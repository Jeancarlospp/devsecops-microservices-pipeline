const Database = require('better-sqlite3');
const { calcularTotal, presentarPedido } = require('./pedido');

function abrirPedidos(ruta) {
  const base = new Database(ruta);
  base.exec(
    'CREATE TABLE IF NOT EXISTS pedidos (' +
      'id INTEGER PRIMARY KEY, usuario_id INTEGER NOT NULL, producto_id INTEGER NOT NULL, ' +
      'cantidad INTEGER NOT NULL, precio_centavos INTEGER NOT NULL, total_centavos INTEGER NOT NULL, ' +
      "estado TEXT NOT NULL DEFAULT 'confirmado', creado_en TEXT NOT NULL)",
  );
  const insertar = base.prepare(
    'INSERT INTO pedidos (usuario_id, producto_id, cantidad, precio_centavos, total_centavos, creado_en) ' +
      'VALUES (@usuarioId, @productoId, @cantidad, @precioCentavos, @totalCentavos, @creadoEn) RETURNING *',
  );

  return {
    crear(datos) {
      const totalCentavos = calcularTotal(datos.precioCentavos, datos.cantidad);
      const creadoEn = new Date().toISOString();
      return presentarPedido(insertar.get({ ...datos, totalCentavos, creadoEn }));
    },
    cerrar() {
      base.close();
    },
  };
}

module.exports = { abrirPedidos };
