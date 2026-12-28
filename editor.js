// Editor experimental de fuentes: espaciado y kerning (ver ownfonts/edit_font.py).
//
// Cada fuente editable es un "documento" en storage/editor/<id>/:
//   source.sfd|ttf|otf  fuente original (los ajustes siempre parten de ella)
//   ligatures.sfd       ligaduras dibujadas en la plantilla de ligaduras (opcional)
//   cursive.sfd         minúsculas enlazadas de la plantilla de cursiva (opcional)
//   variants.sfd        otras versiones de las letras (plantilla de variantes, opcional)
//   glyphs/<glifo>.svg  letras redibujadas en el lienzo del editor (opcional)
//   glyphs/<glifo>.json contornos retocados con el editor de nodos (Bézier, opcional)
//   glyphs/_added.json  letras añadidas que la fuente no tenía: { glifo: { code, width } }
//   replaced.sfd        letras reemplazadas subiendo otra vez páginas de la plantilla (opcional)
//   meta.json           { kind: 'generated'|'upload'|'free', fontName, base?, tokenHash, owner, settings, created,
//                         ligatures|cursive: { status: 'processing'|'ready'|'error', error?, available?, updated },
//                         template (plantilla con que se generó), replaced: [{ name, code }],
//                         retemplate: { status, error?, done?, empty?, updated } }
// Acceso: con el token de edición que recibe quien generó o subió la fuente
// (cabecera X-Edit-Token), o con sesión si es su dueño (fuentes compartidas) o admin.
// - generated: se guarda sobre los archivos publicados de la fuente.
// - upload: cualquier .ttf/.otf/.woff/.woff2; solo se descarga, no se publica.
// - free: una fuente libre del probador (static/fuentes-libres). Se edita, se
//   descarga y, con sesión, se guarda como fuente nueva con otro nombre (OFL).
//   base = { name, author, license, source } de la original, para el crédito.
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { execFile } = require('child_process');
const express = require('express');
const { msg, UserError } = require('./lang');
const multer = require('multer');
const auth = require('./auth');

const EDITOR_DIR = path.join(auth.DATA_DIR, 'editor');
const UPLOAD_TTL_MS = 24 * 3600e3;
const FORMATS = ['ttf', 'otf', 'woff2'];
const EXPORTS = [...FORMATS, 'pdf'];            // pdf: muestra de la fuente (specimen.py)
const MIME = { ttf: 'font/ttf', otf: 'font/otf', woff2: 'font/woff2', pdf: 'application/pdf' };
fs.mkdirSync(EDITOR_DIR, { recursive: true });

const sha = t => crypto.createHash('sha256').update(String(t)).digest('hex');
const docDir = id => path.join(EDITOR_DIR, id);
const validId = id => /^[a-f0-9-]{36}$/.test(id);
const readMeta = id => (validId(id) ? auth.readJson(path.join(docDir(id), 'meta.json'), null) : null);
const writeMeta = (id, meta) => auth.writeJson(path.join(docDir(id), 'meta.json'), meta);
// Cambia solo algunos campos, sobre lo último guardado (hay trabajos en segundo plano)
const updateMeta = (id, patch) => {
  const meta = readMeta(id);
  if (meta) writeMeta(id, { ...meta, ...patch });
};
// Complementos que se dibujan en una plantilla aparte y se suben desde el editor
const ADDONS = {
  ligatures: { template: 'ligaduras', p: 'lig' },
  cursive: { template: 'cursiva', p: 'cur' },
  variants: { template: 'variantes', p: 'var' }
};
const drawnDir = id => path.join(docDir(id), 'glyphs');
const validGlyph = name => /^[A-Za-z0-9._-]{1,64}$/.test(name) && !/^[._]/.test(name);
// Letras corregidas: con lápiz (.svg) o con nodos (.json); lo último gana, así que no hay de los dos
const drawnList = id => (fs.existsSync(drawnDir(id))
  ? [...new Set(fs.readdirSync(drawnDir(id)).filter(n => /^[^._].*\.(svg|json)$/.test(n)).map(n => n.replace(/\.(svg|json)$/, '')))]
  : []);
const removeDrawn = (id, name) => {
  for (const ext of ['svg', 'json']) fs.rmSync(path.join(drawnDir(id), `${name}.${ext}`), { force: true });
};
// Letras añadidas (la fuente no las tenía): nombre uniXXXX / uXXXXX como en FontForge
const addedPath = id => path.join(drawnDir(id), '_added.json');
const readAdded = id => {
  const data = auth.readJson(addedPath(id), {});
  return data && typeof data === 'object' && !Array.isArray(data) ? data : {};
};
const writeAdded = (id, added) => {
  if (!Object.keys(added).length) return fs.rmSync(addedPath(id), { force: true });
  fs.mkdirSync(drawnDir(id), { recursive: true });
  auth.writeJson(addedPath(id), added);
};
const nameForCode = code => (code <= 0xFFFF
  ? `uni${code.toString(16).toUpperCase().padStart(4, '0')}`
  : `u${code.toString(16).toUpperCase().padStart(5, '0')}`);
// Un carácter que se pueda dibujar (no de control, formato, separador ni suplente)
const drawableCode = v => {
  const code = Number(v);
  if (!Number.isInteger(code) || code < 0x21 || code > 0x10FFFF || (code >= 0xD800 && code <= 0xDFFF)) return null;
  return /[\p{C}\p{Z}]/u.test(String.fromCodePoint(code)) ? null : code;
};
const glyphWidth = v => Math.min(3000, Math.max(50, Math.round(Number(v) || 500)));

// Contornos del editor de nodos: [[[x, y, on, smooth], ...], ...] cúbicos y cerrados
// (entre dos nodos, 0 o 2 puntos de control). Devuelve la versión limpia o null.
const MAX_CONTOURS = 200, MAX_POINTS = 3500;
const cleanContours = list => {
  if (!Array.isArray(list) || !list.length || list.length > MAX_CONTOURS) return null;
  let total = 0;
  const out = [];
  for (const c of list) {
    if (!Array.isArray(c) || c.length < 2) return null;
    total += c.length;
    if (total > MAX_POINTS) return null;
    const pts = [];
    for (const p of c) {
      if (!Array.isArray(p) || p.length < 3) return null;
      const [x, y] = [Number(p[0]), Number(p[1])];
      if (![x, y].every(v => Number.isFinite(v) && v >= -3000 && v <= 4000)) return null;
      const on = p[2] ? 1 : 0;
      pts.push([Math.round(x * 10) / 10, Math.round(y * 10) / 10, on, on && p[3] ? 1 : 0]);
    }
    if (!pts[0][2]) return null;
    let nodes = 0, run = 0;
    for (const p of [...pts, pts[0]]) {
      if (p[2]) {
        if (run !== 0 && run !== 2) return null;
        nodes++; run = 0;
      } else run++;
    }
    if (nodes - 1 < 2) return null;
    out.push(pts);
  }
  return out;
};
const addonPath = (id, kind) => path.join(docDir(id), `${kind}.sfd`);
const replacedPath = id => path.join(docDir(id), 'replaced.sfd');
const RT_MAX_CHARS = 40;
const LIG_TIMEOUT_MS = 10 * 60e3;
const sourceOf = id => {
  const name = fs.readdirSync(docDir(id)).find(n => /^source\.(sfd|ttf|otf|woff2?)$/.test(n));
  return name ? path.join(docDir(id), name) : null;
};

