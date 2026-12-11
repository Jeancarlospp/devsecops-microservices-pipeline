class ErrorHttp extends Error {
  constructor(estado, mensaje, opciones) {
    super(mensaje, opciones);
    this.estado = estado;
  }
}

function manejarError(error, req, res, next) {
  if (res.headersSent) {
    return next(error);
  }
  if (error instanceof ErrorHttp) {
    return res.status(error.estado).json({ mensaje: error.message });
  }
  console.error('Error interno del servicio pedidos');
  return res.status(500).json({ mensaje: 'Error interno del servicio' });
}

module.exports = { ErrorHttp, manejarError };
