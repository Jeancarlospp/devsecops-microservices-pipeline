import { Inject, Injectable, OnApplicationBootstrap } from '@nestjs/common';
import { CONFIGURACION, Configuracion } from '../configuracion';
import { UsuariosServicio } from './usuarios.servicio';

/** Crea el administrador de ADMIN_EMAIL y ADMIN_PASSWORD antes de aceptar peticiones. */
@Injectable()
export class AdminInicial implements OnApplicationBootstrap {
  constructor(
    private readonly usuarios: UsuariosServicio,
    @Inject(CONFIGURACION) private readonly configuracion: Configuracion,
  ) {}

  onApplicationBootstrap(): Promise<void> {
    return this.usuarios.asegurarAdmin(
      this.configuracion.adminEmail,
      this.configuracion.adminPassword,
    );
  }
}
