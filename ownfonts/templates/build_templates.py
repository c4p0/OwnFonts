#!/usr/bin/env python3
"""Genera las plantillas de OwnFonts a partir de una sola definición.

Para cada plantilla escribe:
  ownfonts/templates/<id>/template.json   manifiesto que usa el pipeline
  ownfonts/templates/<id>/pagina<N>.png    imagen de referencia para la alineación
  static/plantillas/<pdf>                  PDF para descargar e imprimir
y además data/plantillas.json, que usa Hugo para mostrar las opciones.

La plantilla "completa" es la original (3 páginas): no se redibuja, solo se
describe su contenido real celda a celda (sirven las ya impresas).

Uso (en un equipo con Pillow e ImageMagick):  python3 ownfonts/templates/build_templates.py
"""
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ORIGINAL_PAGES = [os.path.join(HERE, f'Plantilla_Ascii_new0{i}.png') for i in (1, 2, 3)]

# Geometría de la rejilla (igual que el recorte de OwnFonts-node.sh)
GRID_X, GRID_Y = 252, 300          # esquina superior izquierda
CELL_W, CELL_H = 287, 390          # 8 columnas x 10 filas
COLS, ROWS = 8, 10
CELLS = COLS * ROWS
LABEL_H = 58                       # franja con el carácter impreso
PDF_DENSITY = 385                  # 4500 px de alto ≈ alto de una hoja A4

# ---------------------------------------------------------------- contenido
UPPER = list('ABCDEFGHIJKLMN') + ['Ñ'] + list('OPQRSTUVWXYZ')
LOWER = list('abcdefghijklmn') + ['ñ'] + list('opqrstuvwxyz')
DIGITS = list('0123456789')
PUNCT = list('.,;:¿?¡!\'"-()')
ACCENTS = ['´', '¨']               # para componer á é í ó ú ü (y mayúsculas)
SYMBOLS_BASIC = list('@#$%&*/+=_<>[]') + ['€', '«', '»', '°']
SYMBOLS_EXTRA = (list('@#$%&*+=_<>[]{}|\\~^`') +
                 ['€', '£', '¢', '¥', '°', 'º', 'ª', '«', '»', '“', '”', '‘', '’', '…', '–', '—',
                  '·', '•', '§', '©', '®', '™', '¶', '±', '×', '÷', '¬', '¦', '¹', '²', '³',
                  '½', '¼', '¾', 'µ', 'Ç', 'ç', '¸', '‹', '›', '‚', '„', '†', '‡', '‰'])

# Japonés. Las variantes con ゛ ゜ (が, ぱ, ヴ…) y las pequeñas (ゃ, っ, ァ…) se
# crean solas a partir de la letra base (svg_to_fongorge.py)
HIRAGANA = list('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん')
KATAKANA = list('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン')
KANA_MARKS = ['゛', '゜']
JP_PUNCT = list('、。「」『』（）・ー〜！？')
# Kanji de 1.º y 2.º de primaria (学年別漢字配当表: 80 + 160)
KANJI_1 = list('一右雨円王音下火花貝学気九休玉金空月犬見五口校左三山子四糸字耳七車手十出女小上森人水正生青夕石赤'
               '千川先早草足村大男竹中虫町天田土二日入年白八百文木本名目立力林六')
KANJI_2 = list('引羽雲園遠何科夏家歌画回会海絵外角楽活間丸岩顔汽記帰弓牛魚京強教近兄形計元言原戸古午後語工公広交光考'
               '行高黄合谷国黒今才細作算止市矢姉思紙寺自時室社弱首秋週春書少場色食心新親図数西声星晴切雪船線前組走多太'
               '体台地池知茶昼長鳥朝直通弟店点電刀冬当東答頭同道読内南肉馬売買麦半番父風分聞米歩母方北毎妹万明鳴毛門夜'
               '野友用曜来里理話')
# Griego: las vocales con tonos (ά, Ά) y diéresis (ϊ) se componen solas
GREEK_UPPER = [chr(c) for c in range(0x391, 0x3AA) if c != 0x3A2]
GREEK_LOWER = [chr(c) for c in range(0x3B1, 0x3CA) if c != 0x3C2] + ['ς']
GREEK_PUNCT = list('.,;:!?()«»-\'·')
# Ruso: Ё ё (¨) y Й й (˘) se componen solas
CYR_UPPER = [chr(c) for c in range(0x410, 0x430) if c != 0x419]
CYR_LOWER = [chr(c) for c in range(0x430, 0x450) if c != 0x439]
CYR_PUNCT = list('.,!?«»')

