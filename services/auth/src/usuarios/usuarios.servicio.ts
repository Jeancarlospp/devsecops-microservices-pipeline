import { ConflictException, Injectable } from '@nestjs/common';
import * as bcrypt from 'bcrypt';
import { aPublico, Rol, UsuarioPublico } from './usuario';
import { UsuariosRepositorio } from './usuarios.repositorio';

export const COSTO_BCRYPT = 12;

@Injectable()
export class UsuariosServicio {
  constructor(private readonly repositorio: UsuariosRepositorio) {}

  async registrar(email: string, password: string, rol: Rol = 'cliente'): Promise<UsuarioPublico> {
    const hash = await bcrypt.hash(password, COSTO_BCRYPT);
    const usuario = this.repositorio.crear(email, hash, rol);
    if (!usuario) {
      throw new ConflictException('El correo ya está registrado');
    }
    return aPublico(usuario);
  }
}
