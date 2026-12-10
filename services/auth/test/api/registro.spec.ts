import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { CLIENTE_DE_PRUEBA, crearApp } from '../utilidades';

describe('POST /auth/registro', () => {
  let app: INestApplication;
  const registrar = (cuerpo: unknown) =>
    request(app.getHttpServer())
      .post('/auth/registro')
      .send(cuerpo as object);

  beforeEach(async () => {
    app = await crearApp();
  });

  afterEach(async () => {
    await app.close();
  });

  it('responde 201 con id, email y rol cliente, sin la contraseña ni su hash', async () => {
    const respuesta = await registrar(CLIENTE_DE_PRUEBA);
    expect(respuesta.status).toBe(201);
    expect(respuesta.body).toEqual({
      id: expect.any(Number),
      email: 'ana@correo.com',
      rol: 'cliente',
    });
    expect(JSON.stringify(respuesta.body)).not.toMatch(/clave|hash|\$2b\$/);
  });

  it('ignora un rol enviado en el cuerpo y siempre crea un cliente', async () => {
    const respuesta = await registrar({
      ...CLIENTE_DE_PRUEBA,
      rol: 'admin',
    });
    expect(respuesta.status).toBe(201);
    expect(respuesta.body.rol).toBe('cliente');
  });

  it('normaliza el correo (espacios y mayúsculas)', async () => {
    const respuesta = await registrar({ email: '  Ana@Correo.COM ', password: 'una-clave-segura' });
    expect(respuesta.body.email).toBe('ana@correo.com');
  });

  it('responde 409 si el correo ya está registrado, aunque cambien las mayúsculas', async () => {
    await registrar(CLIENTE_DE_PRUEBA).expect(201);
    await registrar({ email: 'ANA@correo.com', password: 'otra-clave-segura' }).expect(409);
  });

  // Ningún caso inválido crea usuarios: comparten una sola app (12 peticiones, bajo el límite de 20).
  describe('entrada inválida', () => {
    let appCompartida: INestApplication;
    const registrarEnCompartida = (cuerpo: unknown) =>
      request(appCompartida.getHttpServer())
        .post('/auth/registro')
        .send(cuerpo as object);

    beforeAll(async () => {
      appCompartida = await crearApp();
    });

    afterAll(async () => {
      await appCompartida.close();
    });

    it.each([
      ['sin cuerpo', undefined],
      ['sin email', { password: 'una-clave-segura' }],
      ['sin password', { email: 'ana@correo.com' }],
      ['email inválido', { email: 'no-es-correo', password: 'una-clave-segura' }],
      [
        'email de más de 254 caracteres',
        { email: `${'a'.repeat(250)}@x.com`, password: 'una-clave' },
      ],
      ['password corta', { email: 'ana@correo.com', password: 'corta' }],
      ['password de 73 caracteres', { email: 'ana@correo.com', password: 'a'.repeat(73) }],
      ['password de más de 72 bytes', { email: 'ana@correo.com', password: 'ñ'.repeat(40) }],
      ['password que no es texto', { email: 'ana@correo.com', password: 12345678 }],
      ['cuerpo que es una lista', [CLIENTE_DE_PRUEBA]],
    ])('responde 400 con %s', async (_caso, cuerpo) => {
      await registrarEnCompartida(cuerpo).expect(400);
    });

    it('responde 400 con JSON mal formado', async () => {
      await request(appCompartida.getHttpServer())
        .post('/auth/registro')
        .set('Content-Type', 'application/json')
        .send('{"email": ')
        .expect(400);
    });
  });
});
