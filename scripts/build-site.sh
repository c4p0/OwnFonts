#!/usr/bin/env bash
# Compila el sitio Hugo y lo publica en public/ sin tocar los datos de runtime.
#
# Uso (en el servidor, como root o como el usuario ownfonts):
#   /opt/ownfonts/scripts/build-site.sh
#
# Requisitos: hugo extended (0.145.0), go, node/npm (y git en un clon del repositorio).
# - Compila en un directorio temporal y solo si termina bien sincroniza
#   con public/ (rsync --delete), conservando public/fonts/ (fuentes
#   generadas por los usuarios).
# - Los cambios en layouts/ y public/ los sirve Express al instante: no hace
#   falta reiniciar el servicio.
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
APP_USER="${APP_USER:-ownfonts}"
CACHE_DIR="${CACHE_DIR:-/var/cache/ownfonts-build}"

# Re-ejecutar como el usuario de la app si se lanza como root
if [[ $(id -u) -eq 0 && "$APP_USER" != root ]]; then
  install -d -o "$APP_USER" -g "$APP_USER" "$CACHE_DIR"
  exec sudo -u "$APP_USER" env APP_USER="$APP_USER" CACHE_DIR="$CACHE_DIR" "$0" "$@"
fi

mkdir -p "$CACHE_DIR"
export HOME="$CACHE_DIR" GOPATH="$CACHE_DIR/go" GOFLAGS=-modcacherw HUGO_CACHEDIR="$CACHE_DIR/hugo"
cd "$APP_DIR"

echo "==> Tema (submódulo themes/kross-hugo)"
# En un clon de git se descarga el submódulo; en el paquete de la release ya viene incluido
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git submodule update --init --depth 1 themes/kross-hugo
fi
[[ -f themes/kross-hugo/theme.toml || -d themes/kross-hugo/layouts ]] || { echo "ERROR: falta el tema en themes/kross-hugo" >&2; exit 1; }

echo "==> Dependencias de npm (PostCSS/PurgeCSS para el CSS)"
if [[ ! -x node_modules/.bin/postcss || package-lock.json -nt node_modules/.package-lock.json ]]; then
  npm ci --no-audit --no-fund
fi

OUT="$(mktemp -d "$CACHE_DIR/out.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT

echo "==> hugo --gc --minify"
hugo --gc --minify --destination "$OUT"

# Comprobación mínima antes de publicar
[[ -s "$OUT/index.html" ]] || { echo "ERROR: la compilación no generó index.html" >&2; exit 1; }

echo "==> Publicando en public/ (se conserva public/fonts/)"
rsync -a --delete --exclude '/fonts/' "$OUT/" "$APP_DIR/public/"

echo "OK: sitio compilado y publicado"
