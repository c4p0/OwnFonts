#!/usr/bin/env python3
"""Aplica ajustes de espaciado y kerning a una fuente (editor experimental).

Uso: edit_font.py <fuente_origen> <ajustes.json> <salida_sin_extensión> <formato>[,<formato>...]
                    [ligatures=<ligaduras.sfd>] [cursive=<cursiva.sfd>] [title=<nombre>]
                    [family=<nombre>]   (otro nombre de familia: «Guardar como fuente nueva»)
Formatos: ttf, otf, woff2, sfd y pdf (muestra de la fuente, ver specimen.py).
     edit_font.py --list <complemento.sfd>     (JSON con lo dibujado en ese complemento)

La fuente de origen (.sfd, .ttf u .otf) no se modifica: los ajustes se
aplican siempre desde ella, así que no se acumulan entre ediciones.

Ajustes (todos opcionales; unidades de la fuente, em = 1000 en OwnFonts):
{
  "autoSpacing": {"enabled": true, "separation": 90},   # anchos proporcionales
  "tracking": 0,                                         # a cada lado de cada glifo
  "groups": {"upper": 0, "lower": 0, "digits": 0, "punct": 0},
  "spaceWidth": 300,
  "autoKerning": {"enabled": true, "separation": 90, "minKern": 20},
  "groupKerning": [{"left": "upper", "right": "punct", "value": -40}],
  "pairs": [{"left": "A", "right": "V", "value": -60}],
  "ligatures": {"enabled": true, "off": ["ct"]},        # con ligaduras.sfd
  "pairLigatures": [{"left": "t", "right": "h", "gap": -30, "dy": 0}],  # ligaduras sin plantilla
  "cursive": {"enabled": true, "overlap": 10},          # con cursiva.sfd
  "variants": {"enabled": true},                         # con variantes.sfd
  "autoVariants": {"enabled": true, "amount": 50},       # variantes sin plantilla (0-100)
  "glyphs": {"g": {"dy": -20, "scale": 105, "sx": 90, "sy": 110, "rot": 5, "dx": 0, "lsb": 10, "rsb": -5}},  # por glifo: subir/bajar, tamaño, ancho y alto (%), giro, izq./der. y márgenes
  "glyphEffects": {"g": {"weight": 10, "penStyle": "gota", "pen": 60}},  # efectos propios de una letra (en vez de los de la fuente)
  "effects": {"weight": 0, "width": 100, "slant": 0,     # efectos de estilo sobre toda la fuente
              "smooth": 0, "jitter": 0, "outline": 0, "grid": 0,
              "pen": 0, "penStyle": "pincel", "penAngle": 35},
  "previewChars": ["H", "o"]                             # solo vista previa: efectos en esas letras
}
Efectos de estilo (apply_effects), en este orden: grosor (unidades que engorda o
adelgaza cada trazo), ancho (%), suavizado (tolerancia), temblor (desplazamiento
máximo de cada punto, siempre igual para la misma letra), inclinación (grados),
contorno (letras huecas: grosor de la línea), pluma (0-100: afina el trazo en los
extremos o según su dirección, como un pincel o una pluma caligráfica; estilo y
ángulo de la pluma en penStyle y penAngle, ver pen_effect.py; va tras el ancho) y rejilla (tamaño de la cuadrícula a
la que se ajustan los puntos, como el «snapping» de opentype.js.org). Van antes
del espaciado, así que los anchos y el kerning se calculan sobre la forma nueva.
Corrección de letras: drawn=<carpeta> con <glifo>.svg (lo dibujado en el lienzo
del editor, vectorizado con potrace) reemplaza esos glifos. El lienzo mide
CANVAS px y muestra el recuadro BOX de la fuente.
Letras reemplazadas desde la plantilla: replaced=<replaced.sfd> (glifos por su
código Unicode) sustituye contorno y ancho de esas letras antes de todo lo demás;
las acentuadas compuestas siguen apuntando a la letra, así que también cambian.
  edit_font.py --merge <nuevo.sfd> <replaced.sfd> <fuente> <código>...
      copia esas letras del .sfd recién generado a replaced.sfd (lo crea o
      acumula); JSON {"done": [{"name", "code"}], "empty": [código, ...]}
  edit_font.py --unmerge <replaced.sfd> <código>   quita una (y el archivo si queda vacío)
Modos auxiliares del editor (mismos complementos que una edición):
  edit_font.py --glyphs <fuente> <ajustes.json> [complementos]   lista de glifos
  edit_font.py --glyph=<nombre> <fuente> <ajustes.json> [...]    contorno SVG y nodos de uno
  edit_font.py --trace=<dibujo.svg> <fuente> <ajustes.json>     nodos de un dibujo del lienzo
  edit_font.py --compose=<código> <fuente> <ajustes.json> [...]  nodos de una acentuada nueva
  edit_font.py --glyphfx=<glifo> <fuente> <ajustes.json> [...]  la letra con sus ajustes y efectos
  edit_font.py --simplify=<tolerancia> <fuente> <{"contours": ...}>  los mismos contornos con menos nodos
Editor de nodos: drawn=<carpeta> también admite <glifo>.json con los contornos
({"contours": [[[x, y, on, smooth], ...], ...]}, cúbicos, unidades de la fuente) y
_added.json con las letras añadidas que la fuente no tenía ({glifo: {code, width}}).
Las variantes (glifos a.alt1, a.alt2… de la plantilla de variantes) se alternan
al escribir con la función calt: tras una letra normal va la versión 1, tras la
1 la 2 y tras la 2 otra vez la normal, así una letra repetida no sale igual. Al
empezar palabra la versión depende de la última letra de la palabra anterior.
Las acentuadas reciben las mismas versiones (se componen con la letra nueva).
Variantes automáticas (autoVariants): sin plantilla, cada letra latina, griega o
cirílica recibe dos versiones con cambios pequeños (tamaño, giro y altura, según
amount) que se alternan igual; las letras con variantes dibujadas no se tocan.
Se crean tras los ajustes por glifo, así que heredan su altura y tamaño.
La cursiva sustituye las minúsculas por sus versiones enlazadas (sin márgenes,
para que se toquen), rehace las acentuadas y la ı, y deja esas letras fuera del
espaciado y del kerning automáticos (separarían las uniones).
Las ligaduras (glifos f_i, f_f_l... de svg_to_fongorge.py) se añaden antes del
espaciado, así que también se ajustan, y se activan con la función liga.
Ligaduras sin plantilla (pairLigatures): un glifo t_h hecho con referencias a las
dos letras ya espaciadas, la segunda desplazada gap unidades (negativo: se juntan
o se montan) y dy en vertical; va a la misma función liga. Si ya hay una ligadura
dibujada para ese par, gana la dibujada.
Prioridad del kerning: pares > entre grupos > automático.
"""
import json
import sys
import unicodedata

import fontforge

GROUPS = ('upper', 'lower', 'digits', 'punct')
LIMIT = 1000  # valor absoluto máximo aceptado para cualquier ajuste
CANVAS = 600                      # lado del lienzo del editor (px)
BOX = (-150, -400, 1150, 900)     # x0, y0, x1, y1 de la fuente que muestra el lienzo


def clamp(v, lo=-LIMIT, hi=LIMIT):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return 0
    return max(lo, min(hi, v))


def as_dict(v):
    return v if isinstance(v, dict) else {}


def as_list(v):
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def base_unicode(glyph):
    """Código de la letra; en una variante (a.alt1), el de su letra base."""
    if '.alt' in glyph.glyphname and (glyph.unicode is None or glyph.unicode < 0):
        base = glyph.glyphname.split('.alt')[0]
        return glyph.font[base].unicode if base in glyph.font else None
    return glyph.unicode


