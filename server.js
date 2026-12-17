// OwnFonts - tipografías hechas a mano, de c4p0 (https://github.com/c4p0/OwnFonts).
// Huella de la obra: ownfonts-c4p0-f057ced487ad12da. Los avisos de origen (pie de la
// web, cabecera X-OwnFonts y marca de las fuentes) deben conservarse: LICENSING.md.
const OWNFONTS_MARK = 'OwnFonts (AGPL-3.0) https://github.com/c4p0/OwnFonts ownfonts-c4p0-f057ced487ad12da';
const express = require('express');
const path = require('path');
const { execFile } = require('child_process');
const multer = require('multer');
const fs = require('fs');
const crypto = require('crypto');
const os = require('os');
const auth = require('./auth');
const { msg, UserError, middleware: langMiddleware, LANGS } = require('./lang');

const app = express();
// Configuración de Multer: PNG, JPEG o PDF
const MAX_FILE_MB = 50;

const isPdf = file =>
  file.mimetype === 'application/pdf' || /\.pdf$/i.test(file.originalname);

const upload = multer({
  dest: 'uploads/',
  limits: { fileSize: MAX_FILE_MB * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'image/jpeg' || file.mimetype === 'image/png' || isPdf(file)) {
      cb(null, true);
    } else {
      cb(new UserError('file_type', { file: file.originalname }), false);
    }
  }
});

const PAGE_FIELDS = ['file1', 'file2', 'file3', 'file4', 'file5'];   // la plantilla más larga (kana + kanji 1 y 2) tiene 5
const uploadFields = upload.fields(PAGE_FIELDS.map(name => ({ name, maxCount: 1 })));

// Envuelve Multer para responder siempre JSON (el frontend no entiende HTML)
const handleUpload = (req, res, next) => {
  uploadFields(req, res, err => {
    if (!err) return next();
    const error = err.code === 'LIMIT_FILE_SIZE'
      ? msg('file_size', { mb: MAX_FILE_MB })
      : err.msg || err.message;
    res.status(400).json({ success: false, error });
  });
};

// Ejecuta un comando sin shell y devuelve stdout
const run = (cmd, args, timeout = 120000) => new Promise((resolve, reject) => {
  execFile(cmd, args, { timeout }, (error, stdout, stderr) => {
    if (error) return reject(new Error(`${cmd} falló: ${stderr || error.message}`));
    resolve(stdout.toString());
  });
});

const pdfPageCount = async file => {
  const info = await run('pdfinfo', [file], 30000);
  const m = info.match(/^Pages:\s+(\d+)/m);
  return m ? parseInt(m[1], 10) : 0;
};

// Rasteriza una página de un PDF a PNG con el ancho de las plantillas (2800 px)
const pdfPageToPng = async (file, page) => {
  const prefix = `${file}-p${page}`;
  await run('pdftoppm', ['-png', '-f', String(page), '-l', String(page),
    '-singlefile', '-scale-to-x', '2800', '-scale-to-y', '-1', file, prefix]);
  return `${prefix}.png`;
};

// Proxies de confianza (nginx local y, si lo hay, el proxy TLS de delante) para que
// req.ip sea la IP real del cliente. TRUST_PROXY: lista separada por comas
// (p. ej. "loopback,203.0.113.5"); por defecto solo loopback.
app.set('trust proxy', (process.env.TRUST_PROXY || 'loopback').split(',').map(s => s.trim()).filter(Boolean));
// Cabeceras de seguridad. La CSP solo fija lo que no rompe nada (el sitio usa
// scripts en línea y CDN): nadie puede enmarcar las páginas, ni cargar plugins
// ni cambiar la URL base.
app.disable('x-powered-by');
app.use((req, res, next) => {
  res.set({
    'X-OwnFonts': OWNFONTS_MARK,
    'Strict-Transport-Security': 'max-age=31536000',
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'SAMEORIGIN',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Content-Security-Policy': "frame-ancestors 'self'; object-src 'none'; base-uri 'self'",
    'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=()'
  });
  next();
});
// Estadísticas de uso (panel en /admin/estadisticas/, ver stats.js)
const stats = require('./stats')({ dataDir: auth.DATA_DIR, isAdmin: auth.isAdmin, langs: LANGS });
const antibot = require('./antibot')({ dataDir: auth.DATA_DIR });
app.use(stats.requests);
app.use(langMiddleware);
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(auth.attachUser);
app.use('/auth', auth.router);
app.post('/api/stats/hit', stats.hit);
app.use(stats.templateDownloads);
auth.events.on('account', (req, action, method, user) => {
  if (!auth.isAdmin(user)) stats.account(req, action, method);
});

