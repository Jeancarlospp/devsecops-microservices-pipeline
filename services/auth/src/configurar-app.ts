import { INestApplication, ValidationPipe } from '@nestjs/common';

/** Configuración HTTP común a main.ts y a las pruebas. */
export function configurarApp(app: INestApplication): INestApplication {
  // whitelist descarta los campos que no están en el DTO (p. ej. un `rol` enviado en el registro).
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
  app.enableShutdownHooks();
  return app;
}
