const { crearApp } = require('./app');
const { cargarConfiguracion } = require('./configuracion');
const { crearReservaProductos } = require('./productos');
const { abrirPedidos } = require('./repositorio');

function iniciar(configuracion) {
  const { puerto, jwtSecret, productosUrl, rutaBaseDatos } = configuracion;
  const pedidos = abrirPedidos(rutaBaseDatos);
  const reservar = crearReservaProductos(productosUrl);
  const servidor = crearApp({ jwtSecret, reservar, pedidos }).listen(puerto, '0.0.0.0');

  servidor.on('close', () => pedidos.cerrar());
  servidor.on('error', () => {
    console.error('El servicio pedidos no pudo abrir el puerto configurado');
    process.exitCode = 1;
  });
}

function arrancar() {
  let configuracion;
  try {
    configuracion = cargarConfiguracion(process.env);
  } catch (error) {
    console.error('El servicio pedidos no puede arrancar: ' + error.message);
    process.exitCode = 1;
    return;
  }

  try {
    iniciar(configuracion);
  } catch {
    console.error('El servicio pedidos no pudo abrir su base de datos');
    process.exitCode = 1;
  }
}

arrancar();
