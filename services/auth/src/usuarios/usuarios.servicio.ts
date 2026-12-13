import { ConflictException, Injectable } from '@nestjs/common';
import * as bcrypt from 'bcrypt';
import { randomBytes } from 'node:crypto';
import { aPublico, Rol, UsuarioPublico } from './usuario';
import { UsuariosRepositorio } from './usuarios.repositorio';

export const COSTO_BCRYPT = 12;

@Injectable()
export class UsuariosServicio {
  /** Se compara contra este hash cuando el correo no existe: así el login tarda lo mismo en ambos casos. */
  private readonly hashDeRelleno = bcrypt.hash(randomBytes(16).toString('hex'), COSTO_BCRYPT);

  constructor(private readonly repositorio: UsuariosRepositorio) {}

  async registrar(email: string, password: string, rol: Rol = 'cliente'): Promise<UsuarioPublico> {
    // La consulta previa evita gastar bcrypt en un 409; ON CONFLICT cubre la carrera entre ambas.
    const usuario =
      !this.repositorio.buscarPorEmail(email) &&
      this.repositorio.crear(email, await bcrypt.hash(password, COSTO_BCRYPT), rol);
    if (!usuario) {
      throw new ConflictException('El correo ya está registrado');
    }
    return aPublico(usuario);
  }

  async validarCredenciales(email: string, password: string): Promise<UsuarioPublico | undefined> {
    const usuario = this.repositorio.buscarPorEmail(email);
    const coincide = await bcrypt.compare(
      password,
      usuario?.hashPassword ?? (await this.hashDeRelleno),
    );
    return usuario && coincide ? aPublico(usuario) : undefined;
  }

  /**
   * Crea el admin la primera vez; si ya existe no lo modifica (cambiar la contraseña después no la cambia).
   * Devuelve false si el correo ya pertenece a un cliente.
   */
  async asegurarAdmin(email: string, password: string): Promise<boolean> {
    const existente = this.repositorio.buscarPorEmail(email);
    if (!existente) {
      await this.registrar(email, password, 'admin');
    }
    return existente?.rol !== 'cliente';
  }
}