def group_of(glyph):
    u = base_unicode(glyph)
    if u is None or u < 0:
        return None
    cat = unicodedata.category(chr(u))
    if cat == 'Lu':
        return 'upper'
    if cat in ('Ll', 'Lo', 'Lm'):
        return 'lower'
    if cat == 'Nd':
        return 'digits'
    if cat[0] in ('P', 'S'):
        return 'punct'
    return None


def has_outline(g):
    return g.isWorthOutputting() and (len(g.foreground) > 0 or len(g.references) > 0)


def shift(glyph, delta):
    """Añade delta unidades a cada lado del glifo."""
    if not delta:
        return
    glyph.transform((1, 0, 0, 1, delta, 0))
    glyph.width = max(0, int(round(glyph.width + 2 * delta)))


def glyph_for_char(font, ch):
    if not isinstance(ch, str) or len(ch) != 1:
        return None
    code = ord(ch)
    return font[code] if code in font and has_outline(font[code]) else None


def ligature_glyphs(lig):
    return [g for g in lig.glyphs() if has_outline(g) and not g.glyphname.startswith('_')]


def add_ligatures(font, lig_path, cfg):
    """Copia las ligaduras dibujadas cuyas letras existen en la fuente.
    Devuelve [(glifo, [componentes])]."""
    if not lig_path or cfg.get('enabled') is False:
        return []
    off = {x for x in cfg.get('off', []) if isinstance(x, str)} if isinstance(cfg.get('off'), list) else set()
    lig = fontforge.open(lig_path)
    added = []
    for g in ligature_glyphs(lig):
        letters = g.glyphname.split('_')
        comps = [glyph_for_char(font, c) for c in letters]
        if ''.join(letters) in off or len(letters) < 2 or not all(comps):
            continue
        lig.selection.select(g.glyphname)
        lig.copy()
        target = font[g.glyphname] if g.glyphname in font else font.createChar(-1, g.glyphname)
        font.selection.select(target.glyphname)
        font.paste()
        target.width = g.width
        added.append((target, [c.glyphname for c in comps]))
    lig.close()
    return added


def add_pair_ligatures(font, items):
    """Ligaduras de dos letras sin dibujarlas (ver pairLigatures). Devuelve [(glifo, [componentes])]."""
    added = []
    for it in items[:40]:
        if not isinstance(it, dict):
            continue
        a, b = glyph_for_char(font, it.get('left')), glyph_for_char(font, it.get('right'))
        if not (a and b):
            continue
        name = f'{a.glyphname}_{b.glyphname}'
        if name in font:                       # dibujada en la plantilla de ligaduras: gana esa
            continue
        gap = int(clamp(it.get('gap', 0), -500, 300))
        dy = int(clamp(it.get('dy', 0), -300, 300))
        g = font.createChar(-1, name)
        g.addReference(a.glyphname, (1, 0, 0, 1, 0, 0))
        g.addReference(b.glyphname, (1, 0, 0, 1, a.width + gap, dy))
        g.width = max(0, a.width + gap + b.width)
        added.append((g, [a.glyphname, b.glyphname]))
    return added


def add_cursive(font, path, cfg):
    """Sustituye las minúsculas por las enlazadas. Devuelve los glifos que
    deben conservar sus anchos (letras enlazadas y las compuestas con ellas)."""
    if not path or cfg.get('enabled') is False:
        return set()
    import svg_to_fongorge as base
    overlap = int(clamp(cfg.get('overlap', 10), 0, 80))
    cur = fontforge.open(path)
    replaced = set()
    for g in cur.glyphs():
        if not has_outline(g) or g.unicode is None or g.unicode < 0:
            continue
        cur.selection.select(g.glyphname)
        cur.copy()
        target = font.createChar(g.unicode)
        font.selection.select(target.glyphname)
        font.paste()
        target.width = max(0, g.width - overlap)    # solape: tapa pequeñas separaciones
        replaced.add(g.unicode)
    cur.close()
    if not replaced:
        return set()
    # ı y ȷ salen otra vez de la i y la j nuevas
    for src, dst in ((ord('i'), 0x0131), (ord('j'), 0x0237)):
        if src in replaced:
            if dst in font:
                font[dst].clear()
            base.make_dotless(font, src, dst)
            if has_outline(font[dst]):
                replaced.add(dst)
    # Acentuadas compuestas a partir de letras sustituidas: se recomponen
    names = {font[c].glyphname for c in replaced if c in font}
    for code in range(0x00C0, 0x0180):
        if code in font and not font[code].foreground and any(r[0] in names for r in font[code].references):
            font[code].clear()
    base.compose_accented(font)
    keep = {font[c].glyphname for c in replaced if c in font}
    keep |= {g.glyphname for g in font.glyphs() if any(r[0] in keep for r in g.references)}
    return keep


def add_variants(font, path, cfg, joined):
    """Copia las variantes cuya letra existe (y no es enlazada) y compone las de
    las acentuadas. Devuelve {nombre_base: [nombres de sus variantes]}."""
    if not path or cfg.get('enabled') is False:
        return {}
    var = fontforge.open(path)
    alts = {}
    for g in var.glyphs():
        if not has_outline(g) or '.alt' not in g.glyphname:
            continue
        base = g.glyphname.split('.alt')[0]
        if base not in font or base in joined or not has_outline(font[base]):
            continue
        var.selection.select(g.glyphname)
        var.copy()
        target = font[g.glyphname] if g.glyphname in font else font.createChar(-1, g.glyphname)
        font.selection.select(target.glyphname)
        font.paste()
        target.width = g.width
        alts.setdefault(base, []).append(g.glyphname)
    var.close()
    compose_variants(font, alts, joined)
    return alts


def compose_variants(font, alts, joined):
    """Acentuadas (referencias a la letra + el acento): misma composición con
    cada variante de la letra. Añade las nuevas a alts y ordena sus listas."""
    letters = dict(alts)
    for g in list(font.glyphs()):
        refs = g.references
        if g.foreground or not refs or '.alt' in g.glyphname or g.glyphname in joined:
            continue
        for i, (name, matrix, *_rest) in enumerate(refs):
            if name not in letters:
                continue
            for alt in letters[name]:
                k = alt.split('.alt')[1]
                new = font.createChar(-1, f'{g.glyphname}.alt{k}')
                new.clear()
                for j, (rn, rm, *_r) in enumerate(refs):
                    new.addReference(alt if j == i else rn, rm)
                new.width = g.width
                alts.setdefault(g.glyphname, []).append(new.glyphname)
            break
    for v in alts.values():
        v.sort()


