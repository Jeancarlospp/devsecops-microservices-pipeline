import { cargarConfiguracion, ErrorConfiguracion } from '../../src/configuracion';
import { SECRETO_DE_PRUEBA } from '../utilidades';

describe('cargarConfiguracion', () => {
  it('usa los valores por defecto cuando solo hay JWT_SECRET', () => {
    expect(cargarConfiguracion({ JWT_SECRET: SECRETO_DE_PRUEBA })).toEqual({
      puerto: 3001,
      jwtSecret: SECRETO_DE_PRUEBA,
      rutaBaseDatos: ':memory:',
    });
  });

  it('lee PORT y DB_PATH', () => {
    const configuracion = cargarConfiguracion({
      JWT_SECRET: SECRETO_DE_PRUEBA,
      PORT: '4000',
      DB_PATH: '/app/data/auth.db',
    });
    expect(configuracion.puerto).toBe(4000);
    expect(configuracion.rutaBaseDatos).toBe('/app/data/auth.db');
  });

  it.each([
    ['falta', {}],
    ['es corto', { JWT_SECRET: 'corto' }],
    ['son solo espacios', { JWT_SECRET: ' '.repeat(40) }],
  ])('no arranca si JWT_SECRET %s', (_caso, entorno) => {
    expect(() => cargarConfiguracion(entorno)).toThrow(/JWT_SECRET .* al menos 32 caracteres/);
  });

  it.each(['0', '70000', 'abc', '30.5'])('rechaza PORT=%s', (puerto) => {
    expect(() => cargarConfiguracion({ JWT_SECRET: SECRETO_DE_PRUEBA, PORT: puerto })).toThrow(
      ErrorConfiguracion,
    );
  });

  it('nunca incluye el valor de una variable en el mensaje', () => {
    const secretoCorto = 'valor-secreto-corto';
    expect(() => cargarConfiguracion({ JWT_SECRET: secretoCorto })).toThrow(
      expect.objectContaining({ message: expect.not.stringContaining(secretoCorto) }),
    );
  });
});