// Crea un documento a partir de un archivo (se mueve dentro del documento)
const createDoc = ({ file, ext, kind, fontName, owner = null, missing, template }) => {
  const id = crypto.randomUUID();
  const token = crypto.randomBytes(24).toString('base64url');
  fs.mkdirSync(docDir(id), { recursive: true });
  auth.moveFile(file, path.join(docDir(id), `source.${ext}`));
  writeMeta(id, {
    kind, fontName, tokenHash: sha(token), owner, settings: null, created: new Date().toISOString(),
    ...(Array.isArray(missing) ? { missing } : {}),
    ...(template ? { template } : {})
  });
  return { id, token };
};

const removeDoc = id => validId(id) && fs.rmSync(docDir(id), { recursive: true, force: true });
const findDocByFont = fontName => {
  for (const id of fs.readdirSync(EDITOR_DIR)) {
    const meta = readMeta(id);
    if (meta?.kind === 'generated' && meta.fontName === fontName) return { id, meta };
  }
  return null;
};

// Limpieza: subidas > 24 h; generadas cuya fuente ya no existe (caducó o se quitó)
const purgeDocs = fontExists => {
  for (const id of fs.readdirSync(EDITOR_DIR)) {
    const meta = readMeta(id);
    if (!meta) { removeDoc(id); continue; }
    const age = Date.now() - Date.parse(meta.created);
    if ((['upload', 'free'].includes(meta.kind) && age > UPLOAD_TTL_MS) || (meta.kind === 'generated' && !fontExists(meta.fontName))) {
      removeDoc(id);
    }
  }
};

// Como mucho N trabajos a la vez; el resto espera turno
const limiter = max => {
  let running = 0;
  const waiting = [];
  return async fn => {
    if (running >= max) await new Promise(resolve => waiting.push(resolve));
    running++;
    try {
      return await fn();
    } finally {
      running--;
      waiting.shift()?.();
    }
  };
};
const withSlot = limiter(2);       // ediciones (rápidas)
const withAddonSlot = limiter(1);  // vectorizar una plantilla complementaria (lento)

// Argumentos de complementos y letras redibujadas para edit_font.py
// Fuente variable → su instancia estática por defecto (FontForge no las abre bien)
const makeStatic = file => new Promise((resolve, reject) => {
  execFile('python3', [path.join(__dirname, 'ownfonts', 'static_instance.py'), file], { timeout: 120000 },
    (err, stdout, stderr) => (err ? reject(new Error(String(stderr).slice(-300) || err.message)) : resolve(String(stdout).trim())));
});

// Escritura principal de la fuente (para el texto de muestra del editor)
const detectScript = file => new Promise(resolve => {
  if (!file) return resolve('latino');
  execFile('python3', [path.join(__dirname, 'ownfonts', 'font_script.py'), file], { timeout: 30000 },
    (err, stdout) => resolve(err ? 'latino' : (String(stdout).trim() || 'latino')));
});

const extraArgs = id => {
  const args = [];
  for (const kind of Object.keys(ADDONS)) {
    if (fs.existsSync(addonPath(id, kind))) args.push(`${kind}=${addonPath(id, kind)}`);
  }
  if (fs.existsSync(drawnDir(id))) args.push(`drawn=${drawnDir(id)}`);
  if (fs.existsSync(replacedPath(id))) args.push(`replaced=${replacedPath(id)}`);
  return args;
};

// Modos auxiliares de edit_font.py que responden JSON (--glyphs, --glyph=<nombre>)
const runQuery = (id, settings, mode) => withSlot(() => new Promise((resolve, reject) => {
  const settingsFile = path.join(docDir(id), `q-${crypto.randomBytes(6).toString('hex')}.json`);
  fs.writeFileSync(settingsFile, JSON.stringify(settings || {}));
  execFile('python3', [path.join(__dirname, 'ownfonts', 'edit_font.py'), mode, sourceOf(id), settingsFile, ...extraArgs(id)],
    { timeout: 60000, maxBuffer: 8 * 1024 * 1024 }, (err, stdout, stderr) => {
      fs.rmSync(settingsFile, { force: true });
      try {
        if (err) throw err;
        resolve(JSON.parse(stdout.toString().trim().split('\n').pop()));
      } catch (e) {
        console.error(`edit_font.py ${mode} falló (${id}):`, String(stderr).slice(-500));
        reject(new UserError('apply_fail'));
      }
    });
}));

const runEdit = (id, settings, formats, more = []) => withSlot(() => new Promise((resolve, reject) => {
  const dir = docDir(id);
  const out = path.join(dir, `out-${crypto.randomBytes(6).toString('hex')}`);
  const settingsFile = `${out}.json`;
  fs.writeFileSync(settingsFile, JSON.stringify(settings || {}));
  const args = [path.join(__dirname, 'ownfonts', 'edit_font.py'), sourceOf(id), settingsFile, out, formats.join(','),
    `title=${readMeta(id)?.fontName || 'OwnFonts'}`, ...extraArgs(id), ...more];
  execFile('python3', args,
    { timeout: 60000 }, (err, stdout, stderr) => {
      fs.rmSync(settingsFile, { force: true });
      if (err) {
        console.error(`edit_font.py falló (${id}):`, stderr.toString().slice(-800));
        for (const f of formats) fs.rmSync(`${out}.${f}`, { force: true });
        return reject(new UserError('apply_fail'));
      }
      resolve(Object.fromEntries(formats.map(f => [f, `${out}.${f}`])));
    });
}));

const cleanup = files => Object.values(files).forEach(f => fs.rmSync(f, { force: true }));

