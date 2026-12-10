#!/bin/bash
set -euo pipefail

# Configuración para Node.js
# 1. stdout: Solo el nombre del archivo final de la fuente
# 2. stderr: Logs de progreso
# 3. Archivo temporal con log completo

LOG_FILE="/tmp/ownfonts_$(date +%s).log"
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

# Manejo de errores
error_exit() {
  log "❌ ERROR: $1"
  output_result "ERROR:$1"  # Formato especial para Node.js
  exit 1
}

# Variables de entrada
FILE1=$(realpath "$1") || error_exit "Archivo 1 no encontrado"
FILE2=$(realpath "$2") || error_exit "Archivo 2 no encontrado"
FILE3=$(realpath "$3") || error_exit "Archivo 3 no encontrado"
FONT_NAME="$4"
FONT_FILE="${FONT_NAME}.ttf"
FONT_SFD="${FONT_NAME}.sfd"
OUTPUT_DIR="../public/fonts"

# Ruta base del script
BASE_DIR=$(cd "$(dirname "$0")" && pwd)

# Verificar directorio de salida
mkdir -p "$BASE_DIR/$OUTPUT_DIR" || error_exit "No se pudo crear directorio de salida"

# Directorio temporal
UNIQUE_ID=$(uuidgen)
TMP_DIR="/dev/shm/ownFont_temp/$UNIQUE_ID"
SVG_SUBDIR="$BASE_DIR/svg/$UNIQUE_ID"

log "Creando directorios temporales..."
mkdir -p "$TMP_DIR" "$SVG_SUBDIR" || error_exit "Error creando directorios temporales"

# Procesamiento principal
try() {
  "$@" || error_exit "Falló el comando: $*"
}

log "Copiando archivos al directorio temporal..."
try cp "$FILE1" "$FILE2" "$FILE3" "$TMP_DIR/"
try cp "$BASE_DIR"/templates/Plantilla_Ascii_new*.png "$TMP_DIR/"
try cp "$BASE_DIR"/pbm_align.py "$TMP_DIR/"

cd "$TMP_DIR"

# Procesar imágenes
log "Procesando imágenes con alineación..."
for i in {1..3}; do
  input_file="$(basename "${!i}")"
  ref_file="Plantilla_Ascii_new0$i.png"
  
  log "Procesando imagen $i: $input_file"
  try python3 pbm_align.py -i "$input_file" -r "$ref_file" -o "$TMP_DIR"
done

# Verificar archivos PBM generados
if [[ $(ls "$TMP_DIR"/resultado*.pbm 2>/dev/null | wc -l) -eq 0 ]]; then
  error_exit "No se generaron archivos PBM"
fi

# Recorte de imágenes
log "Recortando imágenes..."
export TILE_WIDTH=287
export TILE_HEIGHT=390
for i in {1..3}; do
  scene_start=$((i == 1 ? 33 : (i == 2 ? 113 : 193)))
  input_file="resultado_$(basename "${!i%.*}").pbm"
  
  log "Recortando imagen $i (scene_start=$scene_start)"
  try convert "$input_file" -shave 252x300 -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene $scene_start "$TMP_DIR/tile_%d.pbm"
done

# Procesar tiles
log "Vectorizando tiles..."
export POTRACE_OPTS="-s -a 3 -t 2 -O 1 -u 5"
find "$TMP_DIR" -name 'tile_[0-9]*.pbm' | while read -r tile; do
  tile_num=$(basename "$tile" .pbm | sed 's/tile_//')
  if [[ $tile_num -ge 33 && $tile_num -le 272 ]]; then
    try mogrify -crop 267x324+10+62 +repage "$tile"
    try potrace "$tile" $POTRACE_OPTS -o "$SVG_SUBDIR/${tile_num}.svg"
  fi
done

# Verificar SVGs generados
if [[ $(find "$SVG_SUBDIR" -name '*.svg' | wc -l) -lt 200 ]]; then
  error_exit "Insuficientes archivos SVG generados"
fi

# Generar fuente
log "Generando fuente con FontForge..."
cd "$BASE_DIR"
try python3 "$BASE_DIR/svg_to_fongorge.py" "$FONT_NAME" "$SVG_SUBDIR"

# Mover archivos finales
if [[ -f "$FONT_FILE" && -f "$FONT_SFD" ]]; then
  try mv "$FONT_FILE" "$FONT_SFD" "$BASE_DIR/$OUTPUT_DIR/"
else
  error_exit "Archivos de fuente no generados"
fi

# Limpieza
log "Limpiando archivos temporales..."
rm -rf "$TMP_DIR" "$SVG_SUBDIR"

# Resultado final
output_result "$FONT_FILE"
log "✅ Proceso completado exitosamente"