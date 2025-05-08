#!/bin/bash

set -e

DEBUG=true  # Cambia a false para desactivar los mensajes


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

# Entradas
FILE1="$1"
FILE2="$2"
FILE3="$3"
FONT_NAME="$4"

OUTPUT_DIR="public/fonts"
FONT_FILE="${FONT_NAME}.ttf"
FONT_SFD="${FONT_NAME}.sfd"

# Verificaciones
[[ -z "$FONT_NAME" ]] && echo "❌ Error: Falta nombre de fuente" >&2 && exit 1
for f in "$FILE1" "$FILE2" "$FILE3"; do
  [[ ! -f "$f" ]] && echo "❌ Error: Falta archivo $f" >&2 && exit 1
done

start_align=$(date +%s)
# Procesar imágenes
python3 png_bin_align.py -i "$FILE1" -r templates/Plantilla_Ascii_01.png -o resultado1.png
python3 png_bin_align.py -i "$FILE2" -r templates/Plantilla_Ascii_02.png -o resultado2.png
python3 png_bin_align.py -i "$FILE3" -r templates/Plantilla_Ascii_03.png -o resultado3.png
measure_time "Alignment" "$start_align"


# Cortes
NAME="tile"
TILE_WIDTH=287
TILE_HEIGHT=390
rm -rf svg
mkdir -p svg

start_preproc=$(date +%s)
for i in 1 2 3; do
  cp "resultado${i}.png" "procesame${i}.png"

  # Preproceso mínimo eficiente
#  convert "procesame${i}.png" -colorspace Gray \
#    -contrast-stretch 0x5% -threshold 60% \
#    -morphology close square:1 \
#    "procesame${i}.png"

  # Quitar bordes
  mogrify -shave 252x300 "procesame${i}.png"
done
measure_time "Preprocessing" "$start_preproc"


# Cortar en celdas
convert procesame1.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 33  "${NAME}_%d.png"
convert procesame2.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 113 "${NAME}_%d.png"
convert procesame3.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 193 "${NAME}_%d.png"

# Recorte fino
mogrify -crop 267x324+10+62 +repage "${NAME}_*.png"

# Procesar cada celda en paralelo (máx. 4 al mismo tiempo)
max_jobs=4
job_count=0

mkdir -p svg

max_jobs=4
job_count=0

start_vector=$(date +%s)
for input in tile_*.png; do
  (
    [[ ! -f "$input" ]] && exit 0

    # Extrae número desde el nombre del archivo (e.g. tile_33.png → 33)
    num=$(basename "$input" .png | cut -d'_' -f2)
    pbm="${num}.pbm"
    svg="svg/${num}.svg"

    convert "$input" -threshold 50% "$pbm"
    [[ ! -s "$pbm" ]] && rm -f "$pbm" && exit 0

    potrace "$pbm" -s -o "$svg"
    rm -f "$pbm"
  ) &

  ((job_count++))
  if (( job_count >= max_jobs )); then
    wait -n
    ((job_count--))
  fi
done
wait  # Esperar a todos los procesos
measure_time "Vectorization" "$start_vector"

# Limpieza de intermedios
rm -f tile_*.png procesame*.png resultado*.png

# Eliminar SVG vacíos
find svg/ -type f -size 0 -delete

start_fontgen=$(date +%s)
# Generar fuente
python3 numberSVG_to_fongorge.py "$FONT_NAME"
measure_time "Font generation" "$start_fontgen"

if [[ $? -eq 0 ]]; then
  mv "$FONT_FILE" "$FONT_SFD" "$OUTPUT_DIR/"
  echo "✅ Fuente generada: $FONT_FILE"
  echo "$FONT_FILE"
else
  echo "❌ Error al generar fuente" >&2
  exit 1
fi
