const { ErrorHttp } = require('../../src/error-http');
const { bearer, servicioDePrueba, tokenDe } = require('../soporte');

const cuerpo = { producto_id: 3, cantidad: 2 };
const token = tokenDe();
let servicio;
let reservar;

beforeEach(() => {
  reservar = jest.fn().mockResolvedValue(4550);
  servicio = servicioDePrueba(reservar);
});

afterEach(() => servicio.pedidos.cerrar());

test('crea un pedido confirmado con la identidad del JWT y el precio consultado', async () => {
  const respuesta = await servicio.http
    .post('/pedidos')
    .set('authorization', bearer(token))
    .send(cuerpo)
    .expect(201);

  expect(reservar).toHaveBeenCalledWith(3, 2, token);
  expect(respuesta.body).toEqual({
    id: 1,
    usuario_id: 7,
    producto_id: 3,
    cantidad: 2,
    precio_unitario: 45.5,
    total: 91,
    estado: 'confirmado',
    creado_en: expect.any(String),
  });
  expect(new Date(respuesta.body.creado_en).toISOString()).toBe(respuesta.body.creado_en);
});

test.each([401, 404, 409, 503])(
  'si falla la reserva con %i, no guarda el pedido',
  async (estado) => {
    reservar.mockRejectedValueOnce(new ErrorHttp(estado, 'Fallo de productos'));
    const crear = jest.spyOn(servicio.pedidos, 'crear');

    await servicio.http
      .post('/pedidos')
      .set('authorization', bearer(token))
      .send(cuerpo)
      .expect(estado);

    expect(crear).not.toHaveBeenCalled();
  },
);

test.each([
  { producto_id: 3 },
  { ...cuerpo, usuario_id: 8 },
  { ...cuerpo, precio_unitario: 2 },
  { ...cuerpo, producto_id: '3' },
  { ...cuerpo, producto_id: 0 },
  { ...cuerpo, cantidad: 1.5 },
  { ...cuerpo, cantidad: 101 },
  [],
])('rechaza una entrada inválida sin reservar stock', async (entrada) => {
  await servicio.http
    .post('/pedidos')
    .set('authorization', bearer(token))
    .send(entrada)
    .expect(400);
  expect(reservar).not.toHaveBeenCalled();
});

test('exige autenticación y reserva solo para el rol cliente', async () => {
  await servicio.http.post('/pedidos').send(cuerpo).expect(401);
  await servicio.http
    .post('/pedidos')
    .set('authorization', bearer(tokenDe({ rol: 'admin' })))
    .send(cuerpo)
    .expect(403);
  expect(reservar).not.toHaveBeenCalled();
});
