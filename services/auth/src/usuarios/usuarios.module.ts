import { Module } from '@nestjs/common';
import { AdminInicial } from './admin-inicial';
import { UsuariosRepositorio } from './usuarios.repositorio';
import { UsuariosServicio } from './usuarios.servicio';

@Module({
  providers: [UsuariosRepositorio, UsuariosServicio, AdminInicial],
  exports: [UsuariosServicio],
})
export class UsuariosModule {}
