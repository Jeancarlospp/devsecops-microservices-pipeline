const express = require('express');
const helmet = require('helmet');
const { ErrorHttp, manejarError } = require('./error-http');
const { esId, idDesdeTexto } = require('./identificadores');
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

function leerId(texto) {
  const id = idDesdeTexto(texto);
  if (!id) {
    throw new ErrorHttp(400, 'El identificador debe ser un entero positivo');
  }
  return id;
}

function crearApp({ jwtSecret, reservar, pedidos }) {
  const app = express();
  app.disable('x-powered-by');
  app.use(helmet());
  app.get('/health', (req, res) => res.json({ estado: 'ok' }));

  const protegido = autenticar(jwtSecret);
  const json = express.json({ limit: '16kb' });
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

  app.get('/pedidos', protegido, (req, res) => {
    res.json(pedidos.listar(req.usuario));
  });
  app.get('/pedidos/:id', protegido, (req, res) => {
    const pedido = pedidos.buscar(leerId(req.params.id), req.usuario);
    if (!pedido) {
      throw new ErrorHttp(404, 'Pedido no encontrado');
    }
    res.json(pedido);
  });

  app.use((req, res) => res.status(404).json({ mensaje: 'Ruta no encontrada' }));
  app.use(manejarError);
  return app;
}

module.exports = { crearApp };
