#!/bin/bash

# Uso: ./recortar.sh imagen.png

INPUT="$1"

if [ -z "$INPUT" ]; then
  echo "Uso: $0 archivo_imagen"
  exit 1
fi

rm -f procesame.png

# Dimensiones de los bloques
TILE_WIDTH=287
TILE_HEIGHT=390

# Output basename (sin extensión)
BASENAME=$(basename "$INPUT")
NAME="${BASENAME%.*}"

cp "$INPUT" procesame.png

# preprocesado 1
convert procesame.png -colorspace Gray -contrast-stretch 0x5% -threshold 60% -median 5 -despeckle tmp.png ; mv tmp.png procesame.png

# quitar bordes
mogrify -shave 252x300 procesame.png

# Usa imagemagick para recortar en bloques
# -scene 0 para empezar a numerar en 0
# -crop WxH para definir las dimensiones de cada recorte
# +repage elimina metadata del canvas
convert procesame.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 0 "${NAME}_%02d.png"

# Recorta x píxeles por cada lado. # 
mogrify -crop 267x324+10+62 +repage "${NAME}_*.png"