# Chino: caracteres por frecuencia (Jun Da, Modern Chinese Character Frequency
# List, 2004: lingua.mtsu.edu/chinese-computing). El tradicional es esa misma
# lista pasada a tradicional con OpenCC (STCharacters + TWVariants): orden aproximado.
def _hanzi(name):
    with open(os.path.join(HERE, 'data', f'hanzi_{name}.txt'), encoding='utf-8') as f:
        return [l.strip() for l in f if l.strip()]
HANZI_S, HANZI_T = _hanzi('simplificado'), _hanzi('tradicional')
ZH_PUNCT_S = list('，。、；：？！“”‘’（）《》…—')
ZH_PUNCT_T = list('，。、；：？！「」『』（）《》…—')


def zh_pages(punct, hanzi, n_pages):
    """Página 1: puntuación, números y los primeros caracteres; el resto, 80 por página."""
    first = punct + DIGITS
    n = CELLS - len(first) + CELLS * (n_pages - 1)
    cells = first + hanzi[:n]
    return [cells[i:i + CELLS] for i in range(0, len(cells), CELLS)]

# Coreano: las 51 letras jamo (U+3131–U+3163); las 11.172 sílabas se componen
# con ellas (svg_to_fongorge.py). Además, las sílabas más frecuentes para
# dibujarlas a mano (data/hangul_silabas.txt: frecuencia en introducciones de
# Wikipedia en coreano, ver la cabecera del archivo).
JAMO = [chr(c) for c in range(0x3131, 0x3164)]
KO_PUNCT = list('.,?!()"\'-:;~')


def _hangul():
    with open(os.path.join(HERE, 'data', 'hangul_silabas.txt'), encoding='utf-8') as f:
        return [l.strip() for l in f if l.strip() and not l.startswith('#')]

# Etiquetas aclaratorias para celdas que se confunden
HINTS = {'˘': '˘ (й)', '·': '· άνω τελεία',
         '゛': '゛ (が)', '゜': '゜ (ぱ)', 'ー': 'ー (長音)', '〜': '〜 (波)',
         '´': '´ tilde', '¨': '¨ diéresis', '`': '` grave', '^': '^ circunflejo', '~': '~ virgulilla',
         '¸': '¸ cedilla', '˛': '˛ ogonek', '˙': '˙ punto', 'ˇ': 'ˇ carón', '˚': '˚ anillo', '˝': '˝ doble agudo', "'": "' apóstrofo", '-': '- guion', '_': '_ subrayado', '–': '– semiraya',
         '—': '— raya', '·': '· punto medio', '¦': '¦ barra rota', '¬': '¬ negación'}


def completa_cells():
    """Contenido real de la plantilla original: celda n -> carácter impreso."""
    page3_tail = ['\U0001F12F', 'α', 'β', 'γ', 'δ', 'Δ', 'ε', 'θ', 'λ', '√', '∫', '∞', 'ħ', 'ψ', '⇒', '↔', '≈']
    cells = []
    for n in range(33, 273):
        if n >= 256:
            cells.append(page3_tail[n - 256])
        elif n == 127 or n in (160, 173):          # celdas rayadas (no se dibujan)
            cells.append(None)
        elif 128 <= n <= 159:                      # la plantilla muestra Windows-1252
            try:
                cells.append(bytes([n]).decode('cp1252'))
            except UnicodeDecodeError:              # 129, 141, 143, 144, 157: rayadas
                cells.append(None)
        else:
            cells.append(chr(n))
    return [cells[i:i + CELLS] for i in range(0, len(cells), CELLS)]


def pad(cells):
    if len(cells) > CELLS:
        sys.exit(f'Demasiados caracteres en una página: {len(cells)} > {CELLS}')
    return cells + [None] * (CELLS - len(cells))


BASICA = UPPER + LOWER + DIGITS + PUNCT + ACCENTS + ['/']
# Diacríticos (segunda página de «Básica + diacríticos»): los acentos que faltan
# en la básica para componer ą ę ż ł… (polaco), ç ê î û ş (kurdo), è ë ï
# (neerlandés) y muchas más; las letras que no se componen, y comillas y rayas.
DIACRITICS = (['`', '^', '~', '¸', '˛', '˙', 'ˇ', '˘', '˚', '˝'] +
              ['Ł', 'ł', 'Ø', 'ø', 'Đ', 'đ', 'ß', 'Æ', 'æ', 'Œ', 'œ'] +
              ['„', '“', '”', '‚', '‘', '’', '«', '»', '‹', '›', '–', '—', '…'] +
              list('@#%&*+=_[]') + ['€'])
