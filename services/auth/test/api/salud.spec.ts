import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { crearApp } from '../utilidades';

describe('GET /health', () => {
  let app: INestApplication;

  beforeAll(async () => {
    app = await crearApp();
  });

  afterAll(async () => {
    await app.close();
  });

  it('responde 200 con el estado sin pedir token', async () => {
    await request(app.getHttpServer()).get('/health').expect(200, { estado: 'ok' });
  });
});
