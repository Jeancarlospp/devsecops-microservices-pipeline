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
  const listaCompleta = base.prepare('SELECT * FROM pedidos ORDER BY id');
  const listaDeUsuario = base.prepare('SELECT * FROM pedidos WHERE usuario_id = ? ORDER BY id');
  const buscarPorId = base.prepare('SELECT * FROM pedidos WHERE id = ?');
  const buscarDelUsuario = base.prepare('SELECT * FROM pedidos WHERE id = ? AND usuario_id = ?');

  return {
    crear(datos) {
      const totalCentavos = calcularTotal(datos.precioCentavos, datos.cantidad);
      const creadoEn = new Date().toISOString();
      return presentarPedido(insertar.get({ ...datos, totalCentavos, creadoEn }));
    },
    listar(usuario) {
      const filas = usuario.rol === 'admin' ? listaCompleta.all() : listaDeUsuario.all(usuario.id);
      return filas.map(presentarPedido);
    },
    buscar(id, usuario) {
      const fila =
        usuario.rol === 'admin' ? buscarPorId.get(id) : buscarDelUsuario.get(id, usuario.id);
      return fila && presentarPedido(fila);
    },
    cerrar() {
      base.close();
    },
  };
}

module.exports = { abrirPedidos };
