import { ConflictException, Injectable } from '@nestjs/common';
import * as bcrypt from 'bcrypt';
import { randomBytes } from 'node:crypto';
import { aPublico, Rol, UsuarioPublico } from './usuario';
import { UsuariosRepositorio } from './usuarios.repositorio';

export const COSTO_BCRYPT = 12;

@Injectable()
export class UsuariosServicio {
  /** Se compara contra este hash cuando el correo no existe: así el login tarda lo mismo en ambos casos. */
  private readonly hashDeRelleno = bcrypt.hashSync(randomBytes(16).toString('hex'), COSTO_BCRYPT);

  constructor(private readonly repositorio: UsuariosRepositorio) {}

  async registrar(email: string, password: string, rol: Rol = 'cliente'): Promise<UsuarioPublico> {
    const hash = await bcrypt.hash(password, COSTO_BCRYPT);
    const usuario = this.repositorio.crear(email, hash, rol);
    if (!usuario) {
      throw new ConflictException('El correo ya está registrado');
    }
    return aPublico(usuario);
  }

  async validarCredenciales(email: string, password: string): Promise<UsuarioPublico | undefined> {
    const usuario = this.repositorio.buscarPorEmail(email);
    const coincide = await bcrypt.compare(password, usuario?.hashPassword ?? this.hashDeRelleno);
    return usuario && coincide ? aPublico(usuario) : undefined;
  }
}
