#!/usr/bin/env python3
"""Muestra en PDF de una fuente de FontForge, sin dependencias externas.

Cada glifo se escribe una vez como XObject vectorial (sus curvas tal cual) y
se reutiliza en el texto, así que el PDF pesa poco y se ve nítido a cualquier
tamaño. Funciona con cualquier escritura (latín, cirílico, CJK, hangul…)
porque no incrusta la fuente: dibuja sus contornos.

Contenido: nombre, textos de ejemplo a varios tamaños (con el kerning de la
fuente), una línea de legibilidad con letras que se confunden (rn/m, cl/d,
I/l/1, O/0) y la tabla de todos los caracteres.

Uso desde Python: specimen.write(font, 'salida.pdf', 'Nombre')
"""
import zlib
import ownfonts_mark

PAGE_W, PAGE_H = 595.28, 841.89      # A4 en puntos
MARGIN = 48
SAMPLES = [
    'El veloz murciélago hindú comía feliz cardillo y kiwi. La cigüeña tocaba el saxofón detrás del palenque de paja.',
    'The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs.',
    'Ξεσκεπάζω την ψυχοφθόρα βδελυγμία.',
    'Съешь же ещё этих мягких французских булок, да выпей чаю.',
    'いろはにほへと ちりぬるを わかよたれそ つねならむ。',
    '我能吞下玻璃而不伤身体。天地玄黄，宇宙洪荒。',
    '我能吞下玻璃而不傷身體。天地玄黃，宇宙洪荒。',
    '다람쥐 헌 쳇바퀴에 타고파. 키스의 고유조건은 입술끼리 만나야 하고 특별한 기술은 필요치 않다.',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789',
]
LEGIBILITY = 'minimum mill rn m cl d I l 1 | O 0 o 5 S 2 Z 8 B'
SIZES = (32, 20, 13)
GRID_CELL, GRID_SIZE = 37, 24
GRID_MAX = 900          # caracteres como mucho en la tabla


def _frequent_hangul():
    """Sílabas coreanas de la plantilla de sílabas frecuentes: en la tabla solo
    salen esas (las 11.172 compuestas darían decenas de páginas)."""
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates', 'data', 'hangul_silabas.txt')
    try:
        with open(path, encoding='utf-8') as f:
            return {ord(l.strip()) for l in f if l.strip() and not l.startswith('#')}
    except OSError:
        return set()


def _num(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.') or '0'


def _contour_path(contour, quadratic, svg=False):
    pts = [(p.x, p.y, p.on_curve) for p in contour]
    if not pts:
        return ''
    if quadratic:
        # Puntos implícitos: entre dos de control seguidos hay uno sobre la curva
        full = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if not p[2] and not q[2]:
                full.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, True))
            full.append(p)
        pts = full
    start = next((i for i, p in enumerate(pts) if p[2]), None)
    if start is None:
        return ''
    pts = pts[start:] + pts[:start]
    if svg:   # mismas curvas en sintaxis SVG (coordenadas de la fuente, y hacia arriba)
        m_, l_, c_, h_ = (lambda x, y: f'M{_num(x)} {_num(y)}'), (lambda x, y: f'L{_num(x)} {_num(y)}'), \
            (lambda a, b, c, d, e, f: f'C{_num(a)} {_num(b)} {_num(c)} {_num(d)} {_num(e)} {_num(f)}'), 'Z'
    else:
        m_, l_, c_, h_ = (lambda x, y: f'{_num(x)} {_num(y)} m'), (lambda x, y: f'{_num(x)} {_num(y)} l'), \
            (lambda a, b, c, d, e, f: f'{_num(a)} {_num(b)} {_num(c)} {_num(d)} {_num(e)} {_num(f)} c'), 'h'
    out = [m_(pts[0][0], pts[0][1])]
    i, n = 1, len(pts)
    cur = pts[0]
    while i <= n:
        p = pts[i % n]
        if p[2]:
            out.append(l_(p[0], p[1]))
            cur, i = p, i + 1
        elif quadratic:
            to = pts[(i + 1) % n]
            c1 = (cur[0] + 2 / 3 * (p[0] - cur[0]), cur[1] + 2 / 3 * (p[1] - cur[1]))
            c2 = (to[0] + 2 / 3 * (p[0] - to[0]), to[1] + 2 / 3 * (p[1] - to[1]))
            out.append(c_(c1[0], c1[1], c2[0], c2[1], to[0], to[1]))
            cur, i = to, i + 2
        else:
            c1, c2, to = p, pts[(i + 1) % n], pts[(i + 2) % n]
            out.append(c_(c1[0], c1[1], c2[0], c2[1], to[0], to[1]))
            cur, i = to, i + 3
    out.append(h_)
    return ''.join(out) if svg else '\n'.join(out)


