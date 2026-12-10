// Cuentas de usuario de OwnFonts: email + contraseña e inicio de sesión con Google.
//
// - Datos en DATA_DIR (por defecto ./storage, fuera de git): users.json.
// - Sesión: cookie firmada con SESSION_SECRET (HMAC-SHA256), 30 días.
//   Cambiar la contraseña invalida las sesiones abiertas (sessionVersion).
// - Admin: email incluido en ADMIN_EMAILS y verificado (cuenta de Google o
//   creada en el servidor con scripts/user-admin.js). El registro web no
//   permite usar un email de admin: sin verificar el correo, cualquiera
//   podría registrarse con él.
// - Google (opcional): GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET y PUBLIC_URL.
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const express = require('express');
const { msg, homePath } = require('./lang');

const DATA_DIR = process.env.DATA_DIR || path.join(__dirname, 'storage');
const USERS_FILE = path.join(DATA_DIR, 'users.json');
const COOKIE = 'ownfonts_session';
const SESSION_DAYS = 30;
const COOKIE_SECURE = process.env.COOKIE_SECURE !== '0';
const PUBLIC_URL = (process.env.PUBLIC_URL || 'https://ownfonts.cielo.ovh').replace(/\/$/, '');
const ADMIN_EMAILS = new Set(String(process.env.ADMIN_EMAILS || '')
  .split(',').map(e => e.trim().toLowerCase()).filter(Boolean));
const GOOGLE = process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET
  ? { id: process.env.GOOGLE_CLIENT_ID, secret: process.env.GOOGLE_CLIENT_SECRET }
  : null;

const SESSION_SECRET = process.env.SESSION_SECRET || '';
if (SESSION_SECRET.length < 32 && !process.env.OWNFONTS_CLI) {
  console.warn('AVISO: SESSION_SECRET ausente o corto; las sesiones no funcionarán');
}

// ---------------------------------------------------------------- almacén
fs.mkdirSync(DATA_DIR, { recursive: true });

const readJson = (file, fallback) => {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (err) {
    if (err.code !== 'ENOENT') console.error(`No se pudo leer ${file}:`, err.message);
    return fallback;
  }
};

