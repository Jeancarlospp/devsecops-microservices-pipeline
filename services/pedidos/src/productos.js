const { ErrorHttp } = require('./error-http');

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

async function solicitar(url, opciones, reserva) {
  try {
    const respuesta = await fetch(url, { ...opciones, redirect: 'manual' });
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

function crearReservaProductos(urlBase) {
  const base = urlBase.endsWith('/') ? urlBase : urlBase + '/';

  return async (productoId, cantidad, token) => {
    const ruta = 'productos/' + productoId;
    const authorization = 'Bearer ' + token;
    const signal = AbortSignal.timeout(TIEMPO_LIMITE_MS);
    const producto = await solicitar(
      new URL(ruta, base),
      { headers: { authorization }, signal },
      false,
    );
    const precio = producto?.precio;
    if (!Number.isFinite(precio) || precio <= 0 || precio >= PRECIO_MAXIMO) {
      throw errorProductos(503);
    }
    const precioCentavos = Math.round(precio * 100);
    if (precioCentavos / 100 !== precio) {
      throw errorProductos(503);
    }

    await solicitar(
      new URL(ruta + '/reservar', base),
      {
        method: 'POST',
        headers: { authorization, 'content-type': 'application/json' },
        body: JSON.stringify({ cantidad }),
        signal,
      },
      true,
    );
    return precioCentavos;
  };
}

module.exports = { crearReservaProductos };
