#!/usr/bin/env python3

import cv2
import numpy as np
import argparse
import hashlib
import os
import sys
import tempfile

# Caché de lo que se calcula de cada imagen de referencia (puntos SIFT y franjas
# de etiqueta). Es lo mismo en cada trabajo: calcularlo una vez ahorra ~2 s de
# SIFT por página y, al comprobar la plantilla, leer y difuminar ~50 referencias
# completas. Se rehace sola si la referencia cambia (clave: ruta, tamaño, mtime).
CACHE_VERSION = 1
CACHE_DIR = os.environ.get('OWNFONTS_ALIGN_CACHE', '/var/cache/ownfonts-build/align')


def detect_and_match_features(img1, img2):
    """Detecta características y encuentra coincidencias entre dos imágenes."""
    detector = cv2.SIFT_create()
    keypoints1, descriptors1 = detector.detectAndCompute(img1, None)
    keypoints2, descriptors2 = detector.detectAndCompute(img2, None)
    matcher = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
    matches = matcher.match(descriptors1, descriptors2)
    matches = sorted(matches, key=lambda x: x.distance)
    return keypoints1, keypoints2, matches


def compute_homography(img1, img2):
    """Calcula la homografía entre dos imágenes."""
    keypoints1, keypoints2, matches = detect_and_match_features(img1, img2)
    if len(matches) < 4:
        sys.stderr.write("Error: No se encontraron suficientes coincidencias para calcular la homografía.\n")
        return None
    src_pts = np.float32([keypoints1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([keypoints2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    return H, mask


def align_images(img1, img2):
    """Alinea img1 con img2 usando homografía."""
    H, mask = compute_homography(img1, img2)
    if H is None:
        sys.stderr.write("Error: No se pudo calcular la homografía.\n")
        return None
    height, width = img2.shape[:2]
    aligned_img = cv2.warpPerspective(img1, H, (width, height))
    return aligned_img


def image_features(img):
    """Puntos (N×2) y descriptores SIFT de una imagen."""
    keypoints, descriptors = cv2.SIFT_create().detectAndCompute(img, None)
    pts = np.float32([k.pt for k in keypoints]).reshape(-1, 2)
    return pts, descriptors


def homography_from_features(feat1, feat2):
    """Igual que compute_homography, pero con los puntos ya calculados."""
    pts1, desc1 = feat1
    pts2, desc2 = feat2
    if desc1 is None or desc2 is None:
        return None
    matches = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True).match(desc1, desc2)
    matches = sorted(matches, key=lambda x: x.distance)
    if len(matches) < 4:
        return None
    src_pts = pts1[[m.queryIdx for m in matches]].reshape(-1, 1, 2)
    dst_pts = pts2[[m.trainIdx for m in matches]].reshape(-1, 1, 2)
    H, _ = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    return H


# Modo foto (--photo). La idea de comparar cada píxel con el fondo de su zona
# viene de draw-your-font, src/capture.js
# (https://github.com/danilo-znamerovszkij/draw-your-font), licencia MIT,
# Copyright (c) Danilo Znamerovszkij.
#
# Un escáner ilumina la página por igual y basta el umbral fijo; en una foto
# hecha con el móvil hay sombras y degradados, y el umbral fijo convierte las
# zonas oscuras en manchas y borra el trazo en las claras. Se estima el papel
# de cada zona (el máximo local, que ignora la tinta aunque el trazo sea
# grueso), se divide la imagen por él para dejar el papel blanco en toda la
# página, y luego se aplica el mismo umbral que a un escaneo: las guías grises
# de la plantilla quedan fuera igual que ahora.
PHOTO_THRESHOLD = 120
PHOTO_BG_STEP = 8     # el fondo se calcula a 1/8 de resolución
PHOTO_BG_SIZE = 41    # ventana del máximo, a 1/8: ~330 px a tamaño completo (una celda),
                      # para que los trazos gruesos no oscurezcan el fondo


def photo_binarize(gray):
    """Escala de grises -> imagen binaria (0 = tinta, 255 = papel), como el
    umbral fijo, pero tolerante a sombras e iluminación desigual."""
    g = cv2.medianBlur(gray, 3)   # quita el ruido JPEG del borde del trazo
    h, w = g.shape
    small = cv2.resize(g, (max(1, w // PHOTO_BG_STEP), max(1, h // PHOTO_BG_STEP)),
                       interpolation=cv2.INTER_AREA)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (PHOTO_BG_SIZE, PHOTO_BG_SIZE))
    small = cv2.GaussianBlur(cv2.dilate(small, kernel), (0, 0), 3)
    bg = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    flat = g.astype(np.float32) * 255.0 / np.maximum(bg, 1.0)
    ink = (flat < PHOTO_THRESHOLD).astype(np.uint8)
    # Cierre con cruz 3x3: tapa los poros de 1 px que deja el umbral en el
    # borde del trazo (potrace los convertiría en contornos sueltos)
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)))
    return np.where(ink > 0, 0, 255).astype(np.uint8)


def save_as_pbm(image, output_path):
    """Guarda una imagen binaria como PBM."""
    height, width = image.shape
    with open(output_path, 'wb') as f:
        header = f"P4\n{width} {height}\n".encode('ascii')
        f.write(header)
        packed_bits = np.packbits(np.where(image > 0, 0, 1), axis=1)
        f.write(packed_bits.tobytes())


def save_tiles(image, prefix, span):
    """Recorta la rejilla en celdas PBM <prefix><i>.pbm, igual que
    `convert -shave 252x300 -crop WxH +repage -crop (W-20)x324+10+62 +repage`
    pero sin copiar la página entera por cada celda (ImageMagick tardaba ~7 s)."""
    tile_w = CELL_W * span
    cols = (image.shape[1] - 2 * GRID_X) // tile_w
    rows = (image.shape[0] - 2 * GRID_Y) // CELL_H
    for r in range(rows):
        for c in range(cols):
            y = GRID_Y + r * CELL_H + 62
            x = GRID_X + c * tile_w + 10
            save_as_pbm(image[y:y + 324, x:x + tile_w - 20], f"{prefix}{r * cols + c}.pbm")

# Geometría de la rejilla de las plantillas (ver OwnFonts-node.sh)
GRID_X, GRID_Y, CELL_W, CELL_H, LABEL_H, COLS, CELLS = 252, 300, 287, 390, 58, 8, 80
MIN_LABEL_SCORE = 0.4
# Margen alrededor de cada franja: el desenfoque (sigma 3, núcleo 25) solo mira
# 12 px a cada lado, así que difuminar la franja con este margen da lo mismo que
# difuminar la página entera.
STRIP_MARGIN = 16


def _strip_box(i):
    y0 = GRID_Y + (i // COLS) * CELL_H
    x0 = GRID_X + (i % COLS) * CELL_W
    return y0 + 6, y0 + LABEL_H - 4, x0 + 8, x0 + CELL_W - 8


def label_strips(gray):
    """Franjas impresas de las celdas (con margen), sin difuminar, para
    label_score: (CELLS, alto + 2·margen, ancho + 2·margen) uint8."""
    m = STRIP_MARGIN
    h, w = gray.shape[:2]
    padded = cv2.copyMakeBorder(gray, m, m, m, m, cv2.BORDER_REFLECT_101) \
        if any(y0 < m or x0 < m or y1 + m > h or x1 + m > w
               for y0, y1, x0, x1 in map(_strip_box, range(CELLS))) else None
    out = []
    for i in range(CELLS):
        y0, y1, x0, x1 = _strip_box(i)
        if padded is not None:
            out.append(padded[y0:y1 + 2 * m, x0:x1 + 2 * m])
        else:
            out.append(gray[y0 - m:y1 + m, x0 - m:x1 + m])
    return np.stack(out)


def _blur_strips(strips):
    m = STRIP_MARGIN
    return [cv2.GaussianBlur(s.astype(np.float32), (0, 0), 3)[m:-m, m:-m] for s in strips]


def label_score_strips(aligned_strips, ref_strips):
    """label_score sobre franjas ya recortadas (ver label_strips)."""
    a_all = _blur_strips(aligned_strips)
    r_all = _blur_strips(ref_strips)
    vals = []
    for rc, ac in zip(r_all, a_all):
        # Cuenta si alguna de las dos tiene etiqueta impresa: así una página con
        # más celdas que otra (variantes frente a cursiva) no empata con ella
        if rc.std() < 8 and ac.std() < 8:
            continue
        rc = rc - rc.mean()
        ac = ac - ac.mean()
        vals.append(float((rc * ac).sum() / (np.sqrt((rc * rc).sum() * (ac * ac).sum()) + 1e-6)))
    return float(np.mean(vals)) if vals else 0.0


def label_score(aligned_gray, ref_gray):
    """Parecido (correlación normalizada media, -1..1) entre la franja impresa
    de cada celda (el carácter que hay que dibujar) de la imagen alineada y de
    una referencia. Todas las plantillas comparten la geometría, así que una
    imagen alineada se puede comparar con cualquier referencia."""
    return label_score_strips(label_strips(aligned_gray), label_strips(ref_gray))


class RefCache:
    """Datos de las referencias, en memoria y en CACHE_DIR."""

    def __init__(self, cache_dir=CACHE_DIR):
        self.dir = cache_dir
        self.mem = {}

    def _path(self, ref, kind):
        st = os.stat(ref)
        key = f"{CACHE_VERSION}|{os.path.abspath(ref)}|{st.st_size}|{st.st_mtime_ns}"
        return os.path.join(self.dir, f"{kind}-{hashlib.sha1(key.encode()).hexdigest()}.npz")

    def _load(self, ref, kind, build):
        if (ref, kind) in self.mem:
            return self.mem[(ref, kind)]
        path = None
        try:
            path = self._path(ref, kind)
            with np.load(path) as z:
                data = {k: z[k] for k in z.files}
        except Exception:
            data = build()
            if path:
                self._save(path, data)
        self.mem[(ref, kind)] = data
        return data

    def _save(self, path, data):
        # Escritura atómica: otro trabajo puede estar leyendo la misma caché
        try:
            os.makedirs(self.dir, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=self.dir, suffix='.tmp')
            with os.fdopen(fd, 'wb') as f:
                np.savez_compressed(f, **data)
            os.replace(tmp, path)
        except Exception as e:
            sys.stderr.write(f"Aviso: no se pudo guardar la caché ({e})\n")

    def features(self, ref):
        def build():
            pts, desc = image_features(cv2.imread(ref, cv2.IMREAD_COLOR))
            return {'pts': pts, 'desc': desc if desc is not None else np.zeros((0, 128), np.float32)}
        d = self._load(ref, 'sift', build)
        return d['pts'], d['desc']

    def strips(self, ref):
        def build():
            g = cv2.imread(ref, cv2.IMREAD_GRAYSCALE)
            return {'strips': label_strips(g), 'shape': np.array(g.shape)}
        return self._load(ref, 'label', build)

    def shape(self, ref):
        return tuple(int(v) for v in self.strips(ref)['shape'])


def list_candidates(templates_dir):
    import glob
    import json
    candidates = []
    manifests = []
    for mf in glob.glob(os.path.join(templates_dir, '*', 'template.json')):
        with open(mf, encoding='utf-8') as f:
            manifests.append((mf, json.load(f)))
    # Con contenido repetido, que gane la plantilla más corta en la pista
    manifests.sort(key=lambda x: (len(x[1]['pages']), x[1]['id']))
    for mf, m in manifests:
        for n, pg in enumerate(m['pages'], 1):
            ref = os.path.join(os.path.dirname(mf), pg['reference'])
            candidates.append((m['id'], m.get('name', m['id']), n, ref, pg['cells']))
    return candidates


def check_template(aligned_gray, templates_dir, template_id, page, input_img=None,
                   cache=None, input_feat=None):
    """Comprueba que la imagen sea la página <page> de <template_id>: debe
    parecerse a su referencia más que a cualquier otra página de cualquier
    plantilla con contenido distinto. Devuelve (ok, puntuación, mejor_otra)."""
    cache = cache or RefCache()
    candidates = list_candidates(templates_dir)
    expected = next((c for c in candidates if c[0] == template_id and c[2] == page), None)
    if expected is None:
        raise ValueError(f"La plantilla {template_id} no tiene página {page}")
    aligned_strips = label_strips(aligned_gray)
    scores = {}

    def score(ref):
        if ref not in scores:
            scores[ref] = label_score_strips(aligned_strips, cache.strips(ref)['strips'])
        return scores[ref]

    own = score(expected[3])
    others = [c for c in candidates if c[4] != expected[4]]   # mismo contenido (p. ej. página 1 compartida): no cuenta
    best_other = None
    for c in others:
        sc = score(c[3])
        if best_other is None or sc > best_other[0]:
            best_other = (sc, c[1], c[2])
    sys.stderr.write(f"LABEL_SCORE={own:.3f} mejor_otra={best_other}\n")
    ok = own >= MIN_LABEL_SCORE and (best_other is None or own >= best_other[0])
    if not ok and input_img is not None:
        # Alineada con la referencia equivocada la imagen queda descuadrada (cada
        # página tiene sus marcas de esquina) y las puntuaciones no sirven para
        # saber qué página es: se vuelve a alinear con cada una de las demás.
        # Los puntos SIFT de la entrada se calculan una sola vez.
        if input_feat is None:
            input_feat = image_features(input_img)
        best_other = None
        for c in others:
            try:
                H = homography_from_features(input_feat, cache.features(c[3]))
                if H is None:
                    continue
                h, w = cache.shape(c[3])
                realigned = cv2.warpPerspective(input_img, H, (w, h))
                sc = label_score_strips(label_strips(cv2.cvtColor(realigned, cv2.COLOR_BGR2GRAY)),
                                        cache.strips(c[3])['strips'])
            except Exception:
                continue
            if best_other is None or sc > best_other[0]:
                best_other = (sc, c[1], c[2])
        sys.stderr.write(f"Realineada: mejor_otra={best_other}\n")
        # Solo se sugiere otra página si de verdad coincide con ella
        if best_other and best_other[0] < MIN_LABEL_SCORE:
            best_other = None
    return ok, own, best_other


def warm_cache(templates_dir):
    """Precalcula la caché de todas las referencias (tras cambiar plantillas)."""
    from concurrent.futures import ProcessPoolExecutor
    refs = sorted({c[3] for c in list_candidates(templates_dir)})
    with ProcessPoolExecutor() as ex:
        list(ex.map(_warm_one, refs))
    sys.stderr.write(f"Caché lista: {len(refs)} referencias en {CACHE_DIR}\n")


def _warm_one(ref):
    c = RefCache()
    c.strips(ref)
    c.features(ref)


def main():
    parser = argparse.ArgumentParser(description="Alinea imágenes usando detección de características.")
    parser.add_argument("-i", "--input", help="Ruta de la imagen de entrada")
    parser.add_argument("-r", "--reference", help="Ruta de la imagen de referencia")
    parser.add_argument("-o", "--output", help="Directorio de salida")
    parser.add_argument("--check-template", nargs=3, metavar=("TEMPLATES_DIR", "ID", "PAGE"),
                        help="Rechaza la imagen si no es esa página de esa plantilla")
    parser.add_argument("--tiles", nargs=2, metavar=("PREFIJO", "SPAN"),
                        help="Además, guarda cada celda de la rejilla como <PREFIJO><n>.pbm")
    parser.add_argument("--warm-cache", metavar="TEMPLATES_DIR",
                        help="Solo precalcula la caché de las referencias de las plantillas")
    parser.add_argument("--photo", action="store_true",
                        help="La entrada es una foto (no un escaneo): umbral adaptativo")
    args = parser.parse_args()

    if args.warm_cache:
        warm_cache(args.warm_cache)
        return
    if not (args.input and args.reference and args.output):
        parser.error("-i, -r y -o son obligatorios")

    sys.stderr.write("=== Procesamiento iniciado ===\n")

    try:
        # Cargar imagen de entrada; de la referencia basta lo que hay en caché
        input_img = cv2.imread(args.input, cv2.IMREAD_COLOR)
        if input_img is None or not os.path.isfile(args.reference):
            raise ValueError("Error al cargar las imágenes.")
        cache = RefCache()

        # Alinear imágenes
        input_feat = image_features(input_img)
        H = homography_from_features(input_feat, cache.features(args.reference))
        aligned_img = None
        if H is not None:
            height, width = cache.shape(args.reference)
            aligned_img = cv2.warpPerspective(input_img, H, (width, height))
        else:
            sys.stderr.write("Error: No se pudo calcular la homografía.\n")
        if aligned_img is not None:
            # Convertir a escala de grises y binarizar
            gray_img = cv2.cvtColor(aligned_img, cv2.COLOR_BGR2GRAY)
            if args.photo:
                binary_img = photo_binarize(gray_img)
            else:
                _, binary_img = cv2.threshold(gray_img, 120, 255, cv2.THRESH_BINARY)

            if args.check_template:
                tdir, tid, page = args.check_template
                ok, own, other = check_template(gray_img, tdir, tid, int(page), input_img,
                                                cache=cache, input_feat=input_feat)
                if not ok:
                    hint = f"|{other[1]}|{other[2]}" if other and other[0] > own else ""
                    sys.stderr.write(f"PLANTILLA_NO_COINCIDE{hint}\n")
                    sys.exit(3)

            # Generar nombre de archivo de salida
            input_basename = os.path.basename(args.input)
            output_filename = f"resultado_{os.path.splitext(input_basename)[0]}.pbm"
            output_path = os.path.join(args.output, output_filename)

            # Crear directorio de salida si no existe
            os.makedirs(args.output, exist_ok=True)

            # Guardar como PBM
            save_as_pbm(binary_img, output_path)
            if args.tiles:
                save_tiles(binary_img, args.tiles[0], int(args.tiles[1]))
            sys.stderr.write(f"✔ Resultado guardado en {output_path} (PBM)\n")
        else:
            sys.stderr.write("✖ Error en el alineamiento\n")
            sys.exit(1)

    except Exception as e:
        sys.stderr.write(f"Error inesperado: {str(e)}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
