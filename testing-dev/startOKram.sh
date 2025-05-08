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

# Variables de entrada
FILE1=$1
FILE2=$2
FILE3=$3
FONT_NAME=$4
FONT_FILE="${FONT_NAME}.ttf"
FONT_SFD="${FONT_NAME}.sfd"
OUTPUT_DIR="public/fonts"

# Ruta base del script
BASE_DIR=$(cd "$(dirname "$0")" && pwd)

# Verificar que el directorio de salida exista
if [[ ! -d "$BASE_DIR/$OUTPUT_DIR" ]]; then
  echo "❌ Error: El directorio de salida $BASE_DIR/$OUTPUT_DIR no existe." >&2
  exit 1
fi

# Rutas relativas para las plantillas y scripts
REF_IMG1="$BASE_DIR/templates/Plantilla_Ascii_01.png"
REF_IMG2="$BASE_DIR/templates/Plantilla_Ascii_02.png"
REF_IMG3="$BASE_DIR/templates/Plantilla_Ascii_03.png"
PBM_ALINEA_SCRIPT="$BASE_DIR/pbm_alinea.py"
NUMBER_SVG_SCRIPT="$BASE_DIR/numberSVG_to_fongorge.py"

# Verificar que los archivos de entrada existan
[[ ! -f "$FILE1" || ! -f "$FILE2" || ! -f "$FILE3" ]] && {
  echo "❌ Error: Uno o más archivos de entrada no existen: $FILE1, $FILE2, $FILE3" >&2
  exit 1
}

# Verificar que las plantillas existan
[[ ! -f "$REF_IMG1" || ! -f "$REF_IMG2" || ! -f "$REF_IMG3" ]] && {
  echo "❌ Error: Una o más plantillas no existen: $REF_IMG1, $REF_IMG2, $REF_IMG3" >&2
  exit 1
}

# Crear directorios temporales en RAM
TMP_DIR="/dev/shm/ownFont_temp"
SVG_DIR="$TMP_DIR/svg"
mkdir -p "$SVG_DIR"
rm -rf "$TMP_DIR/*" "$SVG_DIR/*" tile_*.png procesame*.png resultado*.png *.pbm *.svg

# Copiar los archivos de entrada y plantillas al sistema de archivos temporal
cp "$FILE1" "$FILE2" "$FILE3" "$TMP_DIR/"
cp "$REF_IMG1" "$REF_IMG2" "$REF_IMG3" "$TMP_DIR/"
cp "$PBM_ALINEA_SCRIPT" "$TMP_DIR/"
cd "$TMP_DIR"

# Procesar y alinear imágenes
start_align=$(date +%s)
parallel --eta python3 "$TMP_DIR/pbm_alinea.py" -i {1} -r {2} -o resultado{#}.pbm ::: "$TMP_DIR/$(basename "$FILE1")" "$TMP_DIR/$(basename "$FILE2")" "$TMP_DIR/$(basename "$FILE3")" :::+ "$TMP_DIR/$(basename "$REF_IMG1")" "$TMP_DIR/$(basename "$REF_IMG2")" "$TMP_DIR/$(basename "$REF_IMG3")"
end_align=$(date +%s)
align_time=$((end_align - start_align))

# Verificar que los archivos de salida existan
[[ ! -f "resultado1.pbm" || ! -f "resultado2.pbm" || ! -f "resultado3.pbm" ]] && {
  echo "❌ Error: Uno o más archivos de salida no se generaron correctamente." >&2
  exit 1
}

# Recorte de imágenes
start_cut=$(date +%s)
export TILE_WIDTH=287
export TILE_HEIGHT=390
ls resultado{1,2,3}.pbm | parallel --eta "
  FILE={}
  SCENE_START=\$(case \$FILE in
    resultado1.pbm) echo 33 ;;
    resultado2.pbm) echo 113 ;;
    resultado3.pbm) echo 193 ;;
  esac)
  convert \$FILE -shave 252x300 -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene \$SCENE_START tile_%d.pbm
"
ls tile_*.pbm | parallel --eta "mogrify -crop 267x324+10+62 +repage {}"
end_cut=$(date +%s)
cut_time=$((end_cut - start_cut))

# Vectorización
start_vectorize=$(date +%s)
export POTRACE_OPTS="-s -a 3 -t 2 -O 1 -u 5"
ls tile_*.pbm | parallel --eta "potrace {} \$POTRACE_OPTS -o $SVG_DIR/{/.}.svg && rm -f {}"
end_vectorize=$(date +%s)
vectorize_time=$((end_vectorize - start_vectorize))

cd $BASE_DIR
# Generar fuente con FontForge
start_fontforge=$(date +%s)
echo "[DEBUG] Directorio actual antes de ejecutar numberSVG_to_fongorge.py: $(pwd)" >&2
if python3 "$NUMBER_SVG_SCRIPT" "$FONT_NAME"; then
  echo "[DEBUG] Directorio actual después de ejecutar numberSVG_to_fongorge.py: $(pwd)" >&2
  echo "[DEBUG] Moviendo archivos generados a: $BASE_DIR/$OUTPUT_DIR/" >&2
  mv "$FONT_FILE" "$FONT_SFD" "$BASE_DIR/$OUTPUT_DIR/"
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

# Limpiar el sistema de archivos temporal
rm -rf "$TMP_DIR"