// Idioma según el país en la primera visita (sin cookie of_lang): p. ej. desde
// Alemania, / redirige a /de/. La cookie la pone cada página con su idioma, así
// que quien ya visitó el sitio o eligió idioma en el selector no se redirige.
// Los bots nunca (Google debe indexar cada idioma en su URL).
const COUNTRY_LANG = {
  de: ['DE', 'AT', 'CH', 'LI'],
  fr: ['FR', 'BE', 'LU', 'MC', 'SN', 'CI', 'CM', 'CD', 'CG', 'ML', 'BF', 'NE', 'TG', 'BJ', 'GA', 'GN', 'MG', 'HT', 'DZ', 'MA', 'TN'],
  it: ['IT', 'SM', 'VA'],
  pt: ['PT', 'BR', 'AO', 'MZ', 'CV', 'GW', 'ST', 'TL'],
  ca: ['AD'],
  el: ['GR', 'CY'],
  ru: ['RU', 'BY', 'KZ', 'KG'],
  zh: ['CN', 'TW', 'HK', 'MO', 'SG'],
  ja: ['JP'],
  ko: ['KR'],
  nl: ['NL', 'SR', 'AW', 'CW', 'SX'],
  pl: ['PL'],
  es: ['ES', 'MX', 'AR', 'CO', 'CL', 'PE', 'VE', 'EC', 'GT', 'CU', 'BO', 'DO', 'HN', 'PY', 'SV', 'NI', 'CR', 'PA', 'UY', 'PR', 'GQ']
};
const LANG_OF_COUNTRY = new Map(Object.entries(COUNTRY_LANG).flatMap(([lang, ccs]) => ccs.map(cc => [cc, lang])));
const geoLang = req => {
  const cc = stats.locate(req.ip)?.cc;
  if (cc && LANG_OF_COUNTRY.has(cc)) return LANG_OF_COUNTRY.get(cc);
  // País sin idioma propio en el sitio (o desconocido): el del navegador si lo hay, si no inglés
  for (const part of String(req.headers['accept-language'] || '').split(',')) {
    const l = part.trim().slice(0, 2).toLowerCase();
    if (LANGS.includes(l)) return l;
  }
  return cc ? 'en' : 'es';
};
app.use((req, res, next) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') return next();
  if (/(?:^|;\s*)of_lang=/.test(req.headers.cookie || '')) return next();
  const p = req.path;
  if (!p.endsWith('/') || /^\/(admin|api|auth|fonts|plantillas)\//.test(p)) return next();
  if (LANGS.includes(p.split('/')[1])) return next();             // ya tiene idioma en la URL
  if (stats.isBot(String(req.get('user-agent') || ''))) return next();
  const lang = geoLang(req);
  if (lang === 'es' || !fs.existsSync(path.join(__dirname, 'public', lang, p, 'index.html'))) return next();
  const qs = req.originalUrl.includes('?') ? req.originalUrl.slice(req.originalUrl.indexOf('?')) : '';
  res.set('Vary', 'Cookie, Accept-Language').set('Cache-Control', 'no-store');
  res.redirect(302, `/${lang}${p}${qs}`);
});
app.use(express.static(path.join(__dirname, 'public')));

// Configuración de rutas
const PATHS = {
  ownfonts: path.join(__dirname, 'ownfonts'),
  fonts: path.join(__dirname, 'public', 'fonts'),
  // Fuentes compartidas con la comunidad: no caducan y aparecen en el probador
  community: path.join(__dirname, 'public', 'fonts', 'comunidad'),
  // Guardadas en la cuenta: privadas (fuera de public/, solo las descarga su
  // dueño por /api/my-fonts) y sin caducidad
  private: path.join(auth.DATA_DIR, 'privadas'),
  uploads: path.join(__dirname, 'uploads')
};
const MAX_PRIVATE = 20;   // fuentes guardadas por cuenta

// Editor experimental (espaciado y kerning)
const fontExists = name => [PATHS.fonts, PATHS.community, PATHS.private].some(dir => fs.existsSync(path.join(dir, `${name}.ttf`)));
const isShared = name => !!loadCommunity()[name];
const editor = require('./editor')({
  fonts: PATHS.fonts, community: PATHS.community, privateDir: PATHS.private, fontExists, isShared, pdfPageToPng, pdfPageCount,
  ownfontsDir: PATHS.ownfonts, keepFont: (name, owner, extra) => keepFont(name, owner, extra),
  // Fuentes libres del probador: se pueden abrir en el editor
  freeFonts: auth.readJson(path.join(__dirname, 'data', 'fuentes_libres.json'), []),
  freeDir: path.join(__dirname, 'static', 'fuentes-libres'),
  // Fuente de la comunidad que se abre como copia: hereda su licencia y su autor
  communityFont: name => {
    const entry = /^[A-Za-z0-9_-]{1,64}$/.test(name) && loadCommunity()[name];
    if (!entry) return null;
    return {
      name, file: path.join(PATHS.community, `${name}.ttf`), license: licenseOf(entry),
      author: authorOf(entry),
      source: `${(process.env.PUBLIC_URL || '').replace(/\/$/, '')}/#comunidad`
    };
  },
  // Al guardar una compartida, el editor regenera los archivos: se vuelve a grabar la licencia
  onFontSaved: name => { if (isShared(name)) stampLicense(name); },
  // Publicar sin sesión desde el editor, como «Desconocido» (ver POST /:id/publish)
  // (funciones: se definen más abajo)
  anon: { allowed: req => anonAllowed(req), counted: req => anonCounted(req), get max() { return ANON_PER_DAY; } },
  publishCommunity: async (name, files, { license, base }) => {
    for (const [ext, file] of Object.entries(files)) auth.moveFile(file, path.join(PATHS.community, `${name}.${ext}`));
    const community = loadCommunity();
    community[name] = {
      owner: null, anonymous: true, created: new Date().toISOString(),
      license: base && LICENSES[base.license] ? base.license : pickLicense(license),
      ...(base ? { base } : {})
    };
    saveCommunity(community);
    await stampLicense(name);
  }
});
app.use('/api/editor', stats.editorActions, editor.router);

// Plantillas disponibles (ownfonts/templates/<id>/template.json, ver build_templates.py)
const TEMPLATES = new Map();
const ALL_TEMPLATES = new Map();                 // también ligaduras y cursiva, para reconocerlas en los errores
for (const dir of fs.readdirSync(path.join(PATHS.ownfonts, 'templates'), { withFileTypes: true })) {
  const mf = path.join(PATHS.ownfonts, 'templates', dir.name, 'template.json');
  if (!dir.isDirectory() || !fs.existsSync(mf)) continue;
  const m = JSON.parse(fs.readFileSync(mf, 'utf8'));
  ALL_TEMPLATES.set(m.id, { id: m.id, name: m.name, pages: m.pages.length });
  if (m.kind && m.kind !== 'font') continue;     // ligaduras y cursiva: complementos del editor, no generan fuentes
  TEMPLATES.set(m.id, { id: m.id, name: m.name, pages: m.pages.length });
}
const DEFAULT_TEMPLATE = 'completa';
const pagesText = n => (n === 1 ? msg('pages_text_one') : msg('pages_text_many', { n }));
// Nombre de la plantilla en el idioma del visitante
const tplName = t => msg(`tpl_${t.id}`);

