import { INestApplication } from '@nestjs/common';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import request from 'supertest';
import { ADMIN_DE_PRUEBA, configuracionDePrueba, crearApp, jwtDePrueba } from '../utilidades';

describe('Admin inicial con SQLite en disco', () => {
  let carpeta: string;
  let app: INestApplication | undefined;

  const arrancar = async () => {
    app = await crearApp(configuracionDePrueba({ rutaBaseDatos: join(carpeta, 'auth.db') }));
    return app.getHttpServer();
  };
  const detener = async () => {
    await app?.close();
    app = undefined;
  };

  beforeEach(() => {
    carpeta = mkdtempSync(join(tmpdir(), 'auth-'));
  });

  afterEach(async () => {
    await detener();
    rmSync(carpeta, { recursive: true, force: true });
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
    const cliente = { email: 'ana@correo.com', password: 'una-clave-segura' };
    await request(await arrancar())
      .post('/auth/registro')
      .send(cliente)
      .expect(201);
    await detener();
    await request(await arrancar())
      .post('/auth/login')
      .send(cliente)
      .expect(200);
  });

  it('no arranca si ADMIN_EMAIL ya pertenece a un cliente', async () => {
    const servidor = await arrancar();
    await request(servidor)
      .post('/auth/registro')
      .send({ email: 'jefe@tienda.local', password: 'una-clave-segura' })
      .expect(201);
    await detener();
    await expect(
      crearApp(
        configuracionDePrueba({
          rutaBaseDatos: join(carpeta, 'auth.db'),
          adminEmail: 'jefe@tienda.local',
        }),
      ),
    ).rejects.toThrow(/ADMIN_EMAIL ya está registrado como cliente/);
  });
});
