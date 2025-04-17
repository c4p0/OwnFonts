#!/bin/bash

# Uso: ./recortar.sh imagen.png

INPUT="$1"

if [ -z "$INPUT" ]; then
  echo "Uso: $0 archivo_imagen"
  exit 1
fi

# Dimensiones de los bloques
TILE_WIDTH=861
TILE_HEIGHT=1170

# Output basename (sin extensión)
BASENAME=$(basename "$INPUT")
NAME="${BASENAME%.*}"

# Usa imagemagick para recortar en bloques
# -scene 0 para empezar a numerar en 0
# -crop WxH para definir las dimensiones de cada recorte
# +repage elimina metadata del canvas
convert "$INPUT" -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 0 "${NAME}_%02d.png"

# Recorta 10 píxeles por cada lado (12x12 total)
mogrify -shave 10x10 "${NAME}_*.png"