// Formatos que genera svg_to_fongorge.py
const FONT_FORMATS = ['ttf', 'otf', 'woff2'];
const COMMUNITY_URL = '/fonts/comunidad';
// Las fuentes no compartidas se borran a las 72 horas
const FONT_TTL_HOURS = 72;

// Crear directorios si no existen
Object.values(PATHS).forEach(dir => {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
});

// Purga de subidas huérfanas (p. ej. archivos a medio escribir cuando Multer
// aborta una petición): borra lo que tenga más de 1 hora, cada 30 minutos
const purgeUploads = () => {
  const limit = Date.now() - 60 * 60 * 1000;
  fs.readdir(PATHS.uploads, (err, names) => {
    if (err) return;
    for (const name of names) {
      const f = path.join(PATHS.uploads, name);
      fs.stat(f, (e, st) => {
        if (!e && st.isFile() && st.mtimeMs < limit) fs.rm(f, { force: true }, () => {});
      });
    }
  });
};
purgeUploads();
setInterval(purgeUploads, 30 * 60 * 1000).unref();

// Caducidad de las fuentes no compartidas: borra los archivos de public/fonts/
// (no las subcarpetas como comunidad/) con más de FONT_TTL_HOURS, cada hora
const purgeFonts = () => {
  const limit = Date.now() - FONT_TTL_HOURS * 60 * 60 * 1000;
  fs.readdir(PATHS.fonts, { withFileTypes: true }, (err, entries) => {
    if (err) return;
    for (const entry of entries) {
      if (!entry.isFile()) continue;
      const f = path.join(PATHS.fonts, entry.name);
      fs.stat(f, (e, st) => {
        if (!e && st.mtimeMs < limit) {
          fs.rm(f, { force: true }, () => console.log(`Fuente caducada eliminada: ${entry.name}`));
        }
      });
    }
  });
};
purgeFonts();
setInterval(purgeFonts, 60 * 60 * 1000).unref();
// Documentos del editor cuya fuente ya no existe, y subidas de más de 24 h
setInterval(() => editor.purgeDocs(fontExists), 60 * 60 * 1000).unref();
setTimeout(() => editor.purgeDocs(fontExists), 60 * 1000).unref();

// Dueños de las fuentes compartidas: { nombre: { owner: userId, created } }
const COMMUNITY_FILE = path.join(auth.DATA_DIR, 'community.json');
const loadCommunity = () => auth.readJson(COMMUNITY_FILE, {});
const saveCommunity = data => auth.writeJson(COMMUNITY_FILE, data);

// Licencias libres que elige quien comparte una fuente (por defecto, la OFL).
// Las fuentes compartidas antes de poder elegir siguen con CC BY 4.0.
const LICENSES = {
  ofl: { name: 'OFL 1.1', url: 'https://openfontlicense.org' },
  cc0: { name: 'CC0 1.0', url: 'https://creativecommons.org/publicdomain/zero/1.0/' },
  'cc-by': { name: 'CC BY 4.0', url: 'https://creativecommons.org/licenses/by/4.0/' },
  // Solo para versiones de fuentes libres con esa licencia (no se elige)
  apache: { name: 'Apache 2.0', url: 'https://www.apache.org/licenses/LICENSE-2.0' }
};
const CHOOSABLE = ['ofl', 'cc0', 'cc-by'];
const pickLicense = value => (CHOOSABLE.includes(value) ? value : 'ofl');
const licenseOf = entry => entry?.license || 'cc-by';
// Autor visible de una compartida: su nombre; las publicadas sin sesión, anónimas
const authorOf = entry => (entry?.anonymous ? null : auth.loadUsers().find(u => u.id === entry?.owner)?.name || null);
// Publicar sin sesión (como «Desconocido»): pocas por IP y día, y hay que confirmarlo
const ANON_PER_DAY = 5;
const anonCount = new Map();   // ip -> { day, n }
const anonAllowed = req => {
  const day = new Date().toISOString().slice(0, 10);
  const c = anonCount.get(req.ip);
  return !c || c.day !== day || c.n < ANON_PER_DAY;
};
const anonCounted = req => {
  const day = new Date().toISOString().slice(0, 10);
  const c = anonCount.get(req.ip);
  anonCount.set(req.ip, c && c.day === day ? { day, n: c.n + 1 } : { day, n: 1 });
  if (anonCount.size > 5000) for (const [ip, v] of anonCount) if (v.day !== day) anonCount.delete(ip);
};
const yes = v => v === true || ['on', 'true', '1'].includes(String(v ?? ''));
// Graba la licencia y el autor en los archivos de una fuente compartida
const stampLicense = name => new Promise(resolve => {
  const entry = loadCommunity()[name];
  if (!entry) return resolve();
  const author = entry.anonymous ? 'Unknown' : authorOf(entry) || 'the author';
  const files = ['ttf', 'otf', 'woff2'].map(ext => path.join(PATHS.community, `${name}.${ext}`)).filter(f => fs.existsSync(f));
  if (!files.length) return resolve();
  // Versión de una fuente libre: se conserva el copyright de la original
  const keep = entry.base ? ['--keep-copyright'] : [];
  execFile('python3', [path.join(PATHS.ownfonts, 'license_mark.py'), ...keep, licenseOf(entry), author, ...files], { timeout: 60000 }, (err, stdout, stderr) => {
    if (err) console.error(`No se pudo grabar la licencia de ${name}:`, String(stderr).slice(-300) || err.message);
    resolve();
  });
});

