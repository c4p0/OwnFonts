#!/bin/bash

set -euo pipefail

# Cambia a false para desactivar los mensajes
DEBUG=true
log_debug() {
  if [ "$DEBUG" = true ]; then
    echo "[DEBUG] $*" >&2
  fi
}

measure_time() {
  local label="$1"
  local start_time="$2"
  local end_time=$(date +%s)
  local elapsed=$((end_time - start_time))
  log_debug "$label took ${elapsed}s"
}

FILE1=$1
FILE2=$2
FILE3=$3
FONT_NAME=$4
FONT_FILE="${FONT_NAME}.ttf"
FONT_SFD="${FONT_NAME}.sfd"
OUTPUT_DIR="public/fonts"

[[ ! -f "$FILE1" || ! -f "$FILE2" || ! -f "$FILE3" ]] && {
  echo "❌ Error: Uno o más archivos de entrada no existen." >&2
  exit 1
}

# Ruta de trabajo temporal
mkdir -p svg
rm -rf svg/* tile_*.png procesame*.png resultado*.png *.pbm *.svg

# Procesar y alinear imágenes
start_align=$(date +%s)
for i in 1 2 3; do
  SCAN_VAR="FILE$i"
  REF_IMG="templates/Plantilla_Ascii_0${i}.png"
  python3 pbm_alinea.py -i "${!SCAN_VAR}" -r "$REF_IMG" -o "resultado${i}.pbm"
  cp "resultado${i}.pbm" "procesame${i}.pbm"
done
measure_time "Alignment" "$start_align"

start_cut=$(date +%s)
# Parámetros de recorte
TILE_WIDTH=287
TILE_HEIGHT=390

# Eliminar bordes en paralelo
export TILE_WIDTH TILE_HEIGHT
ls procesame{1,2,3}.pbm | parallel --eta "mogrify -shave 252x300 {}"

# División en bloques en paralelo
ls procesame{1,2,3}.pbm | parallel --eta "
  FILE={}
  SCENE_START=\$(case \$FILE in
    procesame1.pbm) echo 33 ;;
    procesame2.pbm) echo 113 ;;
    procesame3.pbm) echo 193 ;;
  esac)
  convert \$FILE -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene \$SCENE_START tile_%d.pbm
"

# Recorte final de márgenes en paralelo
ls tile_*.pbm | parallel --eta "mogrify -crop 267x324+10+62 +repage {}"

measure_time "Cut" "$start_cut"




# Vectorización
start_vectorize=$(date +%s)
for i in $(seq 33 272); do
  PBM="tile_${i}.pbm"
  SVG="svg/${i}.svg"

  [[ ! -f "$PBM" ]] && continue
  #potrace "$PBM" -s -a 1.5 -t 2 -O 0.3 -u 5 -o "$SVG" || continue
  potrace "$PBM" -s -a 3 -t 2 -O 1 -u 5 -o "$SVG" || continue
  rm -f "$PBM"
  echo "✅ Generado $SVG" >&2
done
measure_time "Vectorize" "$start_vectorize"

# Limpiar SVG vacíos
#find svg/ -type f -empty -delete
find svg/ -type f -size -522c -delete

start_fontforge=$(date +%s)
# Generar fuente con script Python
if python3 numberSVG_to_fongorge.py "$FONT_NAME"; then
  mv "$FONT_FILE" "$FONT_SFD" "$OUTPUT_DIR/"
  echo "🆗 Fuente generada: $FONT_FILE" >&2
  echo "$FONT_FILE"
else
  echo "❌ Error generando fuente" >&2
  exit 1
fi
measure_time "to_fontforge" "$start_fontforge"
