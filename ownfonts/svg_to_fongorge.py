#!/usr/bin/env python3
"""Genera la fuente (SFD + TTF) a partir de los SVG de cada celda.

Uso: svg_to_fongorge.py <nombre_fuente> <directorio_svg> [template.json]

Con manifiesto, los SVG se llaman p<página>_<celda>.svg y el carácter de cada
celda sale del manifiesto. Sin manifiesto (scripts antiguos), el nombre del SVG
es directamente el código Unicode.

Además:
- crea el espacio (U+0020) y el espacio duro (U+00A0);
- con "lowercase_from_uppercase", las minúsculas no dibujadas usan la mayúscula;
- compone letras acentuadas no dibujadas (á, Ü, ç...) a partir de la letra base
  y el acento dibujado (´ ` ^ ~ ¨ ¸).

Con una plantilla de ligaduras ("kind": "ligatures") solo se guarda un .sfd con
los glifos dibujados, llamados como sus letras unidas por _ (f_i, f_f_l, T_h);
el editor (edit_font.py) los añade a la fuente con la función liga.

Con la plantilla de cursiva ("kind": "cursive") se guarda un .sfd con las
minúsculas enlazadas: sin márgenes laterales (el trazo de entrada empieza en
x=0 y el de salida acaba en el ancho), para que se unan con la anterior y la
siguiente por sus extremos.
"""
import json
import os
import sys
import unicodedata

import fontforge

ADVANCE = 500
SPACE_WIDTH = 300
ACCENT_GAP = 40

# Marca combinante -> acento de espaciado que se dibuja en la plantilla
ACCENTS = {
    '́': ['´'],          # agudo
    '̀': ['`'],          # grave
    '̂': ['^', 'ˆ'],     # circunflejo
    '̃': ['~', '˜'],     # tilde de la ñ
    '̈': ['¨'],          # diéresis
    '̧': ['¸'],          # cedilla (va debajo)
    '̆': ['˘'],          # breve (й)
    '̨': ['˛'],          # ogonek (ą ę: va debajo, a la derecha)
    '̇': ['˙'],          # punto (ż)
    '̌': ['ˇ'],          # carón (č š ž)
    '̊': ['˚', '°'],     # anillo (å ů)
    '̋': ['˝'],          # doble agudo (ő ű)
}
BELOW = {'̧', '̨'}
# Japonés: ゛ ゜ (marcas combinantes U+3099/U+309A) van arriba a la derecha
KANA_MARKS = {'\u3099': ['゛'], '\u309a': ['゜']}
ACCENTS.update(KANA_MARKS)
ADVANCE_WIDE = 1000      # kana, kanji y signos japoneses: ancho completo
SMALL_KANA = 0.7         # escala de ゃ っ ァ… respecto a la letra normal
WIDE_SCALE = 1.15        # el ancho de la celda (≈870 unidades) pasa a ocupar el cuadrado de 1000


def advance_for(code):
    return ADVANCE_WIDE if unicodedata.east_asian_width(chr(code)) in ('W', 'F') else ADVANCE


def center_and_move_glyph(glyph, advance=ADVANCE):
    """Centra el glifo y lo mueve -100 unidades en el eje Y"""
    (xmin, ymin, xmax, ymax) = glyph.boundingBox()
    width = xmax - xmin
    x_offset = (advance - width) / 2 - xmin
    glyph.transform((1, 0, 0, 1, x_offset, -100))
    glyph.width = advance


def has_outline(font, code):
    if code not in font:
        return False
    g = font[code]
    return g.isWorthOutputting() and (len(g.foreground) > 0 or len(g.references) > 0)


def glyph_bbox(font, code):
    g = font[code]
    xmin, ymin, xmax, ymax = g.boundingBox()
    return xmin, ymin, xmax, ymax


