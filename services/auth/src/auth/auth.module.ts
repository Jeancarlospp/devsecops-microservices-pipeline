import { Module } from '@nestjs/common';
import { JwtModule } from '@nestjs/jwt';
import { ThrottlerModule } from '@nestjs/throttler';
import { CONFIGURACION, Configuracion } from '../configuracion';
import { UsuariosModule } from '../usuarios/usuarios.module';
import { AuthControlador } from './auth.controlador';
import { GuardaJwt, GuardaRoles } from './guardas';
import { ALGORITMO_JWT, DURACION_TOKEN_SEGUNDOS, TokensServicio } from './tokens.servicio';

/** Límite del contrato: 20 peticiones por minuto y por IP en login y en registro. */
export const LIMITE_PETICIONES = 20;
const VENTANA_LIMITE_MS = 60_000;

@Module({
  imports: [
    UsuariosModule,
    ThrottlerModule.forRoot([{ ttl: VENTANA_LIMITE_MS, limit: LIMITE_PETICIONES }]),
    JwtModule.registerAsync({
      inject: [CONFIGURACION],
      useFactory: ({ jwtSecret }: Configuracion) => ({
        secret: jwtSecret,
        signOptions: { algorithm: ALGORITMO_JWT, expiresIn: DURACION_TOKEN_SEGUNDOS },
      }),
    }),
  ],
  controllers: [AuthControlador],
  providers: [TokensServicio, GuardaJwt, GuardaRoles],
  exports: [TokensServicio, GuardaJwt, GuardaRoles],
})
export class AuthModule {}
