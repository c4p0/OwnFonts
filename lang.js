// Idioma de cada petición y mensajes traducidos para el usuario.
// Las rutas responden { error: msg('clave', { vars }) } y res.json lo traduce
// al idioma del visitante: cookie of_lang (la pone la web) o Accept-Language.
// Los errores de trabajos en segundo plano se guardan así, sin traducir, y se
// traducen cuando se consultan.
const MESSAGES = require('./messages');
// Idiomas añadidos después, agrupados por idioma
for (const [lang, entries] of Object.entries(require('./messages-extra'))) {
  for (const [key, text] of Object.entries(entries)) (MESSAGES[key] ||= {})[lang] = text;
}

const LANGS = ['es', 'en', 'fr', 'it', 'ca', 'eu', 'gl', 'pt', 'de', 'nl', 'pl', 'el', 'ru', 'zh', 'ja', 'ko', 'ku', 'qu'];

const langOf = req => {
  const c = /(?:^|;\s*)of_lang=([a-z]{2})/.exec(req.headers.cookie || '');
  if (c && LANGS.includes(c[1])) return c[1];
  for (const part of String(req.headers['accept-language'] || '').split(',')) {
    const l = part.trim().slice(0, 2).toLowerCase();
    if (LANGS.includes(l)) return l;
  }
  return 'es';
};

const msg = (key, vars) => ({ __msg: key, ...(vars ? { vars } : {}) });

const render = (lang, m) => {
  const entry = MESSAGES[m.__msg];
  const text = entry ? (entry[lang] || entry.es) : String(m.__msg);
  return text.replace(/\{(\w+)\}/g, (all, k) => {
    const v = m.vars?.[k];
    if (v && typeof v === 'object' && v.__msg) return render(lang, v);
    return v ?? all;
  });
};

const translate = (lang, v) => {
  if (Array.isArray(v)) return v.map(x => translate(lang, x));
  if (v && typeof v === 'object' && v.constructor === Object) {
    if (v.__msg) return render(lang, v);
    const out = {};
    for (const k of Object.keys(v)) out[k] = translate(lang, v[k]);
    return out;
  }
  return v;
};

// Error con mensaje traducible (err.msg); err.message queda en español para el log
class UserError extends Error {
  constructor(key, vars) {
    const m = msg(key, vars);
    super(render('es', m));
    this.msg = m;
  }
}

const middleware = (req, res, next) => {
  req.lang = langOf(req);
  req.t = (key, vars) => render(req.lang, msg(key, vars));
  const json = res.json.bind(res);
  res.json = body => json(translate(req.lang, body));
  next();
};

// Portada del idioma (español en la raíz)
const homePath = req => (req.lang && req.lang !== 'es' ? `/${req.lang}/` : '/');

module.exports = { LANGS, msg, render, translate, UserError, middleware, homePath };
