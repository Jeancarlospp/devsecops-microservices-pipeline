import { Body, Controller, HttpCode, Post, UnauthorizedException } from '@nestjs/common';
import { UsuarioPublico } from '../usuarios/usuario';
import { UsuariosServicio } from '../usuarios/usuarios.servicio';
import { CredencialesDto } from './credenciales.dto';
import { TokenEmitido, TokensServicio } from './tokens.servicio';

@Controller('auth')
export class AuthControlador {
  constructor(
    private readonly usuarios: UsuariosServicio,
    private readonly tokens: TokensServicio,
  ) {}

  @Post('registro')
  registrar(@Body() { email, password }: CredencialesDto): Promise<UsuarioPublico> {
    return this.usuarios.registrar(email, password);
  }

  @Post('login')
  @HttpCode(200)
  async login(@Body() { email, password }: CredencialesDto): Promise<TokenEmitido> {
    const usuario = await this.usuarios.validarCredenciales(email, password);
    if (!usuario) {
      throw new UnauthorizedException('Correo o contraseña incorrectos');
    }
    return this.tokens.emitir(usuario);
  }
}
