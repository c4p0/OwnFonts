#!/usr/bin/env node
// Gestión de cuentas de OwnFonts desde el servidor.
//
// Como root, en el servidor:
//   node /opt/ownfonts/scripts/user-admin.js list
//   node /opt/ownfonts/scripts/user-admin.js set-password <email> [nombre]
//       Crea la cuenta (verificada) o cambia su contraseña; la pide por teclado
//       sin mostrarla. Así se crea la cuenta de admin (email en ADMIN_EMAILS).
//   node /opt/ownfonts/scripts/user-admin.js delete <email>
//
// Usa el mismo DATA_DIR que el servicio (por defecto /opt/ownfonts/storage).
// Lanzado como root, lee ADMIN_EMAILS y DATA_DIR de /etc/ownfonts/env y se
// vuelve a ejecutar como el usuario del servicio (los datos deben ser suyos).
const path = require('path');
const fs = require('fs');
const { spawnSync } = require('child_process');

if (process.getuid && process.getuid() === 0) {
  const vars = {};
  try {
    for (const line of fs.readFileSync(process.env.ENV_FILE || '/etc/ownfonts/env', 'utf8').split('\n')) {
      const m = line.match(/^\s*(ADMIN_EMAILS|DATA_DIR)\s*=\s*(.*?)\s*$/);
      if (m) vars[m[1]] = m[2].replace(/^["']|["']$/g, '');
    }
  } catch (err) {
    console.error(`Aviso: no se pudo leer el archivo de entorno (${err.message})`);
  }
  const user = process.env.APP_USER || 'ownfonts';
  const env = Object.entries(vars).map(([k, v]) => `${k}=${v}`);
  const r = spawnSync('sudo', ['-u', user, 'env', ...env, 'OWNFONTS_CLI=1',
    process.execPath, __filename, ...process.argv.slice(2)], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
}

process.chdir(path.join(__dirname, '..'));
const auth = require('../auth');

const askPassword = prompt => new Promise((resolve, reject) => {
  const stdin = process.stdin;
  if (!stdin.isTTY) {
    // Sin terminal: se lee la primera línea de stdin
    let data = '';
    stdin.setEncoding('utf8');
    stdin.on('data', c => { data += c; });
    stdin.on('end', () => resolve(data.split(/\r?\n/)[0]));
    return;
  }
  process.stdout.write(prompt);
  stdin.setRawMode(true);
  stdin.resume();
  stdin.setEncoding('utf8');
  let pw = '';
  const onData = ch => {
    if (ch === '\r' || ch === '\n' || ch === '\u0004') {
      stdin.setRawMode(false);
      stdin.pause();
      stdin.removeListener('data', onData);
      process.stdout.write('\n');
      resolve(pw);
    } else if (ch === '\u0003') {
      stdin.setRawMode(false);
      reject(new Error('cancelado'));
    } else if (ch === '\u007f' || ch === '\b') {
      pw = pw.slice(0, -1);
    } else {
      pw += ch;
    }
  };
  stdin.on('data', onData);
});

const main = async () => {
  const [cmd, rawEmail, name] = process.argv.slice(2);
  const users = auth.loadUsers();

  if (cmd === 'list') {
    for (const u of users) {
      const how = [u.passwordHash && 'contraseña', u.googleSub && 'Google'].filter(Boolean).join(' + ');
      console.log(`${u.email}\t${u.name}\t${how || '-'}\t${u.verified ? 'verificada' : 'sin verificar'}\t${auth.isAdmin(u) ? 'ADMIN' : ''}\t${u.created}`);
    }
    if (!users.length) console.log('(sin cuentas)');
    return;
  }

  const email = auth.normEmail(rawEmail);
  if (!['set-password', 'delete'].includes(cmd) || !auth.validEmail(email)) {
    console.error('Uso: user-admin.js list | set-password <email> [nombre] | delete <email>');
    process.exit(2);
  }

  if (cmd === 'delete') {
    const rest = users.filter(u => u.email !== email);
    if (rest.length === users.length) throw new Error(`No existe ${email}`);
    auth.saveUsers(rest);
    console.log(`Cuenta ${email} eliminada (sus fuentes compartidas siguen publicadas)`);
    return;
  }

  const pw = await askPassword(`Contraseña para ${email}: `);
  if (pw.length < 8) throw new Error('La contraseña debe tener al menos 8 caracteres');
  if (process.stdin.isTTY) {
    const again = await askPassword('Repítela: ');
    if (again !== pw) throw new Error('Las contraseñas no coinciden');
  }
  const hash = await auth.hashPassword(pw);
  let user = users.find(u => u.email === email);
  if (user) {
    user.passwordHash = hash;
    user.verified = true;
    user.sessionVersion += 1;     // cierra las sesiones abiertas
    if (name) user.name = name;
  } else {
    user = auth.newUser({ email, name, passwordHash: hash, verified: true });
    users.push(user);
  }
  auth.saveUsers(users);
  console.log(`Contraseña guardada para ${email}${auth.isAdmin(user) ? ' (admin)' : ''}`);
};

main().catch(err => {
  console.error(`ERROR: ${err.message}`);
  process.exit(1);
});
