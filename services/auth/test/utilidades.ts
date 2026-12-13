import { INestApplication, ModuleMetadata } from '@nestjs/common';
import { JwtService, JwtSignOptions } from '@nestjs/jwt';
import { Test } from '@nestjs/testing';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import request from 'supertest';
import { AppModule } from '../src/app.module';
import { ALGORITMO_JWT, DURACION_TOKEN_SEGUNDOS } from '../src/auth/tokens.servicio';
import { Configuracion } from '../src/configuracion';
import { configurarApp } from '../src/configurar-app';

export const SECRETO_DE_PRUEBA = 'secreto-de-prueba-con-mas-de-32-caracteres';

export const ADMIN_DE_PRUEBA = {
  email: 'admin@tienda.local',
  password: 'clave-del-admin-de-prueba',
};

export const CLIENTE_DE_PRUEBA = { email: 'ana@correo.com', password: 'una-clave-segura' };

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

/** Levanta la app como main.ts; `extra` agrega módulos o controladores solo para la prueba. */
export async function crearApp(
  configuracion: Configuracion = configuracionDePrueba(),
  extra: Pick<ModuleMetadata, 'imports' | 'controllers'> = {},
): Promise<INestApplication> {
  const modulo = await Test.createTestingModule({
    imports: [AppModule.con(configuracion), ...(extra.imports ?? [])],
    controllers: extra.controllers,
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

/** GET con una cabecera Authorization opcional. */
export function obtener(app: INestApplication, ruta: string, autorizacion?: string) {
  const peticion = request(app.getHttpServer()).get(ruta);
  return autorizacion === undefined ? peticion : peticion.set('Authorization', autorizacion);
}

/** Archivo SQLite en una carpeta temporal; `borrar()` elimina la carpeta. */
export function baseTemporal(): { ruta: string; borrar: () => void } {
  const carpeta = mkdtempSync(join(tmpdir(), 'auth-'));
  return {
    ruta: join(carpeta, 'auth.db'),
    borrar: () => rmSync(carpeta, { recursive: true, force: true }),
  };
}

export const jwtDePrueba = new JwtService({ secret: SECRETO_DE_PRUEBA });

/** Firma un token con el secreto de prueba; por defecto, un cliente válido por 15 minutos. */
export function firmarToken(
  claims: Record<string, unknown> = { sub: '1', email: CLIENTE_DE_PRUEBA.email, rol: 'cliente' },
  opciones: JwtSignOptions = { algorithm: ALGORITMO_JWT, expiresIn: DURACION_TOKEN_SEGUNDOS },
): string {
  return jwtDePrueba.sign(claims, opciones);
}
