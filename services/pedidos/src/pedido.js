function calcularTotal(precioCentavos, cantidad) {
  return precioCentavos * cantidad;
}

function presentarPedido({
  id,
  usuario_id,
  producto_id,
  cantidad,
  precio_centavos,
  total_centavos,
  estado,
  creado_en,
}) {
  return {
    id,
    usuario_id,
    producto_id,
    cantidad,
    precio_unitario: precio_centavos / 100,
    total: total_centavos / 100,
    estado,
    creado_en,
  };
}

module.exports = { calcularTotal, presentarPedido };
