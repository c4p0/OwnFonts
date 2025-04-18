#!/bin/bash

# Uso: ./recortar.sh imagen.png

rm -f resultado_*
rm -f *pbm

INPUT="$1"

rm -rf svg
mkdir -p svg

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
convert procesame.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 0 "${NAME}_%d.png"

# Recorta x píxeles por varios lados. # 
mogrify -crop 267x324+10+62 +repage "${NAME}_*.png"


# generamos el endash (150-34=116) a partir del hypen (45-34=11)
#cp resultado_11.png resultado_110.png

for i in $(seq 0 254); do
    n=$((i + 33))

    input="resultado_${i}.png"
    pbm="${n}.pbm"
    svg="${n}.svg"

    # Convertir PNG a PBM
    convert "$input" "$pbm"

    # Opcional: mejorar el bitmap antes de trazarlo
    # mkbitmap "$pbm" -x -t 0.5 -o "$pbm"

    # Vectorizar usando potrace
    potrace -s "$pbm" -o "$svg"

    # Mostrar el mapeo
    echo "resultado_${i}.png → ${n}.svg"
done

mv *svg svg 2> /dev/null
