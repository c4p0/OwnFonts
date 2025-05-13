#!/usr/bin/env python3
import fontforge
import os
import sys

def center_and_move_glyph(glyph):
    """Centra el glifo y lo mueve -100 unidades en el eje Y"""
    (xmin, ymin, xmax, ymax) = glyph.boundingBox()
    width = xmax - xmin
    x_offset = (500 - width) / 2 - xmin
    glyph.transform((1, 0, 0, 1, x_offset, -100))
    glyph.width = 500

def main():
    if len(sys.argv) < 3:
        sys.stderr.write("Error: Debes especificar el nombre de la fuente y el directorio SVG como argumentos\n")
        sys.stderr.write("Uso: python3 script.py <nombre_fuente> <directorio_svg>\n")
        sys.exit(1)

    fontname = sys.argv[1]
    svg_dir = sys.argv[2]
    output_base = fontname  # Usaremos el mismo nombre para todos los archivos

    # Configuración de la fuente
    font = fontforge.font()
    font.fontname = fontname
    font.familyname = fontname
    font.fullname = fontname
    font.ascent = 750
    font.descent = 250
    font.em = 1000

    # Procesar archivos SVG
    for filename in sorted(os.listdir(svg_dir)):
        if filename.endswith('.svg'):
            base_name = os.path.splitext(filename)[0]

            if base_name.isdigit():
                try:
                    code = int(base_name)
                    glyph = font.createChar(code)
                    glyph.importOutlines(os.path.join(svg_dir, filename))
                    center_and_move_glyph(glyph)
                    sys.stderr.write(f"Procesado: {filename} → U+{code:04X}\n")

                except Exception as e:
                    sys.stderr.write(f"Error procesando {filename}: {str(e)}\n")

    # Guardar archivos
    sfd_file = f"{output_base}.sfd"
    ttf_file = f"{output_base}.ttf"

    font.save(sfd_file)
    sys.stderr.write(f"\n✅ Proyecto guardado como: {sfd_file}\n")

    font.generate(ttf_file)
    sys.stderr.write(f"✅ Fuente TTF generada como: {ttf_file}\n")

if __name__ == "__main__":
    main()