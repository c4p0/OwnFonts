# Contributing to OwnFonts

**English** · [Español](#contribuir-a-ownfonts)

## Report a problem

Open an [issue](https://github.com/c4p0/OwnFonts/issues) and include:

- the template you used and how you digitized it (scanner or phone);
- what you expected and what happened, with the error message if there is one;
- your browser, or your Linux distribution if you use the command-line version.

Issues are public: only attach pages with your handwriting if you are happy for
anyone to see them.

## Where to start

Issues labelled [good first issue](https://github.com/c4p0/OwnFonts/labels/good%20first%20issue)
are small and say when they are done; many don't need FontForge. Comment on one
before you start, so that two people don't do the same work. Questions are
welcome there too.

## Send a change

1. Fork the repository and follow [Self-hosting](README.md#self-hosting) to run
   OwnFonts on your computer.
2. Make one change per pull request and explain what it fixes and how you tried it.
3. If you change font generation (`ownfonts/`), build a font and check the result.
   [ownfonts/README-CLI.md](ownfonts/README-CLI.md) explains how to do it without
   the website.
4. Interface texts are in `data/ui/`, one file per language. If you can't
   translate a new text, say so in the pull request.

If a pull request needs a small change, I may push it to your branch instead of
asking you, when you allow edits from maintainers. You keep the authorship.

This repository is published from a private one, so an accepted change may also
reach `main` as part of a later publication.

By contributing you agree that your change is published under the
[AGPL-3.0-or-later](LICENSE), like the rest of the code. See
[LICENSING.md](LICENSING.md).

---

# Contribuir a OwnFonts

[English](#contributing-to-ownfonts) · **Español**

## Avisar de un problema

Abre un [issue](https://github.com/c4p0/OwnFonts/issues) e indica:

- la plantilla que usaste y cómo la digitalizaste (escáner o móvil);
- qué esperabas y qué ocurrió, con el mensaje de error si lo hay;
- tu navegador, o tu distribución de Linux si usas la versión de terminal.

Los issues son públicos: adjunta páginas con tu letra solo si no te importa que
las vea cualquiera.

## Por dónde empezar

Los issues con la etiqueta [good first issue](https://github.com/c4p0/OwnFonts/labels/good%20first%20issue)
son pequeños e indican cuándo están terminados; muchos no necesitan FontForge.
Coméntalo en el issue antes de empezar, para que dos personas no hagan lo mismo.
Allí también puedes preguntar.

## Enviar un cambio

1. Haz un fork del repositorio y sigue [README.es.md](README.es.md) para ejecutar
   OwnFonts en tu ordenador.
2. Haz un solo cambio por pull request y explica qué corrige y cómo lo probaste.
3. Si cambias la generación de fuentes (`ownfonts/`), crea una fuente y revisa el
   resultado. [ownfonts/README-CLI.es.md](ownfonts/README-CLI.es.md) explica cómo
   hacerlo sin la web.
4. Los textos de la interfaz están en `data/ui/`, un archivo por idioma. Si no
   puedes traducir un texto nuevo, dilo en el pull request.

Si un pull request necesita un cambio pequeño, puede que lo suba yo a tu rama en
vez de pedírtelo, si permites que los mantenedores la editen. Conservas la autoría.

Este repositorio se publica desde uno privado, así que un cambio aceptado también
puede llegar a `main` dentro de una publicación posterior.

Al contribuir aceptas que tu cambio se publique bajo la
[AGPL-3.0-or-later](LICENSE), igual que el resto del código. Consulta
[LICENSING.md](LICENSING.md).
