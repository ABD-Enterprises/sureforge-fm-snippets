# Installation Guide

Follow these steps to install the FileMaker Alfred Snippets collection.

## Prerequisites
- macOS
- [Alfred](https://www.alfredapp.com/) installed
- **Alfred Powerpack** purchased and activated (required for Snippets functionality)

## Steps

1. **Download the snippets file.**
   Download [FileMaker_Functions.alfredsnippets](https://github.com/ABD-Enterprises/sureforge-fm-snippets/raw/main/FileMaker_Functions.alfredsnippets) from <https://github.com/ABD-Enterprises/sureforge-fm-snippets>.

2. **Import it into Alfred.**
   Double-click the downloaded file. Alfred asks whether to import the collection. Confirm.

3. **Turn on automatic expansion.**
   In Alfred Preferences, open **Features** > **Snippets** and check **Automatically expand snippets by keyword**. Alfred has this off by default.

4. **Allow Alfred in macOS.**
   Open **System Settings** > **Privacy & Security** > **Accessibility** and turn on Alfred. Alfred needs this to recognise the keywords you type.

5. **Try one.**
   In a text editor or a FileMaker calculation, type `;fmif`. It should be replaced by `If ( test ; resultIfTrue ; resultIfFalse )`.

## If Nothing Expands

- If Alfred is already on in the Accessibility list, quit Alfred, remove it from the list, add it again and reopen it.
- Turn on Alfred under **System Settings** > **Privacy & Security** > **Input Monitoring** as well. Alfred's help says some Macs need this.
- In Alfred's Snippets preferences, check that the collection is enabled and that the checkbox next to the snippet is on.
- Look for a warning there about secure entry. While another app holds secure input, no snippet can expand.

These steps follow Alfred's own help: [setting up auto-expansion](https://www.alfredapp.com/help/features/snippets/auto-expansion/) and [snippet troubleshooting](https://www.alfredapp.com/help/troubleshooting/snippets/).
