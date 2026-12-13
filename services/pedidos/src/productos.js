const { ErrorHttp } = require('./error-http');
const { esId } = require('./identificadores');

const TIEMPO_LIMITE_MS = 5000;
const PRECIO_MAXIMO = 100_000_000;

function errorProductos(estado, reserva) {
  if (estado === 401) {
    return new ErrorHttp(401, 'Token inválido o expirado');
  }
  if (estado === 404) {
    return new ErrorHttp(404, 'Producto no encontrado');
  }
  if (reserva && estado === 409) {
    return new ErrorHttp(409, 'Stock insuficiente');
  }
  return new ErrorHttp(503, 'Productos no está disponible');
}

async function solicitar(base, productoId, opciones, venceEn) {
  const reserva = opciones.method === 'POST';
  if (!esId(productoId)) {
    throw new ErrorHttp(400, 'El identificador debe ser un entero positivo');
  }
  const ruta = 'productos/' + productoId + (reserva ? '/reservar' : '');
  const tiempoRestante = Math.ceil(venceEn - performance.now());
  if (tiempoRestante <= 0) {
    throw errorProductos(503);
  }
  try {
    const respuesta = await fetch(new URL(ruta, base), {
      ...opciones,
      signal: AbortSignal.timeout(tiempoRestante),
      redirect: 'error',
    });
    if (respuesta.status !== 200 || reserva) {
      await respuesta.body?.cancel();
    }
    if (respuesta.status !== 200) {
      throw errorProductos(respuesta.status, reserva);
    }
    return reserva ? undefined : await respuesta.json();
  } catch (error) {
    if (error instanceof ErrorHttp) {
      throw error;
    }
    throw new ErrorHttp(503, 'Productos no está disponible', { cause: error });
  }
}

function validarPrecio(precio) {
  if (!Number.isFinite(precio) || precio <= 0 || precio >= PRECIO_MAXIMO) {
    throw errorProductos(503);
  }
  const precioCentavos = Math.round(precio * 100);
  if (precioCentavos / 100 !== precio) {
    throw errorProductos(503);
  }
  return precioCentavos;
}

function crearReservaProductos(urlBase) {
  const base = urlBase.endsWith('/') ? urlBase : urlBase + '/';

  return async (productoId, cantidad, credencial) => {
    const authorization = 'Bearer ' + credencial;
    const venceEn = performance.now() + TIEMPO_LIMITE_MS;
    const producto = await solicitar(base, productoId, { headers: { authorization } }, venceEn);
    const precioCentavos = validarPrecio(producto?.precio);
    await solicitar(
      base,
      productoId,
      {
        method: 'POST',
        headers: { authorization, 'content-type': 'application/json' },
        body: JSON.stringify({ cantidad }),
      },
      venceEn,
    );
    return precioCentavos;
  };
}

module.exports = { crearReservaProductos };
