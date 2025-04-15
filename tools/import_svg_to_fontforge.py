#!/usr/bin/env python3
import fontforge
import os

def main():
    # Configuración
    font = fontforge.font()  # Crea una nueva fuente
    svg_dir = "/home/user/Pictures/jorgequien/tipografia/Own-Font/exportSVG"
    output_font = "/home/user/Pictures/jorgequien/tipografia/test_plantilla2.sfd"

    # Mapeo completo de nombres de glifos a Unicode
    glyph_mapping = {
        # Letras con acentos
        'Nacute': 0x0143, 'nacute': 0x0144,
        'aacute': 0x00E1, 'eacute': 0x00E9,
        'iacute': 0x00ED, 'oacute': 0x00F3,
        'uacute': 0x00FA,
        
        # Signos de puntuación
        'exclam': 0x0021, 'exclamdown': 0x00A1,
        'question': 0x003F, 'questiondown': 0x00BF,
        'period': 0x002E, 'comma': 0x002C,
        'colon': 0x003A, 'semicolon': 0x003B,
        'underscore': 0x005F, 'hyphen': 0x002D,
        
        # Símbolos matemáticos
        'plus': 0x002B, 'minus': 0x2212,
        'asterisk': 0x002A, 'slash': 0x002F,
        'equal': 0x003D, 'percent': 0x0025,
        
        # Símbolos varios
        'at': 0x0040, 'numbersign': 0x0023,
        'dollar': 0x0024, 'ampersand': 0x0026,
        
        # Paréntesis y similares
        'parenleft': 0x0028, 'parenright': 0x0029,
        'bracketleft': 0x005B, 'bracketright': 0x005D,
        'braceleft': 0x007B, 'braceright': 0x007D,
        
        # Caracteres especiales
        'acute': 0x00B4, 'degree': 0x00B0,
        'quotedbl': 0x0022, 'quotesingle': 0x0027
    }

    # Procesar archivos SVG
    for filename in sorted(os.listdir(svg_dir)):
        if filename.endswith('.svg'):
            glyph_name = os.path.splitext(filename)[0]
            
            try:
                if glyph_name in glyph_mapping:
                    # Crear glifo usando Unicode conocido
                    glyph = font.createChar(glyph_mapping[glyph_name])
                    glyph.importOutlines(os.path.join(svg_dir, filename))
                    print(f"Procesado: {glyph_name} (U+{glyph_mapping[glyph_name]:04X})")
                elif len(glyph_name) == 1:
                    # Carácter simple (A-Z, a-z, 0-9)
                    unicode_val = ord(glyph_name)
                    glyph = font.createChar(unicode_val)
                    glyph.importOutlines(os.path.join(svg_dir, filename))
                    print(f"Procesado: {glyph_name} (U+{unicode_val:04X})")
                else:
                    print(f"Advertencia: {glyph_name} no tiene mapeo Unicode definido")
            
            except Exception as e:
                print(f"Error al procesar {filename}: {str(e)}")

    # Guardar fuente
    font.save(output_font)
    print(f"\n✅ Fuente guardada en: {output_font}")

if __name__ == "__main__":
    main()
