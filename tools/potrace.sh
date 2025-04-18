#!/bin/bash

# Verifica si se proporcionó la carpeta de entrada y salida
if [ $# -ne 2 ]; then
    echo "Uso: $0 <carpeta_de_imagenes> <carpeta_de_salida>"
    exit 1
fi

input_folder="$1"
output_folder="$2"

# Crear la carpeta de salida si no existe
mkdir -p "$output_folder"

# Convertir cada imagen en la carpeta de entrada a SVG
for img in "$input_folder"/*.{png}; do
    # Verifica si el archivo existe
    [ -e "$img" ] || continue
    # Obtiene el nombre del archivo sin la extensión
    filename=$(basename "$img")
    filename_no_ext="${filename%.*}"
    
    # Convertir la imagen a un formato que Potrace pueda procesar: BMP
    # 'convert' es parte de ImageMagick y convierte PNG a BMP
    convert "$img" -colorspace Gray "$output_folder/$filename_no_ext.bmp"

    # Vectoriza la imagen BMP y la guarda como SVG
    potrace "$output_folder/$filename_no_ext.bmp" -s -o "$output_folder/$filename_no_ext.svg"

    # Opcional: Elimina el archivo BMP después de la conversión
    rm "$output_folder/$filename_no_ext.bmp"
done

echo "Conversión completada. Los SVG vectorizados se guardaron en: $output_folder"

