import { Injectable } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { ROLES, Rol, UsuarioPublico } from '../usuarios/usuario';

export const ALGORITMO_JWT = 'HS256';
export const DURACION_TOKEN_SEGUNDOS = 15 * 60;

export interface TokenEmitido {
  access_token: string;
  token_type: 'Bearer';
  expires_in: number;
}

interface ClaimsToken {
  sub: string;
  email: string;
  rol: Rol;
  exp: number;
}

const ID_EN_TEXTO = /^[1-9]\d*$/;

/** jsonwebtoken solo valida `exp` si existe, por eso se exige aquí junto con los demás claims. */
function sonClaimsValidos(
  claims: Record<string, unknown>,
): claims is Record<string, unknown> & ClaimsToken {
  return (
    typeof claims.sub === 'string' &&
    ID_EN_TEXTO.test(claims.sub) &&
    Number.isSafeInteger(Number(claims.sub)) &&
    typeof claims.email === 'string' &&
    ROLES.includes(claims.rol as Rol) &&
    typeof claims.exp === 'number'
  );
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

  /** Devuelve el usuario del token, o undefined si la firma, el algoritmo, la expiración o los claims fallan. */
  verificar(token: string): UsuarioPublico | undefined {
    let claims: Record<string, unknown>;
    try {
      claims = this.jwt.verify(token, { algorithms: [ALGORITMO_JWT] });
    } catch {
      return undefined;
    }
    if (!sonClaimsValidos(claims)) {
      return undefined;
    }
    return { id: Number(claims.sub), email: claims.email, rol: claims.rol };
  }
}
