const { randomBytes } = require('node:crypto');
const jwt = require('jsonwebtoken');
const request = require('supertest');
const { crearApp } = require('../src/app');
const { abrirPedidos } = require('../src/repositorio');

const jwtSecret = randomBytes(32).toString('hex');

function tokenDe({ sub = '7', rol = 'cliente', ...otros } = {}, opciones = { expiresIn: '15m' }) {
  return jwt.sign({ sub, rol, email: 'cliente@example.test', ...otros }, jwtSecret, opciones);
}

function servicioDePrueba(reservar) {
  const pedidos = abrirPedidos(':memory:');
  const http = request(crearApp({ jwtSecret, reservar, pedidos }));
  return { http, pedidos };
}

function bearer(token) {
  return 'Bearer ' + token;
}

module.exports = { jwtSecret, tokenDe, servicioDePrueba, bearer };