// Escritura atómica: archivo temporal + rename
const writeJson = (file, data) => {
  const tmp = `${file}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data, null, 1), { mode: 0o600 });
  fs.renameSync(tmp, file);
};

// Mueve un archivo aunque origen y destino estén en sistemas de archivos
// distintos (con el aislamiento de systemd, storage/ y public/fonts/ son
// montajes separados y rename() falla con EXDEV): copia, conserva la fecha y
// borra el original
const moveFile = (src, dst) => {
  try {
    fs.renameSync(src, dst);
  } catch (err) {
    if (err.code !== 'EXDEV') throw err;
    const st = fs.statSync(src);
    const tmp = `${dst}.${process.pid}.part`;
    fs.copyFileSync(src, tmp);
    fs.utimesSync(tmp, st.atime, st.mtime);
    fs.renameSync(tmp, dst);
    fs.unlinkSync(src);
  }
};

const loadUsers = () => readJson(USERS_FILE, []);
const saveUsers = users => writeJson(USERS_FILE, users);

const normEmail = e => String(e || '').trim().toLowerCase();
const validEmail = e => /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/.test(e);
const cleanName = n => String(n || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 40);

const findUser = (pred, users = loadUsers()) => users.find(pred) || null;

// ---------------------------------------------------------------- contraseñas
const SCRYPT = { N: 16384, r: 8, p: 1 };
const hashPassword = password => new Promise((resolve, reject) => {
  const salt = crypto.randomBytes(16);
  crypto.scrypt(password, salt, 64, SCRYPT, (err, key) => {
    if (err) return reject(err);
    resolve(`scrypt$${salt.toString('base64')}$${key.toString('base64')}`);
  });
});
const verifyPassword = (password, stored) => new Promise(resolve => {
  const [kind, salt, hash] = String(stored || '').split('$');
  if (kind !== 'scrypt' || !salt || !hash) return resolve(false);
  crypto.scrypt(password, Buffer.from(salt, 'base64'), 64, SCRYPT, (err, key) => {
    if (err) return resolve(false);
    const expected = Buffer.from(hash, 'base64');
    resolve(expected.length === key.length && crypto.timingSafeEqual(expected, key));
  });
});

// Usuario nuevo o actualizado desde la línea de comandos / Google
const newUser = ({ email, name, passwordHash = null, googleSub = null, verified = false }) => ({
  id: crypto.randomUUID(),
  email,
  name: cleanName(name) || email.split('@')[0],
  passwordHash,
  googleSub,
  verified,
  sessionVersion: 1,
  created: new Date().toISOString()
});

const isAdmin = user => !!user && user.verified && ADMIN_EMAILS.has(user.email);
const publicUser = user => user && { id: user.id, email: user.email, name: user.name, isAdmin: isAdmin(user) };

// ---------------------------------------------------------------- sesión
const sign = data => crypto.createHmac('sha256', SESSION_SECRET).update(data).digest('base64url');

const makeToken = user => {
  const payload = Buffer.from(JSON.stringify({
    uid: user.id, sv: user.sessionVersion, exp: Date.now() + SESSION_DAYS * 864e5
  })).toString('base64url');
  return `${payload}.${sign(payload)}`;
};

// Sesiones cerradas con «Salir»: firma -> caducidad, hasta que caducan solas
const REVOKED_FILE = path.join(DATA_DIR, 'revoked.json');
let revoked = null;
const loadRevoked = () => {
  if (!revoked) revoked = new Map(Object.entries(readJson(REVOKED_FILE, {})));
  const now = Date.now();
  for (const [sig, exp] of revoked) if (exp < now) revoked.delete(sig);
  return revoked;
};
const revokeToken = token => {
  const data = readToken(token);
  if (!data) return;
  const list = loadRevoked();
  list.set(String(token).split('.')[1], data.exp);
  writeJson(REVOKED_FILE, Object.fromEntries(list));
};

const readToken = token => {
  if (SESSION_SECRET.length < 32 || !token) return null;
  const [payload, sig] = String(token).split('.');
  if (!payload || !sig) return null;
  const expected = Buffer.from(sign(payload));
  const given = Buffer.from(sig);
  if (expected.length !== given.length || !crypto.timingSafeEqual(expected, given)) return null;
  try {
    const data = JSON.parse(Buffer.from(payload, 'base64url').toString());
    if (!(data.exp > Date.now()) || loadRevoked().has(sig)) return null;
    return data;
  } catch {
    return null;
  }
};

const parseCookies = header => Object.fromEntries(String(header || '').split(';')
  .map(c => c.trim().split('=')).filter(([k, v]) => k && v !== undefined)
  .map(([k, ...v]) => [k, decodeURIComponent(v.join('='))]));

const cookieOptions = maxAgeMs => ({
  httpOnly: true, secure: COOKIE_SECURE, sameSite: 'lax', path: '/', maxAge: maxAgeMs
});

const startSession = (res, user) => res.cookie(COOKIE, makeToken(user), cookieOptions(SESSION_DAYS * 864e5));

// Middleware: req.user con el usuario de la sesión (o null)
const attachUser = (req, res, next) => {
  req.user = null;
  const data = readToken(parseCookies(req.headers.cookie)[COOKIE]);
  if (data) {
    const user = findUser(u => u.id === data.uid);
    if (user && user.sessionVersion === data.sv) req.user = user;
  }
  next();
};

const requireUser = (req, res, next) => (req.user
  ? next()
  : res.status(401).json({ success: false, error: msg('login_required') }));

// Peticiones que cambian algo: solo desde el propio sitio (además de SameSite=Lax)
const sameOrigin = (req, res, next) => {
  if (['GET', 'HEAD', 'OPTIONS'].includes(req.method)) return next();
  const origin = req.headers.origin;
  if (origin) {
    let host;
    try { host = new URL(origin).host; } catch { host = ''; }
    if (host !== req.headers.host && origin !== PUBLIC_URL) {
      return res.status(403).json({ success: false, error: msg('origin') });
    }
  }
  next();
};

// Límite simple de intentos por IP (login/registro)
const attempts = new Map();
const rateLimit = (max, windowMs) => (req, res, next) => {
  const key = `${req.path}|${req.ip}`;
  const now = Date.now();
  const list = (attempts.get(key) || []).filter(t => t > now - windowMs);
  if (list.length >= max) {
    return res.status(429).json({ success: false, error: msg('too_many') });
  }
  list.push(now);
  attempts.set(key, list);
  next();
};
setInterval(() => {
  const now = Date.now();
  for (const [k, list] of attempts) if (!list.some(t => t > now - 3600e3)) attempts.delete(k);
}, 600e3).unref();

// Avisos para las estadísticas: events.on('account', (req, action, method, user))
const events = new (require('events'))();

// ---------------------------------------------------------------- rutas
const router = express.Router();
router.use(sameOrigin);

router.get('/me', (req, res) => {
  res.set('Cache-Control', 'no-store').json({ user: publicUser(req.user), google: !!GOOGLE });
});

router.post('/register', rateLimit(10, 15 * 60e3), async (req, res) => {
  const email = normEmail(req.body.email);
  const password = String(req.body.password || '');
  if (!validEmail(email)) return res.status(400).json({ success: false, error: msg('email_invalid') });
  if (password.length < 8 || password.length > 200) {
    return res.status(400).json({ success: false, error: msg('pw_short') });
  }
  if (ADMIN_EMAILS.has(email)) {
    return res.status(403).json({ success: false, error: msg('server_account') });
  }
  const users = loadUsers();
  const existing = findUser(u => u.email === email, users);
  if (existing) {
    const google = existing.googleSub && !existing.passwordHash;
    return res.status(409).json({ success: false, error: msg(google ? 'exists_google' : 'exists') });
  }
  const user = newUser({ email, name: req.body.name, passwordHash: await hashPassword(password) });
  users.push(user);
  saveUsers(users);
  startSession(res, user);
  events.emit('account', req, 'register', 'email', user);
  res.status(201).json({ success: true, user: publicUser(user) });
});

router.post('/login', rateLimit(10, 15 * 60e3), async (req, res) => {
  const email = normEmail(req.body.email);
  const user = findUser(u => u.email === email);
  const ok = user && user.passwordHash && await verifyPassword(String(req.body.password || ''), user.passwordHash);
  if (!ok) {
    events.emit('account', req, 'login_fail', 'email', user);
    const google = user && !user.passwordHash && user.googleSub;
    return res.status(401).json({ success: false, error: msg(google ? 'bad_login_google' : 'bad_login') });
  }
  startSession(res, user);
  events.emit('account', req, 'login', 'email', user);
  res.json({ success: true, user: publicUser(user) });
});

router.post('/logout', (req, res) => {
  revokeToken(parseCookies(req.headers.cookie)[COOKIE]);
  res.clearCookie(COOKIE, { httpOnly: true, secure: COOKIE_SECURE, sameSite: 'lax', path: '/' });
  res.json({ success: true });
});

// Google OAuth 2.0 (código de autorización)
const GOOGLE_REDIRECT = `${PUBLIC_URL}/auth/google/callback`;
const STATE_COOKIE = 'ownfonts_oauth_state';

router.get('/google', (req, res) => {
  if (!GOOGLE) return res.status(404).send(req.t('google_off'));
  const state = crypto.randomBytes(24).toString('base64url');
  res.cookie(STATE_COOKIE, state, cookieOptions(10 * 60e3));
  const params = new URLSearchParams({
    client_id: GOOGLE.id,
    redirect_uri: GOOGLE_REDIRECT,
    response_type: 'code',
    scope: 'openid email profile',
    state,
    prompt: 'select_account'
  });
  res.redirect(`https://accounts.google.com/o/oauth2/v2/auth?${params}`);
});

