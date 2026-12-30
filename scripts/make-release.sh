#!/bin/bash
# Empaqueta las dos versiones beta a partir del repositorio público (el código
# ya publicado con publish-public.sh), en dist/:
#   ownfonts-cli-<versión>.tar.gz   motor + ownfonts-cli + plantillas imprimibles
#   ownfonts-web-<versión>.tar.gz   la app web completa, con el tema incluido
#   SHA256SUMS-<versión>.txt
# Uso: scripts/make-release.sh <versión> [url-del-repo-público]
set -euo pipefail
VERSION=${1:?Uso: scripts/make-release.sh <versión> [repo]}
REPO=${2:-https://github.com/c4p0/OwnFonts.git}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
DIST="$ROOT/dist"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

echo "==> Clonando $REPO"
git clone -q --recurse-submodules --depth 1 --shallow-submodules "$REPO" "$WORK/src"
SHA=$(git -C "$WORK/src" rev-parse --short HEAD)
mkdir -p "$DIST"

echo "==> App web ($SHA)"
WEB="ownfonts-web-$VERSION"
mkdir "$WORK/$WEB"
tar -C "$WORK/src" --exclude-vcs -cf - . | tar -C "$WORK/$WEB" -xf -
tar -C "$WORK" -czf "$DIST/$WEB.tar.gz" "$WEB"

echo "==> Terminal ($SHA)"
CLI="ownfonts-cli-$VERSION"
mkdir -p "$WORK/$CLI/static"
rsync -a --exclude 'OwnFonts.sh' --exclude 'OwnFonts-original_OK.sh' --exclude 'public' \
  --exclude '__pycache__' --exclude 'README-CLI*.md' "$WORK/src/ownfonts/" "$WORK/$CLI/ownfonts/"
cp -r "$WORK/src/static/plantillas" "$WORK/$CLI/static/"
# Los dos se enlazan entre sí con su nombre en el paquete
sed 's/README-CLI/README/g' "$WORK/src/ownfonts/README-CLI.md" > "$WORK/$CLI/README.md"
sed 's/README-CLI/README/g' "$WORK/src/ownfonts/README-CLI.es.md" > "$WORK/$CLI/README.es.md"
cp "$WORK/src/LICENSE" "$WORK/src/LICENSING.md" "$WORK/$CLI/"
ln -s ownfonts/ownfonts-cli "$WORK/$CLI/ownfonts-cli"
tar -C "$WORK" -czf "$DIST/$CLI.tar.gz" "$CLI"

(cd "$DIST" && sha256sum "$WEB.tar.gz" "$CLI.tar.gz" > "SHA256SUMS-$VERSION.txt")
echo "==> Listo (código $SHA):"
ls -la "$DIST"/*"$VERSION"*
