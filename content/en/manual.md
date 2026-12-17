---
title: "User guide"
description: "How to create, adjust and install your font with OwnFonts, step by step."
layout: "legal"
translation_note: false
updated: "December 17, 2026"
---

OwnFonts turns your handwriting into a font you can install on your computer or use on a website. All you need is a printer (or a tablet to draw on the PDF), a black marker and a scanner or your phone. It is free, and you do not need an account to create a font.

## 1. Choose a template {#plantilla}

“Choose your template” has templates for six scripts: Latin, Greek, Cyrillic, Japanese, Chinese and Korean. For the Latin alphabet:

| Template | What it is for |
|---|---|
| Capitals | Signs and headings: capitals, numbers and signs only |
| Basic | Everyday use: capitals, lowercase, numbers, ñ and punctuation |
| Basic + symbols | Text with symbols: the previous one plus @ # € % & and more |
| Basic + diacritics | Polish, Kurdish, Dutch: ą ę ż ł, ç ê î û ş, è ë ï… |
| Complete | Maximum coverage |

The more characters you draw, the more complete your font. You do not need to draw letters with accents or diaereses: they are composed from the letter and the accent you draw. Click “Download PDF” and print every page at **100 %**, without “fit to page”.

## 2. Fill it in {#rellenar}

The “How to fill in the template” section on the home page shows it with an animation. In short:

- Each cell has three grey lines: the **baseline**, where every letter sits; the **middle** line, the height of lowercase letters; and the **top** line, the height of capitals and numbers.
- Letters with ascenders (b, d, h, k, l, t) reach the top line; letters with descenders (g, j, p, q, y) go below the baseline.
- Use a **black** marker or pen with a firm stroke. Draw inside the cell, without touching the borders or the printed character.
- Keep all letters the same size so the font looks even.
- If you make a mistake, print that page again rather than crossing it out.

## 3. Scan and upload it {#subir}

- Scan each whole page, straight and well lit. With a phone, shoot from above, without shadows and without cropping the edges of the sheet.
- **PNG** is the fastest format (about a minute); JPEG also works and PDF takes a little longer. Maximum 50 MB per file.
- In “Upload your template” type the “Your font's name”, choose the “Template you used” (the one you printed) and upload each page in its box. If you have a PDF with all the pages, upload it in the first box and leave the others empty.
- If the template does not match or a page is not recognised, OwnFonts will tell you: check that you chose the right template and that the photo shows the whole sheet.

## 4. Download your font {#descargar}

When it is ready you will see your font in use and the download buttons:

- **TTF** or **OTF** to install it on your computer; **WOFF2** to use it on a website.
- “PDF specimen”: a sheet with your font at several sizes and all its characters.
- If some characters were left undrawn, they are listed: they will show in another font.

Your font stays on OwnFonts and does not expire, but it is not listed anywhere: download it now. In this browser you will also see it in the editor, under “Generated in this browser”. With an account you can tick “Save to my account” (private, up to 20 fonts) to find it in “My fonts”. “Share my font with the community” publishes it under the free license you choose; without signing in it is published as “Unknown” and you won't be able to remove it yourself (see the [terms](../terminos/#compartidas)).

## 5. Try it out {#probar}

In “Try your font” type any text and compare your font with community fonts and free fonts. You can also load a font from your computer with “Load a font (.ttf, .otf, .woff)”.

## 6. Adjust it in the editor {#editor}

“Fine-tune your font” (experimental) changes a font generated in this browser, one from “My fonts” or one you upload from your computer. The preview updates as you move each control; if not, click “Refresh preview”. The options are in collapsible sections:

- **Spacing** and **Kerning**: the space between letters and the adjustment between specific pairs (AV, To…). “Automatic kerning” calculates it for you.
- **Style effects**: weight, width, slant, smoothing, sketch effect, outline and grid for the whole font.
- **Fix a letter**: move up or down, resize or retouch a single letter by hand.
- **Ligatures**: letters joined with a drawing of their own (fi, th…), with their template. Without drawing anything, **Ligatures without a template** joins two letters by adjusting their gap and height.
- **Joined script** and **Letter variants**: with their templates, lowercase letters that join each other, and alternative versions of each letter that take turns as you type, for a more natural look.
- **Versions**: save the settings under a name to come back to them.

“Save changes” applies the settings to your font (it always starts from the original drawing, so nothing is lost). “Save as new font” creates another font in “My fonts” and leaves the original untouched. You can also download the result directly in any format.

## 7. Install it {#instalar}

- **Windows:** right-click the TTF or OTF file → “Install”.
- **macOS:** double-click the file → “Install” in Font Book.
- **Linux:** double-click and “Install”, or copy the file to `~/.local/share/fonts`.
- **Web:** use the WOFF2 with an `@font-face` rule in your CSS.

After installing it, restart the program you want to use it in. On phones and tablets, installing fonts depends on the system and on each app.

## 8. Common problems {#problemas}

- **Cut-off or smudged letters:** the stroke touched the cell border or the photo had shadows. Redo that page.
- **Letters of different sizes:** follow the guide lines; in the editor, “Fix a letter” lets you fix a single letter.
- **A character is missing:** it was not in the template you used. Choose a more complete template.
- **Generation is slow or fails:** large PDFs take longer. If it fails, try PNG or try again later.

## 9. Help {#ayuda}

Questions, bugs or ideas? Open an issue in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues). It is public: do not write your email or other personal data. Terms of use and privacy are in the [terms and conditions](../terminos/).