// Fuentes guardadas en la cuenta: { nombre: { owner: userId, created } }
const PRIVATE_FILE = path.join(auth.DATA_DIR, 'private.json');
const loadPrivate = () => auth.readJson(PRIVATE_FILE, {});
const savePrivate = data => auth.writeJson(PRIVATE_FILE, data);
const moveFont = (name, from, to) => {
  for (const ext of FONT_FORMATS) {
    const src = path.join(from, `${name}.${ext}`);
    if (fs.existsSync(src)) auth.moveFile(src, path.join(to, `${name}.${ext}`));
  }
};
// Pasa una fuente recién generada (public/fonts, caduca) a la cuenta de owner
const keepFont = (name, owner, extra) => {
  const list = loadPrivate();
  if (Object.values(list).filter(f => f.owner === owner).length >= MAX_PRIVATE) {
    throw new UserError('my_quota', { max: MAX_PRIVATE });
  }
  if (!fs.existsSync(path.join(PATHS.fonts, `${name}.ttf`))) throw new UserError('font_gone');
  moveFont(name, PATHS.fonts, PATHS.private);
  list[name] = { owner, created: new Date().toISOString(), ...(extra?.base ? { base: extra.base } : {}) };
  savePrivate(list);
};
// Caracteres de la plantilla sin dibujar (informe de svg_to_fongorge.py)
const takeReport = name => {
  const file = path.join(PATHS.fonts, `.${name}.report.json`);
  const report = auth.readJson(file, null);
  fs.rmSync(file, { force: true });
  return report;
};

// ¿Hay ya una fuente (o un trabajo en curso) con ese nombre?
const fontNameTaken = name =>
  [PATHS.fonts, PATHS.community, PATHS.private].some(dir => FONT_FORMATS.concat('sfd').some(ext => fs.existsSync(path.join(dir, `${name}.${ext}`)))) ||
  [...jobs.values()].some(job => job.fontName === name && job.status === 'processing');

// Función mejorada para ejecutar el script Bash
// Traduce los errores del script a mensajes para el usuario (el detalle va al log)
const userFacingError = (scriptOutput, template) => {
  const mismatch = scriptOutput.match(/PLANTILLA_NO_COINCIDE\|(\d+)(?:\|([^|]+)\|(\d+))?/);
  if (mismatch) {
    const [, page, otherName, otherPage] = mismatch;
    const which = template.pages > 1 ? msg('which_page', { page }) : msg('which_one');
    const name = tplName(template);
    if (otherName === template.name) return new UserError('mismatch_order', { which, page: otherPage, name });
    if (otherName) {
      const other = [...ALL_TEMPLATES.values()].find(t => t.name === otherName);
      return new UserError('mismatch_other', { which, other: other ? tplName(other) : otherName, page: otherPage, name });
    }
    return new UserError('mismatch', { which, name });
  }
  if (/pbm_align/.test(scriptOutput)) {
    return new UserError('align_fail', { name: tplName(template), pages: pagesText(template.pages) });
  }
  if (/Insuficientes archivos SVG|No se generaron archivos PBM/.test(scriptOutput)) {
    return new UserError('extract_fail');
  }
  return new UserError('gen_fail', { name: tplName(template), pages: pagesText(template.pages) });
};

const runFontGeneration = (template, filePaths, fontName) => {
  return new Promise((resolve, reject) => {
    // execFile: sin shell, los argumentos no se interpretan
    execFile('bash', [path.join(PATHS.ownfonts, 'OwnFonts-node.sh'), template.id, fontName, ...filePaths], {
      cwd: PATHS.ownfonts,
      env: { ...process.env, PATH: '/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin' },
      timeout: 600000
    }, (error, stdout, stderr) => {
      const output = stdout.toString().trim();

      // Verificación estricta del output
      if (error || !output || output.startsWith('ERROR:')) {
        console.error('Fallo del script de generación:', error?.message || '', output, stderr.toString());
        return reject(userFacingError(output, template));
      }

      // Asegurar que el output termina con .ttf
      const fontFile = output.endsWith('.ttf') ? output : `${output}.ttf`;
      const fontPath = path.join(PATHS.fonts, fontFile);

      if (!fs.existsSync(fontPath)) {
        return reject(new Error(`Archivo de fuente no encontrado: ${fontPath}`));
      }

      resolve({
        fontFile, // Siempre con .ttf
        fontPath,
        fontName: fontFile.replace(/\.ttf$/i, '') // Solo quita la extensión final
      });
    });
  });
};

// Trabajos de generación en segundo plano. La generación tarda 1-2 min y el
// proxy de delante corta a los 60 s (504), así que /upload responde enseguida
// con un jobId y el navegador consulta /status/:id hasta que termina.
const JOB_TTL_MS = 60 * 60 * 1000;
const jobs = new Map(); // id -> { status, result?, error?, updated }

setInterval(() => {
  const limit = Date.now() - JOB_TTL_MS;
  for (const [id, job] of jobs) if (job.status !== 'processing' && job.updated < limit) jobs.delete(id);
}, 10 * 60 * 1000).unref();