def import_cells(font, svg_dir, manifest):
    drawn = set()
    for p, page in enumerate(manifest['pages'], 1):
        for cell, ch in enumerate(page['cells']):
            if ch is None:
                continue
            path = os.path.join(svg_dir, f'p{p}_{cell}.svg')
            if not os.path.exists(path):
                sys.stderr.write(f'Falta {path}\n')
                continue
            code = ord(ch)
            if code in drawn:    # repetido en otra página (p. ej. números): vale el primero
                continue
            try:
                glyph = font.createChar(code)
                glyph.importOutlines(path)
                if len(glyph.foreground) == 0:   # celda en blanco
                    font.removeGlyph(glyph)
                    sys.stderr.write(f'Vacía: p{p}_{cell} → U+{code:04X}\n')
                    continue
                if advance_for(code) == ADVANCE_WIDE:
                    glyph.transform((WIDE_SCALE, 0, 0, WIDE_SCALE, 0, 0))
                center_and_move_glyph(glyph, advance_for(code))
                drawn.add(code)
                sys.stderr.write(f'Procesado: p{p}_{cell} → U+{code:04X}\n')
            except Exception as e:
                sys.stderr.write(f'Error procesando {path}: {e}\n')
    return drawn


CELL_W, CELL_H = 267, 324   # zona de dibujo de una celda simple (px)


def svg_map(font, width, height):
    """Cómo coloca importOutlines un SVG de width x height px: FontForge lo
    escala para que quepa en el em, así que una celda doble queda más pequeña.
    Devuelve (sx, tx, sy, ty) con x = sx*px + tx, y = ty - sy*py."""
    import tempfile
    m = 10
    svg = (f'<svg version="1.0" xmlns="http://www.w3.org/2000/svg" width="{width}pt" height="{height}pt" '
           f'viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">'
           f'<path d="M{m} {m} L{width - m} {m} L{width - m} {height - m} L{m} {height - m} Z"/></svg>')
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as f:
        f.write(svg)
    try:
        g = font.createChar(-1, '_ownfonts_calibre')
        g.importOutlines(f.name)
        xmin, ymin, xmax, ymax = g.boundingBox()
        font.removeGlyph(g)
    finally:
        os.unlink(f.name)
    sx = (xmax - xmin) / (width - 2 * m)
    sy = (ymax - ymin) / (height - 2 * m)
    return sx, xmin - sx * m, sy, ymax + sy * m


def import_ligatures(font, svg_dir, manifest):
    """Celdas de varias columnas: se reescalan como una celda simple para que
    las letras de la ligadura midan lo mismo que las sueltas."""
    span = manifest.get('span', 1)
    single = svg_map(font, CELL_W, CELL_H)
    wide = svg_map(font, CELL_W + (span - 1) * 287, CELL_H)
    k = single[2] / wide[2]
    matrix = (k, 0, 0, k, 0, single[3] - k * wide[3])
    drawn = []
    for p, page in enumerate(manifest['pages'], 1):
        for cell, text in enumerate(page['cells']):
            if not text:
                continue
            path = os.path.join(svg_dir, f'p{p}_{cell}.svg')
            if not os.path.exists(path):
                continue
            glyph = font.createChar(-1, '_'.join(text))
            glyph.importOutlines(path)
            if len(glyph.foreground) == 0:
                font.removeGlyph(glyph)
                continue
            glyph.transform(matrix)
            xmin, _, xmax, _ = glyph.boundingBox()
            advance = ADVANCE * len(text)
            glyph.transform((1, 0, 0, 1, (advance - (xmax - xmin)) / 2 - xmin, -100))
            glyph.width = advance
            drawn.append(text)
            sys.stderr.write(f'Ligadura: p{p}_{cell} → {text}\n')
    return drawn


def import_cursive(font, svg_dir, manifest):
    drawn = []
    for p, page in enumerate(manifest['pages'], 1):
        for cell, ch in enumerate(page['cells']):
            path = os.path.join(svg_dir, f'p{p}_{cell}.svg')
            if not ch or not os.path.exists(path):
                continue
            glyph = font.createChar(ord(ch))
            glyph.importOutlines(path)
            if len(glyph.foreground) == 0:
                font.removeGlyph(glyph)
                continue
            xmin, _, xmax, _ = glyph.boundingBox()
            glyph.transform((1, 0, 0, 1, -xmin, -100))
            glyph.width = int(round(xmax - xmin))
            drawn.append(ch)
            sys.stderr.write(f'Enlazada: p{p}_{cell} → {ch}\n')
    return drawn


