const { servicioDePrueba } = require('../soporte');

test('GET /health responde sin token', async () => {
  const { http, pedidos } = servicioDePrueba();
  try {
    await http.get('/health').expect(200, { estado: 'ok' });
  } finally {
    pedidos.cerrar();
  }
});
