const { bearer, servicioDePrueba, tokenDe } = require('../soporte');

let servicio;
let primero;
let segundo;

beforeEach(() => {
  servicio = servicioDePrueba();
  const datos = { productoId: 3, cantidad: 1, precioCentavos: 4550 };
  primero = servicio.pedidos.crear({ ...datos, usuarioId: 7 });
  segundo = servicio.pedidos.crear({ ...datos, usuarioId: 8 });
});

afterEach(() => servicio.pedidos.cerrar());

test('un cliente lista solo sus pedidos y un administrador lista todos', async () => {
  await servicio.http
    .get('/pedidos')
    .set('authorization', bearer(tokenDe()))
    .expect(200, [primero]);
  await servicio.http
    .get('/pedidos')
    .set('authorization', bearer(tokenDe({ rol: 'admin' })))
    .expect(200, [primero, segundo]);
});

test('un cliente puede consultar su pedido y el administrador puede consultar cualquiera', async () => {
  await servicio.http
    .get('/pedidos/1')
    .set('authorization', bearer(tokenDe()))
    .expect(200, primero);
  await servicio.http
    .get('/pedidos/2')
    .set('authorization', bearer(tokenDe({ rol: 'admin' })))
    .expect(200, segundo);
});

test('la consulta de un pedido ajeno responde igual que la de uno inexistente', async () => {
  const cabecera = bearer(tokenDe());
  const ajeno = await servicio.http.get('/pedidos/2').set('authorization', cabecera).expect(404);
  const ausente = await servicio.http.get('/pedidos/99').set('authorization', cabecera).expect(404);
  expect(ajeno.body).toEqual(ausente.body);
});

test.each(['/pedidos', '/pedidos/1'])('exige token al consultar %s', async (ruta) => {
  await servicio.http.get(ruta).expect(401);
});

test.each(['abc', '0', '-1', '1.5', '9007199254740992'])('rechaza el id %s', async (id) => {
  await servicio.http
    .get('/pedidos/' + id)
    .set('authorization', bearer(tokenDe()))
    .expect(400);
});
