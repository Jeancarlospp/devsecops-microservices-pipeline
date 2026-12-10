import { Module } from '@nestjs/common';
import { UsuariosModule } from '../usuarios/usuarios.module';
import { AuthControlador } from './auth.controlador';

@Module({
  imports: [UsuariosModule],
  controllers: [AuthControlador],
})
export class AuthModule {}
