// Anti-bots sin terceros para el formulario de subida (sustituye a reCAPTCHA):
// - ALTCHA (MIT, https://altcha.org): el navegador resuelve en segundo plano una
//   prueba de trabajo que emite y verifica este servidor; no hay desafío visible
//   ni se envían datos a nadie.
// - Campo trampa (honeypot): un campo oculto que una persona nunca rellena.
//
// El secreto HMAC sale de ALTCHA_HMAC_SECRET o, si no existe, de
// DATA_DIR/altcha-secret (se crea al arrancar, permisos 0600).
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { create, CappedMap, randomInt } = require('altcha-lib/frameworks/express');
const { deriveKey } = require('altcha-lib/algorithms/pbkdf2');

// Coste de la prueba: el navegador prueba contadores 0..counter con PBKDF2 de
// COST iteraciones cada uno; con estos valores tarda ~1 s en un móvil medio.
const COST = 1000;
const COUNTER_MIN = 2000;
const COUNTER_MAX = 6000;
const TTL_MS = 30 * 60 * 1000;          // el desafío caduca a los 30 min
const HONEYPOT = 'website';              // nombre del campo trampa del formulario

function loadSecret(dataDir) {
  if (process.env.ALTCHA_HMAC_SECRET) return process.env.ALTCHA_HMAC_SECRET;
  const file = path.join(dataDir, 'altcha-secret');
  try {
    const s = fs.readFileSync(file, 'utf8').trim();
    if (s) return s;
  } catch { /* se crea abajo */ }
  const s = crypto.randomBytes(32).toString('hex');
  fs.mkdirSync(dataDir, { recursive: true });
  fs.writeFileSync(file, s + '\n', { mode: 0o600 });
  return s;
}

module.exports = function antibot({ dataDir }) {
  const secret = loadSecret(dataDir);
  const keySecret = crypto.createHmac('sha256', secret).update('altcha-key-signature').digest('hex');
  // Desafíos ya usados: impide reenviar la misma solución
  const store = new CappedMap({ maxSize: 50000 });
  const altcha = create({
    deriveKey,
    hmacSignatureSecret: secret,
    hmacKeySignatureSecret: keySecret,
    store,
    createChallengeParameters: () => ({
      algorithm: 'PBKDF2/SHA-256',
      cost: COST,
      counter: randomInt(COUNTER_MIN, COUNTER_MAX),
      expiresAt: new Date(Date.now() + TTL_MS),
    }),
  });

  // Devuelve null si pasa, o el motivo: honeypot | missing | invalid | error
  async function check(body) {
    if (String(body?.[HONEYPOT] || '').trim()) return 'honeypot';
    const payload = body?.altcha;
    if (!payload) return 'missing';
    try {
      const r = await altcha.verify(payload, deriveKey, secret, keySecret, store);
      return r.error ? 'invalid' : null;
    } catch (err) {
      console.error('Error verificando ALTCHA:', err);
      return 'error';
    }
  }

  return { challengeHandler: altcha.challengeHandler, check, HONEYPOT };
};
