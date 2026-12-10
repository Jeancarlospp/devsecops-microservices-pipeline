import { Module } from '@nestjs/common';
import { UsuariosRepositorio } from './usuarios.repositorio';
import { UsuariosServicio } from './usuarios.servicio';

@Module({
  providers: [UsuariosRepositorio, UsuariosServicio],
  exports: [UsuariosServicio],
})
export class UsuariosModule {}
