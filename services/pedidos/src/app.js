const express = require('express');
const { ErrorHttp, manejarError } = require('./error-http');
const { esId } = require('./identificadores');
const { autenticar, exigirCliente } = require('./seguridad');

const LIMITE_CANTIDAD = 100;

function leerPedido(cuerpo) {
  if (!cuerpo || Object.keys(cuerpo).length !== 2) {
    throw new ErrorHttp(400, 'Se esperan producto_id y cantidad');
  }
  const { producto_id: productoId, cantidad } = cuerpo;
  if (!esId(productoId) || !esId(cantidad) || cantidad > LIMITE_CANTIDAD) {
    throw new ErrorHttp(400, 'producto_id y cantidad deben ser enteros válidos');
  }
  return { productoId, cantidad };
}

function crearApp({ jwtSecret, reservar, pedidos }) {
  const app = express();
  app.get('/health', (req, res) => res.json({ estado: 'ok' }));

  const protegido = autenticar(jwtSecret);
  const json = express.json();
  app.post('/pedidos', protegido, exigirCliente, json, async (req, res) => {
    const { productoId, cantidad } = leerPedido(req.body);
    const precioCentavos = await reservar(productoId, cantidad, req.token);
    const pedido = pedidos.crear({
      usuarioId: req.usuario.id,
      productoId,
      cantidad,
      precioCentavos,
    });
    res.status(201).json(pedido);
  });

  app.use(manejarError);
  return app;
}

module.exports = { crearApp };
