const PUERTO_PREDETERMINADO = 3002;
const LONGITUD_MINIMA_SECRETO = 32;

function leerUrlProductos(valor) {
  try {
    const url = new URL(valor);
    if (
      ['http:', 'https:'].includes(url.protocol) &&
      !url.username &&
      !url.password &&
      !url.search &&
      !url.hash
    ) {
      return url.href;
    }
  } catch {
    // El mensaje de configuración se genera abajo, sin incluir el valor recibido.
  }
  throw new Error('PRODUCTOS_URL es obligatoria y debe ser una URL HTTP o HTTPS válida');
}

function cargarConfiguracion(entorno) {
  const jwtSecret = entorno.JWT_SECRET ?? '';
  if (jwtSecret.trim().length < LONGITUD_MINIMA_SECRETO) {
    throw new Error('JWT_SECRET es obligatoria y debe tener al menos 32 caracteres');
  }
  const puerto = Number(entorno.PORT ?? PUERTO_PREDETERMINADO);
  if (!Number.isInteger(puerto) || puerto < 1 || puerto > 65535) {
    throw new Error('PORT debe ser un número entero entre 1 y 65535');
  }
  return {
    jwtSecret,
    puerto,
    productosUrl: leerUrlProductos(entorno.PRODUCTOS_URL),
    rutaBaseDatos: entorno.DB_PATH || ':memory:',
  };
}

module.exports = { cargarConfiguracion };