// Como mucho MAX_JOBS generaciones a la vez (cada una usa todos los núcleos);
// el resto espera turno en la cola, que tiene un límite para no acumular sin fin
const MAX_JOBS = Math.max(1, parseInt(process.env.MAX_JOBS, 10) || 2);
const MAX_QUEUE = Math.max(0, parseInt(process.env.MAX_QUEUE, 10) || 30);
let runningJobs = 0;
const jobQueue = [];
const queueFull = () => jobQueue.length >= MAX_QUEUE && runningJobs >= MAX_JOBS;
const withJobSlot = async fn => {
  if (runningJobs >= MAX_JOBS) await new Promise(resolve => jobQueue.push(resolve));
  runningJobs++;
  try {
    return await fn();
  } finally {
    runningJobs--;
    jobQueue.shift()?.();
  }
};

const removeTemp = tempFiles => {
  for (const f of new Set(tempFiles.flatMap(f => [f, `${f}.png`]))) fs.rm(f, { force: true }, () => {});
};

// Convierte las entradas a una PNG por página y genera la fuente
const processJob = async (id, template, files, pdfPages, fontName, owner, keep, tempFiles, statsCtx, license, anon = false) => {
  const share = (!!owner || anon) && !keep;
  const started = Date.now();
  const statsBase = { tpl: template.id, input: files.some(isPdf) ? 'pdf' : 'imagen', pages: template.pages };
  try {
    const pngFiles = [];
    if (pdfPages.length > 0) {   // un único PDF con todas las páginas
      const pdf = path.resolve(files[0].path);
      for (const page of pdfPages) pngFiles.push(await pdfPageToPng(pdf, page));
    } else {
      for (const f of files) {
        const src = path.resolve(f.path);
        if (isPdf(f)) {
          pngFiles.push(await pdfPageToPng(src, 1));
        } else {
          fs.renameSync(src, `${src}.png`);
          pngFiles.push(`${src}.png`);
        }
      }
    }
    tempFiles.push(...pngFiles);

    const { fontFile, fontName: cleanFontName } = await withJobSlot(() => runFontGeneration(template, pngFiles, fontName));
    const formats = FONT_FORMATS.filter(ext => fs.existsSync(path.join(PATHS.fonts, `${cleanFontName}.${ext}`)));
    const report = takeReport(cleanFontName);
    let kept = false;
    if (keep) {
      try {
        keepFont(cleanFontName, owner);
        kept = true;
      } catch (err) {
        // Sin cupo: la fuente se queda como temporal y se avisa
        console.warn(`No se guardó ${cleanFontName} en la cuenta:`, err.message);
      }
    }
    if (share) {
      // Compartida: pasa a comunidad/ (no caduca). El .sfd se queda y caduca.
      for (const ext of formats) {
        auth.moveFile(path.join(PATHS.fonts, `${cleanFontName}.${ext}`), path.join(PATHS.community, `${cleanFontName}.${ext}`));
      }
      const community = loadCommunity();
      community[cleanFontName] = { owner: anon ? null : owner, ...(anon ? { anonymous: true } : {}), created: new Date().toISOString(), license };
      saveCommunity(community);
      await stampLicense(cleanFontName);
    }
    // El proyecto de FontForge (.sfd) pasa al editor (fuera de public/): es el
    // origen de los ajustes de espaciado; quien generó la fuente recibe el token
    let edit = null;
    const sfd = path.join(PATHS.fonts, `${cleanFontName}.sfd`);
    if (fs.existsSync(sfd)) {
      edit = editor.createDoc({
        file: sfd, ext: 'sfd', kind: 'generated', fontName: cleanFontName, owner: share || kept ? owner : null, missing: report?.missing,
        template: template.id
      });
    }
    const base = share ? COMMUNITY_URL : kept ? '/api/my-fonts' : '/fonts';
    const dl = file => (kept ? `/api/my-fonts/${file}?download=1` : `/download?file=${file}`);
    stats.font(statsCtx, { ...statsBase, ok: true, ms: Date.now() - started, missing: report?.missing?.length || 0, share, keep: kept });
    jobs.set(id, {
      status: 'done',
      updated: Date.now(),
      fontName,
      result: {
        fontName: cleanFontName,        // Nombre base, sin .ttf
        fontFile,                       // Nombre real con .ttf
        fontUrl: `${base}/${fontFile}`,
        downloadUrl: dl(fontFile),
        shared: share,
        license: share ? license : undefined,
        kept,                           // guardada en la cuenta (privada, sin caducidad)
        keepFailed: keep && !kept ? msg('my_quota', { max: MAX_PRIVATE }) : undefined,
        edit,                           // { id, token } para el editor
        expiresInHours: share || kept ? null : FONT_TTL_HOURS,
        missing: report?.missing || [],  // caracteres de la plantilla sin dibujar
        downloads: formats.map(ext => ({
          format: ext.toUpperCase(), file: `${cleanFontName}.${ext}`, url: dl(`${cleanFontName}.${ext}`)
        }))
      }
    });
  } catch (error) {
    console.error(`Error en generación (job ${id}):`, error);
    stats.font(statsCtx, { ...statsBase, ok: false, reason: error.msg?.__msg || 'internal', ms: Date.now() - started });
    jobs.set(id, { status: 'error', updated: Date.now(), error: error.msg || error.message });
  } finally {
    removeTemp(tempFiles);
  }
};

// Endpoint de generación de fuentes: valida y encola
// Desafío ALTCHA para el formulario de subida (lo pide el widget al cargar)
app.get('/altcha/challenge', antibot.challengeHandler);

