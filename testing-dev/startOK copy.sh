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
  echo "$elapsed" # Devuelve el tiempo transcurrido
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
# Paralelizar la alineación de imágenes
export REF_IMG1="templates/Plantilla_Ascii_01.png"
export REF_IMG2="templates/Plantilla_Ascii_02.png"
export REF_IMG3="templates/Plantilla_Ascii_03.png"
parallel --eta python3 pbm_alinea.py -i {1} -r {2} -o resultado{#}.pbm ::: "$FILE1" "$FILE2" "$FILE3" :::+ "$REF_IMG1" "$REF_IMG2" "$REF_IMG3"
end_align=$(date +%s)
align_time=$((end_align - start_align))

# Recorte de imágenes
start_cut=$(date +%s)
export TILE_WIDTH=287
export TILE_HEIGHT=390
ls resultado{1,2,3}.pbm | parallel --eta "mogrify -shave 252x300 {}"
ls resultado{1,2,3}.pbm | parallel --eta "
  FILE={}
  SCENE_START=\$(case \$FILE in
    resultado1.pbm) echo 33 ;;
    resultado2.pbm) echo 113 ;;
    resultado3.pbm) echo 193 ;;
  esac)
  convert \$FILE -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene \$SCENE_START tile_%d.pbm
"
ls tile_*.pbm | parallel --eta "mogrify -crop 267x324+10+62 +repage {}"
end_cut=$(date +%s)
cut_time=$((end_cut - start_cut))

# Vectorización
start_vectorize=$(date +%s)
for i in $(seq 33 272); do
  PBM="tile_${i}.pbm"
  SVG="svg/${i}.svg"
  [[ ! -f "$PBM" ]] && continue
  potrace "$PBM" -s -a 3 -t 2 -O 1 -u 5 -o "$SVG" || continue
  rm -f "$PBM"
done
end_vectorize=$(date +%s)
vectorize_time=$((end_vectorize - start_vectorize))

# Generar fuente con FontForge
start_fontforge=$(date +%s)
if python3 numberSVG_to_fongorge.py "$FONT_NAME"; then
  mv "$FONT_FILE" "$FONT_SFD" "$OUTPUT_DIR/"
  echo "$FONT_FILE"
else
  echo "❌ Error generando fuente" >&2
  exit 1
fi
end_fontforge=$(date +%s)
fontforge_time=$((end_fontforge - start_fontforge))

# Imprimir tiempos al final
echo "=== Tiempos de ejecución ===" >&2
echo "Alineación de imágenes: ${align_time}s" >&2
echo "Recorte de imágenes: ${cut_time}s" >&2
echo "Vectorización: ${vectorize_time}s" >&2
echo "Generación de fuente: ${fontforge_time}s" >&2
echo "============================" >&2
echo "✅ Archivo FontForge generado: $FONT_SFD" >&2
echo "🆗 Fuente generada: $FONT_FILE" >&2