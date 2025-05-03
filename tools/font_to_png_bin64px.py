#!/usr/bin/env python3


### convierte archivos .ttf o .otf en imágenes PNG binarias de 64x64 píxeles, 
# capturando cada glifo de la fuente


import os
import argparse
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
import unicodedata

def font_to_binary_images(font_path, output_dir, size=64):
    # Crea el directorio de salida si no existe
    os.makedirs(output_dir, exist_ok=True)
    
    # Carga la fuente y extrae el mapa de caracteres Unicode
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    font.close()

    # Carga la fuente con PIL para renderizar
    pil_font = ImageFont.truetype(font_path, size=size)

    # Procesa cada glifo en el cmap
    for codepoint in cmap:
        char = chr(codepoint)
        
        # Saltar caracteres no imprimibles
        if unicodedata.category(char).startswith(('C', 'Z')):
            continue

        # Crea una imagen temporal para calcular el tamaño
        temp_image = Image.new('L', (size*4, size*4), 255)
        draw = ImageDraw.Draw(temp_image)
        
        # Encuentra el tamaño óptimo usando búsqueda binaria
        low, high = 1, size*4
        best_size = size
        
        for _ in range(10):  # 10 iteraciones para precisión
            mid = (low + high) // 2
            test_font = ImageFont.truetype(font_path, mid)
            bbox = draw.textbbox((0, 0), char, font=test_font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            
            if w < size and h < size:
                best_size = mid
                low = mid + 1
            else:
                high = mid - 1

        # Renderiza el glifo en 64x64
        img = Image.new('L', (size, size), 255)
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(font_path, best_size)
        draw.text((size//2, size//2), char, font=font, fill=0, anchor='mm')
        
        # Convierte a binario (0=negro, 1=blanco)
        img = img.point(lambda x: 0 if x < 128 else 255, '1')
        
        # Guarda como PNG
        hex_code = f"U+{codepoint:04X}"
        img.save(os.path.join(output_dir, f"{hex_code}.png"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Convierte fuentes TTF/OTF a PNG binarios de 64x64')
    parser.add_argument('font_path', help='Ruta al archivo .ttf o .otf')
    parser.add_argument('output_dir', help='Directorio de salida para los PNG')
    
    args = parser.parse_args()
    
    font_to_binary_images(args.font_path, args.output_dir)
