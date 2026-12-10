import { INestApplication } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import { AppModule } from '../src/app.module';
import { Configuracion } from '../src/configuracion';
import { configurarApp } from '../src/configurar-app';

export const SECRETO_DE_PRUEBA = 'secreto-de-prueba-con-mas-de-32-caracteres';

export function configuracionDePrueba(cambios: Partial<Configuracion> = {}): Configuracion {
  return { puerto: 3001, jwtSecret: SECRETO_DE_PRUEBA, rutaBaseDatos: ':memory:', ...cambios };
}

export async function crearApp(
  configuracion: Configuracion = configuracionDePrueba(),
): Promise<INestApplication> {
  const modulo = await Test.createTestingModule({
    imports: [AppModule.con(configuracion)],
  }).compile();
  const app = configurarApp(modulo.createNestApplication({ logger: ['error'] }));
  await app.init();
  return app;
}
