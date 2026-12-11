const request = require('supertest');
const { crearApp } = require('../../src/app');

test('GET /health responde sin token', async () => {
  await request(crearApp()).get('/health').expect(200, { estado: 'ok' });
});
