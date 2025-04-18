#!/bin/bash

# Uso: ./recortar.sh imagen.png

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


# generamos el endash (150) a partir del hypen (45)
cp resultado_45.png resultado_150.png

for i in $(seq -w 0 254); do
#for i in $(seq -w 0 79); do
    base=$((10#$i + 33))

    # Aplicar reglas de desplazamiento para los carácteres que nos saltamos:
    if [ "$base" -ge 188 ]; then       # ¼, ½, ¾
        extra=13
    elif [ "$base" -ge 173 ]; then     # Soft Hyphen (SHY)
        extra=10
    elif [ "$base" -ge 160 ]; then     # Non-breaking space (NBSP)
        extra=9
    elif [ "$base" -ge 157 ]; then     # Unused
        extra=8
    elif [ "$base" -ge 143 ]; then     # 2× Unused
        extra=7
    elif [ "$base" -ge 141 ]; then     # Unused
        extra=3
    elif [ "$base" -ge 129 ]; then     # Unused
        extra=2
    elif [ "$base" -ge 127 ]; then     # DEL (Delete)
        extra=1
    else
        extra=0
    fi

    n=$((base + extra))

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
