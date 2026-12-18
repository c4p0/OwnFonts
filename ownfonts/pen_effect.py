"""Efecto pluma: grosor del trazo según la posición (extremos) o la dirección.

Estilos: pincel (puntas afiladas), ancha (pluma de punta ancha: fino cuando el
trazo va paralelo al filo, con el ángulo dado), fina (pluma de punta fina:
horizontales finas y puntas afiladas), gota (la tinta se acumula en los
extremos) y pincel_ancha (pincel + punta ancha). amount: 0-100.

La letra se pasa a imagen, se saca su eje (esqueleto) y el radio del trazo en
cada punto del eje (transformada de distancia); se vuelve a pintar como unión de
círculos con el radio cambiado según el estilo y se vectoriza con potrace.
"""
import math, os, subprocess, tempfile
import numpy as np
import cv2

STYLES = ('pincel', 'ancha', 'fina', 'gota', 'pincel_ancha')
RES = 512           # px del lado del cuadro (cuadrado) en el que se dibuja la letra


def _flatten(pts, steps=12):
    """Contorno cúbico [[x, y, on]] -> polilínea."""
    out, n, i = [], len(pts), 0
    while i < n:
        p = pts[i]
        if i + 1 < n and not pts[i + 1][2]:
            c1, c2, q = pts[i + 1], pts[i + 2], pts[(i + 3) % n]
            for k in range(steps):
                t = k / steps; u = 1 - t
                out.append((u**3*p[0] + 3*u*u*t*c1[0] + 3*u*t*t*c2[0] + t**3*q[0],
                            u**3*p[1] + 3*u*u*t*c1[1] + 3*u*t*t*c2[1] + t**3*q[1]))
            i += 3
        else:
            out.append((p[0], p[1])); i += 1
    return out


