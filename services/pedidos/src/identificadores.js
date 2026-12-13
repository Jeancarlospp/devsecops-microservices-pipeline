function esId(valor) {
  return Number.isSafeInteger(valor) && valor > 0;
}

function idDesdeTexto(texto) {
  if (typeof texto !== 'string') {
    return null;
  }
  const id = Number(texto);
  return esId(id) && String(id) === texto ? id : null;
}

module.exports = { esId, idDesdeTexto };
