import { Inject, Injectable, OnApplicationBootstrap } from '@nestjs/common';
import { CONFIGURACION, Configuracion, ErrorConfiguracion } from '../configuracion';
import { UsuariosServicio } from './usuarios.servicio';

/** Crea el administrador de ADMIN_EMAIL y ADMIN_PASSWORD antes de aceptar peticiones. */
@Injectable()
export class AdminInicial implements OnApplicationBootstrap {
  constructor(
    private readonly usuarios: UsuariosServicio,
    @Inject(CONFIGURACION) private readonly configuracion: Configuracion,
  ) {}

  async onApplicationBootstrap(): Promise<void> {
    const { adminEmail, adminPassword } = this.configuracion;
    if (!(await this.usuarios.asegurarAdmin(adminEmail, adminPassword))) {
      throw new ErrorConfiguracion(['ADMIN_EMAIL ya está registrado como cliente']);
    }
  }
}