def import_variants(font, svg_dir, manifest):
    """Otras versiones de letras ya dibujadas: la k-ésima vez que aparece una
    letra en la plantilla da el glifo <nombre>.alt<k> (sin código Unicode).
    Se colocan igual que las normales para que midan lo mismo."""
    drawn, seen = [], {}
    for p, page in enumerate(manifest['pages'], 1):
        for cell, ch in enumerate(page['cells']):
            if not ch:
                continue
            k = seen[ch] = seen.get(ch, 0) + 1
            path = os.path.join(svg_dir, f'p{p}_{cell}.svg')
            if not os.path.exists(path):
                continue
            glyph = font.createChar(-1, f'{fontforge.nameFromUnicode(ord(ch))}.alt{k}')
            glyph.importOutlines(path)
            if len(glyph.foreground) == 0:
                font.removeGlyph(glyph)
                continue
            center_and_move_glyph(glyph, advance_for(ord(ch)))
            drawn.append(glyph.glyphname)
            sys.stderr.write(f'Variante: p{p}_{cell} → {glyph.glyphname}\n')
    return drawn


def import_numbered(font, svg_dir):
    """Formato antiguo: <código>.svg"""
    for filename in sorted(os.listdir(svg_dir)):
        base_name, ext = os.path.splitext(filename)
        if ext == '.svg' and base_name.isdigit():
            try:
                code = int(base_name)
                glyph = font.createChar(code)
                glyph.importOutlines(os.path.join(svg_dir, filename))
                center_and_move_glyph(glyph)
                sys.stderr.write(f'Procesado: {filename} → U+{code:04X}\n')
            except Exception as e:
                sys.stderr.write(f'Error procesando {filename}: {e}\n')


def reference_glyph(font, code, src):
    """Crea <code> como referencia a <src> (mismo dibujo)."""
    g = font.createChar(code)
    g.clear()
    g.addReference(font[src].glyphname)
    g.width = font[src].width


def lowercase_from_uppercase(font):
    for c in range(ord('a'), ord('z') + 1):
        up = ord(chr(c).upper())
        if not has_outline(font, c) and has_outline(font, up):
            reference_glyph(font, c, up)
            sys.stderr.write(f'Minúscula {chr(c)} = {chr(up)}\n')
    for low, up in (('ñ', 'Ñ'), ('ç', 'Ç')):
        if not has_outline(font, ord(low)) and has_outline(font, ord(up)):
            reference_glyph(font, ord(low), ord(up))


def make_dotless(font, src, dst):
    """ı/ȷ a partir de i/j: quita el punto (el contorno que queda por encima
    de todos los demás) para poner acentos encima."""
    if has_outline(font, dst) or not has_outline(font, src):
        return
    g = font[src]
    if g.references:
        return
    contours = list(g.foreground)
    if len(contours) < 2:
        return
    boxes = [c.boundingBox() for c in contours]
    top = max(range(len(contours)), key=lambda k: boxes[k][1])
    if boxes[top][1] <= max(b[3] for k, b in enumerate(boxes) if k != top):
        return  # el contorno superior no está separado: no parece un punto
    layer = fontforge.layer()
    for k, c in enumerate(contours):
        if k != top:
            layer += c
    d = font.createChar(dst)
    d.clear()
    d.foreground = layer
    d.width = g.width
    sys.stderr.write(f'Sin punto: {chr(dst)} a partir de {chr(src)}\n')


