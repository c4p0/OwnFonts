#!/usr/bin/env python3
import fontforge
import os
import sys

# Mapeo manual para caracteres especiales en Windows Latin-1 (CP1252)
CP1252_MAPPING = {
    127: 0x03A3,  # Σ
    128: 0x20AC,  # Euro (€)
    129: 0x2200,  # ∀
    130: 0x201A,  # Comilla simple baja (‘)
    131: 0x0192,  # Florín (ƒ)
    132: 0x201E,  # Comillas dobles bajas (“)
    133: 0x2026,  # Puntos suspensivos (…)
    134: 0x2020,  # Daga (†)
    135: 0x2021,  # Daga doble (‡)
    136: 0x02C6,  # Acento circunflejo (ˆ)
    137: 0x2030,  # Signo de permil (‰)
    138: 0x0160,  # S mayúscula con carón (Š)
    139: 0x2039,  # Comillas angulares simples izquierda (‹)
    140: 0x0152,  # OE mayúscula (Œ)
    141: 0x2207,  # ∇
    142: 0x017D,  # Z mayúscula con carón (Ž)
    143: 0x03C0,  # π
    144: 0x03A0,  # Π
    145: 0x2018,  # Comilla simple izquierda (‘)
    146: 0x2019,  # Comilla simple derecha (’)
    147: 0x201C,  # Comillas dobles izquierda (“)
    148: 0x201D,  # Comillas dobles derecha (”)
    149: 0x2022,  # Viñeta (•)
    150: 0x2013,  # Guion corto (–)
    151: 0x2014,  # Guion largo (—)
    152: 0x02DC,  # Tilde (˜)
    153: 0x2122,  # Marca registrada (™)
    154: 0x0161,  # S minúscula con carón (š)
    155: 0x203A,  # Comillas angulares simples derecha (›)
    156: 0x0153,  # OE minúscula (œ)
    157: 0x2260,  # ≠
    158: 0x017E,  # Z minúscula con carón (ž)
    159: 0x0178,  # Y con diéresis (Ÿ)
    160: 0x221D,  # ∝
    173: 0x2208,  # ∈
    256: 0x1F12F,  # Copyleft
    257: 0x03B1,  # α
    258: 0x03B2,  # β
    259: 0x03B3,  # γ
    260: 0x03B4,  # δ
    261: 0x0394,  # Δ
    262: 0x03B5,  # ε
    263: 0x03B8,  # θ
    264: 0x03BB,  # λ
    265: 0x221A,  # √
    266: 0x222B,  # ∫
    267: 0x221E,  # ∞
    268: 0x0127,  # ɧ
    269: 0x03C8,  # ψ
    270: 0x21D2,  # ⇒
    271: 0x2194,  # ↔
    272: 0x2248,  # ≈
}


def center_and_move_glyph(glyph):
    """Centra el glifo y lo mueve -100 unidades en el eje Y"""
    (xmin, ymin, xmax, ymax) = glyph.boundingBox()
    width = xmax - xmin
    x_offset = (500 - width) / 2 - xmin
    glyph.transform((1, 0, 0, 1, x_offset, -100))
    glyph.width = 500


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("Error: Debes especificar el nombre de la fuente como argumento\n")
        sys.stderr.write("Uso: python3 script.py <nombre_fuente>\n")
        sys.exit(1)

    fontname = sys.argv[1]
    svg_dir = "svg"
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
                    unicode_code = CP1252_MAPPING.get(code, code)

                    if unicode_code is None:
                        continue

                    glyph = font.createChar(unicode_code)
                    glyph.importOutlines(os.path.join(svg_dir, filename))
                    center_and_move_glyph(glyph)
                    sys.stderr.write(f"Procesado: {filename} → U+{unicode_code:04X}\n")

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