def _rasterize(contours, to_px):
    """Relleno con la regla de devanado no nulo (como las fuentes)."""
    acc = np.zeros((RES, RES), np.int16)
    for pts in contours:
        poly = _flatten(pts)
        if len(poly) < 3:
            continue
        a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
        m = np.zeros((RES, RES), np.uint8)
        arr = np.array([to_px(x, y) for x, y in poly], np.float64)
        cv2.fillPoly(m, [np.round(arr * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
        acc += np.int16(1 if a > 0 else -1) * m
    return (acc != 0).astype(np.uint8)


N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _skeleton_graph(skel):
    ys, xs = np.nonzero(skel)
    idx = {(y, x): i for i, (y, x) in enumerate(zip(ys, xs))}
    nb = [[idx[(y + dy, x + dx)] for dy, dx in N8 if (y + dy, x + dx) in idx] for y, x in zip(ys, xs)]
    return ys, xs, nb


def _prune(ys, xs, nb, D, keep):
    """Quita las ramitas cortas que el adelgazado deja en las esquinas
    (si no, la letra se afinaría en cada esquina como si fuera un extremo)."""
    for e in [i for i in range(len(nb)) if len(nb[i]) == 1]:
        path, prev, cur = [e], -1, e
        while True:
            nxt = [j for j in nb[cur] if j != prev and keep[j]]
            if len(nxt) != 1 or len(nb[nxt[0]]) > 2:
                junction = nxt[0] if len(nxt) == 1 else None
                break
            prev, cur = cur, nxt[0]; path.append(cur)
            if len(path) > 400:
                junction = None; break
        if junction is not None and len(path) < 1.6 * D[ys[junction], xs[junction]]:
            for p in path:
                keep[p] = False
    return keep


def _end_distance(nb, keep, pts):
    """Distancia (px, por el eje) de cada punto al extremo más cercano."""
    import heapq
    n = len(nb); dist = [math.inf] * n; h = []
    for i in range(n):
        if keep[i] and sum(1 for j in nb[i] if keep[j]) == 1:
            dist[i] = 0.0; h.append((0.0, i))
    heapq.heapify(h)
    while h:
        d, i = heapq.heappop(h)
        if d > dist[i]:
            continue
        for j in nb[i]:
            if not keep[j]:
                continue
            nd = d + math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
            if nd < dist[j]:
                dist[j] = nd; heapq.heappush(h, (nd, j))
    return dist


def _directions(pts, keep, r=5):
    """Dirección del trazo en cada punto del eje (ángulo en radianes, eje y hacia arriba)."""
    from scipy.spatial import cKDTree
    P = np.array(pts, float); tree = cKDTree(P)
    ang = np.zeros(len(P))
    for i, near in enumerate(tree.query_ball_point(P, r)):
        Q = P[[j for j in near if keep[j]]]
        if len(Q) < 3:
            continue
        Q = Q - Q.mean(0)
        w, v = np.linalg.eigh(Q.T @ Q)
        dx, dy = v[:, 1]
        ang[i] = math.atan2(-dy, dx)    # filas hacia abajo -> y hacia arriba
    return ang


def _components(nb, keep):
    comp = np.full(len(nb), -1); n = 0
    for s in range(len(nb)):
        if not keep[s] or comp[s] >= 0:
            continue
        stack = [s]; comp[s] = n
        while stack:
            i = stack.pop()
            for j in nb[i]:
                if keep[j] and comp[j] < 0:
                    comp[j] = n; stack.append(j)
        n += 1
    return comp


def _smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def pen_layer(contours, upm, style, amount, nib_angle=35, quadratic=False):
    """Capa (fontforge.layer, cúbica) de la letra con el efecto; None si no se puede."""
    if not contours:
        return None
    a = max(0.0, min(1.0, amount / 100))
    k = RES / (1.6 * upm)                 # px por unidad (cabe un cuadro de 1,6 em)
    allp = [p for c in contours for p in c]
    cx = (min(p[0] for p in allp) + max(p[0] for p in allp)) / 2
    cy = (min(p[1] for p in allp) + max(p[1] for p in allp)) / 2
    to_px = lambda x, y: ((x - cx) * k + RES / 2, RES / 2 - (y - cy) * k)
    mask = _rasterize(contours, to_px)
    if mask.sum() < 20:
        return None
    D = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    skel = cv2.ximgproc.thinning(mask * 255, thinningType=cv2.ximgproc.THINNING_GUOHALL) > 0
    ys, xs, nb = _skeleton_graph(skel)
    if len(ys) < 3:
        return None
    pts = list(zip(xs.tolist(), ys.tolist()))
    keep = _prune(ys, xs, nb, D, [True] * len(ys))
    R = D[ys, xs].astype(float)
    Rm = float(np.median(R[np.array(keep)])) if any(keep) else float(R.mean())
    f = np.ones(len(ys))
    end = np.array(_end_distance(nb, keep, pts))
    # Puntos y trazos muy cortos (el punto de la i, tildes pequeñas) quedan como están
    comp = _components(nb, keep)
    sizes = np.bincount(comp[comp >= 0]) if (comp >= 0).any() else np.array([])
    short = np.array([c >= 0 and sizes[c] < 3 * Rm for c in comp])
    end[short] = np.inf
    L = (2 + 8 * a) * Rm                  # largo del afinado
    taper = 0.12 + 0.88 * _smoothstep(end / L)          # 0,12 en la punta -> 1
    if style in ('pincel', 'fina', 'pincel_ancha'):
        f *= 1 - (1 - taper) * min(1, 0.4 + a)
    if style in ('ancha', 'fina', 'pincel_ancha'):
        ang = _directions(pts, keep, r=max(4, 1.5 * Rm))
        ang[short] = math.radians(90 if style == 'fina' else nib_angle + 90)
        nib = math.radians(0 if style == 'fina' else nib_angle)
        # Trazo paralelo al filo de la pluma -> fino; perpendicular -> grueso
        contrast = 0.85 * (0.3 + 0.7 * a)
        f *= 1 - contrast * np.cos(ang - nib) ** 2
    grow = style == 'gota'
    if grow:
        f *= 1 + (0.15 + 0.55 * a) * (1 - _smoothstep(end / (3 * Rm)))
    out = np.zeros_like(mask)
    for i in range(len(ys)):
        if not keep[i]:
            continue
        r = R[i] * f[i] + (0.0 if grow else 0.8)
        cv2.circle(out, (int(xs[i] * 16), int(ys[i] * 16)), max(1, int(r * 16)), 1, -1, cv2.LINE_8, 4)
    # Puntas: el eje del adelgazado acaba antes que el trazo; se alarga hasta el borde
    if not grow:
        for i in range(len(ys)):
            if keep[i] and end[i] == 0 and not short[i]:
                j = next((j for j in nb[i] if keep[j]), None)
                if j is None:
                    continue
                # dirección hacia afuera, con algunos pasos del eje
                back, prev, cur = [i], -1, i
                for _ in range(6):
                    nxt = [q for q in nb[cur] if q != prev and keep[q]]
                    if not nxt: break
                    prev, cur = cur, nxt[0]; back.append(cur)
                dx, dy = xs[i] - xs[back[-1]], ys[i] - ys[back[-1]]
                ln = math.hypot(dx, dy) or 1
                dx, dy = dx / ln, dy / ln
                r0 = R[i] * f[i]
                steps = int(R[i] + 2)
                for s in range(1, steps + 1):
                    rr = r0 * (1 - s / (steps + 1)) + 0.6
                    cv2.circle(out, (int((xs[i] + dx * s) * 16), int((ys[i] + dy * s) * 16)), max(1, int(rr * 16)), 1, -1, cv2.LINE_8, 4)
        out &= mask
    else:
        out |= mask
    return _trace(out, k, cx, cy, upm, quadratic)


def variant_layer(contours, upm, seed, amount, side=1, quadratic=False):
    """Variante de la letra con otro trazo: grosor general algo distinto (más
    grueso en una versión y más fino en la otra según side), grosor que cambia
    suavemente a lo largo del trazo y extremos distintos (unos afilados, otros
    con más tinta). Siempre igual para la misma semilla. None si no se puede."""
    if not contours:
        return None
    a = max(0.0, min(1.0, amount / 100))
    rng = np.random.default_rng(seed)
    k = RES / (1.6 * upm)
    allp = [p for c in contours for p in c]
    cx = (min(p[0] for p in allp) + max(p[0] for p in allp)) / 2
    cy = (min(p[1] for p in allp) + max(p[1] for p in allp)) / 2
    to_px = lambda x, y: ((x - cx) * k + RES / 2, RES / 2 - (y - cy) * k)
    mask = _rasterize(contours, to_px)
    if mask.sum() < 20:
        return None
    D = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    skel = cv2.ximgproc.thinning(mask * 255, thinningType=cv2.ximgproc.THINNING_GUOHALL) > 0
    ys, xs, nb = _skeleton_graph(skel)
    if len(ys) < 3:
        return None
    pts = list(zip(xs.tolist(), ys.tolist()))
    keep = _prune(ys, xs, nb, D, [True] * len(ys))
    R = D[ys, xs].astype(float)
    Rm = float(np.median(R[np.array(keep)])) if any(keep) else float(R.mean())
    end = np.array(_end_distance(nb, keep, pts))
    comp = _components(nb, keep)
    sizes = np.bincount(comp[comp >= 0]) if (comp >= 0).any() else np.array([])
    short = np.array([c >= 0 and sizes[c] < 3 * Rm for c in comp])
    X, Y = xs.astype(float), ys.astype(float)
    # 1. Grosor general: una versión más gruesa y la otra más fina
    f = np.full(len(ys), 1 + side * a * rng.uniform(0.10, 0.22))
    # 2. Grosor que varía a lo largo del trazo (ondas suaves de 1/4 a 2/3 de em)
    em = upm * k
    wave = np.zeros(len(ys))
    for _ in range(3):
        th = rng.uniform(0, math.pi)
        lam = em * rng.uniform(0.25, 0.65)
        wave += np.sin((X * math.cos(th) + Y * math.sin(th)) * 2 * math.pi / lam + rng.uniform(0, 2 * math.pi))
    wave /= 3 ** 0.5
    f *= 1 + a * 0.32 * np.clip(wave, -1.5, 1.5)
    # 3. Extremos: afilado, con más tinta o como están
    ends = [i for i in range(len(ys)) if keep[i] and end[i] == 0 and not short[i]]
    tip = {}
    L = (3 + 3 * a) * Rm
    for i in ends:
        kind = rng.choice(['fino', 'gota', 'igual'], p=[0.45, 0.35, 0.2])
        fe = {'fino': 1 - a * rng.uniform(0.35, 0.65), 'gota': 1 + a * rng.uniform(0.2, 0.45), 'igual': 1.0}[kind]
        tip[i] = fe
        d = np.hypot(X - X[i], Y - Y[i])
        f *= 1 + (fe - 1) * (1 - _smoothstep(d / L))
    f[short] = f[short].clip(0.85, 1.2)
    out = np.zeros_like(mask)
    for i in range(len(ys)):
        if keep[i]:
            r = max(0.8, R[i] * f[i] + 0.8)
            cv2.circle(out, (int(xs[i] * 16), int(ys[i] * 16)), max(1, int(r * 16)), 1, -1, cv2.LINE_8, 4)
    # Puntas: el eje acaba antes que el trazo; se alarga hasta el borde
    for i in ends:
        back, prev, cur = [i], -1, i
        for _ in range(6):
            nxt = [q for q in nb[cur] if q != prev and keep[q]]
            if not nxt: break
            prev, cur = cur, nxt[0]; back.append(cur)
        dx, dy = xs[i] - xs[back[-1]], ys[i] - ys[back[-1]]
        ln = math.hypot(dx, dy) or 1
        dx, dy = dx / ln, dy / ln
        r0 = R[i] * f[i]
        steps = int(R[i] + 2)
        for s in range(1, steps + 1):
            t = s / (steps + 1)
            rr = r0 * ((1 - t) if tip[i] < 1 else (1 - 0.45 * t * t)) + 0.6
            cv2.circle(out, (int((xs[i] + dx * s) * 16), int((ys[i] + dy * s) * 16)), max(1, int(rr * 16)), 1, -1, cv2.LINE_8, 4)
    # Lo que engorda puede salirse un poco del trazo original, pero no mucho
    rad = int(math.ceil(0.7 * Rm)) + 1
    grown = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rad + 1, 2 * rad + 1)))
    out &= grown
    if out.sum() < 0.3 * mask.sum():
        return None
    return _trace(out, k, cx, cy, upm, quadratic)