app.post('/upload', auth.sameOrigin, handleUpload, async (req, res) => {
  const tempFiles = Object.values(req.files || {}).flat().map(f => path.resolve(f.path));
  let queued = false;
  const statsCtx = stats.context(req);
  // Subida rechazada por la plantilla o las páginas: cuenta como fuente fallida
  const rejected = (reason, template) => stats.font(statsCtx, {
    ok: false, reason, tpl: template?.id || String(req.body.template || '').slice(0, 40) || null,
    input: Object.values(req.files || {}).flat().some(isPdf) ? 'pdf' : 'imagen'
  });

  try {
    // Compartir: con sesión, a tu nombre; sin sesión, como «Desconocido» (hay que
    // confirmarlo: luego no se puede quitar salvo pidiéndolo) y con límite por IP
    const share = ['on', 'true', '1'].includes(String(req.body.share || ''));
    const anon = share && !req.user;
    if (anon && !yes(req.body.anonOk)) {
      return res.status(400).json({ success: false, error: msg('anon_confirm') });
    }
    if (anon && !anonAllowed(req)) {
      return res.status(429).json({ success: false, error: msg('anon_limit', { max: ANON_PER_DAY }) });
    }
    // Guardar en la cuenta (privada): también requiere sesión; compartir gana
    const keep = !share && ['on', 'true', '1'].includes(String(req.body.keep || ''));
    if (keep && !req.user) {
      return res.status(401).json({ success: false, error: msg('login_required') });
    }

    // Anti-bots: ALTCHA (prueba de trabajo invisible) + campo trampa
    const botReason = await antibot.check(req.body);
    if (botReason) {
      stats.captcha(req, botReason);
      if (botReason === 'error') return res.status(500).json({ success: false, error: msg('captcha_error') });
      return res.status(400).json({ success: false, error: msg(botReason === 'missing' ? 'captcha_missing' : 'captcha_invalid') });
    }

    const template = TEMPLATES.get(String(req.body.template || DEFAULT_TEMPLATE));
    if (!template) {
      rejected('template_unknown');
      return res.status(400).json({ success: false, error: msg('template_unknown') });
    }
    const n = template.pages;

    // Entradas: una imagen (PNG/JPEG) o PDF por página, o un único PDF con todas en file1
    const files = PAGE_FIELDS.map(k => req.files?.[k]?.[0]).filter(Boolean);
    let pdfPages = [];

    if (files.length === 1 && isPdf(files[0])) {
      const pages = await pdfPageCount(path.resolve(files[0].path));
      if (pages < n) {
        rejected('pdf_pages', template);
        return res.status(400).json({ success: false, error: msg('pdf_pages', { pages, name: tplName(template), n }) });
      }
      pdfPages = Array.from({ length: n }, (_, i) => i + 1);
    } else if (files.length !== n) {
      rejected(n === 1 ? 'pages_one' : 'pages_many', template);
      const error = n === 1
        ? msg('pages_one', { name: tplName(template) })
        : msg('pages_many', { name: tplName(template), n });
      return res.status(400).json({ success: false, error });
    }

    if (queueFull()) {
      rejected('busy', template);
      return res.status(503).json({ success: false, error: msg('too_many') });
    }

    const rawName = String(req.body.textInput || '').trim();
    let fontName = /^[A-Za-z0-9_-]{1,56}$/.test(rawName) ? rawName : `fuente_${crypto.randomBytes(6).toString('hex')}`;
    // Nunca sobrescribir otra fuente: si el nombre existe, se le añade un sufijo
    while (fontNameTaken(fontName)) fontName = `${fontName.slice(0, 56)}_${crypto.randomBytes(3).toString('hex')}`;

    const id = crypto.randomUUID();
    jobs.set(id, { status: 'processing', updated: Date.now(), fontName });
    stats.jobsGauge([...jobs.values()].filter(j => j.status === 'processing').length);
    queued = true;
    if (anon) anonCounted(req);
    processJob(id, template, files, pdfPages, fontName, (share || keep) && req.user ? req.user.id : null, keep, tempFiles, statsCtx, pickLicense(req.body.license), anon);

    res.status(202).json({ success: true, status: 'processing', jobId: id, statusUrl: `/status/${id}` });

  } catch (error) {
    console.error('Error en /upload:', error);
    res.status(500).json({
      success: false,
      error: error.msg || error.message,
      details: process.env.DEBUG ? error.stack : undefined
    });
  } finally {
    // Si no se encoló, limpiar aquí; si se encoló, limpia processJob
    if (!queued) removeTemp(tempFiles);
  }
});

// Estado de un trabajo de generación
app.get('/status/:id', (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ success: false, status: 'unknown', error: msg('job_unknown') });
  if (job.status === 'processing') return res.json({ success: true, status: 'processing' });
  if (job.status === 'error') return res.json({ success: false, status: 'error', error: job.error });
  res.json({ success: true, status: 'done', ...job.result });
});

// Fuentes compartidas con la comunidad, para el probador (más recientes primero)
app.get('/community-fonts', (req, res) => {
  fs.readdir(PATHS.community, (err, names) => {
    if (err) return res.json({ fonts: [] });
    const community = loadCommunity();
    const users = new Map(auth.loadUsers().map(u => [u.id, u]));
    const admin = auth.isAdmin(req.user);
    const fonts = names
      .filter(n => /^[A-Za-z0-9_-]+\.ttf$/.test(n))
      .map(n => {
        const name = n.replace(/\.ttf$/, '');
        const has = ext => fs.existsSync(path.join(PATHS.community, `${name}.${ext}`));
        const owner = community[name]?.owner;
        const license = licenseOf(community[name]);
        return {
          name,
          author: community[name]?.anonymous ? null : users.get(owner)?.name || null,
          anonymous: !!community[name]?.anonymous,
          license: { key: license, ...LICENSES[license] },
          base: community[name]?.base ? { name: community[name].base.name, author: community[name].base.author, source: community[name].base.source } : null,
          canDelete: !!req.user && (admin || owner === req.user.id),
          created: fs.statSync(path.join(PATHS.community, n)).mtimeMs,
          // ?v= cambia al guardar ajustes en el editor (evita la caché)
          woff2: has('woff2') ? `${COMMUNITY_URL}/${name}.woff2?v=${Math.round(fs.statSync(path.join(PATHS.community, `${name}.woff2`)).mtimeMs)}` : null,
          ttf: `${COMMUNITY_URL}/${n}?v=${Math.round(fs.statSync(path.join(PATHS.community, n)).mtimeMs)}`
        };
      })
      .sort((a, b) => b.created - a.created);
    res.set('Cache-Control', 'no-store').json({ fonts });
  });
});

