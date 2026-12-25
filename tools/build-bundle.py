#!/usr/bin/env python3
"""
tools/build-bundle.py

Generates and validates the Alfred snippets bundle (FileMaker_Functions.alfredsnippets)
from the source CSV file (data/FileMaker_Functions_Alfred_Snippets.csv).
Needs Python 3.9 or later and nothing else. It never opens Alfred.

Preserves existing UIDs for unchanged keywords so Alfred snippet collections
update in place without duplicates.
"""

import argparse
import csv
import json
import os
import re
import sys
import tempfile
import uuid
import zipfile
from collections import Counter
from pathlib import Path

REQUIRED_HEADERS = {"Name", "Keyword", "Snippet", "Category"}
# Fixed seed for the UIDs of new snippets. Never change it: Alfred treats a new UID as a new snippet.
UID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/ABD-Enterprises/sureforge-fm-snippets")
NAME_PATTERN = re.compile(r"FM [A-Za-z0-9]+(\([A-Za-z0-9]+\))?")
KEYWORD_PATTERN = re.compile(r";fm[a-z0-9]+")
UID_PATTERN = re.compile(r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}")
# Functions that Claris documents with "Parameters: None". They are written without parentheses.
NO_PARAMETER_FUNCTIONS = {"DatabaseNames", "LayoutObjectUUID", "Pi", "Random", "Self"}
# Text that Alfred would replace when the snippet expands.
ALFRED_PLACEHOLDER = re.compile(
    r"\{(query|clipboard|cursor|random|snippet|var|const|(iso)?(date|time|datetime))\b[^}]*\}", re.IGNORECASE
)
EMPTY_PARENTHESES = re.compile(r"\(\s*\)")


def lint_snippet(name: str, snippet: str) -> list[str]:
    """Return the syntax problems that can be found without FileMaker."""
    errors = []
    function = name[len("FM "):]
    base = function.split("(")[0]
    if base in NO_PARAMETER_FUNCTIONS:
        if snippet != function:
            errors.append(f"'{name}' takes no parameters, so the snippet must be exactly '{function}'")
    elif base == "Get" and function != "Get":
        if snippet != function.replace("(", " ( ").replace(")", " )"):
            errors.append(f"Snippet for '{name}' must be '{function}' with a space inside each parenthesis")
    elif re.match(rf"{re.escape(base)}\b", snippet) is None:
        errors.append(f"Snippet for '{name}' must start with '{base}'")
    # FileMaker writes a quotation mark inside a text constant as \" and a backslash as \\.
    without_strings = re.sub(r'"(?:[^"\\]|\\.)*"', "", snippet, flags=re.DOTALL)
    if '"' in without_strings:
        errors.append(f"Unclosed quotation mark in '{name}'")
    closing = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in without_strings:
        if char in "([{":
            stack.append(char)
        elif char in closing and (not stack or stack.pop() != closing[char]):
            stack = ["unbalanced"]
            break
    if stack:
        errors.append(f"Unbalanced brackets in '{name}'")
    if ALFRED_PLACEHOLDER.search(snippet):
        errors.append(f"'{name}' contains an Alfred dynamic placeholder")
    return errors


def lint_row(idx: int, row: dict, seen_keywords: set, seen_names: set) -> list[str]:
    """Validate a single CSV row according to CONTRIBUTING.md guidelines."""
    errors = []

    # Check for surplus fields (e.g. unquoted comma in snippet)
    if None in row:
        errors.append(f"Row {idx}: Surplus fields detected (possible unquoted comma): {row[None]}")

    # Check for missing fields
    missing_headers = [h for h in REQUIRED_HEADERS if h not in row or row[h] is None]
    if missing_headers:
        errors.append(f"Row {idx}: Missing fields for headers {missing_headers}")

    name = row.get("Name") or ""
    kw = row.get("Keyword") or ""
    snippet = row.get("Snippet") or ""
    category = (row.get("Category") or "").strip()

    if not name:
        errors.append(f"Row {idx}: Name is empty")
    else:
        if NAME_PATTERN.fullmatch(name) is None:
            errors.append(f"Row {idx}: Name '{name}' must look like 'FM Abs' or 'FM Get(UUID)'")
        elif snippet:
            errors.extend(f"Row {idx}: {problem}" for problem in lint_snippet(name, snippet))
        if name in seen_names:
            errors.append(f"Row {idx}: Duplicate name '{name}' found")
        seen_names.add(name)
    if not category:
        errors.append(f"Row {idx}: Category is empty")
    if not snippet:
        errors.append(f"Row {idx}: Snippet is empty for '{name}'")

    if not kw:
        errors.append(f"Row {idx}: Keyword is empty for '{name}'")
    else:
        if not kw.startswith(";fm"):
            errors.append(f"Row {idx}: Keyword '{kw}' must start with ';fm'")
        elif kw != kw.lower():
            errors.append(f"Row {idx}: Keyword '{kw}' must be all lowercase")
        elif KEYWORD_PATTERN.fullmatch(kw) is None:
            errors.append(f"Row {idx}: Keyword '{kw}' may contain only ';fm' followed by letters and digits")
        if kw in seen_keywords:
            errors.append(f"Row {idx}: Duplicate keyword '{kw}' found")
        seen_keywords.add(kw)

    return errors


