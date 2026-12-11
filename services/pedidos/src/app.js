const express = require('express');
const helmet = require('helmet');
const { ErrorHttp, manejarError } = require('./error-http');
const { esId, idDesdeTexto } = require('./identificadores');
const { autenticar, exigirCliente } = require('./seguridad');

const LIMITE_CANTIDAD = 100;

function validarPedido(req, res, next) {
  const cuerpo = req.body;
  if (!cuerpo || Object.keys(cuerpo).length !== 2) {
    throw new ErrorHttp(400, 'Se esperan producto_id y cantidad');
  }
  const { producto_id: productoId, cantidad } = cuerpo;
  if (!esId(productoId) || !esId(cantidad) || cantidad > LIMITE_CANTIDAD) {
    throw new ErrorHttp(400, 'producto_id y cantidad deben ser enteros válidos');
  }
  res.locals.pedido = { productoId, cantidad };
  next();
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

  const requireAuth = autenticar(jwtSecret);
  const json = express.json({ limit: '16kb' });
  app.post('/pedidos', requireAuth, exigirCliente, json, validarPedido, async (req, res) => {
    const { productoId, cantidad } = res.locals.pedido;
    const { usuario, credencial } = res.locals.autenticacion;
    const precioCentavos = await reservar(productoId, cantidad, credencial);
    const pedido = pedidos.crear({ usuarioId: usuario.id, productoId, cantidad, precioCentavos });
    res.status(201).json(pedido);
  });

  app.get('/pedidos', requireAuth, (req, res) => {
    res.json(pedidos.listar(res.locals.autenticacion.usuario));
  });
  app.get('/pedidos/:id', requireAuth, (req, res) => {
    const pedido = pedidos.buscar(leerId(req.params.id), res.locals.autenticacion.usuario);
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
