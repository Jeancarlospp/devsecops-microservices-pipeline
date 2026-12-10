import { INestApplication } from '@nestjs/common';

/** Configuración HTTP común a main.ts y a las pruebas. */
export function configurarApp(app: INestApplication): INestApplication {
  app.enableShutdownHooks();
  return app;
}
