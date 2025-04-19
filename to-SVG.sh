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
for img in "$input_folder"/*.{png,jpg,jpeg}; do
    # Verifica si el archivo existe
    [ -e "$img" ] || continue
    # Obtiene el nombre del archivo sin la extensión
    filename=$(basename "$img")
    filename_no_ext="${filename%.*}"
    # Realiza la conversión y guarda el archivo en la carpeta de salida
    inkscape "$img" --export-type="svg" --export-filename="$output_folder/$filename_no_ext.svg" --trace-png 
done

echo "Conversión completada. Los SVG vectorizados se guardaron en: $output_folder"
# Fin del script
# Este script convierte imágenes PNG, JPG o JPEG a SVG utilizando Inkscape.
# Asegúrate de tener Inkscape instalado y en tu PATH.
# Puedes ejecutar el script con: ./to-SVG.sh <carpeta_de_imagenes> <carpeta_de_salida>
# Requiere permisos de ejecución: chmod +x to-SVG.sh
# Asegúrate de que la carpeta de salida tenga permisos de escritura.