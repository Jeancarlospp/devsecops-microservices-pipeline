export interface Configuracion {
  puerto: number;
  jwtSecret: string;
  rutaBaseDatos: string;
}

export const CONFIGURACION = Symbol('CONFIGURACION');

export class ErrorConfiguracion extends Error {}

const PUERTO_POR_DEFECTO = 3001;
const LONGITUD_MINIMA_SECRETO = 32;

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
  if (errores.length > 0) {
    throw new ErrorConfiguracion(`El servicio auth no puede arrancar:\n- ${errores.join('\n- ')}`);
  }
  return { puerto, jwtSecret, rutaBaseDatos: entorno.DB_PATH || ':memory:' };
}
