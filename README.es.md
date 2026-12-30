# OwnFonts

[English](README.md) · **Español**

Crea tu propia fuente tipográfica a partir de tu letra: descarga una plantilla, dibuja
los caracteres, súbela y obtén tu fuente en TTF, OTF y WOFF2. Incluye un editor
experimental de espaciado, kerning, ligaduras y cursiva enlazada.

Sitio: https://ownfonts.org · Código: https://github.com/c4p0/OwnFonts

![Una plantilla rellenada a mano y la fuente creada con ella](docs/images/template-to-font.png)

*Letra real, escaneada a 300 ppp y convertida en fuente con OwnFonts.*

## Capturas

Ajusta el espaciado y el kerning de toda la fuente:

![Editor: controles de espaciado junto a la vista previa de la fuente](docs/images/editor-spacing.png)

O corrige una sola letra dibujando sobre ella o moviendo sus nodos:

![Editor: la letra g con sus nodos](docs/images/editor-letters.png)

## Estructura

- `server.js`, `auth.js`, `editor.js`: servidor (Node.js + Express).
- `ownfonts/`: generación de fuentes (alineación, vectorización con potrace, FontForge) y plantillas.
- `layouts/`, `assets/`, `content/`, `data/`: sitio estático (Hugo, tema Kross).
- `scripts/`: compilación del sitio, base GeoIP y gestión de cuentas.

## Instalación

### Docker

Con [Docker](https://docs.docker.com/get-docker/) no hace falta instalar nada más.
La imagen trae la web y la versión para terminal:

```bash
git clone --recurse-submodules https://github.com/c4p0/OwnFonts.git
cd OwnFonts
docker build -t ownfonts .
docker run -d --init --name ownfonts --shm-size=1g -p 127.0.0.1:3000:3000 \
  -e PUBLIC_URL=http://localhost:3000 \
  -v ownfonts-data:/data -v ownfonts-fonts:/opt/ownfonts/public/fonts ownfonts
```

Abre <http://localhost:3000>. Las cuentas y las fuentes se guardan en los dos
volúmenes, así que puedes recrear el contenedor sin perderlas. Para abrirla desde
otros dispositivos, ponla detrás de un proxy con HTTPS: los navegadores no ejecutan
la comprobación anti-bots del formulario por HTTP, salvo en `localhost`.

Para crear una fuente desde la terminal, ejecuta esto en la carpeta de tus escaneos:

```bash
docker run --rm --shm-size=1g --user "$(id -u):$(id -g)" -v "$PWD:/work" -w /work ownfonts \
  ownfonts-cli generar -t basica -n MiLetra pagina1.png
```

### Sin Docker

Requisitos: Node.js 20+, Hugo extended 0.145+ (con Go y PostCSS para compilar el sitio),
Python 3 con OpenCV, NumPy y fontTools, FontForge (con su módulo de Python), potrace,
ImageMagick y poppler-utils (`pdftoppm`).

```bash
git clone --recurse-submodules https://github.com/c4p0/OwnFonts.git
cd OwnFonts
npm ci
CACHE_DIR=$PWD/.cache scripts/build-site.sh   # compila el sitio en public/
PORT=3000 DATA_DIR=./storage node server.js
```

Variables de entorno principales (ver el comienzo de `server.js` y `auth.js`):

| Variable | Uso |
|---|---|
| `PORT`, `HOST` | dirección de escucha (por defecto 3000) |
| `DATA_DIR` | datos de cuentas, fuentes privadas y editor |
| `ALTCHA_HMAC_SECRET` | opcional: secreto HMAC de ALTCHA (anti-bots del formulario); si falta se crea `DATA_DIR/altcha-secret` |
| `SESSION_SECRET` | firma de las cookies de sesión |
| `ADMIN_EMAILS` | cuentas con acceso a las estadísticas |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `PUBLIC_URL` | inicio de sesión con Google (opcional) |
| `TRUST_PROXY` | proxies de confianza, separados por comas (por defecto `loopback`) |

## Versión para terminal

`ownfonts/ownfonts-cli` genera fuentes sin servidor ni navegador con el mismo
motor (ver [ownfonts/README-CLI.es.md](ownfonts/README-CLI.es.md)). Las versiones
empaquetadas (beta) están en las *releases* del repositorio, generadas con
`scripts/make-release.sh`.

## Desde Claude Code

El repositorio incluye una *skill* de [Claude Code](https://claude.com/claude-code)
que usa la versión para terminal: elige la plantilla, copia el PDF imprimible y
genera la fuente a partir de tus escaneos. Se instala una vez:

```bash
git clone https://github.com/c4p0/OwnFonts.git
mkdir -p ~/.claude/skills && cp -r OwnFonts/skills/ownfonts ~/.claude/skills/
```

Después pide a Claude Code «haz una fuente con mi letra». Funciona en local y
necesita las mismas dependencias de Linux que la versión para terminal.

## Licencia

[AGPL-3.0-or-later](LICENSE), sin licencia comercial ni privativa. Hay que
conservar los avisos de autoría (pie «Hecho con OwnFonts», marca de las fuentes
generadas y huella de la obra): ver «Términos adicionales» en LICENSING.md. Detalles y
componentes de terceros en [LICENSING.md](LICENSING.md).