def load_existing_uids(bundle_path: Path) -> dict[str, str]:
    """Extract existing keyword -> uid mappings from an existing .alfredsnippets zip.

    Raises RuntimeError if the bundle exists but cannot be read or contains malformed JSON,
    preventing partial UID loads that would overwrite existing UIDs on regeneration.
    """
    if not bundle_path.is_file():
        return {}
    uid_map = {}
    seen_uids = set()
    with zipfile.ZipFile(bundle_path, "r") as zf:
        for name in zf.namelist():
            if name.endswith(".json"):
                try:
                    data = json.loads(zf.read(name).decode("utf-8"))
                    snippet_data = data.get("alfredsnippet", {})
                    kw = snippet_data.get("keyword")
                    uid = snippet_data.get("uid")
                    if not kw or not uid:
                        raise ValueError(f"Missing keyword or uid in {name}")
                    if UID_PATTERN.fullmatch(uid) is None:
                        raise ValueError(f"invalid uid '{uid}'")
                    if uid in seen_uids:
                        raise ValueError(f"duplicate uid '{uid}'")
                    if kw in uid_map:
                        raise ValueError(f"duplicate keyword '{kw}'")
                    seen_uids.add(uid)
                    uid_map[kw] = uid
                except Exception as e:
                    raise RuntimeError(f"Corrupt or unparseable snippet '{name}' in {bundle_path.name}: {e}") from e
    return uid_map


def build_snippet_json(name: str, kw: str, snippet: str, uid: str) -> str:
    """Generate formatting-exact Alfred snippet JSON matching existing format."""
    payload = {
        "alfredsnippet": {
            "snippet": snippet,
            "uid": uid,
            "name": name,
            "keyword": kw,
        }
    }
    return json.dumps(payload, indent=2)


def get_snippet_filename(name: str, uid: str) -> str:
    """Standard Alfred snippet filename inside zip."""
    safe_name = name.replace(" ", "_")
    return f"{safe_name} [{uid}].json"


