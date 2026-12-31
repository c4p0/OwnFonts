#!/bin/bash
set -euo pipefail

# Configuración para Node.js
# 1. stdout: Solo el nombre del archivo final de la fuente
# 2. stderr: Logs de progreso
# 3. Archivo temporal con log completo

# Log privado (600) y único por trabajo; se borra si todo va bien y los de
# trabajos fallidos se guardan 7 días para poder revisarlos
find /tmp -maxdepth 1 -name 'ownfonts_*.log' -user "$(id -u)" -mtime +7 -delete 2>/dev/null || true
LOG_FILE=$(umask 077; mktemp /tmp/ownfonts_XXXXXXXX.log)
# Si quien llama pide la ruta del log (ownfonts-cli), se la dejamos escrita
if [[ -n ${OWNFONTS_LOG_PATH_FILE:-} ]]; then
  printf '%s\n' "$LOG_FILE" > "$OWNFONTS_LOG_PATH_FILE"
fi
exec 3>&1  # Guardar stdout original
exec > "$LOG_FILE" 2>&1

# Función de log mejorada
log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >&2
}

# Función para resultado final
output_result() {
  echo "$1" >&3
}

# Manejo de errores: error_exit <mensaje> [mensaje en inglés]
# En español salvo con OWNFONTS_LANG=en, que solo pone ownfonts-cli: server.js
# reconoce algunos de estos textos en español. Los códigos que también leen
# server.js y editor.js (PLANTILLA_NO_COINCIDE, SIN_DIBUJOS) no se traducen
error_exit() {
  local text=$1
  [[ ${OWNFONTS_LANG:-es} == en ]] && text=${2:-$1}
  log "❌ ERROR: $text"
  output_result "ERROR:$text"  # Formato especial para Node.js
  exit 1
}

# Variables de entrada:
#   OwnFonts-node.sh <plantilla> <nombre_fuente> <página1> [página2 ...]
# <plantilla> es un directorio de templates/ con template.json (ver build_templates.py)
# OWNFONTS_PAGES="1,3" (opcional): las páginas recibidas son solo esas páginas de la
# plantilla, en ese orden (reemplazar letras sueltas desde el editor)
TEMPLATE_ID="${1:-}"
FONT_NAME="${2:-}"
shift 2 || true
PAGES=()
for f in "$@"; do
  page=$(realpath -e "$f") || error_exit "Archivo no encontrado: $f" "File not found: $f"
  PAGES+=("$page")
done
FONT_FILE="${FONT_NAME}.ttf"
FONT_SFD="${FONT_NAME}.sfd"

# Ruta base del script
BASE_DIR=$(cd "$(dirname "$0")" && pwd)
# Destino: public/fonts, o el que indique OWNFONTS_OUTPUT_DIR (ligaduras del editor)
OUTPUT_DIR="${OWNFONTS_OUTPUT_DIR:-$BASE_DIR/../public/fonts}"