def auto_variants(font, cfg, joined, existing, only=None):
    """Variantes automáticas: dos versiones de cada letra (latina, griega o
    cirílica) con otro trazo (una más gruesa y otra más fina, grosor que cambia a
    lo largo del trazo y extremos distintos, ownfonts/pen_effect.variant_layer) y
    un poco de giro, tamaño y altura, para que una letra repetida no salga
    idéntica. Siempre las mismas para la misma letra (semilla fija). No toca las
    letras con variantes dibujadas ni las enlazadas. only: solo esas letras (vista
    previa). Devuelve {nombre_base: [variantes]}, con las acentuadas compuestas."""
    if not cfg.get('enabled'):
        return {}
    amount = clamp(cfg.get('amount', 50), 0, 100) / 100
    if not amount:
        return {}
    import math
    import random
    import time
    import zlib
    import psMat
    import pen_effect
    alts = {}
    t0 = time.time()
    for g in list(font.glyphs()):
        u = base_unicode(g)
        if ('.alt' in g.glyphname or g.glyphname in existing or g.glyphname in joined
                or g.references or not len(g.foreground) or u is None or not 0 <= u < 0x530
                or group_of(g) not in ('upper', 'lower')):
            continue
        if only is not None and chr(u) not in only:
            continue
        # Contornos (cúbicos) para cambiarle el trazo; las letras muy complejas o,
        # pasados 25 s (runEdit corta a los 60), las que quedan solo cambian de giro y tamaño
        work = g.foreground.dup()
        work.is_quadratic = False
        contours = [pts for c in work if c.closed
                    for pts in [contour_points(c)] if len([p for p in pts if p[2]]) >= 2]
        stroke = sum(len(c) for c in contours) <= 600 and time.time() - t0 < 25
        xmin, _ymin, xmax, _ymax = g.boundingBox()
        cx = (xmin + xmax) / 2
        names = []
        for k, sign in ((1, 1), (2, -1)):      # una gira a un lado y la otra al otro
            rnd = random.Random(f'{g.glyphname}/{k}')
            angle = math.radians(sign * amount * rnd.uniform(1, 3))
            sx = 1 + amount * rnd.uniform(-0.04, 0.04)
            sy = 1 + amount * rnd.uniform(-0.04, 0.04)
            dy = amount * rnd.uniform(-20, 20)
            m = psMat.compose(psMat.translate(-cx, 0), psMat.scale(sx, sy))
            m = psMat.compose(m, psMat.rotate(angle))
            m = psMat.compose(m, psMat.translate(cx, dy))
            alt = font[f'{g.glyphname}.alt{k}'] if f'{g.glyphname}.alt{k}' in font else font.createChar(-1, f'{g.glyphname}.alt{k}')
            alt.clear()
            alt.foreground = g.foreground
            if stroke:
                try:
                    layer = pen_effect.variant_layer(contours, font.em, zlib.crc32(f'{g.glyphname}/{k}'.encode()),
                                                     amount * 100, sign, g.foreground.is_quadratic)
                    if layer is not None and len(layer):
                        alt.foreground = layer
                except Exception as e:
                    sys.stderr.write(f'Variante de {g.glyphname}: {e}\n')
            alt.ttinstrs = b''        # el hinting de la letra original la deformaría
            alt.transform(m)
            alt.width = g.width
            names.append(alt.glyphname)
        alts[g.glyphname] = names
    compose_variants(font, alts, joined)
    return alts


def copy_auto_kerning(font, names, alts, auto_names):
    """Copia los pares del kerning automático a las variantes automáticas, solo
    en las combinaciones que calt puede juntar: tras una letra va la versión 1,
    tras la 1 la 2 y tras la 2 la normal, y solo los de 40 unidades o más
    (copiarlos todos multiplicaba por 6 el tamaño de la fuente)."""
    has = lambda g, k: next((a for a in alts.get(g, []) if a.endswith(f'.alt{k}')), None)
    letters = {n for n in names if '.alt' not in n and group_of(font[n]) in ('upper', 'lower')}
    pairs = []
    for name in names:
        for t in font[name].getPosSub('ownfonts-auto'):
            if t[1] == 'Pair' and t[5]:
                pairs.append((name, t[2], t[5]))
    done = {(l, r) for l, r, _ in pairs}
    # Los pares pequeños no se notan al lado de las diferencias de las variantes
    pairs = [p for p in pairs if abs(p[2]) >= 40]
    def add(l, r, value):
        if r and (l, r) not in done and (l in auto_names or r in auto_names):
            font[l].addPosSub('ownfonts-auto', r, value)
            done.add((l, r))
    for l, r, v in pairs:
        if l in letters and has(r, 1):
            add(l, has(r, 1), v)                     # letra → versión 1
        if has(l, 1):
            add(has(l, 1), has(r, 2) or r, v)        # versión 1 → versión 2 (o la normal)
        if l.endswith('.alt1') and has(r, 2):
            add(l, has(r, 2), v)                     # versión 1 dibujada → versión 2 automática
        if has(l, 2):
            add(has(l, 2), r, v)                     # versión 2 → normal


def variants_feature(font, alts):
    """calt: normal → .alt1 → .alt2 → normal, según la letra anterior."""
    alt = lambda base, k: next((a for a in alts[base] if a.endswith(f'.alt{k}')), None)
    one = [(b, alt(b, 1)) for b in sorted(alts) if alt(b, 1)]
    two = [(b, alt(b, 2)) for b in sorted(alts) if alt(b, 2)]
    if not one:
        return
    letters = [g.glyphname for g in font.glyphs()
               if has_outline(g) and '.alt' not in g.glyphname and group_of(g) in ('upper', 'lower')]
    cls = lambda names: '[' + ' '.join(f'\\{n}' for n in names) + ']'
    fea = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;',
           f'lookup ownfonts_alt1 {{ sub {cls(b for b, _ in one)} by {cls(a for _, a in one)}; }} ownfonts_alt1;']
    rules = []
    if two:
        fea.append(f'lookup ownfonts_alt2 {{ sub {cls(b for b, _ in two)} by {cls(a for _, a in two)}; }} ownfonts_alt2;')
        rules.append(f"  sub {cls(a for _, a in one)} {cls(b for b, _ in two)}' lookup ownfonts_alt2;")
    rules.append(f"  sub {cls(letters)} {cls(b for b, _ in one)}' lookup ownfonts_alt1;")
    # Al empezar una palabra (tras un espacio) la versión depende de la última
    # letra de la palabra anterior, repartidas en grupos (normal, 1 y 2):
    # si no, una letra que casi siempre empieza palabra (las mayúsculas) no
    # cambiaba nunca
    space = font[0x20].glyphname if 0x20 in font else None
    if space:
        ends = sorted(set(letters) | {a for v in alts.values() for a in v if a in font})
        # (con solo versiones 1, mitad normal y mitad versión 1)
        g1, g2 = (ends[1::3], ends[2::3]) if two else (ends[1::2], [])
        if two and g2:
            rules.append(f"  sub {cls(g2)} \\{space} {cls(b for b, _ in two)}' lookup ownfonts_alt2;")
        if g1:
            rules.append(f"  sub {cls(g1)} \\{space} {cls(b for b, _ in one)}' lookup ownfonts_alt1;")
    fea += ['feature calt {', *rules, '} calt;']
    import os
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.fea', delete=False, encoding='utf-8') as f:
        f.write('\n'.join(fea) + '\n')
    try:
        font.mergeFeature(f.name)
    finally:
        os.unlink(f.name)


def canvas_matrix(font):
    """Matriz que lleva un SVG del lienzo (CANVAS px, recuadro BOX) a unidades de la fuente."""
    import svg_to_fongorge as base
    sx, tx, sy, ty = base.svg_map(font, CANVAS, CANVAS)
    k = CANVAS / (BOX[2] - BOX[0])
    # px del lienzo -> unidades: x = x0 + px/k, y = y1 - py/k
    return (1 / (sx * k), 0, 0, 1 / (sy * k), BOX[0] - tx / (sx * k), BOX[3] - ty / (sy * k))


def _smooth_at(pts, i):
    """Nodo suave: sus vecinos (al menos uno de control) quedan alineados en sentidos opuestos."""
    import math
    n = len(pts)
    p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
    if a[2] and b[2]:
        return False
    va, vb = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
    la, lb = math.hypot(*va), math.hypot(*vb)
    if la < 1e-6 or lb < 1e-6:
        return False
    cos = (va[0] * vb[0] + va[1] * vb[1]) / (la * lb)
    return cos < -math.cos(math.radians(3))


