#!/usr/bin/env python3
import argparse
import os
import random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib import SVGPath
import svgwrite
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np


##### Dependencias
# pip install fonttools svgwrite pillow opencv-python

# Este script aplica efectos de textura a fuentes tipográficas utilizando SVG y PIL.
# Se pueden aplicar efectos como lápiz, tiza o pincel a cada glifo de la fuente.
# Se requiere tener FontForge instalado para compilar la fuente final.
# Se pueden generar archivos SVG individuales o una fuente final en formato TTF/OTF.

# Generar SVGs individuales
### python3 font_texturizer.py -i input.ttf -f pencil -o glyphs/ -F svg

# Generar nueva fuente (requiere FontForge)
### python3 font_texturizer.py -i input.otf -f chalk -o output.ttf -F ttf


class FontTexturizer:
    def __init__(self, input_font, output_format, filter_type, output_path):
        self.font = TTFont(input_font)
        self.output_format = output_format
        self.filter_type = filter_type
        self.output_path = output_path
        self.temp_dir = "/tmp/glyphs"
        os.makedirs(self.temp_dir, exist_ok=True)

    def apply_texture_effect(self, glyph_image):
        """Aplica efectos basados en el filtro seleccionado"""
        if self.filter_type == "pencil":
            return self._pencil_effect(glyph_image)
        elif self.filter_type == "chalk":
            return self._chalk_effect(glyph_image)
        elif self.filter_type == "brush":
            return self._brush_effect(glyph_image)
        else:
            return glyph_image

    def _pencil_effect(self, img):
        # Efecto de lápiz con ruido y bordes
        img_gray = img.convert("L")
        arr = np.array(img_gray)
        noise = np.random.normal(0, 25, arr.shape).astype(np.uint8)
        noisy = Image.fromarray(np.clip(arr + noise, 0, 255), 'L')
        edges = img_gray.filter(ImageFilter.FIND_EDGES)
        return Image.composite(noisy, edges, edges).convert("RGB")

    def _chalk_effect(self, img):
        # Efecto de tiza con textura
        inverted = ImageOps.invert(img.convert("L"))
        texture = Image.new("L", img.size, 255)
        for _ in range(50):
            x, y = random.randint(0, img.width), random.randint(0, img.height)
            texture.paste(0, (x, y, x+2, y+2))
        return ImageChops.multiply(inverted, texture).convert("RGB")

    def _brush_effect(self, img):
        # Efecto de pincel con trazos direccionales
        cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        for _ in range(5):
            angle = random.uniform(0, 180)
            kernel = cv2.getGaborKernel((21, 21), 5, angle, 10, 0.5, 0)
            cv_img = cv2.filter2D(cv_img, -1, kernel)
        return Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))

    def process_glyphs(self):
        """Procesa todos los glifos de la fuente"""
        cmap = self.font.getBestCmap()
        
        for unicode_val, glyph_name in cmap.items():
            # Obtener contorno del glifo
            pen = SVGPathPen(self.font.getGlyphSet(), allow_empty=True)
            self.font.getGlyphSet()[glyph_name].draw(pen)
            
            # Crear SVG con efecto
            self._create_svg_glyph(unicode_val, pen.getCommands())
            
        # Generar archivos finales
        if self.output_format in ["ttf", "otf"]:
            self._build_font()

def _create_svg_glyph(self, unicode_val, path_data):
    """Crea un archivo SVG para el glifo con efecto aplicado"""
    dwg = svgwrite.Drawing(os.path.join(self.temp_dir, f"{unicode_val}.svg"), size=('1000', '1000'))
    
    # Definir el filtro SVG
    if self.filter_type == "pencil":
        pencil_filter = dwg.defs.add(dwg.filter(id="pencilFilter", x="-10%", y="-10%", width="120%", height="120%"))
        turbulence = pencil_filter.feTurbulence(type="fractalNoise", baseFrequency=0.05, numOctaves=3)
        displacement = pencil_filter.feDisplacementMap(in2="SourceGraphic", scale=4)
        pencil_filter.add(turbulence)
        pencil_filter.add(displacement)

        # Asociar el filtro al path
        path = dwg.path(d=path_data, fill="black", filter="url(#pencilFilter)")
    elif self.filter_type == "chalk":
    # Crear el filtro "chalk"
        chalk_filter = dwg.defs.add(dwg.filter(id="chalkFilter", x="-10%", y="-10%", width="120%", height="120%"))
    # Agregar turbulencia para simular textura
        turbulence = chalk_filter.feTurbulence(type="fractalNoise", baseFrequency=0.08, numOctaves=3)
        turbulence.result = "turbulence"
        chalk_filter.add(turbulence)
    # Aplicar desenfoque para suavizar la textura
        blur = chalk_filter.feGaussianBlur(in_="turbulence", stdDeviation=2)
        blur.result = "blurred"
        chalk_filter.add(blur)  
    # Combinar con la gráfica original
        merge = chalk_filter.feBlend(in_="SourceGraphic", in2="blurred", mode="multiply")
        chalk_filter.add(merge)
    # Asociar el filtro al path
        path = dwg.path(d=path_data, fill="black", filter="url(#chalkFilter)")

    elif self.filter_type == "noise":
        noise_filter = dwg.defs.add(dwg.filter(id="noiseFilter", x="-10%", y="-10%", width="120%", height="120%"))
        turbulence = noise_filter.feTurbulence(type="fractalNoise", baseFrequency=0.1, numOctaves=2)
        noise_filter.feDisplacementMap(in2="SourceGraphic", scale=10)
        noise_filter.add(turbulence)
        path = dwg.path(d=path_data, fill="black", filter="url(#noiseFilter)")    
        
    
    else:
        path = dwg.path(d=path_data, fill="black")
    
    dwg.add(path)
    dwg.save()

    def _build_font(self):
        """Compila los SVG procesados en una nueva fuente"""
        # Requiere fontforge instalado
        os.system(f"fontforge -lang=ff -c 'Open(\"{self.font_path}\"); Generate(\"{self.output_path}\")'")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera fuentes texturizadas con SVG por glifo")
    parser.add_argument("-i", "--input", required=True, help="Fuente de entrada (.ttf/.otf)")
    parser.add_argument("-f", "--filter", choices=["pencil", "chalk", "brush"], required=True)
    parser.add_argument("-o", "--output", required=True, help="Salida: archivo .ttf/.otf o directorio para SVG")
    parser.add_argument("-F", "--format", choices=["ttf", "otf", "svg"], default="svg", help="Formato de salida")
    
    args = parser.parse_args()
    
    processor = FontTexturizer(args.input, args.format, args.filter, args.output)
    processor.process_glyphs()