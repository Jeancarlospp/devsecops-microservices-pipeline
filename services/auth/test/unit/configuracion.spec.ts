import { cargarConfiguracion, ErrorConfiguracion } from '../../src/configuracion';
import { ADMIN_DE_PRUEBA, ENTORNO_DE_PRUEBA, SECRETO_DE_PRUEBA } from '../utilidades';

describe('cargarConfiguracion', () => {
  it('usa los valores por defecto cuando solo están las variables obligatorias', () => {
    expect(cargarConfiguracion(ENTORNO_DE_PRUEBA)).toEqual({
      puerto: 3001,
      jwtSecret: SECRETO_DE_PRUEBA,
      rutaBaseDatos: ':memory:',
      adminEmail: ADMIN_DE_PRUEBA.email,
      adminPassword: ADMIN_DE_PRUEBA.password,
    });
  });

  it('lee PORT y DB_PATH y normaliza ADMIN_EMAIL', () => {
    const configuracion = cargarConfiguracion({
      ...ENTORNO_DE_PRUEBA,
      PORT: '4000',
      DB_PATH: '/app/data/auth.db',
      ADMIN_EMAIL: ' Admin@Tienda.LOCAL ',
    });
    expect(configuracion.puerto).toBe(4000);
    expect(configuracion.rutaBaseDatos).toBe('/app/data/auth.db');
    expect(configuracion.adminEmail).toBe('admin@tienda.local');
  });

  it.each([
    ['falta', undefined],
    ['es corto', 'corto'],
    ['son solo espacios', ' '.repeat(40)],
  ])('no arranca si JWT_SECRET %s', (_caso, valor) => {
    expect(() => cargarConfiguracion({ ...ENTORNO_DE_PRUEBA, JWT_SECRET: valor })).toThrow(
      /JWT_SECRET .* al menos 32 caracteres/,
    );
  });

  it.each([
    ['falta', undefined],
    ['no es un correo', 'admin'],
  ])('no arranca si ADMIN_EMAIL %s', (_caso, valor) => {
    expect(() => cargarConfiguracion({ ...ENTORNO_DE_PRUEBA, ADMIN_EMAIL: valor })).toThrow(
      /ADMIN_EMAIL .* correo válido/,
    );
  });

  it.each([
    ['falta', undefined],
    ['es el valor de ejemplo de .env.example', 'REEMPLAZAR'],
    ['tiene 11 caracteres', 'a'.repeat(11)],
    ['supera 72 bytes', 'ñ'.repeat(40)],
  ])('no arranca si ADMIN_PASSWORD %s', (_caso, valor) => {
    expect(() => cargarConfiguracion({ ...ENTORNO_DE_PRUEBA, ADMIN_PASSWORD: valor })).toThrow(
      /ADMIN_PASSWORD .* al menos 12 caracteres y no más de 72 bytes/,
    );
  });

  it.each(['0', '70000', 'abc', '30.5'])('rechaza PORT=%s', (puerto) => {
    expect(() => cargarConfiguracion({ ...ENTORNO_DE_PRUEBA, PORT: puerto })).toThrow(
      ErrorConfiguracion,
    );
  });

  it('enumera todos los problemas juntos', () => {
    expect(() => cargarConfiguracion({})).toThrow(
      /JWT_SECRET[\s\S]*ADMIN_EMAIL[\s\S]*ADMIN_PASSWORD/,
    );
  });

  it('nunca incluye el valor de una variable en el mensaje', () => {
    const valores = { JWT_SECRET: 'secreto-corto', ADMIN_PASSWORD: 'clave-corta' };
    expect(() => cargarConfiguracion({ ...ENTORNO_DE_PRUEBA, ...valores })).toThrow(
      expect.objectContaining({
        message: expect.not.stringMatching(/secreto-corto|clave-corta/),
      }),
    );
  });
});
