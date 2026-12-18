// Motor de trazo del lápiz del editor de letras, con la idea de MyPaint
// (libmypaint, licencia ISC): el trazo es una fila de "toques" (dabs) redondos o
// elípticos, muy juntos, cuyo radio cambia con la presión y la velocidad, y la
// posición sigue al puntero con algo de retraso ("slow tracking") para que el
// trazo salga suave. Las puntas copian a grandes rasgos los pinceles clásicos de
// MyPaint (pen, calligraphy, pencil, marker).
//
// Al levantar el lápiz se afina el final del trazo según lo rápido que iba:
// un trazo lanzado acaba en punta, uno que se detiene acaba redondo. Así no
// quedan finales romos ni cortados en recto.
//
// Uso: const s = OwnFontsBrush.create(ctx, 'brush', grosor);
//      s.add(x, y, presión, tiempo, esLápiz) en cada movimiento (pinta lo nuevo);
//      s.finish() al soltar devuelve todos los toques ya afinados, para repintar
//      con OwnFontsBrush.paint(ctx, s.tip, toques) sobre el lienzo de antes del trazo.
(function () {
  // scale: radio respecto al grosor elegido; ratio/angle: forma del toque
  // (elipse con su eje mayor a angle grados); press: cuánto cambia el radio con
  // la presión (0,6 → de 0,4 a 1,6 veces); speed: cuánto se afina al ir rápido;
  // start: cuánto más fino empieza el trazo; taper: cuánto se afina el final;
  // jitter: temblor del borde (grafito); track: retraso del trazo en ms;
  // space: separación entre toques respecto al radio; blot (opcional): el
  // final se engorda un poco, como la tinta al pararse
  const TIPS = {
    brush:  { scale: 1,    ratio: 1,   angle: 0,   press: 0.6,  speed: 0.3,  start: 0.6,  taper: 1,    jitter: 0,    track: 12, space: 0.18 },
    nib:    { scale: 1,    ratio: 4.5, angle: -40, press: 0.25, speed: 0.1,  start: 0,    taper: 0.35, jitter: 0,    track: 16, space: 0.05 },
    pencil: { scale: 0.45, ratio: 1,   angle: 0,   press: 0.35, speed: 0.05, start: 0.3,  taper: 0.6,  jitter: 0.14, track: 6,  space: 0.2 },
    marker: { scale: 1,    ratio: 1,   angle: 0,   press: 0,    speed: 0,    start: 0,    taper: 0,    jitter: 0,    track: 10, space: 0.18 }
  };
  // Perfil de las puntas: crece rápido junto a la punta y se aplana al llegar al
  // grosor del trazo (forma de bala, como un pincel). Con una curva en S el
  // extremo quedaba como un bulto unido al trazo por un cuello.
  const tipShape = v => 1 - (1 - v) * (1 - v);
  // Ruido con forma de campana (suma de uniformes), para el temblor del lápiz
  const noise = () => (Math.random() + Math.random() + Math.random() - 1.5) / 1.5;

  function paint(ctx, tip, dabs) {
    if (!dabs.length) return;
    const a = tip.angle * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a);
    ctx.fillStyle = '#000';
    ctx.beginPath();
    for (const d of dabs) {
      if (tip.ratio === 1) {
        ctx.moveTo(d.x + d.r, d.y);
        ctx.arc(d.x, d.y, d.r, 0, 2 * Math.PI);
      } else {
        ctx.moveTo(d.x + d.r * ca, d.y + d.r * sa);
        ctx.ellipse(d.x, d.y, d.r, Math.max(0.7, d.r / tip.ratio), a, 0, 2 * Math.PI);
      }
    }
    ctx.fill();
  }

  function create(ctx, name, size) {
    const tip = TIPS[name] || TIPS.brush;
    const R = Math.max(0.8, size / 2 * tip.scale);
    const dabs = [];
    let sx = null, sy, st, rx, ry, rt, p = 0.5, stylus = false;
    let sp = 0, dist = 0, carry = 0, prevR = 0;

    const radius = () => {
      let f = 1 + tip.press * (2 * (stylus ? p : 0.5) - 1);
      f *= 1 - tip.speed * (1 - Math.exp(-sp / 1.2));
      return Math.max(0.6, R * f);
    };
    const dab = (x, y, r) => {
      // b: radio sin temblor (el que se suaviza y afina al soltar), j: temblor
      const d = { x, y, r, b: r, j: 1, d: dist };
      if (tip.jitter) {
        d.x += noise() * tip.jitter * r; d.y += noise() * tip.jitter * r;
        d.j = 1 + noise() * tip.jitter * 0.6;
        d.r = r * d.j;
      }
      dabs.push(d);
      return d;
    };
    // Toques a lo largo del tramo de (sx, sy) a (nx, ny), con el radio pasando de
    // prevR a r1; carry es lo recorrido desde el último toque, dist lo recorrido
    // en todo el trazo (d de cada toque, para afinar el final)
    const segment = (nx, ny, r1) => {
      const out = [];
      const len = Math.hypot(nx - sx, ny - sy), r0 = prevR, x0 = sx, y0 = sy, base = dist;
      let t = 0;
      while (len > 0) {
        const r = r0 + (r1 - r0) * t / len;
        const step = Math.max(0.35, r * tip.space) - carry;
        if (t + step > len) { carry += len - t; break; }
        t += Math.max(0, step); carry = 0;
        const u = t / len;
        dist = base + t;
        out.push(dab(x0 + (nx - x0) * u, y0 + (ny - y0) * u, r0 + (r1 - r0) * u));
      }
      dist = base + len;
      sx = nx; sy = ny; prevR = r1;
      return out;
    };

    return {
      tip,
      dabs,
      add(x, y, pressure, time, isStylus) {
        if (isStylus) stylus = true;
        p = pressure;
        if (sx === null) {
          sx = rx = x; sy = ry = y; st = rt = time;
          prevR = radius();
          dab(x, y, prevR);           // se pinta con el primer tramo, ya con su radio real
          return;
        }
        const dt = Math.max(1, time - rt);
        const v = Math.hypot(x - rx, y - ry) / dt;           // px/ms del puntero real
        sp += (v - sp) * (1 - Math.exp(-dt / 40));
        rx = x; ry = y; rt = time;
        const k = 1 - Math.exp(-Math.max(1, time - st) / tip.track);
        st = time;
        const r = radius();
        const first = dabs.length === 1 && dabs[0];
        if (first) { prevR = first.b = Math.min(first.b, r); first.r = first.b * first.j; }
        const out = segment(sx + (x - sx) * k, sy + (y - sy) * k, r);
        paint(ctx, tip, first ? [first, ...out] : out);
      },
      finish() {
        if (sx === null) return dabs;
        // El trazo suavizado va un poco por detrás: se completa hasta donde se soltó
        if (Math.hypot(rx - sx, ry - sy) > 0.5) segment(rx, ry, radius());
        const fast = Math.min(1, sp / 1.5), total = dist, n = dabs.length;
        // Grosor suavizado a lo largo del trazo (media en una ventana de medio
        // radio): sin escalones cuando cambian de golpe la presión o la velocidad
        const W = R * 0.5, base = dabs.map(d => d.b);
        for (let i = 0, lo = 0, hi = 0, sum = 0; i < n; i++) {
          while (hi < n && dabs[hi].d <= dabs[i].d + W) sum += base[hi++];
          while (dabs[lo].d < dabs[i].d - W) sum -= base[lo++];
          dabs[i].b = sum / (hi - lo);
        }
        // Arranque más fino (con lápiz óptico la mitad: la presión ya empieza baja)
        const st0 = stylus ? tip.start / 2 : tip.start;
        const Ls = Math.min(total * 0.4, R * 3);
        // Final: un trazo lanzado acaba en punta, uno que se detiene, redondo
        const L = Math.min(total * 0.45, R * tip.taper * (2 + 4 * fast));
        const minF = 1 - tip.taper * (0.5 + 0.38 * fast);
        for (const d of dabs) {
          let f = 1;
          if (st0 && Ls > 0 && d.d < Ls) f *= 1 - st0 + st0 * tipShape(d.d / Ls);
          if (tip.taper && n > 2 && L > 0 && total - d.d < L) f *= minF + (1 - minF) * tipShape(Math.max(0, (total - d.d) / L));
          d.r = Math.max(0.6, d.b * f * d.j);
        }
        if (tip.blot) {
          const last = dabs[dabs.length - 1];
          dabs.push({ ...last, r: last.r * (1 + tip.blot) });
        }
        return dabs;
      }
    };
  }

  window.OwnFontsBrush = { TIPS, create, paint };
})();