def main():
    parser = argparse.ArgumentParser(description="Build or verify FileMaker Alfred snippets bundle.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check parity between CSV and .alfredsnippets bundle without modifying files.",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("data/FileMaker_Functions_Alfred_Snippets.csv"),
        help="Path to source CSV file.",
    )
    parser.add_argument(
        "--bundle",
        type=Path,
        default=Path("FileMaker_Functions.alfredsnippets"),
        help="Path to output .alfredsnippets bundle.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    csv_path = repo_root / args.csv
    bundle_path = repo_root / args.bundle

    if not csv_path.is_file():
        print(f"Error: CSV file not found at {csv_path}", file=sys.stderr)
        sys.exit(1)

    # 1. Parse and validate CSV with strict parsing
    rows = []
    seen_keywords = set()
    seen_names = set()
    lint_errors = []

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        fieldnames = reader.fieldnames or []
        missing_headers = REQUIRED_HEADERS - set(fieldnames)
        duplicate_headers = sorted(name for name, count in Counter(fieldnames).items() if count > 1)
        if missing_headers:
            lint_errors.append(f"CSV header missing required columns: {missing_headers}")
        if duplicate_headers:
            lint_errors.append(f"CSV header contains duplicate columns: {duplicate_headers}")
        idx = 2
        while not lint_errors:
            try:
                row = next(reader)
            except StopIteration:
                break
            except csv.Error as e:
                lint_errors.append(f"Row {idx}: CSV format error: {e}")
                break
            errs = lint_row(idx, row, seen_keywords, seen_names)
            lint_errors.extend(errs)
            rows.append(row)
            idx += 1

    if not rows and not lint_errors:
        lint_errors.append("CSV file contains no snippet rows")

    if lint_errors:
        print("Linting errors in CSV:", file=sys.stderr)
        for err in lint_errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    try:
        existing_uids = load_existing_uids(bundle_path)
    except (RuntimeError, zipfile.BadZipFile) as e:
        print(f"Error loading bundle: {e}", file=sys.stderr)
        sys.exit(1)

    empty = sum(1 for row in rows if EMPTY_PARENTHESES.search(row["Snippet"]))
    if empty:
        print(f"Note: {empty} snippets insert empty parentheses instead of parameter names.")

    # 2. Build expected entries
    expected_entries = {}
    for row in rows:
        name = row["Name"]
        kw = row["Keyword"]
        snippet = row["Snippet"]
        uid = existing_uids.get(kw)
        if uid is None:
            uid = str(uuid.uuid5(UID_NAMESPACE, kw)).upper()
        fname = get_snippet_filename(name, uid)
        json_content = build_snippet_json(name, kw, snippet, uid)
        expected_entries[fname] = (kw, uid, name, snippet, json_content)

    # 3. Check mode
    if args.check:
        if not bundle_path.is_file():
            print(f"Error: Bundle file not found at {bundle_path}", file=sys.stderr)
            sys.exit(1)

        discrepancies = []
        with zipfile.ZipFile(bundle_path, "r") as zf:
            existing_files = set(zf.namelist())
            if len(existing_files) != len(zf.namelist()):
                discrepancies.append("Bundle contains two files with the same name")
            expected_files = set(expected_entries.keys())

            missing_in_bundle = expected_files - existing_files
            extra_in_bundle = existing_files - expected_files

            if missing_in_bundle:
                discrepancies.append(f"Missing from bundle ({len(missing_in_bundle)} items): {sorted(missing_in_bundle)[:5]}")
            if extra_in_bundle:
                discrepancies.append(f"Extra in bundle ({len(extra_in_bundle)} items): {sorted(extra_in_bundle)[:5]}")

            for fname in sorted(expected_files & existing_files):
                try:
                    bundle_data = zf.read(fname).decode("utf-8")
                    expected_data = expected_entries[fname][4]
                    b_obj = json.loads(bundle_data)["alfredsnippet"]
                    e_obj = json.loads(expected_data)["alfredsnippet"]
                    if b_obj != e_obj:
                        discrepancies.append(f"Content mismatch in {fname}: bundle has {b_obj}, expected {e_obj}")
                except (KeyError, OSError, RuntimeError, TypeError, UnicodeDecodeError, zipfile.BadZipFile, json.JSONDecodeError) as e:
                    discrepancies.append(f"Failed to parse {fname}: {e}")

        if discrepancies:
            print("Parity check FAILED: bundle and CSV are out of sync:", file=sys.stderr)
            for d in discrepancies:
                print(f"  - {d}", file=sys.stderr)
            sys.exit(1)

        print(f"Parity check passed: all {len(rows)} snippets match between CSV and bundle.")
        sys.exit(0)

    # 4. Write bundle atomically via temporary file
    # Write in CSV order with a fixed timestamp, so the same input gives the same archive
    with tempfile.NamedTemporaryFile(
        prefix=f".{bundle_path.name}.", suffix=".tmp", dir=bundle_path.parent, delete=False
    ) as temp_file:
        tmp_bundle = Path(temp_file.name)
    try:
        with zipfile.ZipFile(tmp_bundle, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fname in expected_entries:
                content = expected_entries[fname][4]
                zinfo = zipfile.ZipInfo(fname, date_time=(2026, 1, 1, 0, 0, 0))
                zinfo.compress_type = zipfile.ZIP_DEFLATED
                zinfo.external_attr = 0o600 << 16
                zf.writestr(zinfo, content.encode("utf-8"))
        os.chmod(tmp_bundle, 0o644)
        os.replace(tmp_bundle, bundle_path)
    finally:
        if tmp_bundle.exists():
            tmp_bundle.unlink()

    print(f"Successfully generated {bundle_path.name} with {len(rows)} snippets.")


if __name__ == "__main__":
    main()
