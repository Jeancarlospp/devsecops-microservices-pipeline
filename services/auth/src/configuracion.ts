import { isEmail } from 'class-validator';
import { MAXIMO_BYTES_BCRYPT, normalizarEmail } from './usuarios/usuario';

export interface Configuracion {
  puerto: number;
  jwtSecret: string;
  rutaBaseDatos: string;
  adminEmail: string;
  adminPassword: string;
}

export const CONFIGURACION = Symbol('CONFIGURACION');

/** Enumera los problemas del entorno sin incluir los valores de las variables. */
export class ErrorConfiguracion extends Error {
  constructor(problemas: string[]) {
    super(`El servicio auth no puede arrancar:\n- ${problemas.join('\n- ')}`);
  }
}

const PUERTO_POR_DEFECTO = 3001;
const LONGITUD_MINIMA_SECRETO = 32;
const LONGITUD_MINIMA_ADMIN = 12;

function leerPuerto(valor: string | undefined, errores: string[]): number {
  if (!valor) {
    return PUERTO_POR_DEFECTO;
  }
  const puerto = Number(valor);
  if (!Number.isInteger(puerto) || puerto < 1 || puerto > 65535) {
    errores.push('PORT debe ser un número entero entre 1 y 65535');
  }
  return puerto;
}

function leerAdmin(entorno: NodeJS.ProcessEnv, errores: string[]) {
  const adminEmail = normalizarEmail(entorno.ADMIN_EMAIL ?? '');
  const adminPassword = entorno.ADMIN_PASSWORD ?? '';
  if (!isEmail(adminEmail)) {
    errores.push('ADMIN_EMAIL es obligatoria y debe ser un correo válido');
  }
  if (
    adminPassword.length < LONGITUD_MINIMA_ADMIN ||
    Buffer.byteLength(adminPassword) > MAXIMO_BYTES_BCRYPT
  ) {
    errores.push(
      `ADMIN_PASSWORD es obligatoria y debe tener al menos ${LONGITUD_MINIMA_ADMIN} caracteres y no más de ${MAXIMO_BYTES_BCRYPT} bytes`,
    );
  }
  return { adminEmail, adminPassword };
}

/** Valida las variables de entorno; nunca incluye sus valores en el mensaje de error. */
export function cargarConfiguracion(entorno: NodeJS.ProcessEnv): Configuracion {
  const errores: string[] = [];
  const jwtSecret = entorno.JWT_SECRET ?? '';
  if (jwtSecret.trim().length < LONGITUD_MINIMA_SECRETO) {
    errores.push(
      `JWT_SECRET es obligatoria y debe tener al menos ${LONGITUD_MINIMA_SECRETO} caracteres`,
    );
  }
  const puerto = leerPuerto(entorno.PORT, errores);
  const admin = leerAdmin(entorno, errores);
  if (errores.length > 0) {
    throw new ErrorConfiguracion(errores);
  }
  return { puerto, jwtSecret, rutaBaseDatos: entorno.DB_PATH || ':memory:', ...admin };
}