def compose_accented(font):
    """Compone letras acentuadas que no se dibujaron: base + acento."""
    make_dotless(font, ord('i'), 0x0131)
    make_dotless(font, ord('j'), 0x0237)
    targets = (list(range(0x00C0, 0x0180)) + list(range(0x0386, 0x03CF)) * 2   # ΐ = ϊ + ́: dos pasadas
               + list(range(0x0400, 0x0460)) + list(range(0x3041, 0x3100)))
    for code in targets:
        if not has_outline(font, code):
            compose_one(font, code)


def compose_one(font, code):
    """Compone una acentuada (base + acento dibujado) si están las dos piezas.
    Devuelve True si la creó."""
    decomp = unicodedata.decomposition(chr(code)).split()
    if len(decomp) != 2 or decomp[0].startswith('<'):
        return False
    base, mark = int(decomp[0], 16), chr(int(decomp[1], 16))
    if base == ord('i') and mark not in BELOW and has_outline(font, 0x0131):
        base = 0x0131
    accent = next((ord(a) for a in ACCENTS.get(mark, []) if has_outline(font, ord(a))), None)
    if accent is None or not has_outline(font, base):
        return False
    bx0, by0, bx1, by1 = glyph_bbox(font, base)
    ax0, ay0, ax1, ay1 = glyph_bbox(font, accent)
    dx = (bx0 + bx1) / 2 - (ax0 + ax1) / 2
    if mark == '́' and 0x0386 <= code <= 0x038F:
        # Mayúscula griega con tonos: el acento va a la izquierda, arriba
        gap = ACCENT_GAP / 2
        shift = (ax1 - ax0) + gap
        g = font.createChar(code)
        g.clear()
        g.addReference(font[base].glyphname, (1, 0, 0, 1, shift, 0))
        g.addReference(font[accent].glyphname, (1, 0, 0, 1, bx0 - ax0, by1 - ay1))
        g.width = font[base].width + int(shift)
        sys.stderr.write(f'Compuesta: {chr(code)} = {chr(accent)} + {chr(base)}\n')
        return True
    if mark in KANA_MARKS:
        # Arriba a la derecha, montando un poco sobre la esquina de la letra
        dx = bx1 - ax0 - (ax1 - ax0) * 0.45
        dy = by1 - ay1 + (ay1 - ay0) * 0.35
    elif mark == '̨':
        # Ogonek: pegado a la línea base, alineado a la derecha de la letra
        dx = bx1 - ax1
        dy = by0 - ay1 + (ay1 - ay0) * 0.15
    elif mark in BELOW:
        dy = (by0 - ACCENT_GAP / 2) - ay1
    else:
        dy = (by1 + ACCENT_GAP) - ay0
    g = font.createChar(code)
    g.clear()
    g.addReference(font[base].glyphname)
    g.addReference(font[accent].glyphname, (1, 0, 0, 1, dx, dy))
    g.width = font[base].width
    sys.stderr.write(f'Compuesta: {chr(code)} = {chr(base)} + {chr(accent)}\n')
    return True


def compose_small_kana(font):
    """ぁ ぃ っ ゃ ァ ヵ…: la letra normal más pequeña, abajo y algo a la izquierda."""
    for code in range(0x3041, 0x3100):
        name = unicodedata.name(chr(code), '')
        if 'SMALL ' not in name or has_outline(font, code):
            continue
        try:
            base = ord(unicodedata.lookup(name.replace('SMALL ', '')))
        except KeyError:
            continue
        if not has_outline(font, base):
            continue
        bx0, by0, bx1, by1 = glyph_bbox(font, base)
        k = SMALL_KANA
        g = font.createChar(code)
        g.clear()
        cx = (bx0 + bx1) / 2
        g.addReference(font[base].glyphname, (k, 0, 0, k, cx - k * cx - (bx1 - bx0) * 0.05, by0 - k * by0))
        g.width = font[base].width
        sys.stderr.write(f'Pequeña: {chr(code)} = {chr(base)}\n')


