#!/bin/bash

set -euo pipefail

# Cambia a false para desactivar los mensajes
DEBUG=false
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
OUTPUT_DIR="../public/fonts" ## Cambia esto a la ruta de salida deseada

# Ruta base del script
BASE_DIR=$(cd "$(dirname "$0")" && pwd)

# Verificar que el directorio de salida exista
if [[ ! -d "$BASE_DIR/$OUTPUT_DIR" ]]; then
  echo "❌ Error: El directorio de salida $BASE_DIR/$OUTPUT_DIR no existe." >&2
  exit 1
fi

# Rutas relativas para las plantillas y scripts
REF_IMG1="$BASE_DIR/templates/Plantilla_Ascii_new01.png"
REF_IMG2="$BASE_DIR/templates/Plantilla_Ascii_new02.png"
REF_IMG3="$BASE_DIR/templates/Plantilla_Ascii_new03.png"
PBM_ALINEA_SCRIPT="$BASE_DIR/pbm_align.py"
NUMBER_SVG_SCRIPT="$BASE_DIR/svg_to_fongorge.py"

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

# Crear directorios temporales únicos para cada ejecución
UNIQUE_ID=$(uuidgen)
TMP_DIR="/dev/shm/ownFont_temp/$UNIQUE_ID"
SVG_SUBDIR="$BASE_DIR/svg/$UNIQUE_ID"

echo "[DEBUG] Creando carpeta TMP_DIR: $TMP_DIR" >&2
mkdir -p "$TMP_DIR"
if [[ ! -d "$TMP_DIR" ]]; then
  echo "❌ Error: No se pudo crear la carpeta $TMP_DIR" >&2
  exit 1
fi

echo "[DEBUG] Creando carpeta SVG_SUBDIR: $SVG_SUBDIR" >&2
mkdir -p "$SVG_SUBDIR"
if [[ ! -d "$SVG_SUBDIR" ]]; then
  echo "❌ Error: No se pudo crear la carpeta $SVG_SUBDIR" >&2
  exit 1
fi

# Copiar los archivos de entrada y plantillas al sistema de archivos temporal
cp "$FILE1" "$FILE2" "$FILE3" "$TMP_DIR/"
cp "$REF_IMG1" "$REF_IMG2" "$REF_IMG3" "$TMP_DIR/"
cp "$PBM_ALINEA_SCRIPT" "$TMP_DIR/"
cd "$TMP_DIR"

# Procesar y alinear imágenes
start_align=$(date +%s)
parallel --eta python3 "$PBM_ALINEA_SCRIPT" -i {1} -r {2} -o "$TMP_DIR" ::: "$TMP_DIR/$(basename "$FILE1")" "$TMP_DIR/$(basename "$FILE2")" "$TMP_DIR/$(basename "$FILE3")" :::+ "$TMP_DIR/$(basename "$REF_IMG1")" "$TMP_DIR/$(basename "$REF_IMG2")" "$TMP_DIR/$(basename "$REF_IMG3")"
wait  # Asegúrate de que todos los procesos hayan terminado
end_align=$(date +%s)
align_time=$((end_align - start_align))

# Verificar que los archivos de salida existan
if [[ $(ls "$TMP_DIR"/*.pbm 2>/dev/null | wc -l) -eq 0 ]]; then
  echo "❌ Error: No se generaron archivos PBM en $TMP_DIR" >&2
  exit 1
fi

# Recorte de imágenes
start_cut=$(date +%s)
export TILE_WIDTH=287
export TILE_HEIGHT=390
ls "$TMP_DIR"/resultado*.pbm | parallel --eta "
  FILE={}
  SCENE_START=\$(case \$FILE in
    *1.pbm) echo 33 ;;
    *2.pbm) echo 113 ;;
    *3.pbm) echo 193 ;;
  esac)
  convert \$FILE -shave 252x300 -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene \$SCENE_START $TMP_DIR/%d.pbm
"
ls "$TMP_DIR"/*.pbm | parallel --eta "mogrify -crop 267x324+10+62 +repage {}"
end_cut=$(date +%s)
cut_time=$((end_cut - start_cut))

# Eliminar los archivos PBM originales para evitar procesarlos en la vectorización
rm -f "$TMP_DIR"/resultado*.pbm

# Vectorización
start_vectorize=$(date +%s)
export POTRACE_OPTS="-s -a 3 -t 2 -O 1 -u 5"
ls "$TMP_DIR"/*.pbm | parallel --eta "potrace {} \$POTRACE_OPTS -o $SVG_SUBDIR/{/.}.svg && rm -f {}"
end_vectorize=$(date +%s)
vectorize_time=$((end_vectorize - start_vectorize))

# Verificar que los archivos SVG se hayan generado
if [[ $(ls "$SVG_SUBDIR"/*.svg 2>/dev/null | wc -l) -eq 0 ]]; then
  echo "❌ Error: No se generaron archivos SVG en $SVG_SUBDIR" >&2
  exit 1
fi
echo "[DEBUG] Archivos SVG generados en: $SVG_SUBDIR" >&2

# Eliminar archivos SVG vacíos
find "$SVG_SUBDIR" -type f -name "*.svg" -size -523c -exec rm -v {} \; >&2
echo "[DEBUG] Archivos SVG vacíos eliminados." >&2
# Verificar que los archivos SVG no estén vacíos
if [[ $(find "$SVG_SUBDIR" -type f -name "*.svg" -size 0 | wc -l) -gt 0 ]]; then
  echo "❌ Error: Se encontraron archivos SVG vacíos en $SVG_SUBDIR" >&2
  exit 1
fi

cd $BASE_DIR
# Generar fuente con FontForge
start_fontforge=$(date +%s)
echo "[DEBUG] Directorio actual antes de ejecutar numberSVG_to_fongorge.py: $(pwd)" >&2
if python3 "$NUMBER_SVG_SCRIPT" "$FONT_NAME" "$SVG_SUBDIR"; then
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
echo "$FONT_FILE"

# Limpiar el sistema de archivos temporal
rm -rf "$TMP_DIR"
rm -rf "$SVG_SUBDIR"
echo "[DEBUG] Carpeta temporal eliminada: $TMP_DIR" >&2
echo "[DEBUG] Carpeta SVG eliminada: $SVG_SUBDIR" >&2
echo "✅ Limpieza de archivos temporales completada." >&2
echo "🗑️ Archivos temporales eliminados." >&2