KANA_PAGES = [pad(HIRAGANA + KANA_MARKS + JP_PUNCT + DIGITS), pad(KATAKANA + ['々'])]
GREEK_PAGE = pad(GREEK_UPPER + GREEK_LOWER + ['´', '¨'] + DIGITS + GREEK_PUNCT)
CYR_PAGE = pad(CYR_UPPER + CYR_LOWER + ['¨', '˘'] + DIGITS + CYR_PUNCT)

# Ligaduras (plantilla complementaria para el editor): celdas dobles, 4 x 10.
# Se dibujan solo las que se quieran; las celdas en blanco se ignoran.
LIGATURES = ['fi', 'fl', 'ff', 'ffi', 'ffl', 'ft', 'fj', 'fb', 'fh', 'fk', 'ty', 'fy',
             'tt', 'th', 'tz', 'st', 'sp', 'ct', 'ch', 'ck', 'll', 'rr', 'ss', 'qu',
             'gg', 'gy', 'Th', 'Qu', 'ri', 'rn', 're', 'ra', 'on', 'an', 'en', 'in',
             'un', 'es', 'os', 'as']

# Cursiva enlazada: minúsculas con trazo de entrada y de salida a la altura de
# las marcas (la guía inferior); la letra se une por sus extremos izquierdo y derecho
CURSIVE = LOWER
BASELINE_Y = 293                   # guía inferior de cada celda (px desde su borde)