def _trace(img, k, cx, cy, upm, quadratic):
    import fontforge
    d = tempfile.mkdtemp()
    pbm, svg = os.path.join(d, 'a.pbm'), os.path.join(d, 'a.svg')
    try:
        with open(pbm, 'wb') as fh:
            fh.write(b'P4\n%d %d\n' % (RES, RES)); fh.write(np.packbits(img, axis=1).tobytes())
        subprocess.run(['potrace', '-s', '-t', '4', '-a', '1.0', '-O', '0.4', '-o', svg, pbm], check=True, timeout=20)
        f = fontforge.font(); f.em = upm
        g = f.createChar(65); g.importOutlines(svg)
        s = upm / RES                      # FontForge: x' = s·px, y' = ascent − s·fila
        asc = f.ascent
        # px -> unidades de la letra: x = cx + (px − RES/2)/k ; y = cy − (fila − RES/2)/k
        # px = x'/s ; fila = (asc − y')/s
        import psMat
        g.transform(psMat.compose(psMat.translate(-0.0, -asc), psMat.scale(1 / (s * k))))
        g.transform(psMat.translate(cx - RES / (2 * k), cy + RES / (2 * k)))
        if quadratic:
            # Pasar a cuadráticas (TrueType) toda la fuente, como al generarla: convertir
            # solo la capa (layer.is_quadratic = True) estropea algunos contornos
            f.layers['Fore'].is_quadratic = True
        return g.foreground.dup()
    finally:
        for p in (pbm, svg):
            if os.path.exists(p): os.unlink(p)
        os.rmdir(d)
