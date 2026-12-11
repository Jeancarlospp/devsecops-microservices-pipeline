const { spawn } = require('node:child_process');
const net = require('node:net');
const path = require('node:path');

function puertoLibre() {
  return new Promise((resolver) => {
    const servidor = net.createServer().listen(0, '127.0.0.1', () => {
      const { port } = servidor.address();
      servidor.close(() => resolver(port));
    });
  });
}

async function esperarSalud(puerto) {
  for (let intento = 0; intento < 50; intento += 1) {
    try {
      if ((await fetch(`http://127.0.0.1:${puerto}/health`)).ok) return;
    } catch {
      // El servidor todavía no escucha.
    }
    await new Promise((resolver) => setTimeout(resolver, 100));
  }
  throw new Error('El servicio no respondió /health');
}

test('termina con código 0 al recibir SIGTERM', async () => {
  const puerto = await puertoLibre();
  const proceso = spawn(process.execPath, [path.join(__dirname, '../../src/main.js')], {
    env: {
      JWT_SECRET: 'x'.repeat(40),
      PORT: String(puerto),
      PRODUCTOS_URL: 'http://127.0.0.1:9',
    },
    stdio: 'ignore',
  });
  const salida = new Promise((resolver) => proceso.once('exit', (codigo) => resolver(codigo)));
  try {
    await esperarSalud(puerto);
    const inicio = Date.now();
    proceso.kill('SIGTERM');
    expect(await salida).toBe(0);
    expect(Date.now() - inicio).toBeLessThan(3000);
  } finally {
    proceso.kill('SIGKILL');
  }
});
