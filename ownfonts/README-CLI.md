# OwnFonts por terminal (beta)

Crea una fuente con tu letra sin servidor ni navegador: imprimes una plantilla,
la rellenas a mano, la escaneas y `ownfonts-cli` genera la fuente en TTF, OTF,
WOFF2 y SFD (FontForge). Usa el mismo motor que la web https://ownfonts.cielo.ovh.

## Requisitos

Linux (probado en Debian 13) con:

```bash
sudo apt install python3 python3-opencv python3-numpy python3-fontforge fontforge \
  potrace imagemagick poppler-utils uuid-runtime
./ownfonts-cli comprobar      # revisa que no falte nada
```

## Uso

```bash
./ownfonts-cli plantillas                         # lista las plantillas (id, páginas)
./ownfonts-cli plantilla completa ~/Plantillas    # copia el PDF para imprimir
# ...imprime, rellena cada casilla con tu letra y escanea (300 ppp, sin recortar)...
./ownfonts-cli generar -t completa -n MiLetra -o ~/Fuentes pagina1.png pagina2.png pagina3.png
./ownfonts-cli generar -t completa -n MiLetra -o ~/Fuentes escaneo.pdf   # un PDF con todas las páginas
```

- Las páginas pueden ser PNG, JPEG o PDF, en el orden de la plantilla.
- El nombre admite letras, números, `-` y `_` (máx. 64).
- Al terminar indica los glifos creados y los caracteres que quedaron sin dibujar.
- Si algo falla, muestra el motivo y la ruta del registro completo.
- Las plantillas `ligaduras`, `variantes` y `cursiva` sirven para el editor de la web.

## Licencia

AGPL-3.0-or-later con los términos adicionales de `LICENSING.md` (atribución,
nombre y logo). Código fuente: https://github.com/c4p0/OwnFonts

---

## English (short)

Command-line OwnFonts: print a template, fill it in by hand, scan it, and
`ownfonts-cli generar -t <template> -n <Name> -o <dir> <pages...>` builds TTF,
OTF, WOFF2 and SFD files. `./ownfonts-cli comprobar` checks the dependencies
listed above; `./ownfonts-cli plantillas` lists templates and
`./ownfonts-cli plantilla <id> [dir]` copies the printable PDF.
License: AGPL-3.0-or-later (see LICENSING.md).