TEMPLATES = [
    {
        'id': 'mayusculas',
        'name': 'Mayúsculas',
        'summary': 'Rótulos y títulos',
        'description': 'Mayúsculas, números, puntuación y símbolos básicos. Al escribir en minúscula se usan las mayúsculas.',
        'pages': [pad(UPPER + DIGITS + PUNCT + ACCENTS + SYMBOLS_BASIC)],
        'lowercase_from_uppercase': True,
    },
    {
        'id': 'basica',
        'name': 'Básica',
        'summary': 'Uso diario',
        'description': 'Mayúsculas, minúsculas, números, ñ y la puntuación más común. Las vocales con tilde se crean solas.',
        'pages': [pad(BASICA)],
    },
    {
        'id': 'basica-simbolos',
        'name': 'Básica + símbolos',
        'summary': 'Textos con símbolos',
        'description': 'La básica más una página de símbolos: @ # € % &, comillas, rayas, ©, ® y más.',
        'pages': [pad(BASICA), pad(SYMBOLS_EXTRA)],
    },
    {
        'id': 'basica-diacriticos',
        'name': 'Básica + diacríticos',
        'summary': 'Polaco, kurdo, neerlandés…',
        'description': 'La básica más una página de acentos y letras especiales: ą ę ż ł (polaco), ç ê î û ş (kurdo), è ë ï (neerlandés) y muchas más se crean solas.',
        'pages': [pad(BASICA), pad(DIACRITICS)],
    },
    {
        'id': 'completa',
        'name': 'Completa',
        'summary': 'Máxima cobertura',
        'description': 'Todos los caracteres latinos, acentuados y símbolos, más algunas letras griegas y signos matemáticos.',
        'pages': completa_cells(),
        'original': True,
    },
    {
        'id': 'griego',
        'name': 'Griego',
        'group': 'griego',
        'summary': 'Alfabeto griego',
        'description': 'Mayúsculas, minúsculas (con ς final), números y puntuación griega. Las vocales con tonos (ά) y diéresis (ϊ) se crean solas.',
        'pages': [GREEK_PAGE],
    },
    {
        'id': 'griego-latino',
        'name': 'Griego + latino',
        'group': 'griego',
        'summary': 'Textos bilingües',
        'description': 'La griega más la básica latina: para escribir en griego y en idiomas con alfabeto latino.',
        'pages': [GREEK_PAGE, pad(BASICA)],
    },
    {
        'id': 'ruso',
        'name': 'Ruso',
        'group': 'ruso',
        'summary': 'Alfabeto cirílico',
        'description': 'Las 33 letras rusas en mayúscula y minúscula, números y puntuación básica. Ё y Й se crean solas.',
        'pages': [CYR_PAGE],
    },
    {
        'id': 'ruso-latino',
        'name': 'Ruso + latino',
        'group': 'ruso',
        'summary': 'Textos bilingües',
        'description': 'La rusa más la básica latina, que añade más signos de puntuación: dos puntos, guion, paréntesis…',
        'pages': [CYR_PAGE, pad(BASICA)],
    },
    *[{
        'id': f'zh-{v}-{n}',
        'name': f'{nombre} · {tam}',
        'group': 'chino',
        'label_face': face,
        'summary': f'{len(zh_pages(p, h, n)[0]) - 26 + 80 * (n - 1)} caracteres frecuentes',
        'description': f'Puntuación china, números y los {CELLS - 26 + CELLS * (n - 1)} caracteres {adj} más frecuentes.',
        'pages': zh_pages(p, h, n),
    } for v, nombre, adj, p, h, face in (('hans', 'Simplificado', 'simplificados', ZH_PUNCT_S, HANZI_S, 2),
                                         ('hant', 'Tradicional', 'tradicionales', ZH_PUNCT_T, HANZI_T, 3))
      for n, tam in ((1, 'básico'), (3, 'medio'), (5, 'amplio'))],
    {
        'id': 'ko-jamo',
        'name': 'Jamo',
        'group': 'coreano',
        'label_face': 1,
        'summary': 'Todas las sílabas',
        'description': 'Las 51 letras jamo, números y puntuación. Las 11.172 sílabas se componen solas (beta).',
        'pages': [pad(JAMO + DIGITS + KO_PUNCT)],
    },
    {
        'id': 'ko-silabas',
        'name': 'Jamo + 240 sílabas',
        'group': 'coreano',
        'label_face': 1,
        'summary': 'Más natural',
        'description': 'Las letras jamo más las 240 sílabas más frecuentes dibujadas a mano; el resto se compone solo.',
        'pages': [pad(JAMO + DIGITS + KO_PUNCT)] + [_hangul()[i:i + CELLS] for i in range(0, 3 * CELLS, CELLS)],
    },
    {
        'id': 'kana',
        'name': 'Kana',
        'group': 'japones',
        'summary': 'Hiragana y katakana',
        'description': 'Los 46 hiragana y los 46 katakana, con ゛ ゜, puntuación japonesa y números. Las variantes (が, ぱ, ゃ, っ…) se crean solas.',
        'pages': KANA_PAGES,
    },
    {
        'id': 'kana-kanji1',
        'name': 'Kana + kanji 1',
        'group': 'japones',
        'summary': 'Frases sencillas',
        'description': 'Kana más los 80 kanji de primer curso (一 二 人 日 山 水…).',
        'pages': KANA_PAGES + [pad(KANJI_1)],
    },
    {
        'id': 'kana-kanji2',
        'name': 'Kana + kanji 1 y 2',
        'group': 'japones',
        'summary': 'Máxima cobertura',
        'description': 'Kana más los 240 kanji de primer y segundo curso (80 + 160).',
        'pages': KANA_PAGES + [pad(KANJI_1), KANJI_2[:CELLS], KANJI_2[CELLS:]],
    },
    {
        'id': 'ligaduras',
        'name': 'Ligaduras',
        'kind': 'ligatures',          # no es una fuente: se añade a una ya generada
        'span': 2,                    # cada celda ocupa 2 columnas
        'pages': [LIGATURES],
    },
    {
        'id': 'cursiva',
        'name': 'Cursiva',
        'kind': 'cursive',            # minúsculas enlazadas para el editor
        'pages': [pad(CURSIVE)],
    },
    {
        # Otras versiones de cada letra: la fuente las alterna al escribir (calt)
        'id': 'variantes',
        'name': 'Variantes',
        'kind': 'variants',
        'pages': [LOWER + LOWER + [c for c in UPPER if c != 'Ñ']],
    },
]


