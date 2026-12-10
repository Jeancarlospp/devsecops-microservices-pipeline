import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { UsuariosRepositorio } from '../../src/usuarios/usuarios.repositorio';
import { configuracionDePrueba } from '../utilidades';

describe('UsuariosRepositorio con SQLite en disco', () => {
  let carpeta: string;
  let abiertos: UsuariosRepositorio[];

  const abrir = (): UsuariosRepositorio => {
    const repositorio = new UsuariosRepositorio(
      configuracionDePrueba({ rutaBaseDatos: join(carpeta, 'auth.db') }),
    );
    abiertos.push(repositorio);
    return repositorio;
  };

  beforeEach(() => {
    carpeta = mkdtempSync(join(tmpdir(), 'auth-'));
    abiertos = [];
  });

  afterEach(() => {
    abiertos.forEach((repositorio) => repositorio.onModuleDestroy());
    rmSync(carpeta, { recursive: true, force: true });
  });

  it('crea y encuentra un usuario por correo', () => {
    const repositorio = abrir();
    const creado = repositorio.crear('ana@correo.com', 'hash', 'cliente');
    expect(creado).toEqual({
      id: 1,
      email: 'ana@correo.com',
      hashPassword: 'hash',
      rol: 'cliente',
    });
    expect(repositorio.buscarPorEmail('ana@correo.com')).toEqual(creado);
    expect(repositorio.buscarPorEmail('otro@correo.com')).toBeUndefined();
  });

  it('devuelve undefined al repetir un correo y conserva el original', () => {
    const repositorio = abrir();
    repositorio.crear('ana@correo.com', 'hash-1', 'cliente');
    expect(repositorio.crear('ana@correo.com', 'hash-2', 'admin')).toBeUndefined();
    expect(repositorio.buscarPorEmail('ana@correo.com')?.hashPassword).toBe('hash-1');
  });

  it('trata el correo como dato, no como SQL', () => {
    const repositorio = abrir();
    repositorio.crear('ana@correo.com', 'hash', 'cliente');
    expect(repositorio.buscarPorEmail("' OR '1'='1")).toBeUndefined();
  });

  it('conserva los usuarios al reabrir el archivo', () => {
    abrir().crear('ana@correo.com', 'hash', 'cliente');
    expect(abrir().buscarPorEmail('ana@correo.com')?.id).toBe(1);
  });

  it('rechaza un rol desconocido en la base', () => {
    expect(() => abrir().crear('ana@correo.com', 'hash', 'root' as never)).toThrow(/CHECK/);
  });
});
