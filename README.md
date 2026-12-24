# FileMaker Alfred Snippets

Alfred snippets for common Claris FileMaker functions and syntax patterns.

## What is this?
This repository provides a collection of Alfred snippets designed specifically for Claris FileMaker developers. It allows you to quickly insert common FileMaker calculation functions, SQL syntax, JSON patterns, and more, directly into the FileMaker calculation dialog or any code editor.

## Who is it for?
Claris FileMaker developers using macOS and the [Alfred](https://www.alfredapp.com/) productivity app (with the Powerpack enabled) who want to speed up their workflow by typing short triggers instead of writing out full function names or syntax.

## Installation

You need macOS, [Alfred](https://www.alfredapp.com/) and a paid [Alfred Powerpack](https://www.alfredapp.com/powerpack/) licence.

1. Download [`FileMaker_Functions.alfredsnippets`](https://github.com/ABD-Enterprises/sureforge-fm-snippets/raw/main/FileMaker_Functions.alfredsnippets).
2. Double-click the file and confirm the import in Alfred.
3. In Alfred Preferences, open **Features > Snippets** and check **Automatically expand snippets by keyword**. Alfred has this off by default.
4. In macOS, open **System Settings > Privacy & Security > Accessibility** and turn on Alfred. Without it, Alfred cannot see the keywords you type.

If nothing expands, see [INSTALL.md](docs/INSTALL.md#if-nothing-expands).

## First Use

1. Open a calculation in FileMaker Pro, or any text editor.
2. Type `;fmif`. Alfred replaces it with `If ( test ; resultIfTrue ; resultIfFalse )`.
3. Replace each name with your own value, for example `If ( Invoice::Total > 0 ; "Due" ; "Paid" )`.

## Example Triggers

Here are a few examples of what you can type to trigger the snippets:

- `;fmlet` → Inserts a multi-line `Let ( [ var = value ] ; result )` statement.
- `;fmcase` → Inserts a multi-line `Case ( test1 ; result1 ; test2 ; result2 ; defaultResult )` block.
- `;fmif` → Inserts `If ( test ; resultIfTrue ; resultIfFalse )`.
- `;fmsql` → Inserts `ExecuteSQL ( "SELECT field FROM table WHERE id = ?" ; "" ; "" ; id )`.

For a full list and usage guide, see [USAGE.md](docs/USAGE.md).

## Limits

- The snippets insert text only. They do not read your FileMaker file, suggest field names or check the calculation.
- Names such as `text`, `field` and `id` are placeholders for you to replace. Parts in curly braces are optional: delete them, or keep them and remove the braces.
- Some triggers are the start of a longer one, for example `;fmgetuuid` and `;fmgetuuidnumber`. Alfred may expand the short one before you finish typing the long one. This has not been tested here. If it happens, change one of the keywords in Alfred.
- The collection covers functions, not script steps. It does not include every function in the latest FileMaker release.
- There are no tagged releases yet. The file on the `main` branch is the current version.

## Disclaimer

**Note:** This is an unofficial community utility. It is not affiliated with, endorsed by, or associated with Claris International Inc. or FileMaker. "FileMaker" and "Claris" are trademarks of Claris International Inc.

## Helpful Links
- [Alfred Snippets Documentation](https://www.alfredapp.com/help/features/snippets/)
- [Claris FileMaker Function Reference](https://help.claris.com/en/pro-help/content/functions-reference.html)

## Contributing
Want to add a snippet or improve an existing one? See [CONTRIBUTING.md](docs/CONTRIBUTING.md).

## License
This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.