def svg_path(glyph):
    """Contornos del glifo (con sus referencias) como 'd' de SVG, en unidades de la fuente."""
    if glyph.references:
        glyph.unlinkRef()
    layer = glyph.foreground
    return ''.join(_contour_path(c, layer.is_quadratic, svg=True) for c in layer)


class _Doc:
    def __init__(self):
        self.objs = []            # bytes de cada objeto (índice + 1 = número)

    def add(self, data=b''):
        self.objs.append(data)
        return len(self.objs)

    def set(self, num, data):
        self.objs[num - 1] = data

    def stream(self, dict_body, data):
        data = zlib.compress(data.encode('latin-1') if isinstance(data, str) else data)
        return self.add(f'<< {dict_body} /Filter /FlateDecode /Length {len(data)} >>\nstream\n'.encode() + data + b'\nendstream')

    def bytes(self, root):
        # Metadatos: marca de origen de OwnFonts (ver ownfonts_mark.py)
        esc = lambda t: t.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        info = self.add(f'<< /Producer ({esc("OwnFonts " + ownfonts_mark.SOURCE_URL)}) '
                        f'/Creator ({esc(ownfonts_mark.site_url())}) '
                        f'/Keywords ({ownfonts_mark.FINGERPRINT}) >>'.encode('latin-1', 'replace'))
        out = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
        offsets = []
        for i, data in enumerate(self.objs, 1):
            offsets.append(len(out))
            out += f'{i} 0 obj\n'.encode() + data + b'\nendobj\n'
        xref = len(out)
        out += f'xref\n0 {len(self.objs) + 1}\n0000000000 65535 f \n'.encode()
        for off in offsets:
            out += f'{off:010d} 00000 n \n'.encode()
        out += f'trailer\n<< /Size {len(self.objs) + 1} /Root {root} 0 R /Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
        return bytes(out)


def _pdf_text(s):
    s = s.encode('cp1252', 'replace').decode('latin-1')
    return '(' + s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)') + ')'


