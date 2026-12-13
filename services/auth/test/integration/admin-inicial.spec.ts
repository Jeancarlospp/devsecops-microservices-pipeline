import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { Configuracion } from '../../src/configuracion';
import {
  ADMIN_DE_PRUEBA,
  baseTemporal,
  CLIENTE_DE_PRUEBA,
  configuracionDePrueba,
  crearApp,
  jwtDePrueba,
} from '../utilidades';

describe('Admin inicial con SQLite en disco', () => {
  let base: ReturnType<typeof baseTemporal>;
  let app: INestApplication | undefined;

  const arrancar = async (cambios: Partial<Configuracion> = {}) => {
    app = await crearApp(configuracionDePrueba({ rutaBaseDatos: base.ruta, ...cambios }));
    return app.getHttpServer();
  };
  const detener = async () => {
    await app?.close();
    app = undefined;
  };

  beforeEach(() => {
    base = baseTemporal();
  });

  afterEach(async () => {
    await detener();
    base.borrar();
  });

  it('crea el admin al arrancar y puede iniciar sesión con rol admin', async () => {
    const servidor = await arrancar();
    const { body } = await request(servidor).post('/auth/login').send(ADMIN_DE_PRUEBA).expect(200);
    expect(jwtDePrueba.decode(body.access_token)).toMatchObject({
      email: ADMIN_DE_PRUEBA.email,
      rol: 'admin',
    });
  });

  it('al reiniciar no duplica el admin ni falla', async () => {
    await arrancar();
    await detener();
    const servidor = await arrancar();
    await request(servidor).post('/auth/login').send(ADMIN_DE_PRUEBA).expect(200);
    await request(servidor).post('/auth/registro').send(ADMIN_DE_PRUEBA).expect(409);
  });

  it('conserva los clientes registrados entre reinicios', async () => {
    await request(await arrancar())
      .post('/auth/registro')
      .send(CLIENTE_DE_PRUEBA)
      .expect(201);
    await detener();
    await request(await arrancar())
      .post('/auth/login')
      .send(CLIENTE_DE_PRUEBA)
      .expect(200);
  });

  it('no arranca si ADMIN_EMAIL ya pertenece a un cliente', async () => {
    await request(await arrancar())
      .post('/auth/registro')
      .send(CLIENTE_DE_PRUEBA)
      .expect(201);
    await detener();
    await expect(arrancar({ adminEmail: CLIENTE_DE_PRUEBA.email })).rejects.toThrow(
      /no puede arrancar:\n- ADMIN_EMAIL ya está registrado como cliente/,
    );
  });
});
