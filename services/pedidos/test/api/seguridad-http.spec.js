const { bearer, servicioDePrueba, tokenDe } = require('../soporte');

let servicio;
let reservar;

beforeEach(() => {
  reservar = jest.fn();
  servicio = servicioDePrueba(reservar);
});

afterEach(() => servicio.pedidos.cerrar());

test('envía cabeceras de seguridad y omite la identificación de Express', async () => {
  const respuesta = await servicio.http.get('/health').expect('x-content-type-options', 'nosniff');
  expect(respuesta.headers['x-powered-by']).toBeUndefined();
  expect(respuesta.headers['access-control-allow-origin']).toBeUndefined();
});

test('devuelve 400 sin repetir el JSON inválido o demasiado grande', async () => {
  for (const cuerpo of ['{entrada-no-valida', JSON.stringify({ dato: 'x'.repeat(17_000) })]) {
    await servicio.http
      .post('/pedidos')
      .set('authorization', bearer(tokenDe()))
      .type('json')
      .send(cuerpo)
      .expect(400, { mensaje: 'Solicitud inválida' });
  }
  expect(reservar).not.toHaveBeenCalled();
});

test('responde con un error genérico si falla la persistencia después de reservar', async () => {
  reservar.mockResolvedValue(4550);
  const registrar = jest.spyOn(console, 'error').mockImplementation(() => {});
  jest.spyOn(servicio.pedidos, 'crear').mockImplementation(() => {
    throw new Error('detalle interno de SQLite');
  });

  try {
    await servicio.http
      .post('/pedidos')
      .set('authorization', bearer(tokenDe()))
      .send({ producto_id: 3, cantidad: 2 })
      .expect(500, { mensaje: 'Error interno del servicio' });
    expect(registrar).toHaveBeenCalledWith('Error interno del servicio pedidos');
  } finally {
    registrar.mockRestore();
  }
});
