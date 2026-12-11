const nock = require('nock');
const { crearReservaProductos } = require('../../src/productos');
const { tokenDe } = require('../soporte');

const origen = 'http://productos.example.test';
const reservar = crearReservaProductos(origen);
const token = tokenDe();
const cabeceras = { reqheaders: { authorization: 'Bearer ' + token } };

beforeAll(() => nock.disableNetConnect());
afterEach(() => nock.cleanAll());
afterAll(() => nock.enableNetConnect());

test('consulta precio y reserva la cantidad con el mismo JWT', async () => {
  const api = nock(origen, cabeceras)
    .get('/productos/3')
    .reply(200, { precio: 45.5 })
    .post('/productos/3/reservar', { cantidad: 2 })
    .reply(200, { stock_restante: 10 });

  await expect(reservar(3, 2, token)).resolves.toBe(4550);
  expect(api.isDone()).toBe(true);
});

test.each([
  [401, 401],
  [404, 404],
  [409, 503],
  [500, 503],
  [302, 503],
])('traduce %i de la consulta a %i y evita la reserva', async (respuesta, estado) => {
  const api = nock(origen, cabeceras).get('/productos/3').reply(respuesta);
  await expect(reservar(3, 2, token)).rejects.toMatchObject({ estado });
  expect(api.isDone()).toBe(true);
});

test.each([
  [401, 401],
  [404, 404],
  [409, 409],
  [500, 503],
])('traduce %i de la reserva a %i', async (respuesta, estado) => {
  const api = nock(origen, cabeceras)
    .get('/productos/3')
    .reply(200, { precio: 45.5 })
    .post('/productos/3/reservar', { cantidad: 2 })
    .reply(respuesta);

  await expect(reservar(3, 2, token)).rejects.toMatchObject({ estado });
  expect(api.isDone()).toBe(true);
});

test('devuelve 503 si productos no responde', async () => {
  const api = nock(origen, cabeceras).get('/productos/3').replyWithError('sin conexión');
  await expect(reservar(3, 2, token)).rejects.toMatchObject({ estado: 503 });
  expect(api.isDone()).toBe(true);
});

test('devuelve 503 si el precio no es un número válido', async () => {
  const api = nock(origen, cabeceras).get('/productos/3').reply(200, { precio: '45.5' });
  await expect(reservar(3, 2, token)).rejects.toMatchObject({ estado: 503 });
  expect(api.isDone()).toBe(true);
});

test('rechaza un identificador inválido antes de realizar la solicitud', async () => {
  await expect(reservar('3', 2, token)).rejects.toMatchObject({ estado: 400 });
});

test('agota el tiempo de espera y devuelve 503', async () => {
  const api = nock(origen, cabeceras)
    .get('/productos/3')
    .delayConnection(5_500)
    .reply(200, { precio: 45.5 });
  await expect(reservar(3, 2, token)).rejects.toMatchObject({ estado: 503 });
  expect(api.isDone()).toBe(true);
}, 7_000);
