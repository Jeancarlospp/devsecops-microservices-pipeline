import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { CLIENTE_DE_PRUEBA, crearApp, jwtDePrueba } from '../utilidades';

describe('POST /auth/login', () => {
  let app: INestApplication;
  const login = (cuerpo: object) => request(app.getHttpServer()).post('/auth/login').send(cuerpo);

  beforeAll(async () => {
    app = await crearApp();
    await request(app.getHttpServer()).post('/auth/registro').send(CLIENTE_DE_PRUEBA).expect(201);
  });

  afterAll(async () => {
    await app.close();
  });

  it('responde 200 con un JWT válido de 15 minutos', async () => {
    const respuesta = await login(CLIENTE_DE_PRUEBA);
    expect(respuesta.status).toBe(200);
    expect(respuesta.body).toEqual({
      access_token: expect.any(String),
      token_type: 'Bearer',
      expires_in: 900,
    });
    const claims = jwtDePrueba.verify(respuesta.body.access_token);
    expect(claims).toMatchObject({
      sub: expect.stringMatching(/^[1-9]\d*$/),
      email: 'ana@correo.com',
      rol: 'cliente',
    });
  });

  it('acepta el correo con otras mayúsculas', async () => {
    await login({ ...CLIENTE_DE_PRUEBA, email: 'ANA@correo.com' }).expect(200);
  });

  it('responde 401 con el mismo mensaje si la contraseña no coincide o el correo no existe', async () => {
    const malaClave = await login({ email: 'ana@correo.com', password: 'clave-equivocada' });
    const sinUsuario = await login({ ...CLIENTE_DE_PRUEBA, email: 'nadie@correo.com' });
    expect(malaClave.status).toBe(401);
    expect(sinUsuario.status).toBe(401);
    expect(malaClave.body).toEqual(sinUsuario.body);
    expect(JSON.stringify(malaClave.body)).not.toContain('clave-equivocada');
  });

  it.each([
    ['una contraseña corta', { ...CLIENTE_DE_PRUEBA, password: 'corta' }],
    ['un correo con formato inválido', { ...CLIENTE_DE_PRUEBA, email: 'no-es-correo' }],
  ])('responde 401 (no 400) con %s que no coincide', async (_caso, cuerpo) => {
    await login(cuerpo).expect(401);
  });

  it('responde 400 si la contraseña supera 72 bytes (bcrypt la truncaría)', async () => {
    await login({ ...CLIENTE_DE_PRUEBA, password: 'ñ'.repeat(40) }).expect(400);
  });

  it('responde 400 con un cuerpo inválido', async () => {
    await login({ email: 'ana@correo.com' }).expect(400);
  });
});