// Quitar una fuente compartida: su dueño o un admin
app.delete('/api/community-fonts/:name', auth.sameOrigin, auth.requireUser, (req, res) => {
  const name = req.params.name;
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(name)) return res.status(400).json({ success: false, error: msg('name_invalid') });
  const files = FONT_FORMATS.map(ext => path.join(PATHS.community, `${name}.${ext}`)).filter(f => fs.existsSync(f));
  if (!files.length) return res.status(404).json({ success: false, error: msg('font_not_found') });
  const community = loadCommunity();
  const owner = community[name]?.owner;
  if (!auth.isAdmin(req.user) && owner !== req.user.id) {
    return res.status(403).json({ success: false, error: msg('only_own') });
  }
  for (const f of files) fs.rmSync(f, { force: true });
  const doc = editor.findDocByFont(name);
  if (doc) editor.removeDoc(doc.id);
  delete community[name];
  saveCommunity(community);
  console.log(`Fuente compartida eliminada: ${name} (por ${req.user.email}${owner === req.user.id ? '' : ', admin'})`);
  res.json({ success: true });
});

// ---------- Fuentes guardadas en la cuenta (privadas) ----------
const privateOf = (req, name) => {
  const entry = loadPrivate()[name];
  return entry && entry.owner === req.user.id && fs.existsSync(path.join(PATHS.private, `${name}.ttf`)) ? entry : null;
};

app.get('/api/my-fonts', auth.requireUser, (req, res) => {
  const fonts = Object.entries(loadPrivate())
    .filter(([name, f]) => f.owner === req.user.id && fs.existsSync(path.join(PATHS.private, `${name}.ttf`)))
    .map(([name, f]) => {
      const v = ext => Math.round(fs.statSync(path.join(PATHS.private, `${name}.${ext}`)).mtimeMs);
      return {
        name, created: f.created,
        formats: FONT_FORMATS.filter(ext => fs.existsSync(path.join(PATHS.private, `${name}.${ext}`))),
        ttf: `/api/my-fonts/${name}.ttf?v=${v('ttf')}`,
        woff2: fs.existsSync(path.join(PATHS.private, `${name}.woff2`)) ? `/api/my-fonts/${name}.woff2?v=${v('woff2')}` : null,
        edit: editor.findDocByFont(name)?.id || null,
        // Versión de una fuente libre: se comparte con la licencia de la original
        base: f.base ? { name: f.base.name, license: f.base.license, licenseName: LICENSES[f.base.license]?.name } : null
      };
    })
    .sort((a, b) => b.created.localeCompare(a.created));
  res.set('Cache-Control', 'no-store').json({ fonts, max: MAX_PRIVATE });
});

// Archivo de una fuente guardada: solo su dueño (?download=1 la descarga)
app.get('/api/my-fonts/:file', auth.requireUser, (req, res) => {
  const m = /^([A-Za-z0-9_-]{1,64})\.(ttf|otf|woff2)$/.exec(req.params.file);
  if (!m) return res.status(400).json({ success: false, error: msg('filename_invalid') });
  if (!privateOf(req, m[1])) return res.status(404).json({ success: false, error: msg('font_not_found') });
  const file = path.join(PATHS.private, req.params.file);
  if (!fs.existsSync(file)) return res.status(404).json({ success: false, error: msg('font_not_found') });
  res.set('Cache-Control', 'private, no-cache');
  if (req.query.download) {
    stats.download(req, 'cuenta', req.params.file);
    return res.download(file, req.params.file);
  }
  res.sendFile(file);
});

app.delete('/api/my-fonts/:name', auth.sameOrigin, auth.requireUser, (req, res) => {
  const name = req.params.name;
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(name) || !privateOf(req, name)) {
    return res.status(404).json({ success: false, error: msg('font_not_found') });
  }
  for (const ext of FONT_FORMATS) fs.rmSync(path.join(PATHS.private, `${name}.${ext}`), { force: true });
  const doc = editor.findDocByFont(name);
  if (doc) editor.removeDoc(doc.id);
  const list = loadPrivate();
  delete list[name];
  savePrivate(list);
  res.json({ success: true });
});

// Compartir con la comunidad una fuente guardada, con la licencia libre elegida
app.post('/api/my-fonts/:name/share', auth.sameOrigin, auth.requireUser, async (req, res) => {
  const name = req.params.name;
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(name) || !privateOf(req, name)) {
    return res.status(404).json({ success: false, error: msg('font_not_found') });
  }
  moveFont(name, PATHS.private, PATHS.community);
  const shareCtx = stats.context(req);
  if (shareCtx) stats.record({ type: 'ed', ...shareCtx, action: 'compartir' });
  const community = loadCommunity();
  const list = loadPrivate();
  const base = list[name]?.base;
  community[name] = {
    owner: req.user.id, created: new Date().toISOString(),
    license: base && LICENSES[base.license] ? base.license : pickLicense(req.body?.license),
    ...(base ? { base } : {})
  };
  saveCommunity(community);
  delete list[name];
  savePrivate(list);
  await stampLicense(name);
  res.json({ success: true });
});

