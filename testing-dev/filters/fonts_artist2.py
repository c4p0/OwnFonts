#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
import json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from multiprocessing import Pool, cpu_count
import numpy as np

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

    def process_glyphs(self, backend, preset=None, pressure_curve=None, **kwargs):
        """Procesa SVG con el backend seleccionado"""
        svg_files = [f for f in os.listdir(self.output_dir) if f.endswith(".svg")]
        
        # Prepara argumentos para paralelización
        tasks = [(backend, {
            'preset': preset,
            'pressure_curve': pressure_curve,
            **kwargs
        }, f) for f in svg_files]

        with Pool(processes=cpu_count()) as pool:
            pool.starmap(self._process_single_glyph, tasks)

    def _process_single_glyph(self, backend, config, svg_file):
        """Procesa un glifo según el backend"""
        svg_path = os.path.join(self.output_dir, svg_file)
        
        try:
            if backend == "inkscape":
                self._inkscape_process(svg_path, **config)
            elif backend == "mypaint":
                self._mypaint_process(svg_path, **config)
            elif backend == "vibra":
                self._vibra_process(svg_path, **config)
            elif backend == "krita":
                self._krita_process(svg_path, **config)
        except Exception as e:
            print(f"Error procesando {svg_file}: {str(e)}")

    def _inkscape_process(self, svg_path, preset, **kwargs):
        """Aplica pinceles de Inkscape con acciones personalizadas"""
        actions = [
            f"select-by-id:path",
            f"apply-preset:{preset}",
            "object-set-attribute:fill:none",
            "object-set-attribute:stroke:black",
            f"export-filename:{svg_path}",
            "export-do"
        ]
        subprocess.run([
            "inkscape",
            svg_path,
            "--actions=" + ";".join(actions),
            "--batch-process"
        ], check=True, stdout=subprocess.DEVNULL)

    def _mypaint_process(self, svg_path, preset, pressure_curve="0.0,0.5,1.0", **kwargs):
        """Usa pinceles MyPaint con curva de presión personalizable"""
        brush_file = os.path.expanduser(f"~/.mypaint/brushes/{preset}.myb")
        if not os.path.exists(brush_file):
            brush_file = preset  # Permitir rutas absolutas

        subprocess.run([
            "mypaint-brush-tool",
            "--brush", brush_file,
            "--input", svg_path,
            "--output", svg_path,
            "--pressure-curve", pressure_curve,
            "--opacity-variation", "0.3"
        ], check=True)

    def _vibra_process(self, svg_path, config_file=None, **kwargs):
        """Aplica efectos de Vibra con archivo de configuración"""
        try:
            from vibra import VectorBrush
            config = {
                'taper': {'start_width': 10, 'end_width': 2},
                'jitter': {'amplitude': 1.5, 'frequency': 0.3}
            }
            
            if config_file:
                with open(config_file) as f:
                    config.update(json.load(f))

            brush = VectorBrush(config)
            brush.load(svg_path)
            brush.apply_taper()
            brush.add_jitter(**config['jitter'])
            brush.save(svg_path)
        except ImportError:
            raise ImportError("Vibra no está instalado. Usa 'pip install vibra'")

    def _krita_process(self, svg_path, brush_preset="krita_pencil", **kwargs):
        """Procesa con Krita via scripting"""
        script = f"""
        import os
        doc = Application.openDocument('{svg_path}')
        layer = doc.activeNode()
        brush = Application.resource("preset", "{brush_preset}")
        Application.setCurrentBrush(brush)
        # Aplicar efectos aquí...
        doc.save()
        """
        subprocess.run([
            "krita",
            "--nosplash",
            "--python", script
        ], check=True)

    def build_font(self, output_file, format):
        """Recompila la fuente usando fontforge o nanoemoji"""
        if format in ("woff", "woff2"):
            cmd = f"nanoemoji --output_format={format} {self.output_dir}/*.svg --output_file={output_file}"
        else:
            cmd = f"fontforge -lang=ff -c 'Open(\"{self.output_dir}\"); Generate(\"{output_file}\")'"
        
        subprocess.run(cmd, shell=True, check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Procesa fuentes con efectos de dibujo avanzados",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("-i", "--input", required=True, help="Fuente de entrada (.ttf/.otf)")
    parser.add_argument("-o", "--output", required=True, help="Archivo/directorio de salida")
    parser.add_argument("-b", "--backend", 
                      choices=["inkscape", "mypaint", "vibra", "krita"], 
                      required=True,
                      help="Motor de procesamiento")
    parser.add_argument("-p", "--preset", 
                      help="Preset de pincel (nombre para Inkscape/MyPaint/Krita o archivo .json para Vibra)")
    parser.add_argument("--pressure-curve", 
                      default="0.0,0.5,1.0",
                      help="Curva de presión para MyPaint (ej: '0.2,0.8,0.5')")
    parser.add_argument("-f", "--format", 
                      choices=["ttf", "otf", "woff", "woff2", "svg"],
                      help="Formato de salida (omitir para solo SVG)")
    parser.add_argument("-j", "--workers",
                      type=int,
                      default=cpu_count(),
                      help="Número de procesos paralelos")

    args = parser.parse_args()

    artist = FontArtist(args.input, "/tmp/glyph_processing")
    print("Exportando glifos...")
    artist.export_glyphs()

    print(f"Procesando con {args.backend}...")
    artist.process_glyphs(
        backend=args.backend,
        preset=args.preset,
        pressure_curve=args.pressure_curve,
        workers=args.workers
    )

    if args.format:
        print(f"Compilando fuente {args.format}...")
        artist.build_font(args.output, args.format)
        print(f"Fuente generada: {args.output}")
    else:
        print(f"SVGs procesados en: {artist.output_dir}")
