# Agent instructions: filemaker-alfred-snippets

<!-- fleet-core:begin (generated: edit the fleet source, not this block) -->
## Fleet core

Applies to new work after a repository adopts this baseline; do not retroactively invalidate in-flight work under its existing contract. It is generated from one source; repository-specific rules go outside the markers.

### Evidence
- Read live state before stating it: fetch the remote, read the default branch, run the command. A number or an "X is missing" taken from a doc or a stale checkout is a claim to verify. A figure in a doc carries its date and how it was read.
- Find the root cause before proposing a remedy. For an unreachable or hung host, check its network interface and the previous boot's log before blaming memory.
- Give one account of a fact. If two places disagree, fix or flag one.
- Say plainly what you did not verify.

### Changes
- One bounded task per change request. Stay in scope: no drive-by edits and no agent scratch files committed.
- Standard workflow: run the repository's relevant declared validation, commit to an unprotected branch, and open a change request. Use the repository's ordinary delivery route unless an explicit owner, adopter or repository requirement selects supervision.
- SureForge supervised contracts are available when work benefits from a bounded contract. They are required when explicitly selected by the owner, adopter or repository; inside a run, its contract and delivery process govern commits and publication. Preserve in-flight contracts and stricter repository or operator requirements; this baseline does not waive them.
- Record one compact, truthful result: tested revision and checks, delivery status, elapsed time and usage where available. Mark unavailable measurements unknown rather than zero; do not create duplicate evidence or accounting gates.
- Generated-policy checks establish instruction consistency; they do not establish runtime enforcement or OS confinement.
- A change request merges after one substantive independent fresh-context review of the exact head has no unresolved P0 or P1 findings, blocking threads are resolved, and every current required check is green. Additional reviews need a specific risk or explicit requirement. A new commit needs a new review; supported native candidate-to-head binding or a clean automatic merge of the base branch may preserve the review under the applicable delivery rules.
- At most three open non-draft change requests per repository. Before starting work, check admission for every target repository: WIP, queue load, default-branch validation and forge API reads must pass. When a target is blocked, finish and land existing work there; unrelated fleet failures do not freeze passing targets. Escalate change-request age without using age alone to block admission. Shared-runner failures affecting a target remain blocking.
- Fix a finding that takes minutes in the current change; fold the rest into an existing tracking issue. A session closes at least as many issues as it opens on its own initiative; tickets the owner asks for in chat are separate.

### Safety
- Never print, log or commit tokens, passwords or keys. Use the credential helper the repository names.
- One writer per checkout: separate worktrees for separate writers. Do not force-push, rebase or delete a branch another session may own.
- Private repositories run CI on self-hosted runners only. A job that must not share a host (for example signing) runs on a dedicated self-hosted runner group, never on a GitHub-hosted runner without the owner's approval.
- Ask the owner only for a step no agent can do or for a spend or legal commitment; decide and record everything else.

### Layout
- AGENTS.md is the canonical agent file; where a CLAUDE.md exists it only imports it. Keep this file under 200 lines.
- Name this repository's validation command, merge rule and changelog rule outside the markers. Rules kept outside the repository are not visible here: if a task seems to need one, ask rather than guess.
- Rules any adopter needs live in SureForge and in this core; rules that name a machine, account or model live in the operator's own configuration repository, from which each tool's settings are meant to be generated so every agent on every machine follows the same rules.
- Shared skills are installed per machine from the fleet skills hub. Name the ones this repository expects below.

### Forge: GitHub
- Prefer REST (`gh api repos/OWNER/REPO/...`) to GraphQL for single reads: the rate-limit pools are shared by every session on the account.
- Required checks and review rules are branch protection or rulesets; read them with `gh api`. Review-thread resolution needs GraphQL.
<!-- fleet-core:end -->

## Repository-specific

- Public repository: the files are world-readable, and so is anything an agent writes into the repository, including issues, pull requests and comments. Keep customer, tenant and internal-host names, private paths and personal data out of all of it. A scan of the tracked files found no home paths or user names (2026-10-21).
- What it is: Alfred text-expansion snippets for Claris FileMaker calculations (`;fm` triggers). The only code is the build tool.
- Layout: `data/FileMaker_Functions_Alfred_Snippets.csv` is the source (columns `Name,Keyword,Snippet,Category`; 360 rows, some snippets span several quoted lines); `FileMaker_Functions.alfredsnippets` is the generated Alfred bundle (a zip of one JSON file per snippet); `tools/build-bundle.py` builds and checks the bundle, with tests in `tests/`; `docs/` holds INSTALL, USAGE and CONTRIBUTING; `README.md` and `SECURITY.md` are at the root.
- Validation: `python3 -m unittest discover -s tests && python3 tools/build-bundle.py --check`. It checks names, keywords, unique ids, bracket balance and that the CSV and the bundle agree. It does not compare parameters with the Claris help; check those by hand against the function's own help page.
- Merge: the fleet core's merge rule applies. The required check on `main` is `sign-off` (read 2026-12-23), a job in `.github/workflows/dco.yml` that also runs the validation above. The rules also require a pull request, squash merging and resolved review threads.
- Changelog: `CHANGELOG.md` at the root is the ledger the pull request template points at. Add one line under `## Unreleased`, in the matching section (`### [FEATURE]`, `### [FIX]`, `### [INTERNAL]` and so on), replacing the `- None.` line if it is the first entry. `docs/CHANGELOG.md` is an older, separate file with one `v1.0.0` entry; leave it alone.
- Bundle and source: change the CSV, run `python3 tools/build-bundle.py`, and commit both files together. Do not edit the zip by hand. The tool keeps the unique id of every existing keyword and does not need Alfred.
- The CSV is the truth for every trigger and expansion: check any example you quote in the docs against it (the documented examples were corrected against it on 2026-10-31).

### Safety

- Never import or open the bundle on the owner's Mac. Double-clicking or running `open` on `FileMaker_Functions.alfredsnippets` imports 360 snippets into the real Alfred setup, where `;fm` triggers expand in any app and may collide with keywords the owner already has. Installation is the owner's step (`docs/INSTALL.md`). To inspect the bundle, unzip a copy into a temporary directory (`unzip -q` into an empty folder) and read the JSON; do not run anything from it.
- Snippet text is typed into the owner's FileMaker calculations and other editors. Keep snippets to plain FileMaker syntax; do not add Alfred dynamic placeholders (such as clipboard, date or cursor tokens) or any text that runs on expansion. None exist today (checked across all 360 snippets).
- Do not add anything personal to a snippet or to the docs: no real field, table, file, customer or server names, and no credentials. Use generic placeholders such as `table`, `field`, `id`.
- `internal/operator-notes/README.md` describes the retired ORC Planner (it carries a status note saying so). It is not an agent instruction; do not follow it. Do not store secrets or machine-local paths in `internal/operator-notes/`.
- The Alfred setting named in `docs/INSTALL.md` ("Automatically expand snippets by keyword") was not checked against a current Alfred; treat the menu path as unverified.

### Skills
- This repository expects no hub skills.
