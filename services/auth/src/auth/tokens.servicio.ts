import { Injectable } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { UsuarioPublico } from '../usuarios/usuario';

export const ALGORITMO_JWT = 'HS256';
export const DURACION_TOKEN_SEGUNDOS = 15 * 60;

export interface TokenEmitido {
  access_token: string;
  token_type: 'Bearer';
  expires_in: number;
}

@Injectable()
export class TokensServicio {
  constructor(private readonly jwt: JwtService) {}

  emitir({ id, email, rol }: UsuarioPublico): TokenEmitido {
    return {
      access_token: this.jwt.sign({ sub: String(id), email, rol }),
      token_type: 'Bearer',
      expires_in: DURACION_TOKEN_SEGUNDOS,
    };
  }
}
