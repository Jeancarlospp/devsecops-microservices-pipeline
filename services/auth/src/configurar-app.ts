import { INestApplication, ValidationPipe } from '@nestjs/common';
import helmet from 'helmet';

/** Configuración HTTP común a main.ts y a las pruebas. */
export function configurarApp(app: INestApplication): INestApplication {
  app.use(helmet());
  // whitelist descarta los campos que no están en el DTO (p. ej. un `rol` enviado en el registro).
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
  app.enableShutdownHooks();
  return app;
}
