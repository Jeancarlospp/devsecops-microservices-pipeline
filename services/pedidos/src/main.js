const { crearApp } = require('./app');
const { cargarConfiguracion } = require('./configuracion');

try {
  const { puerto } = cargarConfiguracion(process.env);
  const servidor = crearApp().listen(puerto, '0.0.0.0');
  servidor.on('error', () => {
    console.error('El servicio pedidos no pudo abrir el puerto configurado');
    process.exitCode = 1;
  });
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