def write(font, out_path, title):
    doc = _Doc()
    catalog, pages_obj = doc.add(), doc.add()
    helv = doc.add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>')
    helvb = doc.add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>')

    glyph_by_code, forms, kern = {}, {}, {}
    for g in font.glyphs():
        if g.unicode is not None and g.unicode >= 0 and g.unicode not in glyph_by_code:
            glyph_by_code[g.unicode] = g
    for g in font.glyphs():
        for e in g.getPosSub('*'):
            if len(e) > 5 and e[1] == 'Pair' and e[5]:
                kern.setdefault((g.glyphname, e[2]), e[5])

    def form(g):
        """XObject del glifo (None si no tiene contornos)."""
        if g.glyphname in forms:
            return forms[g.glyphname]
        if g.references:
            g.unlinkRef()
        layer = g.foreground
        path = '\n'.join(_contour_path(c, layer.is_quadratic) for c in layer)
        if not path.strip():
            forms[g.glyphname] = None
            return None
        x0, y0, x1, y1 = g.boundingBox()
        num = doc.stream(f'/Type /XObject /Subtype /Form /BBox [{_num(x0)} {_num(y0)} {_num(x1)} {_num(y1)}]', path + '\nf')
        forms[g.glyphname] = f'G{num}'
        return forms[g.glyphname]

    em = font.em or 1000
    space = glyph_by_code.get(0x20)
    space_w = space.width if space else em * 0.3

    def advance(ch, nxt):
        g = glyph_by_code.get(ord(ch))
        if g is None:
            return space_w if ch == ' ' else 0
        w = g.width
        n = glyph_by_code.get(ord(nxt)) if nxt else None
        if n is not None:
            w += kern.get((g.glyphname, n.glyphname), 0)
        return w

    pages = []

    class Page:
        def __init__(self):
            self.ops, self.used = [], set()
            self.y = PAGE_H - MARGIN
            pages.append(self)

        def glyph(self, g, x, y, size):
            name = form(g)
            if name:
                s = size / em
                self.used.add(name)
                self.ops.append(f'q {_num(s)} 0 0 {_num(s)} {_num(x)} {_num(y)} cm /{name} Do Q')

        def label(self, text, x, y, size=9, bold=False, gray=0.45):
            self.ops.append(f'BT {gray} g /{"FB" if bold else "F"} {size} Tf {_num(x)} {_num(y)} Td {_pdf_text(text)} Tj ET')

        def rule(self, y):
            self.ops.append(f'0.82 G 0.5 w {MARGIN} {_num(y)} m {_num(PAGE_W - MARGIN)} {_num(y)} l S')

    page = Page()

    def need(height):
        nonlocal page
        if page.y - height < MARGIN + 20:
            page = Page()

    def coverage(text):
        chars = [c for c in text if not c.isspace()]
        return sum(ord(c) in glyph_by_code for c in chars) / max(1, len(chars))

    def lines_of(text, size):
        """Corta el texto en líneas que caben en la página."""
        width = (PAGE_W - 2 * MARGIN) * em / size
        tokens, cur = [], ''
        for ch in text:
            cur += ch
            if ch == ' ' or ord(ch) >= 0x2E80:
                tokens.append(cur)
                cur = ''
        if cur:
            tokens.append(cur)
        lines, line, w = [], '', 0
        for t in tokens:
            tw = sum(advance(c, n) for c, n in zip(t, t[1:] + ' '))
            if line and w + tw > width:
                lines.append(line.rstrip())
                line, w = '', 0
            line += t
            w += tw
        if line.strip():
            lines.append(line.rstrip())
        return lines

    def draw_line(text, size):
        x = MARGIN
        for ch, nxt in zip(text, text[1:] + ' '):
            g = glyph_by_code.get(ord(ch))
            if g is not None and ch != ' ':
                page.glyph(g, x, page.y, size)
            x += advance(ch, nxt) * size / em

    # Cabecera
    page.label(title, MARGIN, page.y - 18, 20, bold=True, gray=0)
    page.label(f'{len(glyph_by_code)} caracteres  ·  Hecha con OwnFonts  ·  {ownfonts_mark.site_host()}', MARGIN, page.y - 34, 9)
    page.y -= 52
    page.rule(page.y)
    page.y -= 16

    samples = [s for s in SAMPLES if coverage(s) >= 0.9][:4] or [''.join(chr(c) for c in sorted(glyph_by_code)[:60])]
    for text in samples:
        for size in SIZES:
            for line in lines_of(text, size)[:2 if size > 20 else 3]:
                need(size * 1.35)
                page.y -= size * 1.15
                draw_line(line, size)
            page.y -= size * 0.45
        page.y -= 6
        need(20)
        page.rule(page.y)
        page.y -= 14

    legible = ' '.join(w for w in LEGIBILITY.split() if w != '|' and coverage(w) == 1)
    if coverage('minimum mill') == 1:
        need(50)
        page.y -= 30
        draw_line(legible, 26)
        page.y -= 16
        page.rule(page.y)
        page.y -= 10

    # Tabla de caracteres
    cols = int((PAGE_W - 2 * MARGIN) // GRID_CELL)
    hangul = _frequent_hangul()
    codes = sorted(c for c in glyph_by_code if c > 0x20 and not (0xAC00 <= c <= 0xD7A3 and c not in hangul))
    codes = [c for c in codes[:GRID_MAX] if form(glyph_by_code[c])]
    for i, code in enumerate(codes):
        col = i % cols
        if col == 0:
            need(GRID_CELL + 4)
            page.y -= GRID_CELL
        g = glyph_by_code[code]
        x = MARGIN + col * GRID_CELL
        page.ops.append(f'0.9 G 0.4 w {_num(x)} {_num(page.y - 8)} {GRID_CELL - 3} {GRID_CELL - 3} re S')
        gx = x + (GRID_CELL - 3 - g.width * GRID_SIZE / em) / 2
        page.glyph(g, gx, page.y, GRID_SIZE)

    page_nums = []
    for p in pages:
        xobjs = ' '.join(f'/{n} {n[1:]} 0 R' for n in sorted(p.used))
        res = f'<< /Font << /F {helv} 0 R /FB {helvb} 0 R >> /XObject << {xobjs} >> >>'
        content = doc.stream('', '\n'.join(p.ops))
        page_nums.append(doc.add(f'<< /Type /Page /Parent {pages_obj} 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] '
                                 f'/Resources {res} /Contents {content} 0 R >>'.encode()))
    doc.set(pages_obj, f'<< /Type /Pages /Kids [{" ".join(f"{n} 0 R" for n in page_nums)}] /Count {len(page_nums)} >>'.encode())
    doc.set(catalog, f'<< /Type /Catalog /Pages {pages_obj} 0 R >>'.encode())
    with open(out_path, 'wb') as f:
        f.write(doc.bytes(catalog))


if __name__ == '__main__':
    import sys
    import fontforge
    write(fontforge.open(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'OwnFonts')
