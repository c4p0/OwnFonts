# OwnFonts

**English** · [Español](README.es.md)

**Turn your handwriting into a real font.** Print a template, fill it in with a
pen, scan or photograph it, and download your font as TTF, OTF and WOFF2. Then
fine-tune spacing, kerning, ligatures and individual letters in the browser.

Free software (AGPL-3.0), free to use with no limits, and self-hostable: your
handwriting stays yours.

**Try it:** https://ownfonts.org

![A template filled in by hand and the font made from it](docs/images/template-to-font.png)

*Real handwriting, scanned at 300 dpi and turned into a font with OwnFonts.*

## Features

- **Six scripts:** Latin, Greek, Cyrillic, Japanese (kana and kanji), Chinese
  (simplified and traditional) and Korean (jamo and syllables), with printable
  templates from capitals only up to full coverage.
- **Accents for free:** accented letters are composed from the base letter and
  the accent you draw.
- **TTF, OTF and WOFF2**, plus a PDF specimen of your font.
- **Editor** (experimental): spacing, automatic and manual kerning, weight,
  width, slant and other style effects, fixing a single letter by hand,
  ligatures, joined script and letter variants that alternate as you type.
- **Interface in 18 languages.**
- **Command-line version** (beta, Linux): the same engine without a server or
  browser, see [ownfonts/README-CLI.md](ownfonts/README-CLI.md) (in Spanish).

## Screenshots

Adjust the spacing and kerning of the whole font:

![Editor: spacing controls next to a preview of the font](docs/images/editor-spacing.png)

Or fix a single letter by drawing on it or moving its nodes:

![Editor: the letter g with its nodes](docs/images/editor-letters.png)

## Use it from Claude Code

The repository includes a [Claude Code](https://claude.com/claude-code) skill
that drives the command-line version: it picks a template, copies the printable
PDF and builds the font from your scans. Install it once:

```bash
git clone https://github.com/c4p0/OwnFonts.git
mkdir -p ~/.claude/skills && cp -r OwnFonts/skills/ownfonts ~/.claude/skills/
```

Then ask Claude Code to "make a font from my handwriting". It runs locally and
needs the same Linux dependencies as the command-line version.


## How it works

1. Choose a template and print it at 100 %.
2. Draw one character per cell with a black pen, sitting on the baseline.
3. Scan each page, or photograph it from above without shadows.
4. Upload the pages: OwnFonts aligns them with the template, vectorizes each
   cell with potrace and builds the font with FontForge.

The [user guide](https://ownfonts.org/en/manual/) covers each step.

## Self-hosting

### Docker

With [Docker](https://docs.docker.com/get-docker/) you don't need to install
anything else. The image has the website and the command line:

```bash
git clone --recurse-submodules https://github.com/c4p0/OwnFonts.git
cd OwnFonts
docker build -t ownfonts .
docker run -d --init --name ownfonts --shm-size=1g -p 127.0.0.1:3000:3000 \
  -e PUBLIC_URL=http://localhost:3000 \
  -v ownfonts-data:/data -v ownfonts-fonts:/opt/ownfonts/public/fonts ownfonts
```

Open <http://localhost:3000>. Accounts and fonts are kept in the two volumes, so
you can recreate the container without losing them. To open it from other
devices, put it behind a proxy with HTTPS: browsers don't run the form's anti-bot
check over plain HTTP, except on `localhost`.

To build a font from the command line, run this in the folder with your scans:

```bash
docker run --rm --shm-size=1g --user "$(id -u):$(id -g)" -v "$PWD:/work" -w /work ownfonts \
  ownfonts-cli generar -t basica -n MyFont page1.png
```

### Without Docker

Requirements: Node.js 20+, Hugo extended 0.145+ (with Go and PostCSS to build the
site), Python 3 with OpenCV, NumPy and fontTools, FontForge (with its Python
module), potrace, ImageMagick and poppler-utils (`pdftoppm`).

```bash
git clone --recurse-submodules https://github.com/c4p0/OwnFonts.git
cd OwnFonts
npm ci
CACHE_DIR=$PWD/.cache scripts/build-site.sh   # builds the site into public/
PORT=3000 DATA_DIR=./storage node server.js
```

Main environment variables (see the top of `server.js` and `auth.js`):

| Variable | Purpose |
|---|---|
| `PORT`, `HOST` | listen address (default 3000) |
| `DATA_DIR` | accounts, private fonts and editor data |
| `ALTCHA_HMAC_SECRET` | optional: HMAC secret for ALTCHA (form anti-bot); if missing, `DATA_DIR/altcha-secret` is created |
| `SESSION_SECRET` | signs the session cookies |
| `ADMIN_EMAILS` | accounts allowed to see the statistics |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `PUBLIC_URL` | Google sign-in (optional) |
| `TRUST_PROXY` | trusted proxies, comma-separated (default `loopback`) |

## Project layout

- `server.js`, `auth.js`, `editor.js`: server (Node.js + Express).
- `ownfonts/`: font generation (alignment, vectorization with potrace,
  FontForge) and templates.
- `layouts/`, `assets/`, `content/`, `data/`: static site (Hugo, Kross theme).
- `scripts/`: site build, GeoIP database and account management.

## License

[AGPL-3.0-or-later](LICENSE), with no commercial or proprietary license. The
authorship notices must be kept (the "Made with OwnFonts" footer, the mark in
generated fonts and the work's fingerprint): see the "Términos adicionales"
section (additional terms under AGPL-3.0 section 7) in
[LICENSING.md](LICENSING.md), in Spanish, which also lists the third-party
components.

If OwnFonts is useful to you, a ⭐ on GitHub helps other people find it.