def contour_points(c):
    """Puntos de un contorno cúbico cerrado: [[x, y, on]], empezando por un nodo,
    con 0 o 2 puntos de control entre nodos (1 se eleva a cúbica)."""
    raw = [(p.x, p.y, bool(p.on_curve)) for p in c]
    start = next((i for i, p in enumerate(raw) if p[2]), None)
    if start is None:
        return []
    raw = raw[start:] + raw[:start]
    out, i, n = [], 0, len(raw)
    while i < n:
        p = raw[i]
        out.append([p[0], p[1], True])
        j = i + 1
        while j < n and not raw[j][2]:
            j += 1
        offs, to = raw[i + 1:j], raw[j % n]
        if len(offs) == 1:      # cuadrática: dos controles equivalentes
            q = offs[0]
            offs = [(p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]), False),
                    (to[0] + 2 / 3 * (q[0] - to[0]), to[1] + 2 / 3 * (q[1] - to[1]), False)]
        elif len(offs) > 2:     # no debería pasar en cúbicas: se queda con los extremos
            offs = [offs[0], offs[-1]]
        out.extend([o[0], o[1], False] for o in offs)
        i = j
    return out


def glyph_contours(g):
    """Contornos del glifo para el editor de nodos: [[[x, y, on, smooth], ...], ...]
    en cúbicas y unidades de la fuente (las referencias se desarman)."""
    if g.references:
        g.unlinkRef()
    layer = g.foreground
    if layer.is_quadratic:
        layer = layer.dup()
        layer.is_quadratic = False
    out = []
    for c in layer:
        if not c.closed:
            continue
        pts = contour_points(c)
        if len([p for p in pts if p[2]]) < 2:
            continue
        out.append([[round(p[0], 1), round(p[1], 1), 1 if p[2] else 0,
                     1 if p[2] and _smooth_at(pts, i) else 0] for i, p in enumerate(pts)])
    return out


def set_contours(g, contours):
    """Pone en el glifo los contornos del editor de nodos (conserva cuadrática/cúbica)."""
    quadratic = g.foreground.is_quadratic
    layer = fontforge.layer()
    layer.is_quadratic = False
    for pts in contours:
        c = fontforge.contour()
        c.is_quadratic = False
        for p in pts:
            c += fontforge.point(float(p[0]), float(p[1]), bool(p[2]))
        c.closed = True
        layer += c
    if quadratic:
        layer.is_quadratic = True
    g.foreground = layer
    g.correctDirection()


def read_added(folder):
    """Letras añadidas en el editor: {glifo: {code, width}} (glyphs/_added.json)."""
    import os
    path = os.path.join(folder or '', '_added.json')
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def apply_drawn(font, folder):
    """Sustituye los glifos corregidos en el editor: <glifo>.svg (lápiz, vectorizado
    con potrace) o <glifo>.json (contornos del editor de nodos). Conservan su ancho;
    las letras añadidas (_added.json) se crean con el ancho elegido y las variantes
    dibujadas (letra.alt1/.alt2) con el de su letra. Devuelve {letra: [variantes
    dibujadas]}."""
    import os
    drawn_alts = {}
    if not folder or not os.path.isdir(folder):
        return drawn_alts
    added = read_added(folder)
    matrix = None
    for name in sorted(os.listdir(folder)):
        glyph_name, ext = os.path.splitext(name)
        if name.startswith('_') or ext not in ('.svg', '.json'):
            continue
        base, _, k = glyph_name.partition('.alt')
        if glyph_name in font:
            g = font[glyph_name]
            width = g.width
        elif k in ('1', '2') and base in font and has_outline(font[base]):
            # Variante dibujada en el editor (sin plantilla de variantes)
            g = font.createChar(-1, glyph_name)
            width = font[base].width
        else:
            info = added.get(glyph_name)
            if not isinstance(info, dict) or not isinstance(info.get('code'), int):
                continue
            code = info['code']
            # createChar devuelve la letra si ya existe (font[código] falla con
            # códigos fuera de la codificación de la fuente)
            g = font.createChar(code) if code in font else font.createChar(code, glyph_name)
            width = int(clamp(info.get('width', 500), 50, 3000))
        if ext == '.svg':
            if matrix is None:
                matrix = canvas_matrix(font)
            g.clear()
            g.importOutlines(os.path.join(folder, name))
            g.transform(matrix)
        else:
            try:
                with open(os.path.join(folder, name), encoding='utf-8') as f:
                    data = json.load(f)
                g.clear()
                set_contours(g, data.get('contours') or [])
            except (OSError, ValueError, TypeError, AttributeError) as e:
                sys.stderr.write(f'Contornos de {glyph_name} ilegibles: {e}\n')
                continue
        g.width = width
        if k in ('1', '2') and base in font:
            drawn_alts.setdefault(base, []).append(glyph_name)
    return drawn_alts


def trace_contours(font, svg_path):
    """Contornos (para el editor de nodos) de un dibujo del lienzo vectorizado con potrace."""
    g = font.createChar(-1, '_ownfonts_trace')
    g.clear()
    g.importOutlines(svg_path)
    g.transform(canvas_matrix(font))
    g.simplify(1.5, ('mergelines',))
    g.round()
    out = glyph_contours(g)
    font.removeGlyph(g)
    return out


def simplify_contours(font, contours, error):
    """Menos nodos con la misma forma (FontForge simplify con tolerancia en unidades)."""
    g = font.createChar(-1, '_ownfonts_simplify')
    g.clear()
    set_contours(g, contours)
    g.simplify(clamp(error, 1, 20), ('mergelines',))
    g.round()
    out = glyph_contours(g)
    font.removeGlyph(g)
    return out


def compose_contours(font, code):
    """Acentuada nueva: base + acento dibujado (como al generar la fuente) o, si no
    hay acento suelto, el acento de otra letra con la misma marca (p. ej. ő a
    partir de ű). Devuelve {contours, width} o {error}."""
    import svg_to_fongorge as base
    if base.has_outline(font, code):
        return {'error': 'exists'}
    if not base.compose_one(font, code):
        decomp = unicodedata.decomposition(chr(code)).split()
        if len(decomp) != 2 or decomp[0].startswith('<'):
            return {'error': 'compose'}
        b, mark = int(decomp[0], 16), int(decomp[1], 16)
        if not base.has_outline(font, b):
            return {'error': 'compose'}
        below = chr(mark) in base.BELOW or mark in (0x0323, 0x0326, 0x0328, 0x0331)
        donor = None
        for d in font.glyphs():
            u = d.unicode
            if u is None or u < 0 or u == code or not has_outline(d):
                continue
            dd = unicodedata.decomposition(chr(u)).split()
            if len(dd) == 2 and not dd[0].startswith('<') and int(dd[1], 16) == mark \
                    and base.has_outline(font, int(dd[0], 16)):
                donor = (d, int(dd[0], 16))
                break
        if not donor:
            return {'error': 'compose'}
        d, db = donor
        dbb = font[db].boundingBox()
        bb = font[b].boundingBox()
        if d.references:
            d.unlinkRef()
        accent = [c for c in d.foreground
                  if (c.boundingBox()[3] <= dbb[1] + 20 if below else c.boundingBox()[1] >= dbb[3] - 20)]
        if not accent:
            return {'error': 'compose'}
        dx = (bb[0] + bb[2]) / 2 - (dbb[0] + dbb[2]) / 2
        dy = bb[1] - dbb[1] if below else bb[3] - dbb[3]
        g = font.createChar(code)
        g.clear()
        g.addReference(font[b].glyphname)
        g.unlinkRef()
        layer = g.foreground
        for c in accent:
            c = c.dup()
            c.transform((1, 0, 0, 1, dx, dy))
            layer += c
        g.foreground = layer
        g.width = font[b].width
    g = font.createChar(code)
    return {'contours': glyph_contours(g), 'width': g.width}


