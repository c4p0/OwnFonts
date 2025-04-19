#!/usr/bin/env python3
import fontforge
import os
import re

def main():
    # Configuración
    font = fontforge.font()  # Crea una nueva fuente
    svg_dir = "svg"
    output_font = "fromNumbers.sfd"

    # Procesar archivos SVG
    for filename in sorted(os.listdir(svg_dir)):
        if filename.endswith('.svg'):
            # Extraer el número ASCII del nombre del archivo (ejemplo: "65.svg" → 65)
            base_name = os.path.splitext(filename)[0]
            
            # Verificar que el nombre sea solo un número
            if base_name.isdigit():
                try:
                    ascii_code = int(base_name)
                    
                    # Verificar que esté en el rango ASCII extendido (0-255)
                    if 0 <= ascii_code <= 255:
                        glyph = font.createChar(ascii_code)
                        glyph.importOutlines(os.path.join(svg_dir, filename))
                        print(f"Procesado: {filename} → ASCII {ascii_code} (U+{ascii_code:04X})")
                    else:
                        print(f"Advertencia: {filename} tiene código ASCII fuera de rango (0-255): {ascii_code}")
                
                except Exception as e:
                    print(f"Error al procesar {filename}: {str(e)}")
            else:
                print(f"Advertencia: {filename} no es un número ASCII válido (debe ser como '65.svg')")

    # Guardar fuente
    font.save(output_font)
    print(f"\n✅ Fuente guardada en: {output_font}")

if __name__ == "__main__":
    main()
