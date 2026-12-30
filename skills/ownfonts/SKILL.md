---
name: ownfonts
description: Turn handwriting into a real installable font (TTF, OTF, WOFF2) with OwnFonts, locally. Use when the user wants to make a font from their own handwriting, asks for a printable handwriting-font template, or has scans or photos of a filled-in OwnFonts template and wants the font. Covers Latin, Greek, Cyrillic, Japanese, Chinese and Korean templates. Not for choosing, recommending or identifying existing fonts.
---

# OwnFonts

Printed template, filled in by hand, scanned → installable font. The
`ownfonts-cli` command does all the work (alignment, vectorization, font
assembly) with the same engine as https://ownfonts.org. You choose the
template, run the commands and explain the results. Never edit glyph outlines,
SVG paths or coordinates yourself.

## Setup (once per session)

Find the CLI, in this order:

1. `command -v ownfonts-cli`
2. `ownfonts/ownfonts-cli` inside a clone of https://github.com/c4p0/OwnFonts
3. `ownfonts-cli` at the top of an unpacked `ownfonts-cli-<version>.tar.gz`
   from the repository's releases

If none exists, ask the user whether to clone the repository or download the
latest `cli-v*` release; do not do either without asking. Below, `$OF` stands
for the path you found: paste the real path in every command, since shell
variables do not persist between tool calls.

Then run `$OF check`. It lists each dependency as `ok` or `MISSING` (`FALTA`
when the system language is Spanish). The CLI needs Linux. If something is
missing, show the user the `apt install` line that `check` prints and let them
run it: it needs `sudo`.

## Decide the flow

- **No template filled in yet** → Template flow.
- **The user gives scans or photos of filled-in pages** → Build flow.
- **The user wants spacing, kerning, ligatures or other changes** → those are in
  the web editor at https://ownfonts.org (it accepts a TTF/OTF uploaded from
  the computer); the CLI only builds the font.

## Template flow

1. `$OF templates` lists every template: id, number of pages and name. Never
   guess an id; pick from this list. Templates marked as being for the editor
   (`ligaduras`, `variantes`, `cursiva`) do not build a font on their own.
2. Suggest one: `basica` (capitals, lowercase, digits, punctuation) for
   everyday use, `completa` for maximum Latin coverage, `basica-diacriticos`
   for Polish, Dutch, Kurdish and similar, `mayusculas` for capitals only; for
   other scripts, the matching `griego*`, `ruso*`, `kana*`, `ko-*` or `zh-*`
   template. Accented Latin letters are composed automatically from the base
   letter and the accent the user draws, so they need not be drawn one by one.
3. `$OF template <id> <folder>` copies the printable PDF and prints its path.
4. Tell the user to print every page at 100 % (no "fit to page"), draw one
   character per cell with a black pen, sitting on the baseline and inside the
   cell, then scan each whole page (300 dpi, not cropped) or photograph it from
   above with even light and no shadows.

## Build flow

```bash
$OF generate -t <template-id> -n <Name> -o <output-folder> page1.png page2.png ...
$OF generate -t <template-id> -n <Name> -o <output-folder> all-pages.pdf
```

- Pages are PNG, JPEG or PDF, one file per page **in the template's page
  order**, or a single PDF with all the pages. The number of pages must match
  the template's (see `$OF templates`).
- The name: letters, digits, `-` and `_`, at most 64 characters. Suggest one
  from the user's name if they do not give one.
- It takes one to two minutes. On success it prints the number of glyphs, the
  characters left undrawn (they will fall back to another font) and the paths
  of the `.ttf`, `.otf`, `.woff2` and `.sfd` (FontForge source) files.

Report the file paths and any undrawn characters. TTF or OTF is for installing
on a computer, WOFF2 for websites.

## When it fails

The error line says why; the full log path is printed after it.

| Message | Meaning and what to tell the user |
|---|---|
| `page <n> does not match that page of the template[; it looks like page <m> of <name> (<id>)]` / `PLANTILLA_NO_COINCIDE\|<n>[\|<template name>\|<m>]` | Page `<n>` does not look like that template page. If another template and page follow, the scan matches that one instead: check the template id (`$OF templates` lists names and ids) and the page order. |
| `Command failed: pbm_align page <n>` / `Falló el comando: pbm_align página <n>` | Page `<n>` could not be aligned: the sheet is cropped, blurred, too dark or not fully in the picture. Rescan it whole. |
| `no drawings found on the scanned pages` / `SIN_DIBUJOS` | Only with the editor templates (`ligaduras`, `variantes`, `cursiva`): nothing drawn was found. Use a black pen with a firm stroke. |
| `template <id> has N page(s) and you gave M` / `la plantilla <id> tiene N página(s) y diste M` | Wrong number of pages for that template. |
| `invalid name` / `nombre no válido` | Fix the `-n` name. |

For anything else, read the log and explain the cause in plain words. Do not
retry the same command unchanged.

## License

OwnFonts is AGPL-3.0. Fonts made with it belong to whoever drew them; the
generated files include an OwnFonts origin mark (maker "OwnFonts" and a link to
the source). See LICENSING.md in the repository.