router.get('/google/callback', async (req, res) => {
  const fail = key => res.redirect(`${homePath(req)}?auth_error=${encodeURIComponent(req.t(key))}#cuenta`);
  if (!GOOGLE) return fail('google_off');
  const expectedState = parseCookies(req.headers.cookie)[STATE_COOKIE];
  res.clearCookie(STATE_COOKIE, { httpOnly: true, secure: COOKIE_SECURE, sameSite: 'lax', path: '/' });
  if (!req.query.code || !expectedState || req.query.state !== expectedState) {
    return fail('google_fail');
  }
  try {
    const tokenRes = await fetch('https://oauth2.googleapis.com/token', {
      method: 'POST',
      body: new URLSearchParams({
        code: String(req.query.code), client_id: GOOGLE.id, client_secret: GOOGLE.secret,
        redirect_uri: GOOGLE_REDIRECT, grant_type: 'authorization_code'
      }),
      signal: AbortSignal.timeout(10000)
    });
    const tokens = await tokenRes.json();
    if (!tokenRes.ok || !tokens.id_token) throw new Error(`token: ${tokenRes.status} ${tokens.error || ''}`);
    // El id_token llega directamente de Google por TLS: basta con validar sus campos
    const claims = JSON.parse(Buffer.from(tokens.id_token.split('.')[1], 'base64url').toString());
    if (claims.aud !== GOOGLE.id || !['accounts.google.com', 'https://accounts.google.com'].includes(claims.iss)
      || claims.exp * 1000 < Date.now() || !claims.email || claims.email_verified !== true) {
      throw new Error('id_token no válido o email sin verificar');
    }
    const email = normEmail(claims.email);
    const users = loadUsers();
    let user = findUser(u => u.googleSub === claims.sub, users) || findUser(u => u.email === email, users);
    const isNew = !user;
    if (user) {
      if (!user.verified && user.passwordHash) {
        // La cuenta se registró con ese email sin verificarlo: Google demuestra
        // quién es el dueño real, así que se anula la contraseña (pudo ponerla
        // otra persona) y se cierran sus sesiones
        user.passwordHash = null;
        user.sessionVersion += 1;
      }
      user.googleSub = claims.sub;
      user.verified = true;           // Google verificó el email
    } else {
      user = newUser({ email, name: claims.name, googleSub: claims.sub, verified: true });
      users.push(user);
    }
    saveUsers(users);
    startSession(res, user);
    events.emit('account', req, isNew ? 'register' : 'login', 'google', user);
    res.redirect(`${homePath(req)}#cuenta`);
  } catch (err) {
    console.error('Error en el login con Google:', err.message);
    fail('google_fail');
  }
});

module.exports = {
  router, attachUser, requireUser, sameOrigin, isAdmin, publicUser, events,
  // para scripts/user-admin.js
  loadUsers, saveUsers, hashPassword, newUser, normEmail, validEmail, DATA_DIR, readJson, writeJson, moveFile
};
