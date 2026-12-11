class ErrorHttp extends Error {
  constructor(estado, mensaje, opciones) {
    super(mensaje, opciones);
    this.estado = estado;
  }
}

module.exports = { ErrorHttp };
