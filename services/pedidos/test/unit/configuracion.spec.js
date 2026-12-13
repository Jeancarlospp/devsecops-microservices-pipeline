const { randomBytes } = require('node:crypto');
const { cargarConfiguracion } = require('../../src/configuracion');

const entorno = {
  JWT_SECRET: randomBytes(32).toString('hex'),
  PRODUCTOS_URL: 'http://productos:8000',
};

test('usa los valores predeterminados y conserva el secreto original', () => {
  expect(cargarConfiguracion(entorno)).toEqual({
    jwtSecret: entorno.JWT_SECRET,
    productosUrl: 'http://productos:8000/',
    puerto: 3002,
    rutaBaseDatos: ':memory:',
  });
});

test.each([undefined, 'corto', ' '.repeat(32)])('exige JWT_SECRET válido', (JWT_SECRET) => {
  expect(() => cargarConfiguracion({ ...entorno, JWT_SECRET })).toThrow('JWT_SECRET');
});

test.each([undefined, 'file:///tmp', 'http://usuario@productos:8000', 'https://productos/?x=1'])(
  'exige una URL HTTP de productos sin credenciales ni parámetros',
  (PRODUCTOS_URL) => {
    expect(() => cargarConfiguracion({ ...entorno, PRODUCTOS_URL })).toThrow('PRODUCTOS_URL');
  },
);

test.each(['0', '65536', '1.5', ''])('rechaza un puerto inválido', (PORT) => {
  expect(() => cargarConfiguracion({ ...entorno, PORT })).toThrow('PORT');
});

test('enumera todos los problemas juntos sin mostrar los valores', () => {
  const invalido = { JWT_SECRET: 'secreto-corto', PORT: '0', PRODUCTOS_URL: 'ftp://x' };
  expect(() => cargarConfiguracion(invalido)).toThrow(
    /no puede arrancar:\n- JWT_SECRET.*\n- PORT.*\n- PRODUCTOS_URL/,
  );
  expect(() => cargarConfiguracion(invalido)).not.toThrow('secreto-corto');
});
