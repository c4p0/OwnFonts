# Licencia de OwnFonts

Copyright © 2025-2026 c4p0 (https://github.com/c4p0)

Código fuente: https://github.com/c4p0/OwnFonts

OwnFonts tiene **doble licencia**:

1. **GNU Affero General Public License v3.0** (`AGPL-3.0-only`, texto completo en
   [LICENSE](LICENSE)). Es software libre: puedes usarlo, estudiarlo, modificarlo y
   redistribuirlo, también con fines comerciales, siempre que cumplas la AGPL. En
   particular, si ofreces OwnFonts (o una versión modificada) como servicio a través
   de una red, debes ofrecer a sus usuarios el código fuente completo de tu versión
   bajo la misma licencia (sección 13).

2. **Licencia comercial.** Si quieres usar OwnFonts sin las obligaciones de la AGPL
   (por ejemplo, integrarlo en un producto o servicio de código cerrado), necesitas
   una licencia comercial del autor. Pídela abriendo una incidencia en
   https://github.com/c4p0/OwnFonts/issues.

## Términos adicionales (sección 7 de la AGPL-3.0)

Según la sección 7(b) de la AGPL-3.0, quien use, modifique o redistribuya OwnFonts,
o lo ofrezca como servicio en red, debe conservar estos avisos de autoría:

1. En las páginas web del servicio, un aviso visible «Hecho con OwnFonts» (o su
   traducción) con un enlace al código fuente de la versión que se ejecuta. Es el
   pie que añade `layouts/partials/essentials/footer.html`.
2. En las fuentes y muestras PDF que genere el servicio, la marca de origen que
   escribe `ownfonts/ownfonts_mark.py`: fabricante «OwnFonts», enlace al código y
   URL del sitio que las generó.
3. Los avisos de copyright y la huella de la obra `ownfonts-c4p0-f057ced487ad12da`
   de los archivos fuente, de la cabecera HTTP `X-OwnFonts` y de las etiquetas
   `<meta name="generator">` y `<meta name="ownfonts">`.

Si una versión modificada cambia el aviso, debe seguir indicando que deriva de
OwnFonts y enlazar a https://github.com/c4p0/OwnFonts. La marca de las fuentes no da
al autor de OwnFonts ningún derecho sobre ellas: son de quien las dibuja.

## Contribuciones

Para poder mantener la doble licencia, al enviar una contribución (pull request,
parche, etc.) aceptas que se publique bajo la AGPL-3.0 y concedes al autor el derecho
de distribuirla también bajo la licencia comercial. Si no estás de acuerdo, indícalo
antes de enviarla.

## Componentes de terceros

| Componente | Licencia | Dónde |
|---|---|---|
| Tema Kross Hugo (Themefisher) y los archivos derivados de él en `layouts/` y `assets/` | MIT | [themes/kross-hugo/LICENSE](themes/kross-hugo/LICENSE) |
| Great Vibes, Playball (TypeSETit) | SIL Open Font License 1.1 | `static/fuentes-libres/OFL-*.txt` |
| Murah (Afkari Studio) | Gratuita para uso personal y comercial según su autor; no se redistribuye para descargar | `data/fuentes_libres.json` |
| Dependencias de Node.js | Las de cada paquete | `package.json` |

Las fuentes que crean los usuarios no forman parte de este código: son de sus autores
(ver los términos y condiciones del sitio).
