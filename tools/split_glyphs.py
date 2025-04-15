#!/usr/bin/env python3

## Script para dividir una imagen alineada en 80 glifos y guardarlos como imágenes independientes.
## Uso: python3 split_glyphs.py --input resultado.jpg --output-dir glifos/
## by c4p0

import cv2
import os
import argparse

def split_glyphs(image_path, output_dir, rows=10, cols=8, offset_y=0):
    """
    Divide una imagen en glifos y guarda cada glifo como una imagen independiente.
    
    :param image_path: Ruta de la imagen de entrada.
    :param output_dir: Directorio donde se guardarán los glifos.
    :param rows: Número de filas en la cuadrícula.
    :param cols: Número de columnas en la cuadrícula.
    :param offset_y: Desplazamiento vertical desde la parte inferior de las marcas superiores.
    """
    # Cargar la imagen
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"No se pudo cargar la imagen: {image_path}")
    
    # Dimensiones de la imagen
    height, width = img.shape[:2]
    
    # Calcular el área de la cuadrícula
    grid_height = height - offset_y
    glyph_height = grid_height // rows
    glyph_width = width // cols
    
    # Crear el directorio de salida si no existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Cortar y guardar cada glifo
    for row in range(rows):
        for col in range(cols):
            # Coordenadas del glifo
            x_start = col * glyph_width
            y_start = offset_y + row * glyph_height
            x_end = x_start + glyph_width
            y_end = y_start + glyph_height
            
            # Extraer el glifo
            glyph = img[y_start:y_end, x_start:x_end]
            
            # Guardar el glifo como una imagen independiente
            glyph_filename = os.path.join(output_dir, f"glyph_{row}_{col}.png")
            cv2.imwrite(glyph_filename, glyph)
            print(f"Glifo guardado: {glyph_filename}")

def main():
    parser = argparse.ArgumentParser(description="Divide una imagen en glifos y los guarda como imágenes independientes.")
    parser.add_argument("-i", "--input", required=True, help="Ruta de la imagen de entrada")
    parser.add_argument("-o", "--output-dir", required=True, help="Directorio donde se guardarán los glifos")
    parser.add_argument("--rows", type=int, default=10, help="Número de filas en la cuadrícula (por defecto: 10)")
    parser.add_argument("--cols", type=int, default=8, help="Número de columnas en la cuadrícula (por defecto: 8)")
    parser.add_argument("--offset-y", type=int, default=0, help="Desplazamiento vertical desde la parte inferior de las marcas superiores (en píxeles)")
    args = parser.parse_args()
    
    print("=== Procesamiento iniciado ===")
    
    try:
        split_glyphs(args.input, args.output_dir, args.rows, args.cols, args.offset_y)
        print("✔ Todos los glifos se han guardado correctamente.")
    except Exception as e:
        print(f"Error inesperado: {str(e)}")

if __name__ == "__main__":
    main()
