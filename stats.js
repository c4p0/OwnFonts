// Estadísticas de uso propias, sin servicios externos ni cookies.
//
// - Páginas vistas: las envía un script de la web (POST /api/stats/hit), así
//   los bots que no ejecutan JavaScript no cuentan. Descargas de plantillas y
//   fuentes generadas: las registra el servidor.
// - No se guarda la IP: se usa al vuelo para el país y la ciudad (base local
//   DB-IP Lite, scripts/update-geoip.sh) y para un identificador de visitante
//   que es un hash con una sal que cambia cada día (no permite seguir a nadie
//   de un día a otro).
// - Se guarda en DATA_DIR/stats/AAAA-MM-DD.jsonl (fecha UTC). Cada día cerrado
//   se resume en stats/sum/AAAA-MM-DD.json; el detalle se borra a los RAW_DAYS
//   días y los resúmenes se conservan.
// - Las visitas de los administradores no se cuentan (salvo STATS_COUNT_ADMIN=1,
//   para pruebas).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const RAW_DAYS = 90;
const SESSION_GAP_MS = 30 * 60 * 1000;   // una visita termina tras 30 min sin actividad
const MAX_HITS_PER_DAY = 500;            // por visitante: frena el relleno con datos falsos
const BOT_RE = /bot|crawl|spider|slurp|headless|lighthouse|pagespeed|curl|wget|python|go-http|httpclient|okhttp|axios|node-fetch|undici|java\/|libwww|facebookexternalhit|embedly|preview|scanner|monitor|uptime/i;

const dayOf = date => date.toISOString().slice(0, 10);
const addDays = (day, n) => dayOf(new Date(Date.parse(`${day}T00:00:00Z`) + n * 86400000));

const parseUA = ua => ({
  dev: /iPad|Tablet|Android(?!.*Mobile)/i.test(ua) ? 'tablet' : /Mobi|iPhone|iPod|Android/i.test(ua) ? 'mobile' : 'desktop',
  br: /Edg(e|A|iOS)?\//.test(ua) ? 'Edge'
    : /OPR\/|Opera/.test(ua) ? 'Opera'
    : /SamsungBrowser/.test(ua) ? 'Samsung Internet'
    : /Firefox|FxiOS/.test(ua) ? 'Firefox'
    : /CriOS|Chrome|Chromium/.test(ua) ? 'Chrome'
    : /Safari/.test(ua) ? 'Safari' : 'Otro',
  os: /Windows/.test(ua) ? 'Windows'
    : /Android/.test(ua) ? 'Android'
    : /iPhone|iPad|iPod/.test(ua) ? 'iOS'
    : /Mac OS X|Macintosh/.test(ua) ? 'macOS'
    : /CrOS/.test(ua) ? 'ChromeOS'
    : /Linux/.test(ua) ? 'Linux' : 'Otro'
});

