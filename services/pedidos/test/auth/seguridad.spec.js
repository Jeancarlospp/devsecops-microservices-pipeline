const jwt = require('jsonwebtoken');
const { autenticar, exigirCliente } = require('../../src/seguridad');
const { jwtSecret, tokenDe } = require('../soporte');

const middleware = autenticar(jwtSecret);
const solicitud = (cabecera) => ({ get: () => cabecera });

test('acepta el esquema Bearer sin distinguir mayúsculas y conserva el mismo token', () => {
  const token = tokenDe();
  const req = solicitud('bEaReR ' + token);
  const siguiente = jest.fn();
  const res = { locals: {} };

  middleware(req, res, siguiente);

  expect(res.locals.autenticacion).toEqual({
    usuario: { id: 7, rol: 'cliente' },
    credencial: token,
  });
  expect(siguiente).toHaveBeenCalledTimes(1);
});

test.each([undefined, 'Basic ejemplo', 'Bearer inválido'])(
  'rechaza una cabecera inválida',
  (cabecera) => {
    expect(() => middleware(solicitud(cabecera), {}, jest.fn())).toThrow(
      expect.objectContaining({ estado: 401 }),
    );
  },
);

test.each([
  ['sub no canónico', () => tokenDe({ sub: '07' })],
  ['sub fuera de rango', () => tokenDe({ sub: '9007199254740992' })],
  ['sub de otro tipo', () => tokenDe({ sub: 7 })],
  ['correo faltante', () => tokenDe({ email: undefined })],
  ['rol desconocido', () => tokenDe({ rol: 'otro' })],
  ['exp faltante', () => tokenDe({}, {})],
  ['exp vencido', () => tokenDe({}, { expiresIn: -1 })],
  ['algoritmo diferente', () => tokenDe({}, { algorithm: 'HS384', expiresIn: '15m' })],
  [
    'firma diferente',
    () =>
      jwt.sign({ sub: '7', rol: 'cliente', email: 'cliente@example.test' }, jwtSecret.slice(1), {
        expiresIn: '15m',
      }),
  ],
])('rechaza un JWT con %s', (_, crearToken) => {
  const req = solicitud('Bearer ' + crearToken());
  expect(() => middleware(req, {}, jest.fn())).toThrow(expect.objectContaining({ estado: 401 }));
});

test('solo el rol cliente pasa el control de creación', () => {
  const siguiente = jest.fn();
  exigirCliente({}, { locals: { autenticacion: { usuario: { rol: 'cliente' } } } }, siguiente);
  expect(siguiente).toHaveBeenCalledTimes(1);
  expect(() =>
    exigirCliente({}, { locals: { autenticacion: { usuario: { rol: 'admin' } } } }, siguiente),
  ).toThrow(expect.objectContaining({ estado: 403 }));
});
