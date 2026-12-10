import { ConflictException } from '@nestjs/common';
import * as bcrypt from 'bcrypt';
import { Rol, Usuario } from '../../src/usuarios/usuario';
import { UsuariosRepositorio } from '../../src/usuarios/usuarios.repositorio';
import { UsuariosServicio } from '../../src/usuarios/usuarios.servicio';

// bcrypt real, pero con compare espiable (el módulo exporta propiedades no configurables).
jest.mock('bcrypt', () => {
  const real = jest.requireActual<typeof import('bcrypt')>('bcrypt');
  return { ...real, compare: jest.fn(real.compare) };
});

class RepositorioEnMemoria {
  readonly usuarios: Usuario[] = [];

  crear(email: string, hashPassword: string, rol: Rol): Usuario | undefined {
    if (this.buscarPorEmail(email)) {
      return undefined;
    }
    const usuario = { id: this.usuarios.length + 1, email, hashPassword, rol };
    this.usuarios.push(usuario);
    return usuario;
  }

  buscarPorEmail(email: string): Usuario | undefined {
    return this.usuarios.find((usuario) => usuario.email === email);
  }
}

describe('UsuariosServicio.registrar', () => {
  let repositorio: RepositorioEnMemoria;
  let servicio: UsuariosServicio;

  beforeEach(() => {
    repositorio = new RepositorioEnMemoria();
    servicio = new UsuariosServicio(repositorio as unknown as UsuariosRepositorio);
  });

  it('crea un cliente y devuelve solo id, email y rol', async () => {
    const usuario = await servicio.registrar('ana@correo.com', 'una-clave-segura');
    expect(usuario).toEqual({ id: 1, email: 'ana@correo.com', rol: 'cliente' });
  });

  it('guarda un hash bcrypt y nunca la contraseña en claro', async () => {
    await servicio.registrar('ana@correo.com', 'una-clave-segura');
    const { hashPassword } = repositorio.usuarios[0];
    expect(hashPassword).not.toContain('una-clave-segura');
    expect(hashPassword).toMatch(/^\$2[aby]\$12\$/);
    await expect(bcrypt.compare('una-clave-segura', hashPassword)).resolves.toBe(true);
  });

  it('permite crear un admin de forma explícita', async () => {
    const usuario = await servicio.registrar('admin@tienda.local', 'clave-de-admin', 'admin');
    expect(usuario.rol).toBe('admin');
  });

  it('lanza 409 si el correo ya existe', async () => {
    await servicio.registrar('ana@correo.com', 'una-clave-segura');
    await expect(servicio.registrar('ana@correo.com', 'otra-clave-segura')).rejects.toThrow(
      ConflictException,
    );
  });
});

describe('UsuariosServicio.validarCredenciales', () => {
  let servicio: UsuariosServicio;

  beforeAll(async () => {
    servicio = new UsuariosServicio(new RepositorioEnMemoria() as unknown as UsuariosRepositorio);
    await servicio.registrar('ana@correo.com', 'una-clave-segura');
  });

  beforeEach(() => {
    jest.mocked(bcrypt.compare).mockClear();
  });

  it('devuelve el usuario público si la contraseña coincide', async () => {
    await expect(
      servicio.validarCredenciales('ana@correo.com', 'una-clave-segura'),
    ).resolves.toEqual({ id: 1, email: 'ana@correo.com', rol: 'cliente' });
  });

  it('devuelve undefined si la contraseña no coincide', async () => {
    await expect(
      servicio.validarCredenciales('ana@correo.com', 'clave-equivocada'),
    ).resolves.toBeUndefined();
  });

  it('compara igualmente con bcrypt si el correo no existe (sin diferencia de tiempo)', async () => {
    const comparar = jest.mocked(bcrypt.compare);
    await expect(
      servicio.validarCredenciales('nadie@correo.com', 'una-clave-segura'),
    ).resolves.toBeUndefined();
    expect(comparar).toHaveBeenCalledTimes(1);
    expect(comparar.mock.calls[0][1] as string).toMatch(/^\$2[aby]\$12\$/);
  });
});

describe('UsuariosServicio.asegurarAdmin', () => {
  let repositorio: RepositorioEnMemoria;
  let servicio: UsuariosServicio;

  beforeEach(() => {
    repositorio = new RepositorioEnMemoria();
    servicio = new UsuariosServicio(repositorio as unknown as UsuariosRepositorio);
  });

  it('crea el admin si no existe', async () => {
    await expect(servicio.asegurarAdmin('admin@tienda.local', 'clave-de-admin')).resolves.toBe(
      true,
    );
    expect(repositorio.usuarios).toMatchObject([{ email: 'admin@tienda.local', rol: 'admin' }]);
  });

  it('no toca un admin existente', async () => {
    await servicio.asegurarAdmin('admin@tienda.local', 'clave-de-admin');
    const { hashPassword } = repositorio.usuarios[0];
    await expect(servicio.asegurarAdmin('admin@tienda.local', 'otra-clave')).resolves.toBe(true);
    expect(repositorio.usuarios).toHaveLength(1);
    expect(repositorio.usuarios[0].hashPassword).toBe(hashPassword);
  });

  it('devuelve false si el correo es de un cliente', async () => {
    await servicio.registrar('jefe@tienda.local', 'una-clave-segura');
    await expect(servicio.asegurarAdmin('jefe@tienda.local', 'clave-de-admin')).resolves.toBe(
      false,
    );
  });
});
