import { INestApplication } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import request from 'supertest';
import { CLIENTE_DE_PRUEBA, crearApp, firmarToken, obtener } from '../utilidades';

const base64url = (objeto: object) => Buffer.from(JSON.stringify(objeto)).toString('base64url');
const enUnMinuto = () => Math.floor(Date.now() / 1000) + 60;

describe('GET /auth/perfil (autenticación con JWT)', () => {
  let app: INestApplication;
  const perfil = (autorizacion?: string) => obtener(app, '/auth/perfil', autorizacion);

  beforeAll(async () => {
    app = await crearApp();
  });

  afterAll(async () => {
    await app.close();
  });

  it('responde 200 con el usuario del token', async () => {
    await perfil(`Bearer ${firmarToken()}`).expect(200, {
      id: 1,
      email: 'ana@correo.com',
      rol: 'cliente',
    });
  });

  it('acepta el esquema Bearer sin distinguir mayúsculas', async () => {
    await perfil(`bearer ${firmarToken()}`).expect(200);
  });

  it('acepta el token emitido por el propio login', async () => {
    const servidor = app.getHttpServer();
    const credenciales = { ...CLIENTE_DE_PRUEBA, email: 'luis@correo.com' };
    await request(servidor).post('/auth/registro').send(credenciales).expect(201);
    const { body } = await request(servidor).post('/auth/login').send(credenciales).expect(200);
    const respuesta = await perfil(`Bearer ${body.access_token}`).expect(200);
    expect(respuesta.body.email).toBe('luis@correo.com');
  });

  const sinExp = { sub: '1', email: 'ana@correo.com', rol: 'cliente' };
  it.each([
    ['sin cabecera', undefined],
    ['con esquema Basic', `Basic ${firmarToken()}`],
    ['con "Bearer" sin token', 'Bearer '],
    ['con texto extra después del token', `Bearer ${firmarToken()} extra`],
    ['con un token mal formado', 'Bearer no-es-un-jwt'],
    [
      'firmado con otro secreto',
      `Bearer ${new JwtService({ secret: 'otro-secreto-de-mas-de-32-caracteres!!' }).sign(sinExp, { expiresIn: 900 })}`,
    ],
    [
      'expirado',
      `Bearer ${firmarToken({ ...sinExp, exp: Math.floor(Date.now() / 1000) - 1 }, {})}`,
    ],
    [
      'con alg none',
      `Bearer ${base64url({ alg: 'none', typ: 'JWT' })}.${base64url({ ...sinExp, exp: enUnMinuto() })}.`,
    ],
    ['firmado con HS512', `Bearer ${firmarToken(sinExp, { algorithm: 'HS512', expiresIn: 900 })}`],
    ['sin exp', `Bearer ${firmarToken(sinExp, {})}`],
    ['sin email', `Bearer ${firmarToken({ sub: '1', rol: 'cliente' })}`],
    ['sin rol', `Bearer ${firmarToken({ sub: '1', email: 'ana@correo.com' })}`],
    ['con un rol desconocido', `Bearer ${firmarToken({ ...sinExp, rol: 'root' })}`],
    ['con sub numérico', `Bearer ${firmarToken({ ...sinExp, sub: 1 })}`],
    ['con sub que no es entero', `Bearer ${firmarToken({ ...sinExp, sub: 'ana' })}`],
    ['con sub 0', `Bearer ${firmarToken({ ...sinExp, sub: '0' })}`],
  ])('responde 401 %s', async (_caso, autorizacion) => {
    await perfil(autorizacion).expect(401);
  });
});
