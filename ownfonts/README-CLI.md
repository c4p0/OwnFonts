# OwnFonts for the command line (beta)

[Español](README-CLI.es.md)

Turn your handwriting into a font without a server or a browser: print a
template, fill it in by hand, scan it, and `ownfonts-cli` builds the font as TTF,
OTF, WOFF2 and SFD (FontForge). It uses the same engine as https://ownfonts.org.

## Requirements

Linux (tested on Debian 13) with:

```bash
sudo apt install python3 python3-opencv python3-numpy python3-fontforge fontforge \
  potrace imagemagick poppler-utils uuid-runtime
./ownfonts-cli check          # checks that nothing is missing
```

## Usage

```bash
./ownfonts-cli templates                          # lists the templates (id, pages)
./ownfonts-cli template completa ~/Templates      # copies the PDF to print
# ...print it, fill in each box by hand and scan it (300 dpi, without cropping)...
./ownfonts-cli generate -t completa -n MyHandwriting -o ~/Fonts page1.png page2.png page3.png
./ownfonts-cli generate -t completa -n MyHandwriting -o ~/Fonts scan.pdf   # one PDF with all the pages
```

- The pages can be PNG, JPEG or PDF, in the order of the template.
- The name can have letters, numbers, `-` and `_` (64 at most).
- At the end it tells how many glyphs it created and which characters were not drawn.
- If something fails, it shows the reason and the path of the full log.
- The `ligaduras`, `variantes` and `cursiva` templates are for the editor of the website.
- The messages are in Spanish if your system is in Spanish, and in English otherwise.

## License

AGPL-3.0-or-later with the additional terms in `LICENSING.md` (attribution, name
and logo; in Spanish). Source code: https://github.com/c4p0/OwnFonts
