const express = require('express');

function crearApp() {
  const app = express();
  app.get('/health', (req, res) => res.json({ estado: 'ok' }));
  return app;
}

module.exports = { crearApp };
