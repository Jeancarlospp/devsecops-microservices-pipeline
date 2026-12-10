import {
  Body,
  Controller,
  Get,
  HttpCode,
  Post,
  UnauthorizedException,
  UseGuards,
} from '@nestjs/common';
import { ThrottlerGuard } from '@nestjs/throttler';
import { UsuarioPublico } from '../usuarios/usuario';
import { UsuariosServicio } from '../usuarios/usuarios.servicio';
import { CredencialesDto } from './credenciales.dto';
import { GuardaJwt, UsuarioActual } from './guardas';
import { TokenEmitido, TokensServicio } from './tokens.servicio';

@Controller('auth')
export class AuthControlador {
  constructor(
    private readonly usuarios: UsuariosServicio,
    private readonly tokens: TokensServicio,
  ) {}

  @Post('registro')
  @UseGuards(ThrottlerGuard)
  registrar(@Body() { email, password }: CredencialesDto): Promise<UsuarioPublico> {
    return this.usuarios.registrar(email, password);
  }

  @Post('login')
  @UseGuards(ThrottlerGuard)
  @HttpCode(200)
  async login(@Body() { email, password }: CredencialesDto): Promise<TokenEmitido> {
    const usuario = await this.usuarios.validarCredenciales(email, password);
    if (!usuario) {
      throw new UnauthorizedException('Correo o contraseña incorrectos');
    }
    return this.tokens.emitir(usuario);
  }

  @Get('perfil')
  @UseGuards(GuardaJwt)
  perfil(@UsuarioActual() usuario: UsuarioPublico): UsuarioPublico {
    return usuario;
  }
}