[[ $TEMPLATE_ID =~ ^[a-z0-9-]+$ ]] || error_exit "Plantilla inválida: $TEMPLATE_ID" "Invalid template: $TEMPLATE_ID"
TEMPLATE_DIR="$BASE_DIR/templates/$TEMPLATE_ID"
MANIFEST="$TEMPLATE_DIR/template.json"
[[ -f $MANIFEST ]] || error_exit "Plantilla desconocida: $TEMPLATE_ID" "Unknown template: $TEMPLATE_ID"
[[ $FONT_NAME =~ ^[A-Za-z0-9_-]{1,64}$ ]] || error_exit "Nombre de fuente inválido" "Invalid font name"
mapfile -t REFS < <(python3 -c 'import json,sys; [print(p["reference"]) for p in json.load(open(sys.argv[1]))["pages"]]' "$MANIFEST")
mapfile -t SPANS < <(python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); [print(m.get("span", 1)) for p in m["pages"]]' "$MANIFEST")
KIND=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("kind", "font"))' "$MANIFEST")
if [[ -n ${OWNFONTS_PAGES:-} ]]; then
  [[ $OWNFONTS_PAGES =~ ^[0-9]+(,[0-9]+)*$ ]] || error_exit "OWNFONTS_PAGES inválido" "Invalid OWNFONTS_PAGES"
  IFS=, read -ra PAGE_NUMS <<< "$OWNFONTS_PAGES"
  for p in "${PAGE_NUMS[@]}"; do
    (( p >= 1 && p <= ${#REFS[@]} )) || error_exit "La plantilla $TEMPLATE_ID no tiene página $p" \
      "Template $TEMPLATE_ID has no page $p"
  done
else
  PAGE_NUMS=($(seq 1 ${#REFS[@]}))
fi
EXPECTED_CELLS=$(python3 -c 'import json,sys; pg=json.load(open(sys.argv[1]))["pages"]; print(sum(c is not None for n in sys.argv[2].split(",") for c in pg[int(n)-1]["cells"]))' "$MANIFEST" "$(IFS=,; echo "${PAGE_NUMS[*]}")")
[[ ${#PAGES[@]} -eq ${#PAGE_NUMS[@]} ]] || error_exit "La plantilla $TEMPLATE_ID tiene ${#PAGE_NUMS[@]} página(s) y se recibieron ${#PAGES[@]}" \
    "Template $TEMPLATE_ID has ${#PAGE_NUMS[@]} page(s) and ${#PAGES[@]} were given"

# Verificar directorio de salida
mkdir -p "$OUTPUT_DIR" || error_exit "No se pudo crear directorio de salida" "Could not create the output folder"

# Directorio temporal
UNIQUE_ID=$(uuidgen)
TMP_DIR="/dev/shm/ownFont_temp/$UNIQUE_ID"
# Todo lo temporal va en TMP_DIR: el servicio no puede escribir en ownfonts/
SVG_SUBDIR="$TMP_DIR/svg"

log "Creando directorios temporales..."
mkdir -p "$TMP_DIR" "$SVG_SUBDIR" || error_exit "Error creando directorios temporales" \
    "Could not create the temporary folders"
trap 'rm -rf "$TMP_DIR" "$SVG_SUBDIR"' EXIT

# Procesamiento principal
try() {
  "$@" || error_exit "Falló el comando: $*" "Command failed: $*"
}

cd "$TMP_DIR"
try cp "$BASE_DIR"/pbm_align.py "$TMP_DIR/"

# Recorte en rejilla de 8x10 celdas de 287x390 px tras quitar el margen
# (con "span" 2, celdas dobles: 4x10 de 574x390): lo hace pbm_align.py --tiles
POTRACE_OPTS="-s -a 3 -t 2 -O 1 -u 5"
JOBS=$(nproc 2>/dev/null || echo 2)
export POTRACE_OPTS SVG_SUBDIR
vectorize_tile() {
  local tile=$1 cell
  cell=$(basename "$tile" .pbm); cell=${cell#tile_${PAGE_N}_}
  potrace "$tile" $POTRACE_OPTS -o "$SVG_SUBDIR/p${PAGE_N}_${cell}.svg"
}
export -f vectorize_tile

for i in "${!PAGES[@]}"; do
  n=${PAGE_NUMS[$i]}
  input_file="pagina${n}.png"
  try cp "${PAGES[$i]}" "$TMP_DIR/$input_file"
  ref_file="$TEMPLATE_DIR/${REFS[$((n - 1))]}"

  span=${SPANS[$((n - 1))]}
  [[ $span =~ ^[1248]$ ]] || error_exit "span inválido en la plantilla" "Invalid span in the template"

  log "Alineando página $n con $(basename "$ref_file")"
  # pbm_align.py también recorta la rejilla en celdas (tile_<n>_<i>.pbm): con
  # "span" 2, celdas dobles de 574 px; de cada celda queda el interior
  # (W-20)x324+10+62, sin la etiqueta impresa
  set +e
  python3 pbm_align.py -i "$input_file" -r "$ref_file" -o "$TMP_DIR" \
    --check-template "$BASE_DIR/templates" "$TEMPLATE_ID" "$n" \
    --tiles "$TMP_DIR/tile_${n}_" "$span" 2> "$TMP_DIR/align.log"
  rc=$?
  set -e
  cat "$TMP_DIR/align.log" >&2
  if [[ $rc -eq 3 ]]; then
    # Formato para server.js: PLANTILLA_NO_COINCIDE|<página>[|<plantilla parecida>|<su página>]
    hint=$(sed -n 's/^PLANTILLA_NO_COINCIDE|//p' "$TMP_DIR/align.log" | head -1)
    error_exit "PLANTILLA_NO_COINCIDE|$n${hint:+|$hint}"
  fi
  [[ $rc -eq 0 ]] || error_exit "Falló el comando: pbm_align página $n" "Command failed: pbm_align page $n"

  result="resultado_pagina${n}.pbm"
  [[ -f $result ]] || error_exit "No se generaron archivos PBM" "No PBM files were generated"

  log "Vectorizando página $n..."
  # potrace en paralelo, una celda por proceso
  PAGE_N=$n
  export PAGE_N
  printf '%s\0' "$TMP_DIR"/tile_${n}_*.pbm \
    | xargs -0 -n 1 -P "$JOBS" bash -c 'vectorize_tile "$1"' _ \
    || error_exit "Falló el comando: potrace página $n" "Command failed: potrace page $n"
done

# Verificar SVGs generados
if [[ $(find "$SVG_SUBDIR" -name '*.svg' | wc -l) -lt $EXPECTED_CELLS ]]; then
  error_exit "Insuficientes archivos SVG generados" "Not enough SVG files were generated"
fi

# Generar fuente
log "Generando fuente con FontForge..."
cd "$TMP_DIR"
set +e
python3 "$BASE_DIR/svg_to_fongorge.py" "$FONT_NAME" "$SVG_SUBDIR" "$MANIFEST"
rc=$?
set -e
[[ $rc -eq 4 ]] && error_exit "SIN_DIBUJOS"
[[ $rc -eq 0 ]] || error_exit "Falló el comando: svg_to_fongorge.py" "Command failed: svg_to_fongorge.py"

# Mover archivos finales (ligaduras y cursiva son solo un .sfd con sus glifos)
if [[ $KIND != font && -f "$FONT_SFD" ]]; then
  try mv "$FONT_SFD" "$OUTPUT_DIR/"
  FONT_FILE="$FONT_SFD"
elif [[ -f "$FONT_FILE" && -f "$FONT_SFD" && -f "${FONT_NAME}.otf" && -f "${FONT_NAME}.woff2" ]]; then
  try mv "$FONT_FILE" "$FONT_SFD" "${FONT_NAME}.otf" "${FONT_NAME}.woff2" "$OUTPUT_DIR/"
  # Informe de caracteres sin dibujar (archivo oculto: no lo sirve express.static)
  [[ -f "${FONT_NAME}.report.json" ]] && mv "${FONT_NAME}.report.json" "$OUTPUT_DIR/.${FONT_NAME}.report.json"
else
  error_exit "Archivos de fuente no generados" "The font files were not generated"
fi

# Limpieza
log "Limpiando archivos temporales..."
rm -rf "$TMP_DIR" "$SVG_SUBDIR"

# Resultado final
output_result "$FONT_FILE"
log "✅ Proceso completado exitosamente"
rm -f "$LOG_FILE"
