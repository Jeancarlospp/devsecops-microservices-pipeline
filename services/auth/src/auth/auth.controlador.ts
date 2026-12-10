import { Body, Controller, Post } from '@nestjs/common';
import { UsuarioPublico } from '../usuarios/usuario';
import { UsuariosServicio } from '../usuarios/usuarios.servicio';
import { CredencialesDto } from './credenciales.dto';

@Controller('auth')
export class AuthControlador {
  constructor(private readonly usuarios: UsuariosServicio) {}

  @Post('registro')
  registrar(@Body() { email, password }: CredencialesDto): Promise<UsuarioPublico> {
    return this.usuarios.registrar(email, password);
  }
}
