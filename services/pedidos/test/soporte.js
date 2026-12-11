const { randomBytes } = require('node:crypto');
const jwt = require('jsonwebtoken');

const jwtSecret = randomBytes(32).toString('hex');

function tokenDe({ sub = '7', rol = 'cliente', ...otros } = {}, opciones = { expiresIn: '15m' }) {
  return jwt.sign({ sub, rol, email: 'cliente@example.test', ...otros }, jwtSecret, opciones);
}

module.exports = { jwtSecret, tokenDe };
