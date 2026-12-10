import { Module } from '@nestjs/common';
import { JwtModule } from '@nestjs/jwt';
import { CONFIGURACION, Configuracion } from '../configuracion';
import { UsuariosModule } from '../usuarios/usuarios.module';
import { AuthControlador } from './auth.controlador';
import { ALGORITMO_JWT, DURACION_TOKEN_SEGUNDOS, TokensServicio } from './tokens.servicio';

@Module({
  imports: [
    UsuariosModule,
    JwtModule.registerAsync({
      inject: [CONFIGURACION],
      useFactory: ({ jwtSecret }: Configuracion) => ({
        secret: jwtSecret,
        signOptions: { algorithm: ALGORITMO_JWT, expiresIn: DURACION_TOKEN_SEGUNDOS },
        verifyOptions: { algorithms: [ALGORITMO_JWT] },
      }),
    }),
  ],
  controllers: [AuthControlador],
  providers: [TokensServicio],
})
export class AuthModule {}