# ---------------------------------------------------------------- dibujo
def cell_box(i, span=1):
    r, c = divmod(i, COLS // span)
    return GRID_X + c * span * CELL_W, GRID_Y + r * CELL_H


FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
# Dominio impreso en una segunda línea del pie (vacío = sin línea). Va debajo
# del pie, entre las marcas de esquina y fuera de la rejilla (no se vectoriza).
SITE_URL = os.environ.get('OWNFONTS_TEMPLATE_URL', '').strip()


def is_cjk(c):
    return 0x3000 <= ord(c) <= 0x9FFF or 0xAC00 <= ord(c) <= 0xD7AF or 0xFF00 <= ord(c) <= 0xFFEF


def number_page(img, p, n):
    """Número de página grande arriba, entre las marcas de esquina y fuera de la
    rejilla (no se vectoriza). Solo en plantillas de más de una página."""
    if n < 2:
        return img
    d = ImageDraw.Draw(img)
    d.text((img.width / 2, GRID_Y / 2), f'{p} / {n}', fill='black', font=ImageFont.truetype(FONT_BOLD, 120), anchor='mm')
    return img


def add_site_url(img):
    if SITE_URL:
        ImageDraw.Draw(img).text((img.width / 2, 4400), SITE_URL, fill=(60, 60, 60),
                                 font=ImageFont.truetype(FONT_BOLD, 40), anchor='mm')
    return img


def draw_page(base_page, cells, footer, span=1, kind='font', face=0):
    img = Image.open(base_page).convert('RGB')
    # Los bordes (marcas de esquina) vienen de la página original equivalente;
    # el interior de la rejilla, de la página 1 (sin celdas rayadas)
    grid = Image.open(ORIGINAL_PAGES[0]).convert('RGB')
    img.paste(grid.crop((0, GRID_Y + 2, img.width, GRID_Y + ROWS * CELL_H - 2)), (0, GRID_Y + 2))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 40)
    small = ImageFont.truetype(FONT, 30)
    cjk = ImageFont.truetype(FONT_CJK, 44, index=face)       # 0 JP, 1 KR, 2 SC, 3 TC
    cjk_small = ImageFont.truetype(FONT_CJK, 30, index=face)
    cell_w = CELL_W * span
    for i, ch in enumerate(cells):
        x, y = cell_box(i, span)
        # Celdas dobles: la línea vertical interior se tapa con un trozo de la
        # misma celda (así las guías horizontales siguen continuas)
        for k in range(1, span):
            patch = img.crop((x + 20, y + 3, x + 30, y + CELL_H - 3))
            img.paste(patch, (x + k * CELL_W - 4, y + 3))
        d.rectangle([x + 4, y + 4, x + cell_w - 4, y + LABEL_H - 2], fill='white')
        if ch is None:
            # Celda sin uso: rayado para que no se dibuje en ella
            w, h = cell_w - 6, CELL_H - LABEL_H - 6
            hatch = Image.new('RGB', (w, h), 'white')
            hd = ImageDraw.Draw(hatch)
            for k in range(-h, w, 36):
                hd.line([(k, h), (k + h, 0)], fill=(150, 150, 150), width=3)
            img.paste(hatch, (x + 3, y + LABEL_H + 3))
            continue
        if kind == 'cursive':
            # Marcas de entrada y salida del trazo, en la línea base y fuera de
            # la zona que se vectoriza (10 px junto a cada borde)
            by = y + BASELINE_Y
            d.polygon([(x + 2, by - 24), (x + 7, by), (x + 2, by + 24)], fill='black')
            d.polygon([(x + cell_w - 1, by - 24), (x + cell_w - 6, by), (x + cell_w - 1, by + 24)], fill='black')
        label = HINTS.get(ch, ch)
        if any(is_cjk(c) for c in label):
            f = cjk if len(label) == 1 else cjk_small
        else:
            f = font if len(label) == 1 or span > 1 else small
        d.text((x + cell_w / 2, y + LABEL_H / 2 + 1), label, fill='black', font=f, anchor='mm')
    d.text((img.width / 2, 4330), footer, fill=(60, 60, 60), font=ImageFont.truetype(FONT, 46), anchor='mm')
    return add_site_url(img)


def _english_template_names():
    """Lee los nombres en inglés de las plantillas desde data/ui/en.yaml."""
    en_yaml = os.path.join(REPO, 'data', 'ui', 'en.yaml')
    names = {}
    in_tpl = False
    cur_id = None
    with open(en_yaml, encoding='utf-8') as f:
        for raw in f:
            line = raw.rstrip('\r\n')
            m_top = re.match(r'^(lig_title|cur_title|var_title):\s*"([^"]+)"', line)
            if m_top:
                key_map = {'lig_title': 'ligaduras', 'cur_title': 'cursiva', 'var_title': 'variantes'}
                names[key_map[m_top.group(1)]] = m_top.group(2)
            if line == 'tpl:':
                in_tpl = True
                cur_id = None
                continue
            if in_tpl:
                if line and not line.startswith(' ') and not line.startswith('#'):
                    in_tpl = False
                    cur_id = None
                    continue
                m_id = re.match(r'^  ([A-Za-z0-9_-]+):\s*$', line)
                if m_id:
                    cur_id = m_id.group(1)
                    continue
                m_name = re.match(r'^    name:\s*"([^"]+)"', line)
                if m_name and cur_id:
                    names[cur_id] = m_name.group(1)
    return names


