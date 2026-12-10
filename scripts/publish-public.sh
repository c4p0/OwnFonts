#!/usr/bin/env bash
# Publica una instantánea (sin historial) del repositorio privado en el público.
#
# Uso: scripts/publish-public.sh [--push] [rama]      (por defecto: main, en seco)
#
# - Toma el contenido de la rama con `git archive` (respeta export-ignore de
#   .gitattributes), lo copia sobre un clon del repositorio público y crea un
#   commit «Sincroniza con OwnFonts-web @<sha>». Sin --push solo lo muestra.
# - Antes de hacer commit busca secretos y datos de infraestructura; si
#   encuentra algo, se detiene sin publicar.
# - PROD_SECRET_SHA256 (opcional): hash SHA-256 (hex, 12 primeros) del secreto de
#   reCAPTCHA de producción; se comprueba que ninguna cadena 6L… coincida.
set -euo pipefail

PUBLIC_REPO="${PUBLIC_REPO:-https://github.com/c4p0/OwnFonts.git}"
PUSH=0; REF=main
for a in "$@"; do case "$a" in --push) PUSH=1 ;; *) REF="$a" ;; esac; done

SRC="$(cd "$(dirname "$0")/.." && pwd)"
SHA=$(git -C "$SRC" rev-parse --short "$REF")
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT

echo "==> Exportando $REF ($SHA)"
mkdir "$WORK/export"
git -C "$SRC" archive "$REF" | tar -x -C "$WORK/export"

echo "==> Clonando $PUBLIC_REPO"
git clone -q "$PUBLIC_REPO" "$WORK/pub"
rsync -a --delete --exclude /.git "$WORK/export/" "$WORK/pub/"

# Submódulo del tema: git archive no lo incluye; se registra el mismo commit
THEME_SHA=$(git -C "$SRC" ls-tree "$REF" themes/kross-hugo | awk '{print $3}')
cd "$WORK/pub"
rm -rf themes/kross-hugo
git add -A
[[ -n $THEME_SHA ]] && git update-index --add --cacheinfo "160000,$THEME_SHA,themes/kross-hugo"

echo "==> Buscando secretos"
fail=0
check() {  # descripción, patrón (grep -E), [excepciones (grep -E)]
  local hits rc=0
  hits=$(git grep --cached -nIE "$2" -- . ':!static/fuentes-libres/' ':!themes/') || rc=$?
  # git grep: 0 = hay coincidencias, 1 = ninguna, otro = error (se aborta)
  (( rc > 1 )) && { echo "  ERROR al buscar: $1"; exit 2; }
  [[ -n ${3:-} ]] && hits=$(printf '%s\n' "$hits" | grep -vE "$3" || true)
  hits=$(printf '%s' "$hits" | cut -c1-160)
  if [[ -n $hits ]]; then echo "  PROBLEMA: $1"; echo "$hits" | sed 's/^/    /'; fail=1; fi
}
check "clave de reCAPTCHA asignada a un secreto" "(secret|SECRET)[^=:]*[=:][^;]*['\"]6L[0-9A-Za-z_-]{30,}"
check "contraseña escrita en el código" "pass(word|wd)?['\"]?[[:space:]]*[:=][[:space:]]*['\"][^'\"]{4,}['\"]" "^data/ui/|^content/|autocomplete"
check "clave privada" "BEGIN [A-Z ]*PRIVATE KEY"
check "IP de red local" "(^|[^0-9])(192\\.168|10\\.[0-9]+\\.[0-9]+)\\.[0-9]+"
check "correo electrónico" "[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\\.[A-Za-z.]{2,}" "@(email\\.com|example\\.(com|org)|users\\.noreply\\.github\\.com)"
if [[ -n ${PROD_SECRET_SHA256:-} ]]; then
  while read -r k; do
    [[ $(printf '%s\n' "$k" | sha256sum | cut -c1-12) == "$PROD_SECRET_SHA256" ]] && { echo "  PROBLEMA: aparece el secreto de producción"; fail=1; }
  done < <(git grep --cached -hoIE "6L[0-9A-Za-z_-]{30,}" -- . | sort -u || true)
fi
[[ $fail -eq 0 ]] || { echo "Se detiene: revisa lo anterior."; exit 1; }
echo "  sin problemas"

if git diff --cached --quiet; then echo "Nada que publicar: el repositorio público ya está al día."; exit 0; fi
git -c user.name="$(git -C "$SRC" config user.name)" -c user.email="$(git -C "$SRC" config user.email)" \
  commit -q -m "Sincroniza con OwnFonts-web @$SHA"
git show --stat --format='%h %s' HEAD | tail -5
echo "    ($(git show --stat --format= HEAD | wc -l) líneas de resumen)"
if [[ $PUSH -eq 1 ]]; then git push -q origin HEAD; echo "OK: publicado en $PUBLIC_REPO"; else echo "En seco: añade --push para publicar."; fi
