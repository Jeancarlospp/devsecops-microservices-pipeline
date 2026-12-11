const { crearApp } = require('./app');
const { cargarConfiguracion } = require('./configuracion');
const { crearReservaProductos } = require('./productos');
const { abrirPedidos } = require('./repositorio');

const PLAZO_APAGADO_MS = 5000;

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

  // Apagado ordenado: deja de aceptar conexiones y cierra la base. Además, como PID 1 del contenedor
  // Node ignora SIGTERM si no hay manejador, y docker stop esperaría 10 s antes de matarlo.
  const detener = () => {
    servidor.close();
    // Si una petición en curso no termina a tiempo, se corta para no llegar al SIGKILL de docker stop.
    setTimeout(() => servidor.closeAllConnections(), PLAZO_APAGADO_MS).unref();
  };
  process.once('SIGTERM', detener);
  process.once('SIGINT', detener);
}

function arrancar() {
  let configuracion;
  try {
    configuracion = cargarConfiguracion(process.env);
  } catch (error) {
    console.error(error.message);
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
