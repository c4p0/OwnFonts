#!/usr/bin/env python3
import argparse
from fontTools.ttLib import TTFont
import os
import subprocess

class AdvancedFontModder:
    def __init__(self, input_font, output_dir):
        self.font = TTFont(input_font)
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_glyphs_to_svg(self):
        """Exporta todos los glifos a SVG individuales"""
        for glyph_name in self.font.getGlyphOrder():
            unicode_val = self.font.getBestCmap().get(glyph_name, f"uni{glyph_name}")
            svg_path = os.path.join(self.output_dir, f"{unicode_val}.svg")
            
            # Usa fontTools para exportar el glifo como SVG
            self.font.saveGlyph(glyph_name, svg_path, format="svg")

    def process_with_inkscape(self, brush_preset):
        """Aplica pinceles de Inkscape a cada SVG"""
        for svg_file in os.listdir(self.output_dir):
            if svg_file.endswith(".svg"):
                subprocess.run([
                    "inkscape",
                    os.path.join(self.output_dir, svg_file),
                    "--actions",
                    f"select-by-id:glyph; apply-pencil-preset:{brush_preset}; export-filename:{svg_file}; export-do"
                ])

    def rebuild_font(self, output_format):
        """Recompila los SVG modificados en una nueva fuente"""
        # Requiere FontForge o nanoemoji para conversión SVG -> Font
        subprocess.run([
            "fontforge",
            "-script",
            f"convert_svgs_to_font.pe {self.output_dir} {output_format}"
        ])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("-b", "--brush", help="Preset de pincel de Inkscape")
    parser.add_argument("-f", "--format", choices=["ttf", "otf"])
    parser.add_argument("-o", "--output", required=True)
    
    args = parser.parse_args()
    
    modder = AdvancedFontModder(args.input, "/tmp/glyphs")
    modder.export_glyphs_to_svg()
    modder.process_with_inkscape(args.brush)
    modder.rebuild_font(args.format)