module.exports = ({ dataDir, isAdmin, langs }) => {
  const dir = path.join(dataDir, 'stats');
  const sumDir = path.join(dir, 'sum');
  fs.mkdirSync(sumDir, { recursive: true });
  const countAdmin = process.env.STATS_COUNT_ADMIN === '1';

  // ---------- Geolocalización (opcional: sin la base, país desconocido) ----------
  const geoFile = process.env.GEOIP_DB || path.join(dataDir, 'geoip', 'dbip-city-lite.mmdb');
  let geo = { reader: null, mtime: 0 };
  const loadGeo = () => {
    try {
      const { mtimeMs } = fs.statSync(geoFile);
      if (mtimeMs === geo.mtime) return;
      const { Reader } = require('mmdb-lib');
      geo = { reader: new Reader(fs.readFileSync(geoFile)), mtime: mtimeMs };
      console.log(`Estadísticas: base de geolocalización cargada (${geoFile})`);
    } catch (err) {
      if (geo.reader || err.code !== 'ENOENT') console.warn('Estadísticas: sin geolocalización:', err.message);
      geo = { reader: null, mtime: 0 };
    }
  };
  loadGeo();
  setInterval(loadGeo, 60 * 60 * 1000).unref();   // recoge la base nueva de update-geoip.sh

  const name = names => (names && (names.es || names.en)) || null;
  const locate = ip => {
    if (!geo.reader || !ip) return null;
    try {
      const r = geo.reader.get(ip.replace(/^::ffff:/, ''));
      if (!r?.country?.iso_code) return null;
      return { cc: r.country.iso_code, country: name(r.country.names), city: name(r.city?.names) };
    } catch {
      return null;
    }
  };

  // ---------- Visitante: hash con sal diaria ----------
  let salt = null;
  const hitsToday = new Map();
  const saltFor = day => {
    if (salt?.day === day) return salt.value;
    const f = path.join(dir, '.salt.json');
    try {
      const saved = JSON.parse(fs.readFileSync(f, 'utf8'));
      if (saved.day === day) salt = saved;
    } catch { /* primera vez del día */ }
    if (salt?.day !== day) {
      salt = { day, value: crypto.randomBytes(16).toString('hex') };
      fs.writeFileSync(f, JSON.stringify(salt), { mode: 0o600 });
    }
    hitsToday.clear();
    return salt.value;
  };

  // Datos comunes de un evento; null si no se cuenta (bot o administrador)
  const context = req => {
    const ua = String(req.get('user-agent') || '');
    if (!ua || BOT_RE.test(ua)) return null;
    if (!countAdmin && isAdmin(req.user)) return null;
    const now = new Date();
    const day = dayOf(now);
    const v = crypto.createHash('sha256').update(`${saltFor(day)}|${req.ip}|${ua}`).digest('hex').slice(0, 16);
    const g = locate(req.ip);
    return { t: now.toISOString(), v, cc: g?.cc || null, country: g?.country || null, city: g?.city || null, ...parseUA(ua) };
  };

  const record = evt => {
    if (!evt) return;
    fs.appendFile(path.join(dir, `${evt.t.slice(0, 10)}.jsonl`), `${JSON.stringify(evt)}\n`, err => {
      if (err) console.warn('Estadísticas: no se pudo registrar:', err.message);
    });
  };

  // ---------- Registro ----------
  const langOfPath = p => {
    const m = /^\/([a-z]{2})(\/|$)/.exec(p);
    return m && langs.includes(m[1]) ? m[1] : 'es';
  };
  const clean = (s, max) => String(s || '').slice(0, max);

  // POST /api/stats/hit { p: ruta, r: referrer, bl: idioma del navegador, s: utm_source }
  const hit = (req, res) => {
    res.status(204).end();
    const ctx = context(req);
    if (!ctx) return;
    const n = (hitsToday.get(ctx.v) || 0) + 1;
    hitsToday.set(ctx.v, n);
    if (n > MAX_HITS_PER_DAY) return;
    const body = req.body || {};
    const p = clean(body.p, 200);
    if (!p.startsWith('/') || p.startsWith('/api/')) return;
    let ref = null;
    try {
      const host = new URL(clean(body.r, 500)).hostname.replace(/^www\./, '');
      if (host && host !== req.hostname.replace(/^www\./, '')) ref = host;
    } catch { /* sin referrer */ }
    const src = clean(body.s, 60).replace(/[^\w.-]/g, '');
    const bl = /^[a-z]{2}$/i.test(body.bl) ? body.bl.toLowerCase() : null;
    record({ type: 'pv', ...ctx, p, l: langOfPath(p), ref: ref || (src ? `utm:${src}` : null), bl, au: !!req.user || undefined });
  };

  // Descargas de plantillas (PDF estático): una por visitante y plantilla cada 10 min
  const recentTpl = new Map();
  const templateDownloads = (req, res, next) => {
    const m = /^\/plantillas\/Plantilla(?:-([\w-]+))?\.pdf$/.exec(req.path);
    if (m && req.method === 'GET' && !/^bytes=(?!0-)/.test(req.get('range') || '')) {
      const ctx = context(req);
      if (ctx) {
        const tpl = m[1] || 'completa';   // Plantilla.pdf es la completa
        const key = `${ctx.v}|${tpl}`;
        const now = Date.now();
        if (!(recentTpl.get(key) > now - 10 * 60 * 1000)) {
          recentTpl.set(key, now);
          if (recentTpl.size > 5000) for (const [k, t] of recentTpl) if (t < now - 10 * 60 * 1000) recentTpl.delete(k);
          record({ type: 'tpl', ...ctx, tpl, l: req.lang });
        }
      }
    }
    next();
  };

  // Generación de fuentes: el contexto se toma al subir (la petición termina antes)
  const font = (ctx, data) => ctx && record({ type: 'font', ...ctx, t: new Date().toISOString(), ...data });

  // Acciones del editor (/api/editor): se registran las que terminan bien
  const EDITOR_ACTIONS = [
    [/^POST \/upload$/, 'abrir'], [/^POST \/free$/, 'abrir_libre'], [/^POST \/[^/]+\/save$/, 'guardar'], [/^POST \/[^/]+\/publish$/, 'publicar_anonima'], [/^POST \/[^/]+\/keep$/, 'guardar_cuenta'],
    [/^POST \/[^/]+\/glyph\/[^/]+$/, 'corregir_letra'], [/^POST \/[^/]+\/glyph-outline\/[^/]+$/, 'corregir_letra'], [/^POST \/[^/]+\/glyph-compose$/, 'componer_letra'], [/^POST \/[^/]+\/retemplate$/, 'reemplazar_plantilla'], [/^DELETE \/[^/]+\/glyph\/[^/]+$/, 'revertir_letra'],
    [/^POST \/[^/]+\/export\/pdf$/, 'muestra_pdf'], [/^POST \/[^/]+\/export\/(\w+)$/, 'exportar'],
    [/^POST \/[^/]+\/(\w+)$/, 'complemento']    // ligaduras, cursiva, variantes
  ];
  const editorActions = (req, res, next) => {
    res.on('finish', () => {
      if (res.statusCode >= 400 || req.method === 'GET') return;
      const key = `${req.method} ${req.path}`;
      for (const [re, action] of EDITOR_ACTIONS) {
        const m = re.exec(key);
        if (!m) continue;
        if (action === 'complemento' && /^(preview|glyph-view)$/.test(m[1])) return;
        const ctx = context(req);
        if (ctx) record({ type: 'ed', ...ctx, action, detail: m[1] || undefined });
        return;
      }
    });
    next();
  };

  // Descarga de una fuente: kind = temporal | comunidad | cuenta | editor
  const download = (req, kind, file) => {
    const ctx = context(req);
    if (!ctx) return;
    const m = /^(.+)\.(\w+)$/.exec(file || '');
    record({ type: 'dl', ...ctx, kind, fmt: m?.[2] || null, font: kind === 'comunidad' ? m?.[1] : undefined });
  };

  // Cuentas: register | login | login_fail, method = email | google
  const account = (req, action, method) => {
    const ctx = context(req);
    if (ctx) record({ type: 'acct', ...ctx, action, method });
  };
  // Anti-bots (ALTCHA + campo trampa) rechazado: reason = honeypot | missing | invalid | error
  const captcha = (req, reason) => {
    const ctx = context(req);
    if (ctx) record({ type: 'captcha', ...ctx, reason });
  };

  // ---------- Salud del servidor: peticiones por grupo, en memoria y volcadas cada 10 min ----------
  const routeGroup = p => {
    if (p === '/upload') return 'subida';
    if (p.startsWith('/status/')) return 'estado';
    if (p.startsWith('/api/editor')) return 'editor';
    if (p.startsWith('/api/my-fonts')) return 'mis fuentes';
    if (p.startsWith('/auth/')) return 'cuentas';
    if (p === '/download') return 'descargas';
    if (p.startsWith('/community-fonts') || p.startsWith('/api/community-fonts')) return 'comunidad';
    if (p.startsWith('/api/')) return 'otras api';
    if (p.startsWith('/fonts/')) return 'archivos de fuentes';
    return /\.[a-z0-9]+$/i.test(p) && !p.endsWith('.html') ? 'recursos' : 'páginas';
  };
  let health = {};
  let maxJobs = 0;
  const SAMPLE = 400;
  const requests = (req, res, next) => {
    const start = process.hrtime.bigint();
    res.on('finish', () => {
      // originalUrl: dentro de un router montado req.path es relativo
      const p = req.originalUrl.split('?')[0];
      if (p === '/api/stats/hit') return;
      const g = (health[routeGroup(p)] ||= { n: 0, e4: 0, e5: 0, ms: [] });
      const ms = Number(process.hrtime.bigint() - start) / 1e6;
      g.n++;
      if (res.statusCode >= 500) g.e5++;
      else if (res.statusCode >= 400 && res.statusCode !== 404) g.e4++;
      else if (res.statusCode === 404) g.nf = (g.nf || 0) + 1;
      // Muestra acotada de tiempos para los percentiles
      if (g.ms.length < SAMPLE) g.ms.push(Math.round(ms));
      else { const i = Math.floor(Math.random() * g.n); if (i < SAMPLE) g.ms[i] = Math.round(ms); }
    });
    next();
  };
  const jobsGauge = n => { if (n > maxJobs) maxJobs = n; };
  const flushHealth = () => {
    if (!Object.keys(health).length && !maxJobs) return;
    record({ type: 'health', t: new Date().toISOString(), g: health, maxJobs });
    health = {};
    maxJobs = 0;
  };
  setInterval(flushHealth, 10 * 60 * 1000).unref();
  for (const sig of ['SIGTERM', 'SIGINT']) {
    process.once(sig, () => {
      // Volcado síncrono al parar el servicio (systemctl restart en cada despliegue)
      try {
        if (Object.keys(health).length) {
          const t = new Date().toISOString();
          fs.appendFileSync(path.join(dir, `${t.slice(0, 10)}.jsonl`), `${JSON.stringify({ type: 'health', t, g: health, maxJobs })}\n`);
        }
      } finally { process.exit(0); }
    });
  }

  // ---------- Resumen por día ----------
  const inc = (map, key, n = 1) => { if (key != null && key !== '') map[key] = (map[key] || 0) + n; };

  const summarize = (day, events) => {
    const s = {
      date: day, pv: 0, visitors: 0, visits: 0, bounces: 0, duration: 0,
      hours: Array(24).fill(0), pages: {}, entries: {}, refs: {}, countries: {}, countryVisitors: {},
      countryNames: {}, cities: {}, lang: {}, blang: {}, dev: {}, br: {}, os: {},
      tpl: {}, fonts: { ok: 0, fail: 0, reasons: {}, byTpl: {}, input: {}, ms: [] },
      funnel: {}, editor: {}, editorDetail: {}, dl: { kind: {}, fmt: {}, community: {} },
      acct: {}, authVisitors: 0, captcha: {}, health: { groups: {}, maxJobs: 0 }
    };
    // Embudo: visitantes distintos que llegan a cada paso
    const steps = { pv: new Set(), tpl: new Set(), up: new Set(), ok: new Set(), dl: new Set(), share: new Set() };
    const authSeen = new Set();
    const byVisitor = new Map();
    const countrySeen = new Set();
    for (const e of events) {
      if (e.cc && e.country) s.countryNames[e.cc] = e.country;
      if (e.type === 'pv') {
        steps.pv.add(e.v);
        if (e.au) authSeen.add(e.v);
        s.pv++;
        s.hours[new Date(e.t).getUTCHours()]++;
        inc(s.pages, e.p);
        inc(s.countries, e.cc || '??');
        if (!countrySeen.has(`${e.v}|${e.cc}`)) { countrySeen.add(`${e.v}|${e.cc}`); inc(s.countryVisitors, e.cc || '??'); }
        if (e.city) inc(s.cities, `${e.city}|${e.cc}`);
        inc(s.lang, e.l);
        inc(s.blang, e.bl || '??');
        if (!byVisitor.has(e.v)) {
          byVisitor.set(e.v, []);
          inc(s.dev, e.dev); inc(s.br, e.br); inc(s.os, e.os);
        }
        byVisitor.get(e.v).push(e);
      } else if (e.type === 'tpl') {
        steps.tpl.add(e.v);
        inc(s.tpl, e.tpl);
      } else if (e.type === 'font') {
        const f = s.fonts;
        e.ok ? f.ok++ : f.fail++;
        if (!e.ok) inc(f.reasons, e.reason || 'otro');
        const bt = (f.byTpl[e.tpl || '?'] ||= { ok: 0, fail: 0 });
        e.ok ? bt.ok++ : bt.fail++;
        inc(f.input, e.input);
        if (e.ok && e.ms > 0) f.ms.push(Math.round(e.ms));
        steps.up.add(e.v);
        if (e.ok) steps.ok.add(e.v);
        if (e.ok && e.share) steps.share.add(e.v);
      } else if (e.type === 'ed') {
        inc(s.editor, e.action);
        if (e.detail) inc(s.editorDetail, `${e.action}:${e.detail}`);
        if (e.action === 'compartir') steps.share.add(e.v);
        if (e.action === 'exportar') { steps.dl.add(e.v); inc(s.dl.kind, 'editor'); inc(s.dl.fmt, e.detail); }
      } else if (e.type === 'dl') {
        steps.dl.add(e.v);
        inc(s.dl.kind, e.kind);
        inc(s.dl.fmt, e.fmt);
        if (e.font) inc(s.dl.community, e.font);
      } else if (e.type === 'acct') {
        inc(s.acct, `${e.action}:${e.method}`);
      } else if (e.type === 'captcha') {
        inc(s.captcha, e.reason);
      } else if (e.type === 'health') {
        s.health.maxJobs = Math.max(s.health.maxJobs, e.maxJobs || 0);
        for (const [name, g] of Object.entries(e.g || {})) {
          const h = (s.health.groups[name] ||= { n: 0, e4: 0, e5: 0, nf: 0, ms: [] });
          h.n += g.n; h.e4 += g.e4; h.e5 += g.e5; h.nf += g.nf || 0;
          h.ms = h.ms.concat(g.ms).slice(0, 2000);
        }
      }
    }
    for (const [k, set] of Object.entries(steps)) s.funnel[k] = set.size;
    s.authVisitors = authSeen.size;
    // Visitas (sesiones): páginas del mismo visitante separadas por < 30 min
    s.visitors = byVisitor.size;
    for (const list of byVisitor.values()) {
      list.sort((a, b) => a.t.localeCompare(b.t));
      let start = null, last = null, pages = 0;
      const close = () => {
        if (start == null) return;
        s.visits++;
        if (pages === 1) s.bounces++;
        s.duration += last - start;
      };
      for (const e of list) {
        const t = Date.parse(e.t);
        if (last == null || t - last > SESSION_GAP_MS) {
          close();
          start = t; pages = 0;
          inc(s.entries, e.p);
          if (e.ref) inc(s.refs, e.ref);
          else inc(s.refs, '(directo)');
        }
        last = t; pages++;
      }
      close();
    }
    return s;
  };

  const readRaw = day => {
    const f = path.join(dir, `${day}.jsonl`);
    if (!fs.existsSync(f)) return null;
    const events = [];
    for (const line of fs.readFileSync(f, 'utf8').split('\n')) {
      if (!line) continue;
      try { events.push(JSON.parse(line)); } catch { /* línea incompleta */ }
    }
    return events;
  };

  // Resumen de un día: los cerrados se guardan en sum/ la primera vez
  const daySummary = (day, today) => {
    const sumFile = path.join(sumDir, `${day}.json`);
    if (day < today && fs.existsSync(sumFile)) {
      try { return JSON.parse(fs.readFileSync(sumFile, 'utf8')); } catch { /* se recalcula */ }
    }
    const events = readRaw(day);
    if (!events) return null;
    const s = summarize(day, events);
    if (day < today) fs.writeFileSync(sumFile, JSON.stringify(s));
    return s;
  };

  // Borra el detalle de hace más de RAW_DAYS días (tras guardar su resumen)
  const purge = () => {
    const today = dayOf(new Date());
    const limit = addDays(today, -RAW_DAYS);
    for (const f of fs.readdirSync(dir)) {
      const m = /^(\d{4}-\d{2}-\d{2})\.jsonl$/.exec(f);
      if (m && m[1] < limit) {
        daySummary(m[1], today);
        fs.rmSync(path.join(dir, f), { force: true });
      }
    }
  };
  setTimeout(purge, 60 * 1000).unref();
  setInterval(purge, 24 * 60 * 60 * 1000).unref();

  const firstDay = () => {
    const days = fs.readdirSync(dir).concat(fs.readdirSync(sumDir))
      .map(f => /^(\d{4}-\d{2}-\d{2})\.json/.exec(f)?.[1]).filter(Boolean).sort();
    return days[0] || null;
  };

  // ---------- Informe para el panel ----------
  const top = (map, n = 20) => Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, n).map(([key, value]) => ({ key, value }));
  const merge = (into, from) => { for (const [k, v] of Object.entries(from)) into[k] = (into[k] || 0) + v; };
  const quantile = (sorted, q) => (sorted.length ? sorted[Math.min(sorted.length - 1, Math.floor(q * sorted.length))] : null);

  const report = ({ days, tz }) => {
    const today = dayOf(new Date());
    const from = days === 'all' ? (firstDay() || today) : addDays(today, -(days - 1));
    const zone = (() => { try { return new Intl.DateTimeFormat('en-US', { timeZone: tz }) && tz; } catch { return 'UTC'; } })();
    const fmt = new Intl.DateTimeFormat('en-US', { timeZone: zone, weekday: 'short', hour: 'numeric', hourCycle: 'h23' });
    const WD = { Mon: 0, Tue: 1, Wed: 2, Thu: 3, Fri: 4, Sat: 5, Sun: 6 };

    const t = { pv: 0, visitors: 0, visits: 0, bounces: 0, duration: 0, tpl: 0, fontsOk: 0, fontsFail: 0 };
    const maps = { pages: {}, entries: {}, refs: {}, countries: {}, countryVisitors: {}, cities: {}, lang: {}, blang: {}, dev: {}, br: {}, os: {}, tpl: {}, reasons: {}, input: {} };
    const names = {};
    const byTpl = {};
    const heat = Array.from({ length: 7 }, () => Array(24).fill(0));
    const series = [];
    let ms = [];
    const funnel = { pv: 0, tpl: 0, up: 0, ok: 0, dl: 0, share: 0 };
    const p2 = { editor: {}, editorDetail: {}, dlKind: {}, dlFmt: {}, dlCommunity: {}, acct: {}, captcha: {} };
    let authVisitors = 0, maxJobsSeen = 0;
    const hGroups = {};

    for (let day = from; day <= today; day = addDays(day, 1)) {
      const s = daySummary(day, today);
      const tplN = s ? Object.values(s.tpl).reduce((a, b) => a + b, 0) : 0;
      series.push({ date: day, pv: s?.pv || 0, visitors: s?.visitors || 0, visits: s?.visits || 0, tpl: tplN, fontsOk: s?.fonts.ok || 0, fontsFail: s?.fonts.fail || 0 });
      if (!s) continue;
      for (const k of ['pv', 'visitors', 'visits', 'bounces', 'duration']) t[k] += s[k];
      t.tpl += tplN; t.fontsOk += s.fonts.ok; t.fontsFail += s.fonts.fail;
      for (const k of ['pages', 'entries', 'refs', 'countries', 'countryVisitors', 'cities', 'lang', 'blang', 'dev', 'br', 'os', 'tpl']) merge(maps[k], s[k]);
      merge(maps.reasons, s.fonts.reasons);
      merge(maps.input, s.fonts.input);
      Object.assign(names, s.countryNames);
      for (const [id, c] of Object.entries(s.fonts.byTpl)) {
        const b = (byTpl[id] ||= { ok: 0, fail: 0 });
        b.ok += c.ok; b.fail += c.fail;
      }
      ms = ms.concat(s.fonts.ms);
      // Fase 2 (los resúmenes antiguos pueden no tener estos campos)
      for (const k of Object.keys(funnel)) funnel[k] += s.funnel?.[k] || 0;
      merge(p2.editor, s.editor || {}); merge(p2.editorDetail, s.editorDetail || {});
      merge(p2.dlKind, s.dl?.kind || {}); merge(p2.dlFmt, s.dl?.fmt || {}); merge(p2.dlCommunity, s.dl?.community || {});
      merge(p2.acct, s.acct || {}); merge(p2.captcha, s.captcha || {});
      authVisitors += s.authVisitors || 0;
      maxJobsSeen = Math.max(maxJobsSeen, s.health?.maxJobs || 0);
      for (const [name, g] of Object.entries(s.health?.groups || {})) {
        const h = (hGroups[name] ||= { n: 0, e4: 0, e5: 0, nf: 0, ms: [] });
        h.n += g.n; h.e4 += g.e4; h.e5 += g.e5; h.nf += g.nf || 0;
        if (h.ms.length < 20000) h.ms = h.ms.concat(g.ms);
      }
      s.hours.forEach((n, h) => {
        if (!n) return;
        const parts = Object.fromEntries(fmt.formatToParts(new Date(Date.parse(`${day}T00:00:00Z`) + h * 3600000)).map(p => [p.type, p.value]));
        heat[WD[parts.weekday]][Number(parts.hour) % 24] += n;
      });
    }

    // Activos ahora: visitantes distintos en los últimos 5 minutos
    const since = new Date(Date.now() - 5 * 60 * 1000).toISOString();
    const active = new Set((readRaw(today) || []).filter(e => e.type === 'pv' && e.t >= since).map(e => e.v)).size;

    ms.sort((a, b) => a - b);
    // Lo que aún no se ha volcado de la salud del servidor también cuenta (hoy)
    for (const [name, g] of Object.entries(health)) {
      const h = (hGroups[name] ||= { n: 0, e4: 0, e5: 0, nf: 0, ms: [] });
      h.n += g.n; h.e4 += g.e4; h.e5 += g.e5; h.nf += g.nf || 0; h.ms = h.ms.concat(g.ms);
    }
    maxJobsSeen = Math.max(maxJobsSeen, maxJobs);
    const routes = Object.entries(hGroups).map(([key, h]) => {
      const sorted = h.ms.slice().sort((a, b) => a - b);
      return { key, n: h.n, e4: h.e4, e5: h.e5, nf: h.nf, p50: quantile(sorted, 0.5), p95: quantile(sorted, 0.95) };
    }).sort((a, b) => b.n - a.n);
    return {
      from, to: today, tz: zone, geo: !!geo.reader, active,
      totals: {
        ...t,
        bounceRate: t.visits ? t.bounces / t.visits : null,
        avgDuration: t.visits ? t.duration / t.visits : null,
        pagesPerVisit: t.visits ? t.pv / t.visits : null
      },
      series, heat,
      pages: top(maps.pages), entries: top(maps.entries, 10), refs: top(maps.refs, 15),
      countries: top(maps.countries, 30).map(r => ({ ...r, name: names[r.key] || null, visitors: maps.countryVisitors[r.key] || 0 })),
      cities: top(maps.cities, 20).map(({ key, value }) => { const [city, cc] = key.split('|'); return { key: city, cc, value }; }),
      lang: top(maps.lang), blang: top(maps.blang), dev: top(maps.dev), br: top(maps.br), os: top(maps.os),
      tools: {
        templates: top(maps.tpl, 50),
        byTemplate: byTpl,
        reasons: top(maps.reasons),
        input: top(maps.input),
        ms: { count: ms.length, median: quantile(ms, 0.5), p90: quantile(ms, 0.9), avg: ms.length ? ms.reduce((a, b) => a + b, 0) / ms.length : null }
      },
      funnel,
      editor: top(p2.editor), editorDetail: top(p2.editorDetail),
      downloads: { kind: top(p2.dlKind), fmt: top(p2.dlFmt), community: top(p2.dlCommunity, 15) },
      accounts: { events: p2.acct, activeUsers: authVisitors },
      health: { routes, captcha: top(p2.captcha), maxJobs: maxJobsSeen }
    };
  };

  // CSV con una fila por día
  const csv = ({ days, tz }) => {
    const r = report({ days, tz });
    const cols = ['date', 'visitors', 'visits', 'pv', 'tpl', 'fontsOk', 'fontsFail'];
    const head = ['fecha', 'visitantes', 'visitas', 'paginas_vistas', 'plantillas_descargadas', 'fuentes_generadas', 'fuentes_fallidas'];
    return [head.join(','), ...r.series.map(d => cols.map(c => d[c]).join(','))].join('\n') + '\n';
  };

  return {
    context, record, hit, templateDownloads, font, report, csv, parseUA, summarize, locate,
    editorActions, download, account, captcha, requests, jobsGauge, isBot: ua => !ua || BOT_RE.test(ua)
  };
};
