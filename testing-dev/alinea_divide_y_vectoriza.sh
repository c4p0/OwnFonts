#!/bin/bash

if [[ ! -f scan1.png || ! -f scan2.png || ! -f scan3.png ]]; then
  echo "Error: Uno o más archivos requeridos no existen: scan1.png scan2.png scan3.png" >&2
  exit 1
fi

python3 alinea.py -i scan1.png -r Plantilla_Ascii_01.png -o resultado1.png
python3 alinea.py -i scan2.png -r Plantilla_Ascii_02.png -o resultado2.png
python3 alinea.py -i scan3.png -r Plantilla_Ascii_03.png -o resultado3.png

NAME="tile"

rm -rf svg procesame.png
mkdir -p svg

# Dimensiones de los bloques
TILE_WIDTH=287
TILE_HEIGHT=390

cp resultado1.png procesame1.png
cp resultado2.png procesame2.png
cp resultado3.png procesame3.png

# preprocesado 1
convert procesame1.png -colorspace Gray -contrast-stretch 0x5% -threshold 60% -median 5 -despeckle tmp.png ; mv tmp.png procesame1.png
convert procesame2.png -colorspace Gray -contrast-stretch 0x5% -threshold 60% -median 5 -despeckle tmp.png ; mv tmp.png procesame2.png
convert procesame3.png -colorspace Gray -contrast-stretch 0x5% -threshold 60% -median 5 -despeckle tmp.png ; mv tmp.png procesame3.png

# quitar bordes
mogrify -shave 252x300 procesame1.png
mogrify -shave 252x300 procesame2.png
mogrify -shave 252x300 procesame3.png

# Usa imagemagick para recortar en bloques
# -scene 0 para empezar a numerar en 0
# -crop WxH para definir las dimensiones de cada recorte
# +repage elimina metadata del canvas
convert procesame1.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 33   "${NAME}_%d.png"
convert procesame2.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 113 "${NAME}_%d.png"
convert procesame3.png -crop ${TILE_WIDTH}x${TILE_HEIGHT} +repage -scene 193 "${NAME}_%d.png"

# Recorta x píxeles por varios lados. # 
mogrify -crop 267x324+10+62 +repage "${NAME}_*.png"


for i in $(seq 33 255); do
    input="${NAME}_${i}.png"
    pbm="${i}.pbm"
    svg="${i}.svg"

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


# Borrar los archivos vacíos y temporales
find ./svg/ -maxdepth 1 -type f -empty -delete 
rm -f tile_*
rm -f *pbm
rm -r resultado*
