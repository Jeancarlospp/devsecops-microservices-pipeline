import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { LIMITE_PETICIONES } from '../../src/auth/auth.module';
import { crearApp } from '../utilidades';

describe('Cabeceras de seguridad (helmet)', () => {
  let app: INestApplication;

  beforeAll(async () => {
    app = await crearApp();
  });

  afterAll(async () => {
    await app.close();
  });

  it('agrega las cabeceras de helmet y oculta X-Powered-By', async () => {
    const respuesta = await request(app.getHttpServer()).get('/health').expect(200);
    expect(respuesta.headers['x-content-type-options']).toBe('nosniff');
    expect(respuesta.headers['x-frame-options']).toBe('SAMEORIGIN');
    expect(respuesta.headers['x-powered-by']).toBeUndefined();
  });

  it('no expone trazas ni rutas internas en un 404', async () => {
    const respuesta = await request(app.getHttpServer()).get('/no-existe').expect(404);
    expect(JSON.stringify(respuesta.body)).not.toMatch(/node_modules|\/src\/|at /);
  });
});

describe(`Límite de ${LIMITE_PETICIONES} peticiones por minuto`, () => {
  let app: INestApplication;

  beforeEach(async () => {
    app = await crearApp();
  });

  afterEach(async () => {
    await app.close();
  });

  // Cuerpos inválidos (400): el límite se aplica antes de validar y no hace falta esperar a bcrypt.
  const agotarLimite = async (ruta: string) => {
    for (let intento = 0; intento < LIMITE_PETICIONES; intento++) {
      await request(app.getHttpServer()).post(ruta).send({}).expect(400);
    }
  };

  it.each(['/auth/login', '/auth/registro'])(
    'responde 429 en %s al pasar el límite',
    async (ruta) => {
      await agotarLimite(ruta);
      await request(app.getHttpServer()).post(ruta).send({}).expect(429);
    },
  );

  it('cuenta login y registro por separado y no limita /health', async () => {
    await agotarLimite('/auth/login');
    await request(app.getHttpServer()).post('/auth/registro').send({}).expect(400);
    await request(app.getHttpServer()).get('/health').expect(200);
  });
});
