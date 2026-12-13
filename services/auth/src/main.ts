import 'reflect-metadata';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { cargarConfiguracion, ErrorConfiguracion } from './configuracion';
import { configurarApp } from './configurar-app';

async function iniciar(): Promise<void> {
  const configuracion = cargarConfiguracion(process.env);
  const app = configurarApp(await NestFactory.create(AppModule.con(configuracion)));
  await app.listen(configuracion.puerto);
}

iniciar().catch((error: unknown) => {
  console.error(error instanceof ErrorConfiguracion ? error.message : error);
  process.exit(1);
});
