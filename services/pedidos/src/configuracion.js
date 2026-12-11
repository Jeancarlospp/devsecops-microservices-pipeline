const PUERTO_PREDETERMINADO = 3002;
const LONGITUD_MINIMA_SECRETO = 32;

/** Devuelve la URL normalizada, o null si no es una URL HTTP o HTTPS sin consulta ni fragmento. */
function leerUrlProductos(valor) {
  let direccion;
  try {
    // Request aplica las mismas restricciones que fetch, incluidas las de credenciales en la URL.
    direccion = new Request(valor).url;
  } catch {
    return null;
  }
  const esHttp = direccion.startsWith('http://') || direccion.startsWith('https://');
  return esHttp && !direccion.includes('?') && !direccion.includes('#') ? direccion : null;
}

/** Valida el entorno y enumera todos los problemas juntos, sin incluir los valores. */
function cargarConfiguracion(entorno) {
  const problemas = [];
  const jwtSecret = entorno.JWT_SECRET ?? '';
  if (jwtSecret.trim().length < LONGITUD_MINIMA_SECRETO) {
    problemas.push('JWT_SECRET es obligatoria y debe tener al menos 32 caracteres');
  }
  const puerto = Number(entorno.PORT ?? PUERTO_PREDETERMINADO);
  if (!Number.isInteger(puerto) || puerto < 1 || puerto > 65535) {
    problemas.push('PORT debe ser un número entero entre 1 y 65535');
  }
  const productosUrl = leerUrlProductos(entorno.PRODUCTOS_URL);
  if (productosUrl === null) {
    problemas.push('PRODUCTOS_URL es obligatoria y debe ser una URL HTTP o HTTPS válida');
  }
  if (problemas.length > 0) {
    throw new Error('El servicio pedidos no puede arrancar:\n- ' + problemas.join('\n- '));
  }
  return { jwtSecret, puerto, productosUrl, rutaBaseDatos: entorno.DB_PATH || ':memory:' };
}

module.exports = { cargarConfiguracion };