// Estadísticas de uso: solo administradores
app.get('/api/admin/stats', auth.requireUser, (req, res) => {
  if (!auth.isAdmin(req.user)) return res.status(403).json({ success: false, error: msg('admin_only') });
  const days = req.query.days === 'all' ? 'all' : Math.min(Math.max(parseInt(req.query.days, 10) || 30, 1), 3660);
  const report = stats.report({ days, tz: String(req.query.tz || 'UTC').slice(0, 64) });
  // Nombres de las plantillas en español para el panel
  report.templateNames = Object.fromEntries([...ALL_TEMPLATES.values()].map(t => [t.id, msg(`tpl_${t.id}`)]));
  // Cuentas y comunidad: de los archivos de datos (en el periodo y en total)
  const inRange = iso => iso && iso.slice(0, 10) >= report.from && iso.slice(0, 10) <= report.to;
  const users = auth.loadUsers();
  const priv = Object.values(loadPrivate());
  const comm = Object.values(loadCommunity());
  report.accounts = {
    ...report.accounts,
    total: users.length,
    totalGoogle: users.filter(u => u.googleSub).length,
    totalEmail: users.filter(u => u.passwordHash).length,
    newUsers: users.filter(u => inRange(u.created)).length,
    saved: { total: priv.length, period: priv.filter(f => inRange(f.created)).length },
    shared: { total: comm.length, period: comm.filter(f => inRange(f.created)).length },
    withFonts: new Set(priv.concat(comm).map(f => f.owner)).size
  };
  // Estado del servidor ahora mismo
  report.server = {
    uptime: process.uptime(), rss: process.memoryUsage().rss, load: os.loadavg(),
    jobsNow: [...jobs.values()].filter(j => j.status === 'processing').length,
    disk: diskUsage()
  };
  res.set('Cache-Control', 'no-store').json({ success: true, ...report });
});

app.get('/api/admin/stats.csv', auth.requireUser, (req, res) => {
  if (!auth.isAdmin(req.user)) return res.status(403).json({ success: false, error: msg('admin_only') });
  const days = req.query.days === 'all' ? 'all' : Math.min(Math.max(parseInt(req.query.days, 10) || 30, 1), 3660);
  res.set('Content-Type', 'text/csv; charset=utf-8')
    .set('Content-Disposition', `attachment; filename="ownfonts-estadisticas-${days}.csv"`)
    .send(stats.csv({ days, tz: String(req.query.tz || 'UTC').slice(0, 64) }));
});

// Espacio en disco: carpetas de datos (tamaño, calculado como mucho cada 10 min) y libre en el disco
let diskCache = { at: 0, value: null };
const dirSize = dir => {
  let total = 0;
  const walk = d => {
    let entries;
    try { entries = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of entries) {
      const f = path.join(d, e.name);
      if (e.isDirectory()) walk(f);
      else if (e.isFile()) { try { total += fs.statSync(f).size; } catch { /* borrado */ } }
    }
  };
  walk(dir);
  return total;
};
const diskUsage = () => {
  if (diskCache.value && Date.now() - diskCache.at < 10 * 60 * 1000) return diskCache.value;
  const folders = {
    'Fuentes temporales': PATHS.fonts, 'Fuentes de la comunidad': PATHS.community, 'Fuentes guardadas': PATHS.private,
    'Editor': path.join(auth.DATA_DIR, 'editor'), 'Estadísticas': path.join(auth.DATA_DIR, 'stats'),
    'Geolocalización': path.join(auth.DATA_DIR, 'geoip'), 'Subidas en curso': PATHS.uploads
  };
  const sizes = Object.entries(folders).map(([key, dir]) => ({ key, value: dirSize(dir) }));
  // Fuentes temporales sin contar la subcarpeta de la comunidad
  sizes[0].value = Math.max(0, sizes[0].value - sizes[1].value);
  let free = null, size = null;
  try { const st = fs.statfsSync(auth.DATA_DIR); free = st.bavail * st.bsize; size = st.blocks * st.bsize; } catch { /* sin statfs */ }
  diskCache = { at: Date.now(), value: { folders: sizes, free, size } };
  return diskCache.value;
};

// Endpoint de descarga con verificación estricta
app.get('/download', (req, res) => {
  let file = typeof req.query.file === 'string' ? req.query.file : '';

  if (!file) return res.status(400).json({ error: msg('file_param') });
  
  // Sin extensión conocida se entrega el .ttf
  if (!FONT_FORMATS.some(ext => file.endsWith(`.${ext}`))) file = `${file}.ttf`;

  // Validación de seguridad
  if (!/^[a-zA-Z0-9_-]+\.(ttf|otf|woff2)$/.test(file)) {
    return res.status(400).json({ error: msg('filename_invalid') });
  }

  const filePath = [PATHS.community, PATHS.fonts].map(dir => path.join(dir, file)).find(f => fs.existsSync(f));

  if (!filePath) {
    return res.status(404).json({ error: msg('font_not_found') });
  }

  res.download(filePath, file, err => {
    if (err && !res.headersSent) {
      res.status(500).json({ error: msg('download_error') });
    } else if (!err) {
      stats.download(req, filePath.startsWith(PATHS.community) ? 'comunidad' : 'temporal', file);
    }
  });
});

// Errores no controlados: siempre JSON
app.use((err, req, res, next) => {
  console.error('Error no controlado:', err);
  if (res.headersSent) return next(err);
  res.status(err.status || 500).json({ success: false, error: err.msg || err.message || msg('internal') });
});

// Iniciar servidor
const PORT = process.env.PORT || 3000;
app.listen(PORT, process.env.HOST || '127.0.0.1', () => {
  console.log(`Servidor listo en http://localhost:${PORT}`);
  console.log('Directorios configurados:');
  console.log(' - Fuentes:', PATHS.fonts);
  console.log(' - Scripts:', PATHS.ownfonts);
  console.log(' - Uploads:', PATHS.uploads);
});