#!/usr/bin/env bash
# Publica una instantánea (sin historial) del repositorio privado en el público.
#
# Uso: scripts/publish-public.sh [--push] [--message-file=<archivo>] [rama]
#      (por defecto: main, en seco)
#
# - Toma el contenido de la rama con `git archive` (respeta export-ignore de
#   .gitattributes), lo copia sobre un clon del repositorio público y crea un
#   commit que describe los cambios: los commits del privado desde la última
#   publicación (título y descripción, sin las líneas Co-Authored-By), y al
#   final «Instantánea de OwnFonts-web @<sha>». --message-file usa otro texto.
#   Sin --push solo lo muestra.
# - Antes de hacer commit busca secretos y datos de infraestructura; si
#   encuentra algo, se detiene sin publicar.
# - PROD_SECRET_SHA256 (opcional): hash SHA-256 (hex, 12 primeros) del secreto de
#   reCAPTCHA de producción; se comprueba que ninguna cadena 6L… coincida.
set -euo pipefail

PUBLIC_REPO="${PUBLIC_REPO:-https://github.com/c4p0/OwnFonts.git}"
PUSH=0; REF=main; MSG_FILE=
for a in "$@"; do case "$a" in --push) PUSH=1 ;; --message-file=*) MSG_FILE="${a#*=}" ;; *) REF="$a" ;; esac; done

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

# Mensaje del commit: los cambios desde la última publicación (su «@<sha>»)
MSG="$WORK/msg.txt"
if [[ -n $MSG_FILE ]]; then
  cp "$MSG_FILE" "$MSG"
else
  LAST=$(git log -1 --format=%B | grep -oE '@[0-9a-f]{7,40}' | tail -1 | tr -d @ || true)
  if [[ -n $LAST ]] && git -C "$SRC" merge-base --is-ancestor "$LAST" "$REF" 2>/dev/null; then
    RANGE="$LAST..$REF"
  else
    RANGE="-1 $REF"
  fi
  mapfile -t COMMITS < <(git -C "$SRC" rev-list --reverse $RANGE)
  if (( ${#COMMITS[@]} == 0 )); then COMMITS=("$(git -C "$SRC" rev-parse "$REF")"); fi
  subject() { git -C "$SRC" log -1 --format=%s "$1"; }
  body() { git -C "$SRC" log -1 --format=%b "$1" | grep -v '^Co-Authored-By:' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'; }
  {
    if (( ${#COMMITS[@]} == 1 )); then
      subject "${COMMITS[0]}"; echo
      b=$(body "${COMMITS[0]}"); [[ -n $b ]] && { echo "$b"; echo; }
    else
      # Título: el commit con más líneas cambiadas (el cambio principal)
      main=$(for c in "${COMMITS[@]}"; do
        echo "$(git -C "$SRC" show --numstat --format= "$c" | awk '{s += $1 + $2} END {print s + 0}') $c"
      done | sort -rn | head -1 | cut -d' ' -f2)
      more=$((${#COMMITS[@]} - 1))
      echo "$(subject "$main") (y ${more} cambio$([[ $more -gt 1 ]] && echo s) más)"; echo
      for c in "${COMMITS[@]}"; do
        echo "* $(subject "$c")"
        b=$(body "$c"); [[ -n $b ]] && echo "$b" | sed 's/^/  /'
        echo
      done
    fi
    echo "Instantánea de OwnFonts-web @$SHA."
    echo
  } > "$MSG"
fi

# Nunca atribuir coautoría a herramientas (decisión del autor): se quitan los
# trailers y se aborta si el mensaje sigue mencionando a Claude o Anthropic.
sed -i -E '/^(Co-Authored-By|Generated-By|Signed-off-by):/Id' "$MSG"
if grep -qiE 'claude|anthropic' "$MSG"; then echo "ERROR: el mensaje menciona a Claude/Anthropic; no se publica." >&2; exit 2; fi

echo "==> Buscando secretos"
fail=0
check() {  # descripción, patrón (grep -E), [excepciones (grep -E)]
  local hits rc=0
  hits=$(git grep --cached -nIE "$2" -- . ':!static/fuentes-libres/' ':!themes/') || rc=$?
  # git grep: 0 = hay coincidencias, 1 = ninguna, otro = error (se aborta)
  (( rc > 1 )) && { echo "  ERROR al buscar: $1"; exit 2; }
  if [[ -n ${3:-} && -n $hits ]]; then
    # grep -v: 0 = quedan líneas, 1 = no queda ninguna, otro = patrón inválido (se aborta)
    local erc=0
    hits=$(printf '%s\n' "$hits" | grep -vE "$3") || erc=$?
    (( erc > 1 )) && { echo "  ERROR en las excepciones de: $1"; exit 2; }
  fi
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
# El mensaje del commit también se publica
msg_hits=$(grep -nE "6L[0-9A-Za-z_-]{30,}|BEGIN [A-Z ]*PRIVATE KEY|(^|[^0-9])(192\.168|10\.[0-9]+\.[0-9]+)\.[0-9]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}" "$MSG" \
  | grep -vE "@(email\.com|example\.(com|org)|users\.noreply\.github\.com)" || true)
if [[ -n $msg_hits ]]; then echo "  PROBLEMA: mensaje del commit"; echo "$msg_hits" | sed 's/^/    /'; fail=1; fi
[[ $fail -eq 0 ]] || { echo "Se detiene: revisa lo anterior."; exit 1; }
echo "  sin problemas"

if git diff --cached --quiet; then echo "Nada que publicar: el repositorio público ya está al día."; exit 0; fi
git -c user.name="$(git -C "$SRC" config user.name)" -c user.email="$(git -C "$SRC" config user.email)" \
  commit -q -F "$MSG"
echo "==> Mensaje del commit"; git log -1 --format=%B | sed 's/^/  | /'
git show --stat --format='%h %s' HEAD | tail -5
echo "    ($(git show --stat --format= HEAD | wc -l) líneas de resumen)"
if [[ $PUSH -eq 1 ]]; then git push -q origin HEAD; echo "OK: publicado en $PUBLIC_REPO"; else echo "En seco: añade --push para publicar."; fi