# Coreano: sílabas (U+AC00–U+D7A3) compuestas con las letras jamo dibujadas
# (jamo de compatibilidad U+3131–U+3163). Cada sílaba es inicial + vocal
# (+ final); su posición depende de la forma de la vocal.
HANGUL_L = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
HANGUL_V = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
HANGUL_T = ['', *'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ']
V_HORIZ = set('ㅗㅛㅜㅠㅡ')            # vocal debajo de la inicial
V_MIXED = set('ㅘㅙㅚㅝㅞㅟㅢ')        # vocal debajo y a la derecha
# Cajas (x0, y0, x1, y1) en fracciones del cuadro de la sílaba (y hacia arriba)
HANGUL_BOXES = {
    ('vert', False): {'L': (0.00, 0.00, 0.56, 1.00), 'V': (0.52, 0.00, 1.00, 1.00)},
    ('horiz', False): {'L': (0.05, 0.46, 0.95, 1.00), 'V': (0.00, 0.00, 1.00, 0.46)},
    ('mixed', False): {'L': (0.00, 0.46, 0.60, 1.00), 'V': (0.00, 0.00, 1.00, 1.00)},
    ('vert', True): {'L': (0.00, 0.40, 0.56, 1.00), 'V': (0.52, 0.40, 1.00, 1.00), 'T': (0.08, 0.00, 0.92, 0.36)},
    ('horiz', True): {'L': (0.05, 0.70, 0.95, 1.00), 'V': (0.00, 0.40, 1.00, 0.70), 'T': (0.08, 0.00, 0.92, 0.36)},
    ('mixed', True): {'L': (0.00, 0.70, 0.60, 1.00), 'V': (0.00, 0.40, 1.00, 1.00), 'T': (0.08, 0.00, 0.92, 0.36)},
}
HANGUL_CELL = (90, -80, 910, 790)     # cuadro de la sílaba en unidades de la fuente
MAX_STRETCH = 1.5                     # límite de deformación de una letra (ancho/alto)


def fit_matrix(bbox, box):
    """Matriz que lleva el contorno bbox a la caja box, sin deformarlo más de MAX_STRETCH."""
    x0, y0, x1, y1 = bbox
    bx0, by0, bx1, by1 = box
    sx = (bx1 - bx0) / max(x1 - x0, 1)
    sy = (by1 - by0) / max(y1 - y0, 1)
    sx, sy = min(sx, sy * MAX_STRETCH), min(sy, sx * MAX_STRETCH)
    # centrado en la caja
    tx = (bx0 + bx1) / 2 - sx * (x0 + x1) / 2
    ty = (by0 + by1) / 2 - sy * (y0 + y1) / 2
    return (sx, 0, 0, sy, tx, ty)