// Ajustes aceptados (el script vuelve a limitar los valores)
const pickSettings = body => {
  const s = body?.settings;
  if (!s || typeof s !== 'object' || Array.isArray(s)) return {};
  const out = JSON.parse(JSON.stringify(s, (k, v) => (typeof v === 'string' ? v.slice(0, 16) : v)));
  delete out.previewChars;  // solo lo pone la vista previa (ver /:id/preview)
  return out;
};

// Estado de un complemento para el navegador
const addonInfo = (meta, kind) => {
  const a = meta[kind];
  if (!a) return null;
  if (a.status === 'processing' && Date.now() - a.updated > LIG_TIMEOUT_MS) {
    return { status: 'error', error: msg('interrupted') };
  }
  return { status: a.status, error: a.error, available: a.available || [], done: a.done, empty: a.empty };
};

const addonError = (output, kind) => {
  const { p } = ADDONS[kind];
  if (/PLANTILLA_NO_COINCIDE/.test(output)) return msg(`${p}_mismatch`);
  if (/SIN_DIBUJOS/.test(output)) return msg(`${p}_none`);
  if (/pbm_align/.test(output)) return msg(`${p}_align`);
  return msg(`${p}_read`);
};

module.exports = ({ fonts, community, privateDir, fontExists, isShared, keepFont, onFontSaved, pdfPageToPng, pdfPageCount, ownfontsDir, freeFonts = [], freeDir, communityFont = () => null, anon = null, publishCommunity = null }) => {
  const router = express.Router();
  // Licencia de una fuente libre del probador, como clave de LICENSES (server.js)
  const freeLicense = f => (/apache/i.test(f.license) ? 'apache' : 'ofl');

  // Plantillas de fuente (no complementos) y en qué página está cada carácter
  // (si se repite, vale la primera aparición, como en svg_to_fongorge.py)
  const FONT_TEMPLATES = new Map();
  for (const dir of fs.readdirSync(path.join(ownfontsDir, 'templates'), { withFileTypes: true })) {
    const mf = path.join(ownfontsDir, 'templates', dir.name, 'template.json');
    if (!dir.isDirectory() || !fs.existsSync(mf)) continue;
    const m = JSON.parse(fs.readFileSync(mf, 'utf8'));
    if (m.kind && m.kind !== 'font') continue;
    const pageOf = new Map();
    m.pages.forEach((pg, i) => pg.cells.forEach(c => {
      if (typeof c === 'string' && [...c].length === 1 && !pageOf.has(c.codePointAt(0))) pageOf.set(c.codePointAt(0), i + 1);
    }));
    FONT_TEMPLATES.set(m.id, { id: m.id, pages: m.pages.length, pageOf });
  }
  const templateList = () => [...FONT_TEMPLATES.values()]
    .map(t => ({ id: t.id, pages: t.pages }));

  // Caracteres pedidos -> códigos y páginas de la plantilla que hacen falta
  const retemplatePlan = (templateId, chars) => {
    const tpl = FONT_TEMPLATES.get(String(templateId || ''));
    if (!tpl) return null;
    const list = (Array.isArray(chars) ? chars : []).slice(0, RT_MAX_CHARS)
      .map(c => String(c)).filter(c => [...c].length === 1);
    const codes = [...new Set(list.map(c => c.codePointAt(0)))];
    const known = codes.filter(c => tpl.pageOf.has(c));
    const unknown = codes.filter(c => !tpl.pageOf.has(c)).map(c => String.fromCodePoint(c));
    const pages = [...new Set(known.map(c => tpl.pageOf.get(c)))].sort((a, b) => a - b);
    return { tpl, codes: known, unknown, pages };
  };

  const replacedList = meta => (Array.isArray(meta.replaced) ? meta.replaced : []);
  const pyRun = args => new Promise((resolve, reject) => execFile('python3',
    [path.join(ownfontsDir, 'edit_font.py'), ...args], { timeout: 60000 },
    (err, stdout, stderr) => (err ? reject(new Error(String(stderr).slice(-500))) : resolve(stdout.toString()))));
  // Quita una letra de las reemplazadas (al redibujarla o volver al original)
  const unreplace = async (id, name) => {
    const meta = readMeta(id);
    const hit = replacedList(meta || {}).find(r => r.name === name);
    if (!hit) return;
    await pyRun(['--unmerge', replacedPath(id), String(hit.code)]);
    updateMeta(id, { replaced: replacedList(readMeta(id)).filter(r => r.name !== name) });
  };
  router.use(auth.sameOrigin);

  // Acceso al documento: token de edición, dueño con sesión o admin (este,
  // solo en las compartidas con la comunidad: las guardadas son privadas)
  const access = (req, res, next) => {
    const meta = readMeta(req.params.id);
    if (!meta || !sourceOf(req.params.id)) {
      return res.status(404).json({ success: false, error: msg('edit_gone') });
    }
    const token = req.get('X-Edit-Token');
    const ok = (token && sha(token) === meta.tokenHash)
      || (req.user && meta.owner && meta.owner === req.user.id)
      || (auth.isAdmin(req.user) && meta.kind === 'generated' && !!meta.owner && isShared(meta.fontName));
    if (!ok) return res.status(403).json({ success: false, error: msg('edit_forbidden') });
    req.doc = { id: req.params.id, meta };
    next();
  };

  // Límite por IP para las vistas previas
  const hits = new Map();
  const limit = (req, res, next) => {
    const now = Date.now();
    const list = (hits.get(req.ip) || []).filter(t => t > now - 60e3);
    if (list.length >= 60) return res.status(429).json({ success: false, error: msg('too_many_previews') });
    list.push(now);
    hits.set(req.ip, list);
    next();
  };
  setInterval(() => hits.clear(), 10 * 60e3).unref();

  // Fuentes compartidas del usuario (o todas, si es admin) que se pueden editar
  router.get('/docs', (req, res) => {
    if (!req.user) return res.json({ docs: [] });
    const admin = auth.isAdmin(req.user);
    const docs = [];
    for (const id of fs.readdirSync(EDITOR_DIR)) {
      const meta = readMeta(id);
      if (meta?.kind === 'generated' && meta.owner && (meta.owner === req.user.id || (admin && isShared(meta.fontName)))) {
        docs.push({ id, fontName: meta.fontName, mine: meta.owner === req.user.id });
      }
    }
    res.set('Cache-Control', 'no-store').json({ docs: docs.sort((a, b) => a.fontName.localeCompare(b.fontName)) });
  });

  // Subir cualquier fuente para ajustarla y descargarla
  const upload = multer({
    dest: path.join(EDITOR_DIR, '.incoming'),
    limits: { fileSize: 10 * 1024 * 1024 },
    fileFilter: (req, file, cb) => cb(null, /\.(ttf|otf|woff2?)$/i.test(file.originalname))
  }).single('font');
  router.post('/upload', limit, (req, res) => upload(req, res, async err => {
    if (err || !req.file) {
      if (req.file) fs.rmSync(req.file.path, { force: true });
      return res.status(400).json({ success: false, error: msg(err?.code === 'LIMIT_FILE_SIZE' ? 'font_size' : 'font_type') });
    }
    const ext = req.file.originalname.split('.').pop().toLowerCase();
    const fontName = req.file.originalname.replace(/\.[^.]+$/, '').replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 64) || 'fuente';
    try {
      await makeStatic(req.file.path);
    } catch (e) {
      fs.rmSync(req.file.path, { force: true });
      return res.status(400).json({ success: false, error: msg('font_type') });
    }
    const { id, token } = createDoc({ file: req.file.path, ext, kind: 'upload', fontName });
    res.status(201).json({ success: true, id, token, fontName, kind: 'upload' });
  }));

  // Abrir en el editor una fuente libre del probador: se copia como documento
  // temporal. Límite propio por IP: no hay archivo que subir, pero se copia uno
  const freeHits = new Map();
  router.post('/free', async (req, res) => {
    const now = Date.now();
    const list = (freeHits.get(req.ip) || []).filter(t => t > now - 10 * 60e3);
    if (list.length >= 10) return res.status(429).json({ success: false, error: msg('too_many_previews') });
    // Fuente libre del probador ({ name }) o compartida por la comunidad ({ community })
    let src = null;
    let base = null;
    if (req.body?.community) {
      const c = communityFont(String(req.body.community));
      if (c) {
        src = c.file;
        base = { name: c.name, author: c.author, license: c.license, source: c.source };
      }
    } else {
      const f = freeFonts.find(x => x.name === String(req.body?.name || ''));
      const file = f && (f.ttf || f.woff2);
      if (file && freeDir) {
        src = path.join(freeDir, file);
        base = { name: f.name, author: f.author, license: freeLicense(f), source: f.source };
      }
    }
    if (!src || !fs.existsSync(src)) {
      return res.status(404).json({ success: false, error: msg('font_not_found') });
    }
    list.push(now);
    freeHits.set(req.ip, list);
    const tmp = path.join(EDITOR_DIR, '.incoming', `free-${crypto.randomBytes(8).toString('hex')}`);
    fs.mkdirSync(path.dirname(tmp), { recursive: true });
    fs.copyFileSync(src, tmp);
    try {
      await makeStatic(tmp);
    } catch (e) {
      fs.rmSync(tmp, { force: true });
      console.error(`Fuente libre ${base.name}:`, e.message);
      return res.status(422).json({ success: false, error: msg('internal') });
    }
    const fontName = base.name.replace(/[^A-Za-z0-9_-]/g, '') || 'fuente';
    const { id, token } = createDoc({ file: tmp, ext: src.split('.').pop().toLowerCase(), kind: 'free', fontName });
    updateMeta(id, { base });
    res.status(201).json({ success: true, id, token, fontName, kind: 'free' });
  });
  setInterval(() => freeHits.clear(), 30 * 60e3).unref();

  // Se calcula una vez y se guarda; las fuentes libres ya la traen en su ficha
  const scriptOf = async (id, meta) => {
    if (meta.script) return meta.script;
    const free = meta.base && freeFonts.find(f => f.name === meta.base.name);
    const script = free?.script || await detectScript(sourceOf(id));
    updateMeta(id, { script });
    return script;
  };

  router.get('/:id', access, async (req, res) => {
    const { meta } = req.doc;
    const script = await scriptOf(req.doc.id, meta);
    res.set('Cache-Control', 'no-store').json({
      success: true, id: req.doc.id, fontName: meta.fontName, kind: meta.kind,
      canSave: meta.kind === 'generated' && fontExists(meta.fontName), settings: meta.settings,
      versions: meta.versions || [],
      base: meta.base || null,
      script,
      // Temporal (caduca a las 72 h): con sesión se puede guardar en la cuenta
      canKeep: meta.kind === 'generated' && fs.existsSync(path.join(fonts, `${meta.fontName}.ttf`)),
      missing: meta.missing || [],
      drawn: drawnList(req.doc.id),
      added: Object.keys(readAdded(req.doc.id)),
      ...(meta.kind === 'generated'
        ? {
          ...Object.fromEntries(Object.keys(ADDONS).map(k => [k, addonInfo(meta, k)])),
          replaced: replacedList(meta).map(r => r.name),
          retemplate: addonInfo(meta, 'retemplate'),
          template: meta.template || null,
          templates: templateList()
        }
        : {})
    });
  });

  // Complementos: se sube su plantilla dibujada (imagen o PDF, 1 página)
  const addonUpload = multer({
    dest: path.join(EDITOR_DIR, '.incoming'),
    limits: { fileSize: 25 * 1024 * 1024 },
    fileFilter: (req, file, cb) => cb(null, /\.(png|jpe?g|pdf)$/i.test(file.originalname))
  }).single('page');

  const processAddon = async (id, kind, file, isPdf) => {
    const tmp = [file];
    const fail = error => updateMeta(id, { [kind]: { status: 'error', error, updated: Date.now() } });
    try {
      let png = `${file}.png`;
      if (isPdf) {
        png = await pdfPageToPng(file, 1);
      } else {
        fs.renameSync(file, png);
      }
      tmp.push(png);
      const name = `${kind}_${crypto.randomBytes(6).toString('hex')}`;
      const output = await withAddonSlot(() => new Promise(resolve => {
        execFile('bash', [path.join(ownfontsDir, 'OwnFonts-node.sh'), ADDONS[kind].template, name, png], {
          cwd: ownfontsDir,
          env: { ...process.env, PATH: '/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin', OWNFONTS_OUTPUT_DIR: docDir(id) },
          timeout: 300000
        }, (err, stdout) => resolve(err ? `ERROR:${stdout}` : stdout.toString().trim()));
      }));
      const made = path.join(docDir(id), `${name}.sfd`);
      if (output.startsWith('ERROR:') || !fs.existsSync(made)) {
        fs.rmSync(made, { force: true });
        console.error(`${kind} (${id}):`, output.slice(-300));
        return fail(addonError(output, kind));
      }
      fs.renameSync(made, addonPath(id, kind));
      const list = await new Promise(resolve => execFile('python3',
        [path.join(ownfontsDir, 'edit_font.py'), '--list', addonPath(id, kind)], { timeout: 30000 },
        (err, stdout) => { try { resolve(JSON.parse(stdout)); } catch { resolve([]); } }));
      updateMeta(id, { [kind]: { status: 'ready', available: list, updated: Date.now() } });
    } catch (err) {
      console.error(`${kind} (${id}):`, err.message);
      fail(msg('process_fail'));
    } finally {
      for (const f of tmp) fs.rmSync(f, { force: true });
    }
  };

  for (const kind of Object.keys(ADDONS)) {
    router.post(`/:id/${kind}`, limit, access, (req, res) => addonUpload(req, res, err => {
      const fail = (code, error) => {
        if (req.file) fs.rmSync(req.file.path, { force: true });
        res.status(code).json({ success: false, error });
      };
      const { p } = ADDONS[kind];
      if (err || !req.file) {
        return fail(400, msg(err?.code === 'LIMIT_FILE_SIZE' ? 'addon_size' : `${p}_type`));
      }
      const { id, meta } = req.doc;
      if (meta.kind !== 'generated') return fail(400, msg(`${p}_only_generated`));
      if (addonInfo(readMeta(id), kind)?.status === 'processing') return fail(409, msg(`${p}_busy`));
      updateMeta(id, { [kind]: { status: 'processing', updated: Date.now() } });
      processAddon(id, kind, req.file.path, /\.pdf$/i.test(req.file.originalname));
      res.status(202).json({ success: true, [kind]: { status: 'processing' } });
    }));

    router.delete(`/:id/${kind}`, access, (req, res) => {
      const { id } = req.doc;
      if (addonInfo(readMeta(id), kind)?.status === 'processing') return res.status(409).json({ success: false, error: msg('wait_processing') });
      fs.rmSync(addonPath(id, kind), { force: true });
      updateMeta(id, { [kind]: null });
      res.json({ success: true });
    });
  }

  // ---------- corrección de letras ----------
  // Lista de glifos (con los complementos según los ajustes guardados)
  router.get('/:id/glyphs', limit, access, async (req, res) => {
    try {
      const { glyphs, width, guides } = await runQuery(req.doc.id, req.doc.meta.settings || {}, '--glyphs');
      res.set('Cache-Control', 'no-store').json({ success: true, glyphs, width, guides, added: Object.keys(readAdded(req.doc.id)) });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Contorno de un glifo para el lienzo (antes de subir/bajar y escalar)
  router.post('/:id/glyph-view', limit, access, async (req, res) => {
    const name = String(req.body?.name || '');
    if (!validGlyph(name)) return res.status(400).json({ success: false, error: msg('glyph_unknown') });
    try {
      // fx: la letra con sus ajustes y efectos (capa del visor), si no la del lienzo
      const glyph = await runQuery(req.doc.id, pickSettings(req.body), `${req.body?.fx ? '--glyphfx' : '--glyph'}=${name}`);
      if (glyph.error) return res.status(404).json({ success: false, error: msg('glyph_unknown') });
      res.json({ success: true, glyph, drawn: drawnList(req.doc.id).includes(name) });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Lo dibujado en el lienzo (PNG en blanco y negro) se vectoriza con potrace
  const glyphUpload = multer({
    dest: path.join(EDITOR_DIR, '.incoming'),
    limits: { fileSize: 2 * 1024 * 1024 },
    fileFilter: (req, file, cb) => cb(null, file.mimetype === 'image/png')
  }).single('image');
  const run = (cmd, args) => new Promise((resolve, reject) =>
    execFile(cmd, args, { timeout: 30000 }, e => (e ? reject(e) : resolve())));
  const traceToSvg = async tmp => {
    await run('convert', [`png:${tmp}`, '-background', 'white', '-alpha', 'remove', '-alpha', 'off',
      '-resize', '600x600!', '-colorspace', 'Gray', '-threshold', '50%', `pbm:${tmp}.pbm`]);
    await run('potrace', [`${tmp}.pbm`, '-s', '-a', '1', '-t', '4', '-O', '0.5', '-o', `${tmp}.svg`]);
    return `${tmp}.svg`;
  };
  const cleanTmp = tmp => { if (tmp) for (const f of [tmp, `${tmp}.pbm`, `${tmp}.svg`]) fs.rmSync(f, { force: true }); };
  const glyphState = id => ({
    success: true, drawn: drawnList(id), replaced: replacedList(readMeta(id)).map(r => r.name),
    added: Object.keys(readAdded(id))
  });

  // Letra nueva (code): el nombre tiene que ser el suyo y la fuente no debe tenerla ya
  // (salvo que sea una añadida antes, que se vuelve a guardar)
  const checkNew = async (req, name, codeIn) => {
    if (codeIn === undefined || codeIn === null || codeIn === '') return null;
    const code = drawableCode(codeIn);
    if (code === null || nameForCode(code) !== name) throw new UserError('glyph_unknown');
    if (!readAdded(req.doc.id)[name]) {
      const { glyphs } = await runQuery(req.doc.id, req.doc.meta.settings || {}, '--glyphs');
      if (glyphs.some(g => g.name === name || g.char === String.fromCodePoint(code))) {
        throw Object.assign(new UserError('glyph_exists'), { status: 409 });
      }
    }
    return code;
  };
  const registerNew = (id, name, code, width) => {
    if (code === null) return;
    writeAdded(id, { ...readAdded(id), [name]: { code, width: glyphWidth(width) } });
  };

  router.post('/:id/glyph/:name', limit, access, (req, res) => glyphUpload(req, res, async err => {
    const name = req.params.name;
    const tmp = req.file?.path;
    const done = (code, body) => { cleanTmp(tmp); res.status(code).json(body); };
    if (err || !tmp || !validGlyph(name)) return done(400, { success: false, error: msg('glyph_image') });
    let code;
    try {
      code = await checkNew(req, name, req.body?.code);
    } catch (e) {
      return done(e.msg ? e.status || 400 : 422, { success: false, error: e.msg || msg('glyph_image') });
    }
    try {
      const svg = await traceToSvg(tmp);
      fs.mkdirSync(drawnDir(req.doc.id), { recursive: true });
      removeDrawn(req.doc.id, name);
      fs.renameSync(svg, path.join(drawnDir(req.doc.id), `${name}.svg`));
      registerNew(req.doc.id, name, code, req.body?.width);
      await unreplace(req.doc.id, name);   // lo último gana
      done(200, glyphState(req.doc.id));
    } catch (e) {
      console.error(`Dibujo de ${name} (${req.doc.id}):`, e.message);
      done(422, { success: false, error: msg('glyph_image') });
    }
  }));

  // Del lápiz a los nodos: vectoriza el dibujo y devuelve sus contornos (no guarda nada)
  router.post('/:id/glyph-trace', limit, access, (req, res) => glyphUpload(req, res, async err => {
    const tmp = req.file?.path;
    const done = (code, body) => { cleanTmp(tmp); res.status(code).json(body); };
    if (err || !tmp) return done(400, { success: false, error: msg('glyph_image') });
    try {
      const svg = await traceToSvg(tmp);
      const { contours } = await runQuery(req.doc.id, {}, `--trace=${svg}`);
      done(200, { success: true, contours });
    } catch (e) {
      console.error(`Vectorizar dibujo (${req.doc.id}):`, e.message);
      done(422, { success: false, error: msg('glyph_image') });
    }
  }));

  // Contornos retocados con el editor de nodos
  router.post('/:id/glyph-outline/:name', limit, access, async (req, res) => {
    const name = req.params.name;
    const contours = cleanContours(req.body?.contours);
    if (!validGlyph(name) || !contours) return res.status(400).json({ success: false, error: msg('outline_bad') });
    if (readMeta(req.doc.id)?.retemplate?.status === 'processing') {
      return res.status(409).json({ success: false, error: msg('wait_processing') });
    }
    try {
      const code = await checkNew(req, name, req.body?.code);
      fs.mkdirSync(drawnDir(req.doc.id), { recursive: true });
      removeDrawn(req.doc.id, name);
      auth.writeJson(path.join(drawnDir(req.doc.id), `${name}.json`), { contours });
      registerNew(req.doc.id, name, code, req.body?.width);
      await unreplace(req.doc.id, name);   // lo último gana
      res.json(glyphState(req.doc.id));
    } catch (e) {
      if (e.msg) return res.status(e.status || 400).json({ success: false, error: e.msg });
      console.error(`Nodos de ${name} (${req.doc.id}):`, e.message);
      res.status(500).json({ success: false, error: msg('internal') });
    }
  });

  // Simplificar el trazado del editor de nodos: menos nodos, misma forma (no guarda nada)
  router.post('/:id/glyph-simplify', limit, access, async (req, res) => {
    const contours = cleanContours(req.body?.contours);
    if (!contours) return res.status(400).json({ success: false, error: msg('outline_bad') });
    const amount = Math.min(20, Math.max(1, Number(req.body?.amount) || 6));
    try {
      const out = await runQuery(req.doc.id, { contours }, `--simplify=${amount}`);
      res.json({ success: true, contours: out.contours });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Acentuada nueva compuesta con su letra base y el acento (no guarda nada:
  // el resultado se abre en el editor de nodos)
  router.post('/:id/glyph-compose', limit, access, async (req, res) => {
    const chars = [...String(req.body?.char || '')];
    const code = chars.length === 1 ? drawableCode(chars[0].codePointAt(0)) : null;
    if (code === null) return res.status(400).json({ success: false, error: msg('glyph_unknown') });
    try {
      const out = await runQuery(req.doc.id, req.doc.meta.settings || {}, `--compose=${code}`);
      if (out.error === 'exists') return res.status(409).json({ success: false, error: msg('glyph_exists') });
      if (out.error) return res.status(422).json({ success: false, error: msg('compose_fail') });
      res.json({ success: true, name: nameForCode(code), code, contours: out.contours, width: out.width });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Volver al glifo original (una letra añadida se quita)
  router.delete('/:id/glyph/:name', access, async (req, res) => {
    const name = req.params.name;
    if (!validGlyph(name)) return res.status(400).json({ success: false, error: msg('glyph_unknown') });
    if (readMeta(req.doc.id)?.retemplate?.status === 'processing') {
      return res.status(409).json({ success: false, error: msg('wait_processing') });
    }
    removeDrawn(req.doc.id, name);
    const added = readAdded(req.doc.id);
    if (added[name]) { delete added[name]; writeAdded(req.doc.id, added); }
    try {
      await unreplace(req.doc.id, name);
    } catch (e) {
      console.error(`Revertir ${name} (${req.doc.id}):`, e.message);
      return res.status(500).json({ success: false, error: msg('internal') });
    }
    res.json(glyphState(req.doc.id));
  });

  // ---------- reemplazar letras subiendo otra vez la plantilla ----------
  const parseChars = v => {
    if (Array.isArray(v)) return v;
    try { const a = JSON.parse(String(v || '[]')); return Array.isArray(a) ? a : []; } catch { return []; }
  };

  // Qué páginas hay que subir para esas letras
  router.post('/:id/retemplate/plan', limit, access, (req, res) => {
    const plan = retemplatePlan(req.body?.template, parseChars(req.body?.chars));
    if (!plan) return res.status(400).json({ success: false, error: msg('template_unknown') });
    res.json({ success: true, pages: plan.pages, unknown: plan.unknown, count: plan.codes.length });
  });

  const rtUpload = multer({
    dest: path.join(EDITOR_DIR, '.incoming'),
    limits: { fileSize: 25 * 1024 * 1024, files: 10 },
    fileFilter: (req, file, cb) => cb(null, /\.(png|jpe?g|pdf)$/i.test(file.originalname))
  }).array('pages', 10);

  const rtError = output => {
    const m = output.match(/PLANTILLA_NO_COINCIDE\|(\d+)/);
    if (m) return msg('rt_mismatch', { page: m[1] });
    if (/SIN_DIBUJOS/.test(output)) return msg('rt_none');
    const a = output.match(/pbm_align p\S* (\d+)/);
    if (a) return msg('rt_align', { page: a[1] });
    return msg('rt_read');
  };

  const processRetemplate = async (id, plan, files) => {
    const tmp = files.map(f => f.path);
    const work = path.join(docDir(id), `rt-${crypto.randomBytes(6).toString('hex')}`);
    const fail = error => updateMeta(id, { retemplate: { status: 'error', error, updated: Date.now() } });
    try {
      // Una imagen por página necesaria, o un PDF: con la plantilla entera se
      // toman esas páginas por número; si no, sus primeras páginas en orden
      let pngs = [];
      if (files.length === 1 && /\.pdf$/i.test(files[0].originalname)) {
        const pdf = files[0].path;
        const count = await pdfPageCount(pdf);
        if (count < plan.pages.length) return fail(msg('rt_pages', { n: plan.pages.length, pages: plan.pages.join(', ') }));
        const pick = count >= plan.tpl.pages ? plan.pages : plan.pages.map((_, i) => i + 1);
        for (const page of pick) pngs.push(await pdfPageToPng(pdf, page));
      } else {
        for (const f of files) {
          const png = `${f.path}.${/\.pdf$/i.test(f.originalname) ? 'pdf' : 'img'}`;
          fs.renameSync(f.path, png);
          tmp.push(png);
          pngs.push(/\.pdf$/.test(png) ? await pdfPageToPng(png, 1) : png);
        }
      }
      tmp.push(...pngs);
      fs.mkdirSync(work, { recursive: true });
      const name = `rt_${crypto.randomBytes(6).toString('hex')}`;
      const output = await withAddonSlot(() => new Promise(resolve => {
        execFile('bash', [path.join(ownfontsDir, 'OwnFonts-node.sh'), plan.tpl.id, name, ...pngs], {
          cwd: ownfontsDir,
          env: {
            ...process.env, PATH: '/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin',
            OWNFONTS_OUTPUT_DIR: work, OWNFONTS_PAGES: plan.pages.join(',')
          },
          timeout: 300000
        }, (err, stdout) => resolve(err ? `ERROR:${stdout}` : stdout.toString().trim()));
      }));
      const made = path.join(work, `${name}.sfd`);
      if (output.startsWith('ERROR:') || !fs.existsSync(made)) {
        console.error(`retemplate (${id}):`, output.slice(-300));
        return fail(rtError(output));
      }
      const result = JSON.parse((await pyRun(['--merge', made, replacedPath(id), sourceOf(id), ...plan.codes.map(String)]))
        .trim().split('\n').pop());
      if (!result.done.length) return fail(msg('rt_none'));
      // Lo último gana: se quitan los redibujos de esas letras (también si se añadieron
      // en el editor con otro nombre: cuenta el código)
      const added = readAdded(id);
      for (const r of result.done) {
        removeDrawn(id, r.name);
        for (const [n, v] of Object.entries(added)) {
          if (v.code === r.code) { removeDrawn(id, n); delete added[n]; }
        }
      }
      writeAdded(id, added);
      const names = new Set(result.done.map(r => r.name));
      const replaced = [...replacedList(readMeta(id)).filter(r => !names.has(r.name)), ...result.done];
      const chr = c => String.fromCodePoint(c);
      updateMeta(id, {
        replaced,
        retemplate: {
          status: 'ready', updated: Date.now(),
          done: result.done.map(r => chr(r.code)), empty: result.empty.map(chr)
        }
      });
    } catch (err) {
      console.error(`retemplate (${id}):`, err.message);
      fail(msg('process_fail'));
    } finally {
      for (const f of tmp) fs.rmSync(f, { force: true });
      fs.rmSync(work, { recursive: true, force: true });
    }
  };

  router.post('/:id/retemplate', limit, access, (req, res) => rtUpload(req, res, err => {
    const files = req.files || [];
    const fail = (code, error) => {
      for (const f of files) fs.rmSync(f.path, { force: true });
      res.status(code).json({ success: false, error });
    };
    if (err) return fail(400, msg(err.code === 'LIMIT_FILE_SIZE' ? 'addon_size' : 'rt_type'));
    const { id, meta } = req.doc;
    if (meta.kind !== 'generated') return fail(400, msg('rt_only_generated'));
    const plan = retemplatePlan(req.body?.template, parseChars(req.body?.chars));
    if (!plan) return fail(400, msg('template_unknown'));
    if (!plan.codes.length) return fail(400, msg('rt_chars'));
    if (!files.length) return fail(400, msg('rt_type'));
    const onePdf = files.length === 1 && /\.pdf$/i.test(files[0].originalname);
    if (!onePdf && files.length !== plan.pages.length) {
      return fail(400, msg('rt_pages', { n: plan.pages.length, pages: plan.pages.join(', ') }));
    }
    if (addonInfo(readMeta(id), 'retemplate')?.status === 'processing') {
      return fail(409, msg('rt_busy'));
    }
    updateMeta(id, { retemplate: { status: 'processing', updated: Date.now() } });
    processRetemplate(id, plan, files);
    res.status(202).json({ success: true, retemplate: { status: 'processing' }, pages: plan.pages });
  }));

  // Vista previa: WOFF2 en base64 (se carga con FontFace en el navegador)
  router.post('/:id/preview', limit, access, async (req, res) => {
    try {
      // Con los caracteres del cuadro de prueba, los efectos de estilo solo se
      // aplican a esas letras (la vista previa no enseña más; ahorra segundos)
      const settings = pickSettings(req.body);
      const chars = req.body?.previewChars;
      if (Array.isArray(chars)) settings.previewChars = chars.filter(c => typeof c === 'string').map(c => c.slice(0, 2)).slice(0, 300);
      const files = await runEdit(req.doc.id, settings, ['woff2']);
      const data = fs.readFileSync(files.woff2).toString('base64');
      cleanup(files);
      res.json({ success: true, woff2: data });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Descargar con los ajustes aplicados (sin guardar). Sin ajustes en la
  // petición se usan los guardados: así la muestra en PDF del panel de
  // resultados enseña la fuente tal como se descarga.
  router.post('/:id/export/:format', limit, access, async (req, res) => {
    const format = req.params.format;
    if (!EXPORTS.includes(format)) return res.status(400).json({ success: false, error: msg('format_invalid') });
    try {
      const { meta } = req.doc;
      const settings = req.body?.settings ? pickSettings(req.body) : (meta.settings || {});
      // Una versión con nombre se descarga con ese nombre (archivo y, si se puede,
      // familia: así se instala junto a la original). Con una fuente libre OFL, la
      // familia no puede contener el nombre original (ver save-as)
      const name = slug(versionName(req.body?.name));
      const squash = v => String(v ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
      const rename = name && !(meta.base?.license === 'ofl' && squash(name).includes(squash(meta.base.name)));
      const files = await runEdit(req.doc.id, settings, [format], rename ? [`family=${name}`] : []);
      res.set('Content-Type', MIME[format]);
      res.download(files[format], `${name || meta.fontName}.${format}`, () => cleanup(files));
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Guardar: reemplaza los archivos publicados de la fuente generada
  // Versiones con nombre: copias de los ajustes (espaciado, kerning, efectos...)
  // dentro del documento. Las letras redibujadas o reemplazadas son comunes a
  // todas. Mismo nombre = se reemplaza; como mucho MAX_VERSIONS (sale la más antigua).
  const MAX_VERSIONS = 30;
  const versionName = v => String(v ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 40);
  router.post('/:id/versions', limit, access, (req, res) => {
    const meta = readMeta(req.doc.id);
    const name = versionName(req.body?.name) || new Date().toISOString().slice(0, 16).replace('T', ' ');
    const versions = (meta.versions || []).filter(v => v.name !== name);
    versions.push({ name, created: new Date().toISOString(), settings: pickSettings(req.body) });
    updateMeta(req.doc.id, { versions: versions.slice(-MAX_VERSIONS) });
    res.json({ success: true, name, versions: versions.slice(-MAX_VERSIONS) });
  });
  router.delete('/:id/versions/:name', access, (req, res) => {
    const meta = readMeta(req.doc.id);
    const name = versionName(req.params.name);
    const versions = (meta.versions || []).filter(v => v.name !== name);
    updateMeta(req.doc.id, { versions });
    res.json({ success: true, versions });
  });

  // Guardar como fuente nueva: aplica los ajustes, la guarda en la cuenta con
  // otro nombre (aparece en «Mis fuentes») y le crea su propio documento del
  // editor (copia del dibujo, complementos y letras corregidas)
  const slug = v => String(v ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^A-Za-z0-9_-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48);
  router.post('/:id/save-as', limit, access, auth.requireUser, async (req, res) => {
    const { id, meta } = req.doc;
    if (!['generated', 'free'].includes(meta.kind)) return res.status(400).json({ success: false, error: msg('cannot_save') });
    // Una fuente libre se guarda con otro nombre: la OFL no deja usar el
    // original (nombre reservado) en una versión modificada
    const squash = v => String(v ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
    if (meta.base && (!slug(req.body?.name) || (meta.base.license === 'ofl' && squash(req.body.name).includes(squash(meta.base.name))))) {
      return res.status(400).json({ success: false, error: msg('saveas_rename', { name: meta.base.name }) });
    }
    let base = slug(req.body?.name) || `fuente_${Date.now()}`;
    let name = base;
    for (let n = 2; fontExists(name); n++) name = `${base}_${n}`;
    let files = null;
    try {
      const settings = pickSettings(req.body);
      files = await runEdit(id, settings, FORMATS, [`family=${name}`]);
      for (const f of FORMATS) auth.moveFile(files[f], path.join(fonts, `${name}.${f}`));
      files = null;
      keepFont(name, req.user.id, meta.base ? { base: meta.base } : undefined);   // a privadas + registro + límite por cuenta
      // Documento propio: copia de la carpeta del original, sin versiones
      const newId = crypto.randomUUID();
      fs.cpSync(docDir(id), docDir(newId), { recursive: true, filter: src => !/^(out|q)-/.test(path.basename(src)) });
      const token = crypto.randomBytes(24).toString('base64url');
      writeMeta(newId, { ...readMeta(id), kind: 'generated', fontName: name, owner: req.user.id, tokenHash: sha(token), settings,
        versions: [], created: new Date().toISOString() });
      onFontSaved?.(name);
      res.json({ success: true, fontName: name, id: newId, token });
    } catch (err) {
      if (files) cleanup(files);
      for (const f of FORMATS) fs.rmSync(path.join(fonts, `${name}.${f}`), { force: true });
      res.status(err.msg ? 400 : 422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Publicar en la comunidad sin sesión, como «Desconocido»: con otro nombre, la
  // licencia elegida (o la de la fuente original) y la confirmación de que luego
  // no se podrá quitar; pocas por IP y día (ver anon en server.js)
  router.post('/:id/publish', limit, access, async (req, res) => {
    const { id, meta } = req.doc;
    if (!publishCommunity || !anon) return res.status(404).json({ success: false, error: msg('font_not_found') });
    if (!['generated', 'free'].includes(meta.kind)) return res.status(400).json({ success: false, error: msg('cannot_save') });
    if (!(req.body?.anonOk === true || req.body?.anonOk === 'on')) return res.status(400).json({ success: false, error: msg('anon_confirm') });
    if (!anon.allowed(req)) return res.status(429).json({ success: false, error: msg('anon_limit', { max: anon.max }) });
    const squash = v => String(v ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
    if (!slug(req.body?.name)) return res.status(400).json({ success: false, error: msg('anon_name') });
    if (meta.base && meta.base.license === 'ofl' && squash(req.body.name).includes(squash(meta.base.name))) {
      return res.status(400).json({ success: false, error: msg('saveas_rename', { name: meta.base.name }) });
    }
    const base = slug(req.body.name);
    let name = base;
    for (let n = 2; fontExists(name); n++) name = `${base}_${n}`;
    let files = null;
    try {
      files = await runEdit(id, pickSettings(req.body), FORMATS, [`family=${name}`]);
      await publishCommunity(name, files, { license: req.body?.license, base: meta.base || null });
      files = null;
      anon.counted(req);
      res.json({ success: true, fontName: name });
    } catch (err) {
      if (files) cleanup(files);
      res.status(err.msg ? 400 : 422).json({ success: false, error: err.msg || err.message });
    }
  });

  router.post('/:id/save', limit, access, async (req, res) => {
    const { id, meta } = req.doc;
    if (meta.kind !== 'generated') return res.status(400).json({ success: false, error: msg('cannot_save') });
    const dir = [community, privateDir, fonts].find(d => fs.existsSync(path.join(d, `${meta.fontName}.ttf`)));
    if (!dir) return res.status(404).json({ success: false, error: msg('font_gone') });
    try {
      const settings = pickSettings(req.body);
      const files = await runEdit(id, settings, FORMATS);
      for (const f of FORMATS) {
        const target = path.join(dir, `${meta.fontName}.${f}`);
        const mtime = fs.existsSync(target) ? fs.statSync(target).mtime : new Date();
        auth.moveFile(files[f], target);
        // Las privadas conservan su fecha: guardar no alarga las 72 h
        if (dir === fonts) fs.utimesSync(target, mtime, mtime);
      }
      updateMeta(id, { settings });
      onFontSaved?.(meta.fontName);
      res.json({ success: true });
    } catch (err) {
      res.status(422).json({ success: false, error: err.msg || err.message });
    }
  });

  // Guardar en la cuenta una fuente temporal (quien la generó, con sesión)
  router.post('/:id/keep', limit, access, auth.requireUser, (req, res) => {
    const { id, meta } = req.doc;
    if (meta.kind !== 'generated') return res.status(400).json({ success: false, error: msg('cannot_save') });
    try {
      keepFont(meta.fontName, req.user.id);
      updateMeta(id, { owner: req.user.id });
      res.json({ success: true });
    } catch (err) {
      res.status(err.msg ? 409 : 500).json({ success: false, error: err.msg || msg('internal') });
    }
  });

  return { router, createDoc, findDocByFont, removeDoc, purgeDocs, readMeta };
};
