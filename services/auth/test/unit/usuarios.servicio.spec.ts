import { ConflictException } from '@nestjs/common';
import * as bcrypt from 'bcrypt';
import { Rol, Usuario } from '../../src/usuarios/usuario';
import { UsuariosRepositorio } from '../../src/usuarios/usuarios.repositorio';
import { UsuariosServicio } from '../../src/usuarios/usuarios.servicio';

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