def build():
    en_names = _english_template_names()
    data = []
    for t in TEMPLATES:
        tdir = os.path.join(HERE, t['id'])
        os.makedirs(tdir, exist_ok=True)
        refs = []
        if t.get('original'):
            # Páginas originales (las que ya se imprimieron), solo con el número
            pngs = []
            for p, src in enumerate(ORIGINAL_PAGES, 1):
                out = os.path.join(tdir, f'pagina{p}.png')
                number_page(add_site_url(Image.open(src).convert('RGB')), p, len(ORIGINAL_PAGES)).convert('L').save(out, optimize=True)
                pngs.append(out)
                refs.append(os.path.basename(out))
            pdf = 'Plantilla.pdf'
            subprocess.run(['convert', *pngs, '-units', 'PixelsPerInch', '-density', str(PDF_DENSITY),
                            '-compress', 'zip', os.path.join(REPO, 'static', 'plantillas', pdf)], check=True)
        else:
            pngs = []
            n = len(t['pages'])
            for p, cells in enumerate(t['pages'], 1):
                footer = {
                    'ligatures': 'OwnFonts · Ligaduras · dibuja solo las que quieras y deja el resto en blanco',
                    'cursive': 'OwnFonts · Cursiva · empieza y acaba cada letra con un trazo a la altura de las marcas',
                    'variants': 'OwnFonts · Variantes · dibuja cada letra un poco distinta: se alternan al escribir',
                }.get(t.get('kind'), f'OwnFonts · Plantilla {t["name"]} · página {p} de {n}')
                img = number_page(draw_page(ORIGINAL_PAGES[min(p, 3) - 1], cells, footer, t.get('span', 1), t.get('kind', 'font'),
                                            t.get('label_face', 0)), p, n)
                out = os.path.join(tdir, f'pagina{p}.png')
                img.convert('L').save(out, optimize=True)
                pngs.append(out)
                refs.append(os.path.basename(out))
            pdf = f'Plantilla-{t["id"]}.pdf'
            subprocess.run(['convert', *pngs, '-units', 'PixelsPerInch', '-density', str(PDF_DENSITY),
                            '-compress', 'zip', os.path.join(REPO, 'static', 'plantillas', pdf)], check=True)

        # Miniatura de la página 1 para la web
        first = os.path.join(tdir, refs[0])
        preview = f'Plantilla-{t["id"]}.png'
        Image.open(first).convert('L').resize((360, 579), Image.LANCZOS).save(
            os.path.join(REPO, 'static', 'plantillas', preview), optimize=True)

        drawn = [c for page in t['pages'] for c in page if c is not None]
        manifest = {
            'id': t['id'],
            'name': t['name'],
            'name_en': en_names[t['id']],
            'pdf': pdf,
            'lowercase_from_uppercase': t.get('lowercase_from_uppercase', False),
            'kind': t.get('kind', 'font'),
            'span': t.get('span', 1),
            'pages': [{'reference': ref, 'cells': cells} for ref, cells in zip(refs, t['pages'])],
        }
        with open(os.path.join(tdir, 'template.json'), 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False, indent=1)
            f.write('\n')
        if t.get('kind') in ('ligatures', 'cursive', 'variants'):   # se ofrecen en el editor, no en la lista
            print(f'{t["id"]}: {len(drawn)} glifos, {pdf}')
            continue
        data.append({'id': t['id'], 'name': t['name'], 'summary': t['summary'],
                     'description': t['description'], 'pages': len(t['pages']), 'group': t.get('group', 'latino'),
                     'characters': len(drawn), 'pdf': f'/plantillas/{pdf}',
                     'preview': f'/plantillas/{preview}'})
        print(f'{t["id"]}: {len(t["pages"])} pág., {len(drawn)} caracteres, {pdf}')

    # Orden de las secciones de la web (data/grupos_plantillas.json)
    groups = list(dict.fromkeys(d['group'] for d in data))
    with open(os.path.join(REPO, 'data', 'grupos_plantillas.json'), 'w', encoding='utf-8') as f:
        json.dump(groups, f, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(REPO, 'data', 'plantillas.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    build()