def compose_hangul(font):
    jamo = {ch: ord(ch) for ch in set(HANGUL_L + HANGUL_V) | set(HANGUL_T[1:])}
    if not all(has_outline(font, jamo[c]) for c in HANGUL_L + HANGUL_V):
        return 0
    cx0, cy0, cx1, cy1 = HANGUL_CELL
    # Si hay sílabas dibujadas a mano, las compuestas toman su tamaño (mediana)
    # para que no se vean más grandes o más pequeñas al mezclarse en el texto.
    drawn = [glyph_bbox(font, c) for c in range(0xAC00, 0xD7A4) if has_outline(font, c)]
    if len(drawn) >= 20:
        med = lambda i: sorted(b[i] for b in drawn)[len(drawn) // 2]
        cy0, cy1 = med(1), med(3)
        half = (cy1 - cy0) * (HANGUL_CELL[2] - HANGUL_CELL[0]) / (HANGUL_CELL[3] - HANGUL_CELL[1]) / 2
        cx0, cx1 = ADVANCE_WIDE / 2 - half, ADVANCE_WIDE / 2 + half
    to_cell = lambda b: (cx0 + b[0] * (cx1 - cx0), cy0 + b[1] * (cy1 - cy0), cx0 + b[2] * (cx1 - cx0), cy0 + b[3] * (cy1 - cy0))
    bbox = {c: glyph_bbox(font, code) for c, code in jamo.items() if has_outline(font, code)}
    made = 0
    for li, l in enumerate(HANGUL_L):
        for vi, v in enumerate(HANGUL_V):
            shape = 'horiz' if v in V_HORIZ else 'mixed' if v in V_MIXED else 'vert'
            for ti, t in enumerate(HANGUL_T):
                code = 0xAC00 + (li * 21 + vi) * 28 + ti
                if has_outline(font, code) or (t and t not in bbox):
                    continue
                boxes = HANGUL_BOXES[(shape, bool(t))]
                g = font.createChar(code)
                g.clear()
                for part, ch in (('L', l), ('V', v), ('T', t)):
                    if ch:
                        g.addReference(font[jamo[ch]].glyphname, fit_matrix(bbox[ch], to_cell(boxes[part])))
                g.width = ADVANCE_WIDE
                made += 1
    sys.stderr.write(f'Sílabas coreanas compuestas: {made}\n')
    return made


def add_spaces(font):
    for code in (0x20, 0xA0):
        if code not in font:
            g = font.createChar(code)
            g.width = SPACE_WIDTH
    # Espacio ideográfico, si la fuente tiene japonés
    if any(has_outline(font, c) for c in range(0x3041, 0x30FF)) and 0x3000 not in font:
        font.createChar(0x3000).width = ADVANCE_WIDE


def write_report(font, manifest, path):
    """Caracteres de la plantilla que quedaron sin dibujo (ni compuestos a
    partir de otros): el servidor los muestra al terminar."""
    expected = []
    for page in manifest['pages']:
        for ch in page['cells']:
            if ch and len(ch) == 1 and ch not in expected:
                expected.append(ch)
    missing = [ch for ch in expected if not has_outline(font, ord(ch))]
    glyphs = sum(1 for g in font.glyphs() if g.unicode >= 0 and (len(g.foreground) or len(g.references)))
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'expected': len(expected), 'missing': missing, 'glyphs': glyphs}, f, ensure_ascii=False)


def main():
    if len(sys.argv) < 3:
        sys.stderr.write("Uso: python3 svg_to_fongorge.py <nombre_fuente> <directorio_svg> [template.json]\n")
        sys.exit(1)

    fontname, svg_dir = sys.argv[1], sys.argv[2]
    manifest = None
    if len(sys.argv) > 3:
        with open(sys.argv[3], encoding='utf-8') as f:
            manifest = json.load(f)

    font = fontforge.font()
    font.encoding = 'UnicodeFull'
    font.fontname = fontname
    font.familyname = fontname
    font.fullname = fontname
    font.ascent = 750
    font.descent = 250
    font.em = 1000

    if manifest and manifest.get('kind') in ('ligatures', 'cursive', 'variants'):
        importer = {'ligatures': import_ligatures, 'cursive': import_cursive, 'variants': import_variants}[manifest['kind']]
        drawn = importer(font, svg_dir, manifest)
        if not drawn:
            sys.stderr.write('No hay nada dibujado\n')
            sys.exit(4)
        font.save(f'{fontname}.sfd')
        sys.stderr.write(f'\n✅ {len(drawn)} glifos guardados en {fontname}.sfd\n')
        return

    if manifest:
        import_cells(font, svg_dir, manifest)
        if manifest.get('lowercase_from_uppercase'):
            lowercase_from_uppercase(font)
        compose_accented(font)
        compose_small_kana(font)
        compose_hangul(font)
    else:
        import_numbered(font, svg_dir)
    add_spaces(font)
    if manifest:
        write_report(font, manifest, f'{fontname}.report.json')

    import ownfonts_mark
    ownfonts_mark.stamp(font)
    font.save(f'{fontname}.sfd')
    sys.stderr.write(f'\n✅ Proyecto guardado como: {fontname}.sfd\n')
    for ext in ('ttf', 'otf', 'woff2'):
        font.generate(f'{fontname}.{ext}')
        sys.stderr.write(f'✅ Fuente {ext.upper()} generada como: {fontname}.{ext}\n')


if __name__ == '__main__':
    main()
