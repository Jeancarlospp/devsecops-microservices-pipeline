import { INestApplication } from '@nestjs/common';
import { JwtService, JwtSignOptions } from '@nestjs/jwt';
import { Test } from '@nestjs/testing';
import { AppModule } from '../src/app.module';
import { Configuracion } from '../src/configuracion';
import { configurarApp } from '../src/configurar-app';

export const SECRETO_DE_PRUEBA = 'secreto-de-prueba-con-mas-de-32-caracteres';

export const ADMIN_DE_PRUEBA = {
  email: 'admin@tienda.local',
  password: 'clave-del-admin-de-prueba',
};

export const ENTORNO_DE_PRUEBA = {
  JWT_SECRET: SECRETO_DE_PRUEBA,
  ADMIN_EMAIL: ADMIN_DE_PRUEBA.email,
  ADMIN_PASSWORD: ADMIN_DE_PRUEBA.password,
};

export function configuracionDePrueba(cambios: Partial<Configuracion> = {}): Configuracion {
  return {
    puerto: 3001,
    jwtSecret: SECRETO_DE_PRUEBA,
    rutaBaseDatos: ':memory:',
    adminEmail: ADMIN_DE_PRUEBA.email,
    adminPassword: ADMIN_DE_PRUEBA.password,
    ...cambios,
  };
}

export async function crearApp(
  configuracion: Configuracion = configuracionDePrueba(),
): Promise<INestApplication> {
  const modulo = await Test.createTestingModule({
    imports: [AppModule.con(configuracion)],
  }).compile();
  const app = configurarApp(modulo.createNestApplication({ logger: ['error'] }));
  try {
    await app.init();
  } catch (error) {
    await app.close(); // libera el archivo SQLite (en Windows no se podría borrar abierto)
    throw error;
  }
  return app;
}

export const jwtDePrueba = new JwtService({ secret: SECRETO_DE_PRUEBA });

/** Firma un token con el secreto de prueba; por defecto, un cliente válido por 15 minutos. */
export function firmarToken(
  claims: Record<string, unknown> = { sub: '1', email: 'ana@correo.com', rol: 'cliente' },
  opciones: JwtSignOptions = { algorithm: 'HS256', expiresIn: 900 },
): string {
  return jwtDePrueba.sign(claims, opciones);
}
