#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
from fontTools.ttLib import TTFont
from multiprocessing import Pool
import numpy as np

## Dependencias
# pip install fonttools svgwrite pillow opencv-python
# from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
#         draw = ImageDraw.Draw(texture)
#         draw.text((0, 0), "Chalk", fill=255, font=ImageFont.load_default())
#         return Image.composite(img, texture, texture).convert("RGB")



class FontArtist:
    def __init__(self, input_font, output_dir):
        self.font = TTFont(input_font)
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_glyphs(self):
        """Exporta glifos a SVG usando fontTools"""
        cmap = self.font.getBestCmap()
        for unicode_val, glyph_name in cmap.items():
            svg_path = os.path.join(self.output_dir, f"U+{unicode_val:04X}.svg")
            with open(svg_path, "w") as f:
                pen = SVGPathPen(self.font.getGlyphSet())
                self.font.getGlyphSet()[glyph_name].draw(pen)
                f.write(f'<svg viewBox="0 0 1000 1000"><path d="{pen.getCommands()}"/></svg>')

    def process_glyphs(self, backend, preset):
        """Procesa SVG con el backend seleccionado"""
        svg_files = [f for f in os.listdir(self.output_dir) if f.endswith(".svg")]
        
        with Pool() as pool:
            pool.starmap(self._process_single_glyph, 
                        [(backend, preset, f) for f in svg_files])

    def _process_single_glyph(self, backend, preset, svg_file):
        """Procesa un glifo según el backend"""
        svg_path = os.path.join(self.output_dir, svg_file)
        
        if backend == "inkscape":
            self._inkscape_process(svg_path, preset)
        elif backend == "mypaint":
            self._mypaint_process(svg_path, preset)
        elif backend == "vibra":
            self._vibra_process(svg_path, preset)

    def _inkscape_process(self, svg_path, preset):
        """Aplica pinceles de Inkscape"""
        subprocess.run([
            "inkscape",
            svg_path,
            "--actions",
            f"select-by-id:path; apply-preset:{preset}; export-filename:{svg_path}; export-do",
            "--batch-process"
        ], check=True)

    def _mypaint_process(self, svg_path, brush_file):
        """Usa pinceles MyPaint via libmypaint"""
        subprocess.run([
            "mypaint-brush-tool",
            "--brush", brush_file,
            "--input", svg_path,
            "--output", svg_path,
            "--pressure-curve", "0.2,0.8,0.5"
        ], check=True)

    def _vibra_process(self, svg_path, config):
        """Aplica efectos de Vibra (simulación vectorial)"""
        try:
            from vibra import VectorBrush
            brush = VectorBrush(config)
            brush.load(svg_path)
            brush.apply_taper()
            brush.add_jitter(amplitude=1.5)
            brush.save(svg_path)
        except ImportError:
            print("Error: Vibra no está instalado. Usa 'pip install vibra'")

    def build_font(self, output_file, format):
        """Recompila la fuente con fontforge"""
        subprocess.run([
            "fontforge",
            "-lang=ff",
            "-c", f"Open('{self.output_dir}'); Generate('{output_file}')"
        ], check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Procesa fuentes con efectos de dibujo")
    parser.add_argument("-i", "--input", required=True, help="Fuente de entrada (.ttf/.otf)")
    parser.add_argument("-o", "--output", required=True, help="Archivo o directorio de salida")
    parser.add_argument("-b", "--backend", choices=["inkscape", "mypaint", "vibra"], required=True)
    parser.add_argument("-p", "--preset", help="Preset de pincel (depende del backend)")
    parser.add_argument("-f", "--format", choices=["ttf", "otf", "woff", "woff2"], help="Formato de salida")

    args = parser.parse_args()

    artist = FontArtist(args.input, "/tmp/glyph_processing")
    artist.export_glyphs()
    artist.process_glyphs(args.backend, args.preset)
    
    if args.format:
        artist.build_font(args.output, args.format)
    else:
        print(f"SVGs procesados en: {artist.output_dir}")
