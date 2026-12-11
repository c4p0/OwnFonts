// Editor de nodos (Bézier) del editor de fuentes: mover nodos y tiradores (los
// del nodo elegido y sus vecinos), elegir varios nodos con un rectángulo (o con
// Mayús + clic) y moverlos juntos,
// nodo suave/esquina (doble clic en el nodo), añadir nodo (doble clic en el
// trazo), borrar nodo, deshacer y rehacer. Trabaja en unidades de la fuente
// (y hacia arriba) sobre un <svg> que se superpone al lienzo.
//
// Intercambio con el servidor: [[[x, y, on, smooth], ...], ...] (cúbicos, cerrados,
// 0 o 2 puntos de control entre nodos). Dentro, cada contorno es una lista de
// nodos { x, y, smooth, in, out } con sus tiradores ([x, y] o null).
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const MAX_UNDO = 50;
  const clone = v => JSON.parse(JSON.stringify(v));
  const same = (a, b) => a && b && Math.abs(a[0] - b[0]) < 0.01 && Math.abs(a[1] - b[1]) < 0.01;

  // Puntos del servidor -> nodos
  function fromPoints(list) {
    const out = [];
    for (const pts of list || []) {
      const nodes = [];
      let i = 0;
      while (i < pts.length) {
        const p = pts[i];
        if (!p[2]) { i++; continue; }
        const node = { x: p[0], y: p[1], smooth: !!p[3], in: null, out: null };
        nodes.push(node);
        const a = pts[i + 1], b = pts[i + 2];
        if (a && !a[2] && b && !b[2]) {
          node.out = [a[0], a[1]];
          node.pendingIn = [b[0], b[1]];   // tirador de entrada del nodo siguiente
          i += 3;
        } else i += 1;
      }
      // El tirador pendiente de cada nodo va al siguiente (cíclico)
      nodes.forEach((n, k) => {
        if (n.pendingIn) { nodes[(k + 1) % nodes.length].in = n.pendingIn; delete n.pendingIn; }
      });
      for (const n of nodes) {
        if (same(n.in, [n.x, n.y])) n.in = null;
        if (same(n.out, [n.x, n.y])) n.out = null;
      }
      if (nodes.length >= 2) out.push(nodes);
    }
    return out;
  }

  // Nodos -> puntos del servidor (un tramo es curva si alguno de sus extremos tiene tirador)
  function toPoints(contours) {
    const r = v => Math.round(v * 10) / 10;
    return contours.filter(c => c.length >= 2).map(nodes => {
      const pts = [];
      nodes.forEach((n, k) => {
        const m = nodes[(k + 1) % nodes.length];
        pts.push([r(n.x), r(n.y), 1, n.smooth ? 1 : 0]);
        if (n.out || m.in) {
          const c1 = n.out || [n.x, n.y], c2 = m.in || [m.x, m.y];
          pts.push([r(c1[0]), r(c1[1]), 0, 0], [r(c2[0]), r(c2[1]), 0, 0]);
        }
      });
      return pts;
    });
  }

  function pathData(contours) {
    let d = '';
    for (const nodes of contours) {
      if (nodes.length < 2) continue;
      d += `M${nodes[0].x} ${nodes[0].y}`;
      nodes.forEach((n, k) => {
        const m = nodes[(k + 1) % nodes.length];
        if (n.out || m.in) {
          const c1 = n.out || [n.x, n.y], c2 = m.in || [m.x, m.y];
          d += `C${c1[0]} ${c1[1]} ${c2[0]} ${c2[1]} ${m.x} ${m.y}`;
        } else d += `L${m.x} ${m.y}`;
      });
      d += 'Z';
    }
    return d;
  }

  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  // Punto del tramo n -> m en t
  function segPoint(n, m, t) {
    const p0 = [n.x, n.y], p3 = [m.x, m.y];
    if (!n.out && !m.in) return lerp(p0, p3, t);
    const p1 = n.out || p0, p2 = m.in || p3;
    const a = lerp(p0, p1, t), b = lerp(p1, p2, t), c = lerp(p2, p3, t);
    return lerp(lerp(a, b, t), lerp(b, c, t), t);
  }

  window.OFNodes = function (svg, { onChange } = {}) {
    let contours = [];
    let undo = [], redo = [];
    let sel = null;          // { c, i } nodo seleccionado
    let drag = null;         // { c, i, kind: 'node'|'in'|'out'|'group', last, moved }
    let picked = new Set();  // nodos elegidos ('c:i'); con uno solo se ven sus tiradores
    let marquee = null;      // { a: [x, y], b: [x, y], add } rectángulo de selección
    let box = [-150, -400, 1150, 900];
    let advance = 500;
    let frame = 0;
    const coarse = window.matchMedia?.('(pointer: coarse)').matches;

    svg.setAttribute('tabindex', '0');
    const root = document.createElementNS(NS, 'g');
    root.setAttribute('transform', 'scale(1,-1)');
    svg.append(root);

    const unitsPerPx = () => (box[2] - box[0]) / (svg.getBoundingClientRect().width || 400);
    const changed = () => { if (onChange) onChange(); };
    const key = (c, i) => `${c}:${i}`;
    const keyOf = k => k.split(':').map(Number);
    // Un solo nodo elegido (o ninguno)
    const pickOne = (c, i) => { sel = c === null ? null : { c, i }; picked = new Set(c === null ? [] : [key(c, i)]); };
    const pickedNodes = () => [...picked].map(keyOf).map(([c, i]) => contours[c]?.[i]).filter(Boolean);
    const snapshot = () => {
      undo.push(clone(contours));
      if (undo.length > MAX_UNDO) undo.shift();
      redo = [];
    };

    function el(name, attrs, parent = root) {
      const e = document.createElementNS(NS, name);
      for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
      parent.append(e);
      return e;
    }

    function render() {
      frame = 0;
      svg.setAttribute('viewBox', `${box[0]} ${-box[3]} ${box[2] - box[0]} ${box[3] - box[1]}`);
      root.replaceChildren();
      const u = unitsPerPx();
      const r = (coarse ? 6.5 : 5) * u;   // el radio para acertar con el dedo es mayor (hitTest)
      el('path', { d: pathData(contours), class: 'nodes-fill', 'fill-rule': 'evenodd' });
      el('path', { d: pathData(contours), class: 'nodes-stroke', 'stroke-width': 1.5 * u, 'data-hit': 'path' });
      // Trazo ancho e invisible para acertar con el doble clic
      el('path', { d: pathData(contours), class: 'nodes-hit', 'stroke-width': 14 * u, 'data-hit': 'path' });
      // Tiradores: solo los del nodo elegido y sus vecinos (con todos se satura el lienzo)
      const near = (c, i) => {
        if (!sel || sel.c !== c || picked.size > 1) return false;
        const len = contours[c].length;
        return i === sel.i || i === (sel.i + 1) % len || i === (sel.i - 1 + len) % len;
      };
      contours.forEach((nodes, c) => nodes.forEach((n, i) => {
        const selected = picked.has(key(c, i));
        for (const kind of ['in', 'out']) {
          const h = n[kind];
          if (!h || !near(c, i)) continue;
          el('line', { x1: n.x, y1: n.y, x2: h[0], y2: h[1], class: 'nodes-arm', 'stroke-width': u });
          el('circle', { cx: h[0], cy: h[1], r: r * 0.8, class: 'nodes-handle', 'stroke-width': u, 'data-c': c, 'data-i': i, 'data-kind': kind });
        }
        const attrs = { class: `nodes-node${selected ? ' is-sel' : ''}`, 'stroke-width': 1.5 * u, 'data-c': c, 'data-i': i, 'data-kind': 'node' };
        if (n.smooth) el('circle', { cx: n.x, cy: n.y, r, ...attrs });
        else el('rect', { x: n.x - r, y: n.y - r, width: 2 * r, height: 2 * r, ...attrs });
      }));
      if (marquee) {
        const [x0, x1] = [marquee.a[0], marquee.b[0]].sort((a, b) => a - b);
        const [y0, y1] = [marquee.a[1], marquee.b[1]].sort((a, b) => a - b);
        el('rect', { x: x0, y: y0, width: x1 - x0, height: y1 - y0, class: 'nodes-marquee', 'stroke-width': u, 'stroke-dasharray': `${4 * u} ${3 * u}` });
      }
    }
    const draw = () => { if (!frame) frame = requestAnimationFrame(render); };

    // Pantalla -> unidades de la fuente (incluye la escala y el giro del grupo y
    // las transformaciones CSS del lienzo)
    function toFont(e) {
      const p = svg.createSVGPoint();
      p.x = e.clientX; p.y = e.clientY;
      const q = p.matrixTransform(root.getScreenCTM().inverse());
      return [Math.round(q.x), Math.round(q.y)];
    }

    // Mueve un tirador; en un nodo suave, el opuesto se alinea y conserva su largo
    function moveHandle(n, kind, p) {
      n[kind] = p;
      const other = kind === 'in' ? 'out' : 'in';
      if (!n.smooth || !n[other]) return;
      const dx = n.x - p[0], dy = n.y - p[1];
      const len = Math.hypot(dx, dy);
      const keep = Math.hypot(n[other][0] - n.x, n[other][1] - n.y);
      if (len < 0.5) return;
      n[other] = [Math.round(n.x + dx / len * keep), Math.round(n.y + dy / len * keep)];
    }

    function moveNode(n, p) {
      const dx = p[0] - n.x, dy = p[1] - n.y;
      n.x = p[0]; n.y = p[1];
      if (n.in) n.in = [n.in[0] + dx, n.in[1] + dy];
      if (n.out) n.out = [n.out[0] + dx, n.out[1] + dy];
    }

    // Tramo más cercano al punto (para insertar un nodo): { c, k, t, d }
    function nearestSegment(p) {
      let best = null;
      contours.forEach((nodes, c) => nodes.forEach((n, k) => {
        const m = nodes[(k + 1) % nodes.length];
        for (let s = 0; s <= 60; s++) {
          const q = segPoint(n, m, s / 60);
          const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
          if (!best || d < best.d) best = { c, k, t: s / 60, d };
        }
      }));
      if (!best) return null;
      // Afinar t alrededor del mejor
      const nodes = contours[best.c], n = nodes[best.k], m = nodes[(best.k + 1) % nodes.length];
      for (let s = -10; s <= 10; s++) {
        const t = Math.min(1, Math.max(0, best.t + s / 600));
        const q = segPoint(n, m, t);
        const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
        if (d < best.d) Object.assign(best, { t, d });
      }
      return best;
    }

    function insertAt({ c, k, t }) {
      const nodes = contours[c], n = nodes[k], m = nodes[(k + 1) % nodes.length];
      const p0 = [n.x, n.y], p3 = [m.x, m.y];
      let node;
      if (!n.out && !m.in) {
        const q = lerp(p0, p3, t);
        node = { x: Math.round(q[0]), y: Math.round(q[1]), smooth: false, in: null, out: null };
      } else {
        // De Casteljau: el tramo se parte en dos curvas con la misma forma
        const p1 = n.out || p0, p2 = m.in || p3;
        const a = lerp(p0, p1, t), b = lerp(p1, p2, t), cc = lerp(p2, p3, t);
        const d = lerp(a, b, t), e = lerp(b, cc, t), f = lerp(d, e, t);
        const rd = v => [Math.round(v[0]), Math.round(v[1])];
        n.out = rd(a); m.in = rd(cc);
        node = { x: Math.round(f[0]), y: Math.round(f[1]), smooth: true, in: rd(d), out: rd(e) };
      }
      nodes.splice(k + 1, 0, node);
      pickOne(c, k + 1);
    }

    function toggleSmooth(n) {
      n.smooth = !n.smooth;
      if (!n.smooth) return;
      // Alinear los dos tiradores en la dirección media (o crear el que falte)
      const vin = n.in ? [n.x - n.in[0], n.y - n.in[1]] : null;
      const vout = n.out ? [n.out[0] - n.x, n.out[1] - n.y] : null;
      if (!vin && !vout) return;
      const norm = v => { const l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l]; };
      let dir;
      if (vin && vout) { const a = norm(vin), b = norm(vout); dir = norm([a[0] + b[0], a[1] + b[1]]); } else dir = norm(vin || vout);
      const lin = vin ? Math.hypot(...vin) : Math.hypot(...vout);
      const lout = vout ? Math.hypot(...vout) : Math.hypot(...vin);
      n.in = [Math.round(n.x - dir[0] * lin), Math.round(n.y - dir[1] * lin)];
      n.out = [Math.round(n.x + dir[0] * lout), Math.round(n.y + dir[1] * lout)];
    }

    // Borra los nodos elegidos; un contorno con menos de 2 nodos desaparece
    function deleteSelected() {
      const list = [...picked].map(keyOf).filter(([c, i]) => contours[c]?.[i]);
      if (!list.length) return false;
      snapshot();
      list.sort((a, b) => b[0] - a[0] || b[1] - a[1]);
      for (const [c, i] of list) contours[c].splice(i, 1);
      contours = contours.filter(n => n.length >= 2);
      pickOne(null);
      render(); changed();
      return true;
    }

    // Nodos dentro del rectángulo (unidades de la fuente)
    function pickInside(a, b, add) {
      const [x0, x1] = [a[0], b[0]].sort((p, q) => p - q);
      const [y0, y1] = [a[1], b[1]].sort((p, q) => p - q);
      const next = add ? new Set(picked) : new Set();
      contours.forEach((nodes, c) => nodes.forEach((n, i) => {
        if (n.x >= x0 && n.x <= x1 && n.y >= y0 && n.y <= y1) next.add(key(c, i));
      }));
      picked = next;
      const only = picked.size === 1 ? keyOf([...picked][0]) : null;
      sel = only ? { c: only[0], i: only[1] } : null;
    }

    // Nodo o tirador (visible) más cercano al puntero, dentro de un radio que en
    // pantallas táctiles es mayor (el destino del evento no es fiable con el dedo)
    function hitTest(e) {
      const p = toFont(e);
      const lim = (coarse || e.pointerType === 'touch' ? 22 : 9) * unitsPerPx();
      let best = null;
      const consider = (c, i, kind, x, y) => {
        const d = Math.hypot(x - p[0], y - p[1]);
        // A igual distancia gana el tirador (suele estar encima del nodo)
        if (d <= lim && (!best || d < best.d - (kind !== 'node' ? 0.5 : 0))) best = { c, i, kind, d };
      };
      contours.forEach((nodes, c) => nodes.forEach((n, i) => {
        consider(c, i, 'node', n.x, n.y);
        if (sel && sel.c === c) {
          const len = nodes.length;
          if (i === sel.i || i === (sel.i + 1) % len || i === (sel.i - 1 + len) % len) {
            for (const kind of ['in', 'out']) if (n[kind]) consider(c, i, kind, n[kind][0], n[kind][1]);
          }
        }
      }));
      return best;
    }

    // ---------- puntero ----------
    svg.addEventListener('pointerdown', e => {
      if (e.button !== undefined && e.button !== 0) return;
      e.preventDefault();
      svg.focus({ preventScroll: true });
      svg.setPointerCapture(e.pointerId);
      const hit = hitTest(e);
      const p = toFont(e);
      if (!hit) {
        // Zona vacía: rectángulo de selección (con Mayús se suma a lo elegido)
        if (!e.shiftKey) pickOne(null);
        marquee = { a: p, b: p, add: e.shiftKey };
        draw();
        return;
      }
      const { c, i, kind } = hit;
      if (kind === 'node' && e.shiftKey) {
        // Mayús + clic: añade o quita ese nodo de la selección
        const k = key(c, i);
        if (picked.has(k)) picked.delete(k); else picked.add(k);
        const only = picked.size === 1 ? keyOf([...picked][0]) : null;
        sel = only ? { c: only[0], i: only[1] } : null;
        draw();
        return;
      }
      if (kind === 'node' && picked.has(key(c, i)) && picked.size > 1) {
        drag = { kind: 'group', last: p, moved: false, before: clone(contours) };
      } else {
        if (kind === 'node' || !sel || sel.c !== c) pickOne(c, i);
        drag = { c, i, kind, moved: false, before: clone(contours) };
      }
      draw();
    });
    svg.addEventListener('pointermove', e => {
      if (marquee) { marquee.b = toFont(e); draw(); return; }
      if (!drag) return;
      const p = toFont(e);
      const n = drag.kind === 'group' ? null : contours[drag.c]?.[drag.i];
      if (drag.kind !== 'group' && !n) return;
      if (!drag.moved) {
        undo.push(drag.before);
        if (undo.length > MAX_UNDO) undo.shift();
        redo = [];
        drag.moved = true;
      }
      if (drag.kind === 'group') {
        const dx = p[0] - drag.last[0], dy = p[1] - drag.last[1];
        drag.last = p;
        for (const m of pickedNodes()) moveNode(m, [m.x + dx, m.y + dy]);
      } else if (drag.kind === 'node') moveNode(n, p); else moveHandle(n, drag.kind, p);
      draw();
    });
    const endDrag = () => {
      if (marquee) {
        pickInside(marquee.a, marquee.b, marquee.add);
        marquee = null;
        draw();
      }
      if (drag?.moved) changed();
      drag = null;
    };
    svg.addEventListener('pointerup', endDrag);
    svg.addEventListener('pointercancel', endDrag);
    // Doble clic, o doble toque en pantallas táctiles (no todos los navegadores
    // móviles lanzan dblclick)
    let lastTap = null, lastTouch = 0;
    svg.addEventListener('pointerup', e => {
      if (e.pointerType === 'mouse') return;
      const now = Date.now();
      lastTouch = now;
      if (lastTap && now - lastTap.t < 350 && Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y) < 24) {
        lastTap = null;
        onDouble(e);
      } else lastTap = { t: now, x: e.clientX, y: e.clientY };
    });
    svg.addEventListener('dblclick', e => { if (Date.now() - lastTouch > 800) onDouble(e); });   // el del toque ya se trató
    function onDouble(e) {
      const t = hitTest(e);
      if (t?.kind === 'node') {
        snapshot();
        toggleSmooth(contours[t.c][t.i]);
        render(); changed();
        return;
      }
      const hit = nearestSegment(toFont(e));
      if (!hit || hit.d > 14 * unitsPerPx()) return;
      snapshot();
      insertAt(hit);
      render(); changed();
    }
    svg.addEventListener('keydown', e => {
      const mod = e.ctrlKey || e.metaKey;
      if (mod && e.key.toLowerCase() === 'z') { e.preventDefault(); (e.shiftKey ? api.redo : api.undo)(); return; }
      if (mod && e.key.toLowerCase() === 'y') { e.preventDefault(); api.redo(); return; }
      if (mod && e.key.toLowerCase() === 'a') {   // elegir todos los nodos
        e.preventDefault();
        picked = new Set(contours.flatMap((nodes, c) => nodes.map((_, i) => key(c, i))));
        sel = null;
        render();
        return;
      }
      if (e.key === 'Escape') { pickOne(null); render(); return; }
      if (e.key === 'Delete' || e.key === 'Backspace') { if (deleteSelected()) e.preventDefault(); return; }
      const arrows = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
      const list = pickedNodes();
      if (arrows[e.key] && list.length) {
        e.preventDefault();
        snapshot();
        const k = e.shiftKey ? 10 : 1;
        for (const n of list) moveNode(n, [n.x + arrows[e.key][0] * k, n.y + arrows[e.key][1] * k]);
        render(); changed();
      }
    });
    window.addEventListener('resize', draw);

    // Nodos a los que se aplican tensión y suavizado: los elegidos, o todos
    const targets = () => {
      const all = contours.flatMap((nodes, c) => nodes.map((_, i) => [c, i]));
      return picked.size ? all.filter(([c, i]) => picked.has(key(c, i))) : all;
    };
    let tensionBase = null;   // contornos al empezar a mover el control (la tensión es relativa a ellos)

    const api = {
      // Carga contornos nuevos (borra el historial)
      load(points, newBox, width) {
        contours = fromPoints(points);
        if (newBox) box = [...newBox];
        if (width) advance = width;
        undo = []; redo = []; pickOne(null);
        render();
      },
      points: () => toPoints(contours),
      isEmpty: () => !contours.length,
      clear() { if (!contours.length) return; snapshot(); contours = []; pickOne(null); render(); changed(); },
      undo() { if (!undo.length) return; redo.push(clone(contours)); contours = undo.pop(); pickOne(null); render(); changed(); },
      redo() { if (!redo.length) return; undo.push(clone(contours)); contours = redo.pop(); pickOne(null); render(); changed(); },
      deleteSelected,
      selectedCount: () => picked.size,
      count: () => contours.reduce((a, nodes) => a + nodes.length, 0),
      // Sustituye los contornos (p. ej. tras simplificar); se puede deshacer
      setPoints(points) { snapshot(); contours = fromPoints(points); pickOne(null); render(); changed(); },
      // Tensión de las curvas (%): alarga o acorta los tiradores respecto del nodo.
      // Menos: curvas más relajadas; más: curvas más llenas. Mientras se mueve el
      // control se parte siempre de la forma inicial; tensionEnd la fija.
      tension(pct) {
        if (!tensionBase) { tensionBase = clone(contours); snapshot(); }
        const k = pct / 100;
        for (const [c, i] of targets()) {
          const b = tensionBase[c]?.[i], n = contours[c]?.[i];
          if (!b || !n) continue;
          for (const kind of ['in', 'out']) {
            n[kind] = b[kind] ? [Math.round(b.x + (b[kind][0] - b.x) * k), Math.round(b.y + (b[kind][1] - b.y) * k)] : null;
          }
        }
        draw();
      },
      tensionEnd() { if (tensionBase) { tensionBase = null; changed(); } },
      // Suavizar uniones: las esquinas con tiradores pasan a nodos suaves. Devuelve cuántas
      smoothCorners() {
        const list = targets().map(([c, i]) => contours[c][i]).filter(n => !n.smooth && (n.in || n.out));
        if (!list.length) return 0;
        snapshot();
        for (const n of list) toggleSmooth(n);
        render(); changed();
        return list.length;
      },
      canUndo: () => undo.length > 0,
      canRedo: () => redo.length > 0,
      // Pinta el relleno en un canvas 2D (para seguir con el lápiz)
      paint(ctx, k) {
        ctx.save();
        ctx.setTransform(k, 0, 0, -k, -box[0] * k, box[3] * k);
        ctx.fillStyle = '#000';
        ctx.fill(new Path2D(pathData(contours)), 'evenodd');
        ctx.restore();
      },
      get advance() { return advance; },
      redraw: render
    };
    return api;
  };
})();