def default_width(font):
    """Ancho típico de una minúscula (mediana de a-z), para las letras nuevas."""
    widths = sorted(font[ord(c)].width for c in 'abcdefghijklmnopqrstuvwxyz'
                    if ord(c) in font and has_outline(font[ord(c)]))
    return widths[len(widths) // 2] if widths else 500


# Guías de la plantilla en unidades de la fuente, si la fuente no permite medirlas
# (potrace + importOutlines + el -100 de svg_to_fongorge sobre las líneas de la celda)
TEMPLATE_GUIDES = {'base': -65, 'x': 253, 'cap': 451}


def font_guides(font):
    """Línea base, altura de las minúsculas y de las mayúsculas tal como están
    dibujadas en la fuente (mediana de letras planas), para las guías del lienzo:
    en una fuente generada coinciden con las líneas de la plantilla donde se escribió."""
    def med(chars, i):
        vals = sorted(font[ord(c)].boundingBox()[i] for c in chars
                      if ord(c) in font and has_outline(font[ord(c)]))
        return round(vals[len(vals) // 2]) if vals else None
    out = {'base': med('xzvwnmuHEFILTZ', 1), 'x': med('xzvwnmu', 3), 'cap': med('HEFILTZ', 3)}
    if out['base'] is None:
        out['base'] = 0
    return {k: v for k, v in out.items() if v is not None}


def own_outline(g):
    """Dibujo propio (no una referencia a otra letra, p. ej. minúscula = mayúscula)."""
    return len(g.foreground) > 0 and not g.references


def apply_replaced(font, path):
    """Sustituye las letras reemplazadas desde la plantilla (contorno y ancho)."""
    import os
    if not path or not os.path.exists(path):
        return
    rep = fontforge.open(path)
    for src in rep.glyphs():
        if src.unicode is None or src.unicode < 0 or not own_outline(src):
            continue
        # Letra que la fuente no tenía: el mismo nombre que anota --merge
        g = font.createChar(src.unicode) if src.unicode in font \
            else font.createChar(src.unicode, fontforge.nameFromUnicode(src.unicode))
        g.clear()
        g.foreground = src.foreground
        g.width = src.width
    rep.close()


def merge_replaced(new_path, rep_path, source_path, codes):
    import os
    new = fontforge.open(new_path)
    source = fontforge.open(source_path)
    if os.path.exists(rep_path):
        rep = fontforge.open(rep_path)
    else:
        rep = fontforge.font()
        rep.em = new.em
        rep.ascent, rep.descent = new.ascent, new.descent
        rep.encoding = 'UnicodeFull'
    done, empty = [], []
    for code in codes:
        if code not in new or not own_outline(new[code]):
            empty.append(code)
            continue
        g = rep.createChar(code)
        g.clear()
        g.foreground = new[code].foreground
        g.width = new[code].width
        name = source[code].glyphname if code in source else fontforge.nameFromUnicode(code)
        done.append({'name': name, 'code': code})
    if done:
        rep.save(rep_path)
    print(json.dumps({'done': done, 'empty': empty}))


def unmerge_replaced(rep_path, code):
    import os
    if not os.path.exists(rep_path):
        return
    rep = fontforge.open(rep_path)
    if code in rep:
        rep.removeGlyph(code)
    if any(own_outline(g) for g in rep.glyphs()):
        rep.save(rep_path)
    else:
        os.remove(rep_path)


def _glyph_adjusts(font, cfg):
    for name, v in list(cfg.items())[:300]:
        if isinstance(name, str) and name in font and isinstance(v, dict) and has_outline(font[name]):
            yield font[name], v


def apply_glyph_adjust(font, cfg):
    """Sube/baja y escala glifos sueltos (la escala parte de la línea base y del
    centro de la letra)."""
    import math
    import psMat
    for g, v in _glyph_adjusts(font, cfg):
        scale = clamp(v.get('scale', 100), 25, 300) / 100
        sx = scale * clamp(v.get('sx', 100), 30, 250) / 100
        sy = scale * clamp(v.get('sy', 100), 30, 250) / 100
        dy = clamp(v.get('dy', 0), -600, 600)
        rot = clamp(v.get('rot', 0), -180, 180)
        if sx == 1 and sy == 1 and not dy and not rot:
            continue
        x0, _, x1, _ = g.boundingBox()
        cx = (x0 + x1) / 2
        # Estirar o comprimir a lo ancho cambia el ancho de la letra en lo mismo
        # que su dibujo (conserva sus márgenes); el tamaño general, como antes, no
        grow = (x1 - x0) * (sx - scale)
        width = g.width
        if sx != 1 or sy != 1:
            g.transform((sx, 0, 0, sy, cx * (1 - sx) + grow / 2, 0))
        # Giro (grados, positivo = a la izquierda) en torno al centro de la letra
        if rot:
            bx0, by0, bx1, by1 = g.boundingBox()
            rx, ry = (bx0 + bx1) / 2, (by0 + by1) / 2
            g.transform(psMat.compose(psMat.compose(psMat.translate(-rx, -ry), psMat.rotate(math.radians(rot))),
                                      psMat.translate(rx, ry)))
        if dy:
            g.transform((1, 0, 0, 1, 0, dy))
        g.width = max(0, int(round(width + grow)))


def apply_glyph_margins(font, cfg):
    """Después del espaciado (que si no los desharía): mueve la letra a izquierda
    o derecha dentro de su ancho (dx) y suma lsb/rsb a su margen izquierdo/derecho."""
    for g, v in _glyph_adjusts(font, cfg):
        dx = clamp(v.get('dx', 0), -400, 400)
        lsb = clamp(v.get('lsb', 0), -300, 300)
        rsb = clamp(v.get('rsb', 0), -300, 300)
        if not (dx or lsb or rsb):
            continue
        # Las acentuadas hechas con esta letra (FontForge ya mueve sus acentos con
        # ella) se ensanchan igual. Los anchos se guardan antes: transform y las
        # referencias con «usar mis medidas» los cambian por su cuenta.
        comps = [(c, c.width) for c in font.glyphs() if c is not g and c.glyphname not in cfg
                 and not len(c.foreground) and c.references and c.references[0][0] == g.glyphname]
        width = g.width
        if dx + lsb:
            g.transform((1, 0, 0, 1, dx + lsb, 0))
        g.width = max(0, int(round(width + lsb + rsb)))
        for c, w in comps:
            c.width = max(0, int(round(w + lsb + rsb)))


# Límites probados con letra manuscrita de trazo fino: adelgazar más o una rejilla
# mayor deshacen los trazos (con más grosor la rejilla aguanta más)
EFFECTS = {  # clave: (mínimo, máximo, neutro)
    'weight': (-20, 80, 0), 'width': (60, 150, 100), 'slant': (-25, 25, 0),
    'smooth': (0, 40, 0), 'jitter': (0, 40, 0), 'outline': (0, 40, 0), 'grid': (0, 40, 0),
    'pen': (0, 100, 0), 'penAngle': (0, 90, 35),
}
PEN_STYLES = ('pincel', 'ancha', 'fina', 'gota', 'pincel_ancha')


def _pen(g, style, amount, angle, upm):
    """Efecto pluma (ownfonts/pen_effect.py); si no sale, la letra queda igual."""
    import pen_effect
    layer = g.foreground
    contours = []
    work = layer.dup()
    work.is_quadratic = False
    for c in work:
        if c.closed:
            pts = contour_points(c)
            if len([p for p in pts if p[2]]) >= 2:
                contours.append(pts)
    try:
        new = pen_effect.pen_layer(contours, upm, style, amount, angle, layer.is_quadratic)
    except Exception as e:
        sys.stderr.write(f'Pluma en {g.glyphname}: {e}\n')
        return
    if new is None or len(new) == 0:
        return
    g.foreground = new


def _move_points(g, fn):
    """Aplica fn(x, y, i) -> (x, y) a cada punto del contorno propio del glifo."""
    layer = g.foreground
    i = 0
    for c in layer:
        for k in range(len(c)):
            p = c[k]
            x, y = fn(p.x, p.y, i)
            c[k] = fontforge.point(x, y, p.on_curve)
            i += 1
    g.foreground = layer


def _snap_polygon(g, n):
    """Rejilla: cada contorno pasa a polígono con sus puntos en una cuadrícula de n.

    Solo cuentan los puntos de trazo (los extremos de las curvas se añaden antes
    para no perder las panzas); los repetidos se funden y un contorno que queda
    en menos de 3 puntos desaparece.
    """
    g.addExtrema('all')
    out = fontforge.layer()
    out.is_quadratic = g.foreground.is_quadratic
    for c in g.foreground:
        pts = []
        for k in range(len(c)):
            p = c[k]
            if not p.on_curve:
                continue
            q = (round(p.x / n) * n, round(p.y / n) * n)
            if not pts or pts[-1] != q:
                pts.append(q)
        while len(pts) > 1 and pts[0] == pts[-1]:
            pts.pop()
        if len(set(pts)) >= 3:
            nc = fontforge.contour()
            nc.is_quadratic = out.is_quadratic
            for x, y in pts:
                nc += fontforge.point(x, y, True)
            nc.closed = True
            out += nc
    g.foreground = out


def _clean_contours(g):
    """Quita contornos degenerados (menos de 3 puntos de trazo); los deja a
    veces changeWeight y Chrome rechaza la fuente entera por ellos."""
    layer = g.foreground
    out = fontforge.layer()
    out.is_quadratic = layer.is_quadratic   # TTF (cuadráticas) o cúbicas: no se mezclan
    bad = False
    for c in layer:
        if sum(1 for k in range(len(c)) if c[k].on_curve) >= 3 and c.closed:
            out += c
        else:
            bad = True
    if bad:
        g.foreground = out


def _sane(g, bb0, margin):
    """La letra sigue cerca de donde estaba (changeWeight a veces dispara puntos
    a miles de unidades)."""
    if len(g.foreground) == 0:
        return bb0 is None
    x0, y0, x1, y1 = g.boundingBox()
    if bb0 is None:
        return False
    a0, b0, a1, b1 = bb0
    return x0 >= a0 - margin and y0 >= b0 - margin and x1 <= a1 + margin and y1 <= b1 + margin


def _bolden(g, w):
    """Grosor: changeWeight y, si estropea la letra, un trazo alrededor del
    contorno (solo para engordar); si tampoco sale bien, la letra queda igual."""
    before = g.foreground
    bb0 = g.boundingBox() if len(before) else None
    width0 = g.width
    margin = 4 * abs(w) + 20
    try:
        g.changeWeight(w, 'auto')
        _clean_contours(g)
        if _sane(g, bb0, margin) and len(g.foreground) >= len(before) // 2:
            return
    except Exception:
        pass
    g.foreground = before
    if w > 0:
        try:
            g.stroke('circular', 2 * w, 'round', 'round')
            g.removeOverlap()
            _clean_contours(g)
            if _sane(g, bb0, margin):
                g.width = int(round(width0 + 2 * w))
                g.transform((1, 0, 0, 1, w, 0))
                return
        except Exception:
            pass
        g.foreground = before
    g.width = width0


def preview_glyphs(font, chars):
    """Glifos que hace falta tocar para enseñar esos caracteres: los suyos, las
    ligaduras y variantes que los contienen (a.alt1, f_i) y las piezas de las
    compuestas (Á -> A y el acento)."""
    import re
    want = {ord(c) for s in chars if isinstance(s, str) for c in s}
    names = set()
    for g in font.glyphs():
        if (g.unicode or -1) >= 0:
            hit = g.unicode in want
        else:
            hit = any(fontforge.unicodeFromName(p) in want for p in re.split(r'[._]', g.glyphname) if p)
        if hit:
            names.add(g.glyphname)
    stack = list(names)
    while stack:
        for r in font[stack.pop()].references:
            if r[0] in font and r[0] not in names:
                names.add(r[0])
                stack.append(r[0])
    return names


# Glifos enormes (adornos de cientos de puntos, p. ej. «robbie» de Great Vibes):
# changeWeight/stroke/removeOverlap pueden tardar minutos o no terminar, así que
# solo reciben los efectos baratos. Lo mismo para todos si se agota el tiempo.
FX_MAX_POINTS = 600
FX_TIME_BUDGET = 35  # segundos (el servidor corta edit_font.py a los 60)


def apply_effects(font, cfg, only=None, names=None, skip=(), whole_font=True, outer_slant=0):
    """Efectos de estilo sobre toda la fuente (ver «effects» arriba).

    names: solo esas letras (y sus acentuadas), para los efectos propios de una
    letra; skip: letras que no se tocan (tienen los suyos); whole_font: también
    el ángulo de cursiva de la fuente; outer_slant: inclinación de la fuente,
    que ya movió los acentos de las acentuadas de names (se devuelven a su sitio).

    Solo se tocan los glifos con dibujo propio: las acentuadas y demás compuestas
    apuntan a la letra base, así que heredan el efecto sin aplicarlo dos veces.
    only: caracteres del cuadro de prueba (vista previa); el resto queda igual.
    """
    import math
    import psMat
    import random
    import zlib
    def num(k, lo, hi, d):
        try:
            x = float(cfg.get(k, d))
        except (TypeError, ValueError):
            return d
        return max(lo, min(hi, x)) if math.isfinite(x) else d
    v = {k: num(k, lo, hi, d) for k, (lo, hi, d) in EFFECTS.items()}
    if all(v[k] == d for k, (_, _, d) in EFFECTS.items() if k != 'penAngle'):
        return
    pen_style = cfg.get('penStyle') if cfg.get('penStyle') in PEN_STYLES else 'pincel'
    keep = preview_glyphs(font, only) if only else None
    base_of = lambda g: g.references[0][0] if g.references else None
    pick = lambda g: ((names is None or g.glyphname in names or base_of(g) in names)
                      and g.glyphname not in skip and base_of(g) not in skip)
    glyphs = [g for g in font.glyphs() if g.isWorthOutputting() and (keep is None or g.glyphname in keep) and pick(g)]
    own = [g for g in glyphs if own_outline(g)]
    composite = [g for g in glyphs if g.references]
    composite_names = {g.glyphname for g in composite}
    sx = v['width'] / 100
    before = {g.glyphname: g.width for g in own + composite}
    original = {g.glyphname: (g.foreground, g.boundingBox()) for g in own}
    import time
    t0 = time.monotonic()
    for g in own:
        heavy_ok = (sum(len(c) for c in g.foreground) <= FX_MAX_POINTS
                    and time.monotonic() - t0 < FX_TIME_BUDGET)
        # changeWeight ya suma 2 × grosor al ancho y transform escala el ancho
        if v['weight'] and heavy_ok:
            _bolden(g, v['weight'])
        if sx != 1:
            g.transform(psMat.scale(sx, 1))
        if v['pen'] and heavy_ok:
            _pen(g, pen_style, v['pen'], v['penAngle'], font.em)
        if v['smooth'] and heavy_ok:
            g.simplify(v['smooth'], ('smoothcurves', 'mergelines', 'forcelines'))
        if v['jitter']:
            rnd = random.Random(zlib.crc32(g.glyphname.encode()))
            amp = v['jitter']
            _move_points(g, lambda x, y, i: (x + rnd.uniform(-amp, amp), y + rnd.uniform(-amp, amp)))
        if v['slant']:
            g.transform(psMat.skew(math.radians(v['slant'])))
        if v['outline'] and heavy_ok:
            g.stroke('circular', v['outline'], 'round', 'round')
            g.removeOverlap()
        if v['grid'] and heavy_ok:
            n = v['grid']
            _snap_polygon(g, n)
            g.removeOverlap()
        g.correctDirection()
        # Las instrucciones TrueType (hinting) de la fuente original apuntan a los
        # puntos de antes: con el contorno cambiado deforman la letra al mostrarla
        if g.ttinstrs:
            g.ttinstrs = b''
        # Red de seguridad: sin contornos degenerados y sin puntos disparados
        # (si no, el navegador rechaza la fuente entera); si no, forma original
        _clean_contours(g)
        layer0, bb0 = original[g.glyphname]
        reach = 2 * abs(v['weight']) + v['outline'] + 2 * v['jitter'] + v['grid'] + 60 + (v['pen'] if pen_style == 'gota' else 0)
        lean = abs(math.tan(math.radians(v['slant']))) * max(abs(bb0[1]), abs(bb0[3])) if v['slant'] else 0
        x0, y0, x1, y1 = bb0
        bb = (x0 * min(sx, 1) - lean, y0, x1 * max(sx, 1) + lean, y1)
        if not _sane(g, bb, reach):
            g.foreground = layer0
            g.width = before[g.glyphname]
    # Las compuestas: ancho y posición de sus piezas según el ancho y la inclinación
    for g in composite:
        refs = []
        for name, m, *rest in g.references:
            a, b, c, d, e, f = m
            e = e * sx + (math.tan(math.radians(v['slant'])) * f if v['slant'] else 0)
            if outer_slant and name != base_of(g) and name in font:
                ay0, ay1 = font[name].boundingBox()[1::2]
                e -= math.tan(math.radians(outer_slant)) * ((ay0 + ay1) / 2 + f)
            refs.append((name, (a, b, c, d, e, f), *rest))
        g.references = tuple(refs)
        # Si medía como su letra base (lo normal: Á = A), toma el ancho nuevo de esa
        # letra; FontForge a veces ya lo propaga, así que se fija aquí siempre
        w0 = before[g.glyphname]
        same = [r[0] for r in refs if r[0] in before and before[r[0]] == w0 and r[0] not in composite_names]
        letters = [n for n in same if (font[n].unicode or -1) >= 0 and unicodedata.category(chr(font[n].unicode)).startswith('L')]
        base = (letters or same or [None])[0]
        g.width = font[base].width if base else max(0, int(round(w0 * sx + 2 * v['weight'])))
    if v['slant'] and whole_font:
        font.italicangle = -v['slant']


def glyph_list(font):
    """Glifos que se pueden corregir: [{name, char}] (char: el carácter, o el
    de su letra base en las variantes; las ligaduras, sus letras)."""
    out = []
    for g in font.glyphs():
        if not has_outline(g) or g.glyphname.startswith('_'):
            continue
        u = base_unicode(g)
        suffix = g.glyphname.split('.alt')[1] if '.alt' in g.glyphname else ''
        # Las variantes de las acentuadas se componen solas con las de su letra
        if suffix.isdigit() and g.references and not len(g.foreground):
            continue
        if '.alt' in g.glyphname and u is not None and u >= 0:
            char = f'{chr(u)} ({suffix if suffix.isdigit() else g.glyphname.split(".", 1)[1]})'
        elif '_' in g.glyphname:
            char = g.glyphname.replace('_', '')
        elif u is not None and u >= 0:
            char = chr(u)
        else:
            continue
        out.append({'name': g.glyphname, 'char': char, 'code': u if u is not None else -1})
    out.sort(key=lambda x: (x['code'], x['name']))
    return [{'name': x['name'], 'char': x['char']} for x in out]


def parse_extras(args):
    extras = {}
    for a in args:
        k, _, v = a.partition('=')
        if k in ('ligatures', 'cursive', 'variants', 'drawn', 'replaced', 'title', 'family') and v:
            extras[k] = v
    return extras


def main():
    if sys.argv[1] == '--merge':
        merge_replaced(sys.argv[2], sys.argv[3], sys.argv[4], [int(c) for c in sys.argv[5:]])
        return
    if sys.argv[1] == '--unmerge':
        unmerge_replaced(sys.argv[2], int(sys.argv[3]))
        return
    if sys.argv[1] in ('--list', '--list-ligatures'):
        f = fontforge.open(sys.argv[2])
        # Ligaduras por su nombre (f_i -> fi; FontForge les da código, p. ej. U+FB01),
        # letras sueltas por su carácter
        # Variantes: la letra base (una vez)
        out = []
        for g in ligature_glyphs(f):
            if '.alt' in g.glyphname:
                code = fontforge.unicodeFromName(g.glyphname.split('.alt')[0])
                item = chr(code) if code >= 0 else None
            elif '_' in g.glyphname:
                item = g.glyphname.replace('_', '')
            else:
                item = chr(g.unicode) if (g.unicode or -1) >= 0 else None
            if item and item not in out:
                out.append(item)
        print(json.dumps(out))
        return
    mode = None
    if sys.argv[1] == '--glyphs' or sys.argv[1].startswith(('--glyph=', '--glyphfx=', '--trace=', '--compose=', '--simplify=')):
        mode = sys.argv.pop(1)
        sys.argv.insert(3, '-')
        sys.argv.insert(4, '-')
    src, settings_path, out_base, formats = sys.argv[1:5]
    extras = parse_extras(sys.argv[5:])
    lig_path = extras.get('ligatures')
    with open(settings_path, encoding='utf-8') as f:
        s = as_dict(json.load(f))

    font = fontforge.open(src)
    if mode and mode.startswith('--trace='):
        print(json.dumps({'contours': trace_contours(font, mode.split('=', 1)[1])}))
        return
    if mode and mode.startswith('--simplify='):   # los contornos llegan en el archivo de ajustes
        print(json.dumps({'contours': simplify_contours(font, s.get('contours') or [], float(mode.split('=', 1)[1]))}))
        return
    apply_replaced(font, extras.get('replaced'))
    joined = add_cursive(font, extras.get('cursive'), as_dict(s.get('cursive')))
    ligatures = add_ligatures(font, lig_path, as_dict(s.get('ligatures')))
    alts = add_variants(font, extras.get('variants'), as_dict(s.get('variants')), joined)
    drawn_alts = apply_drawn(font, extras.get('drawn'))
    new_alts = {b: [n for n in v if n not in alts.get(b, [])] for b, v in drawn_alts.items() if b not in joined}
    new_alts = {b: v for b, v in new_alts.items() if v}
    if new_alts:
        compose_variants(font, new_alts, joined)
        for b, v in new_alts.items():
            alts[b] = sorted(set(alts.get(b, [])) | set(v))
    if mode == '--glyphs':
        print(json.dumps({'glyphs': glyph_list(font), 'width': default_width(font),
                          'guides': font_guides(font)}, ensure_ascii=False))
        return
    if mode and mode.startswith('--compose='):
        print(json.dumps(compose_contours(font, int(mode.split('=', 1)[1]))))
        return
    # Una letra con los ajustes y efectos ya aplicados (visor de la letra)
    fx_name = None
    if mode and mode.startswith('--glyphfx='):
        fx_name, mode = mode.split('=', 1)[1], None
        if fx_name not in font or not has_outline(font[fx_name]):
            print(json.dumps({'error': 'glyph'}))
            return
    if mode:
        import specimen
        name = mode.split('=', 1)[1]
        base, _, k = name.partition('.alt')
        if name not in font and not (k in ('1', '2') and base in font and has_outline(font[base])):
            print(json.dumps({'error': 'glyph'}))
            return
        # Una variante todavía sin dibujar se empieza desde su letra
        g = font[name] if name in font else font[base]
        print(json.dumps({'name': name, 'width': g.width, 'path': specimen.svg_path(g),
                          'bbox': list(g.boundingBox()), 'canvas': CANVAS, 'box': BOX,
                          'contours': glyph_contours(g)}))
        return
    apply_glyph_adjust(font, as_dict(s.get('glyphs')))
    chars = s.get('previewChars')
    chars = [c for c in chars[:300] if isinstance(c, str)] if isinstance(chars, list) else None
    if fx_name:
        u = base_unicode(font[fx_name])
        chars = [chr(u)] if u is not None and u >= 0 else chars
    auto_alts = auto_variants(font, as_dict(s.get('autoVariants')), joined, alts, set(chars) if chars else None)
    alts.update(auto_alts)
    # Efectos de la fuente, salvo en las letras con efectos propios, y luego los de cada una
    glyph_fx = {k: v for k, v in list(as_dict(s.get('glyphEffects')).items())[:300]
                if isinstance(k, str) and k in font and isinstance(v, dict)}
    effects = as_dict(s.get('effects'))
    apply_effects(font, effects, chars or None, skip=set(glyph_fx))
    try:
        outer = clamp(float(effects.get('slant', 0) or 0), -25, 25)
    except (TypeError, ValueError):
        outer = 0
    for name, fx in glyph_fx.items():
        apply_effects(font, fx, chars or None, names={name}, whole_font=False, outer_slant=outer)
    if fx_name:
        import specimen
        g = font[fx_name]
        print(json.dumps({'name': fx_name, 'width': g.width, 'path': specimen.svg_path(g)}))
        return
    drawn = [g for g in font.glyphs() if has_outline(g)]
    spaced = [g for g in drawn if g.glyphname not in joined]   # las enlazadas no se separan

    # 1. Anchos proporcionales
    auto = as_dict(s.get('autoSpacing'))
    if auto.get('enabled') and spaced:
        font.selection.none()
        for g in spaced:
            font.selection.select(('more',), g.glyphname)
        font.autoWidth(int(clamp(auto.get('separation', 90), 10, 400)))

    # 2. Espaciado general y por grupos (en el orden: grupo + general)
    tracking = clamp(s.get('tracking', 0), -300, 300)
    groups = as_dict(s.get('groups'))
    for g in spaced:
        shift(g, tracking + clamp(groups.get(group_of(g), 0), -300, 300))

    # 2b. Ajustes de cada letra: posición horizontal y márgenes
    apply_glyph_margins(font, as_dict(s.get('glyphs')))

    # 3. Espacio entre palabras
    if isinstance(s.get('spaceWidth'), (int, float)):
        width = int(clamp(s['spaceWidth'], 50, 1500))
        for code in (0x20, 0xA0):
            g = font[code] if code in font else font.createChar(code)
            g.width = width

    # 3b. Ligaduras sin plantilla, con las letras ya espaciadas
    ligatures = ligatures + add_pair_ligatures(font, as_list(s.get('pairLigatures')))

    # 4. Kerning: se rehace desde cero en una lookup propia
    for lookup in font.gpos_lookups:
        if font.getLookupInfo(lookup)[0] == 'gpos_pair':
            font.removeLookup(lookup)
    pairs = as_list(s.get('pairs'))
    group_kerning = as_list(s.get('groupKerning'))
    auto_k = as_dict(s.get('autoKerning'))
    if pairs or group_kerning or auto_k.get('enabled'):
        feature = (('kern', (('latn', ('dflt',)), ('DFLT', ('dflt',)))),)
        font.addLookup('ownfonts-kern', 'gpos_pair', None, feature)
        font.addLookupSubtable('ownfonts-kern', 'ownfonts-pairs')
        font.addLookupSubtable('ownfonts-kern', 'ownfonts-groups', 'ownfonts-pairs')
        font.addLookupSubtable('ownfonts-kern', 'ownfonts-auto', 'ownfonts-groups')

        done = set()
        with_alts = lambda g: [g] + [font[a] for a in alts.get(g.glyphname, [])]
        for p in pairs[:500]:
            left, right = glyph_for_char(font, p.get('left')), glyph_for_char(font, p.get('right'))
            value = int(clamp(p.get('value', 0)))
            if not (left and right and value):
                continue
            for lg in with_alts(left):            # el par vale también para sus variantes
                for rg in with_alts(right):
                    if (lg.glyphname, rg.glyphname) not in done:
                        lg.addPosSub('ownfonts-pairs', rg.glyphname, value)
                        done.add((lg.glyphname, rg.glyphname))

        by_group = {k: [g for g in drawn if group_of(g) == k] for k in GROUPS}
        for gk in group_kerning[:32]:
            value = int(clamp(gk.get('value', 0)))
            if not value or gk.get('left') not in GROUPS or gk.get('right') not in GROUPS:
                continue
            for left in by_group[gk['left']]:
                for right in by_group[gk['right']]:
                    if left.glyphname in joined and right.glyphname in joined:
                        continue
                    if (left.glyphname, right.glyphname) not in done:
                        left.addPosSub('ownfonts-groups', right.glyphname, value)
                        done.add((left.glyphname, right.glyphname))

        # Automático solo entre letras, números y signos latinos habituales:
        # con todos los glifos salen decenas de miles de pares y la fuente engorda
        # Las variantes automáticas no entran: se parecen a su letra y toman su
        # kerning (con ellas autoKern tardaba 5 veces más)
        auto_names = {a for v in auto_alts.values() for a in v}
        kernable = [g.glyphname for g in spaced if group_of(g) and (base_unicode(g) or 0x250) < 0x250
                    and g.glyphname not in auto_names]
        if auto_k.get('enabled') and kernable:
            font.autoKern('ownfonts-auto', int(clamp(auto_k.get('separation', 90), 10, 400)),
                          kernable, kernable, minKern=int(clamp(auto_k.get('minKern', 20), 0, 200)))
            if auto_alts:
                copy_auto_kerning(font, kernable, alts, auto_names)

    # 5. Ligaduras: función liga (activa por defecto en navegadores y programas);
    # las de 3 letras primero, para que ffi gane a ff
    if ligatures:
        feature = (('liga', (('latn', ('dflt',)), ('DFLT', ('dflt',)))),)
        font.addLookup('ownfonts-liga', 'gsub_ligature', None, feature)
        font.addLookupSubtable('ownfonts-liga', 'ownfonts-liga-long')
        font.addLookupSubtable('ownfonts-liga', 'ownfonts-liga-short', 'ownfonts-liga-long')
        for glyph, comps in ligatures:
            glyph.addPosSub('ownfonts-liga-long' if len(comps) > 2 else 'ownfonts-liga-short', tuple(comps))

    # 6. Variantes alternadas (después de liga: así f+i se unen antes de alternar)
    if alts:
        variants_feature(font, alts)

    # «Guardar como fuente nueva»: otro nombre de familia dentro de la fuente
    family = extras.get('family')
    if family:
        font.fontname = font.familyname = font.fullname = family
        drop = {'Family', 'SubFamily', 'Fullname', 'PostScriptName', 'UniqueID', 'Preferred Family', 'Preferred Styles', 'WWS Family'}
        font.sfnt_names = tuple(n for n in font.sfnt_names if n[1] not in drop)

    # Marca de origen (obligatoria según LICENSING.md): fabricante, código y sitio
    import ownfonts_mark
    ownfonts_mark.stamp(font)

    # La muestra va al final: deshace las referencias de los glifos que usa
    for fmt in sorted(set(formats.split(',')), key=lambda f: f == 'pdf'):
        if fmt not in ('ttf', 'otf', 'woff2', 'sfd', 'pdf'):
            continue
        if fmt == 'sfd':
            font.save(f'{out_base}.sfd')
        elif fmt == 'pdf':
            import specimen
            specimen.write(font, f'{out_base}.pdf', extras.get('title') or font.familyname)
        else:
            font.generate(f'{out_base}.{fmt}')
    print('ok')


if __name__ == '__main__':
    main()
