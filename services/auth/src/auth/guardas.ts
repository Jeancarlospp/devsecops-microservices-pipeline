import {
  CanActivate,
  createParamDecorator,
  ExecutionContext,
  ForbiddenException,
  Injectable,
  SetMetadata,
  UnauthorizedException,
} from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { Rol, UsuarioPublico } from '../usuarios/usuario';
import { TokensServicio } from './tokens.servicio';

interface PeticionAutenticada {
  headers: { authorization?: string };
  usuario?: UsuarioPublico;
}

const CABECERA_BEARER = /^Bearer (\S+)$/;
const CLAVE_ROLES = 'roles';

const peticionDe = (contexto: ExecutionContext): PeticionAutenticada =>
  contexto.switchToHttp().getRequest<PeticionAutenticada>();

/** Exige `Authorization: Bearer <jwt>` válido; si no, 401. Deja el usuario en la petición. */
@Injectable()
export class GuardaJwt implements CanActivate {
  constructor(private readonly tokens: TokensServicio) {}

  canActivate(contexto: ExecutionContext): boolean {
    const peticion = peticionDe(contexto);
    const token = CABECERA_BEARER.exec(peticion.headers.authorization ?? '')?.[1];
    const usuario = token ? this.tokens.verificar(token) : undefined;
    if (!usuario) {
      throw new UnauthorizedException('Token ausente o inválido');
    }
    peticion.usuario = usuario;
    return true;
  }
}

/** Restringe un endpoint a ciertos roles. Se usa después de GuardaJwt. */
export const Roles = (...roles: Rol[]) => SetMetadata(CLAVE_ROLES, roles);

/** Responde 403 si el rol del token no está entre los permitidos por @Roles. */
@Injectable()
export class GuardaRoles implements CanActivate {
  constructor(private readonly reflector: Reflector) {}

  canActivate(contexto: ExecutionContext): boolean {
    const permitidos = this.reflector.getAllAndOverride<Rol[] | undefined>(CLAVE_ROLES, [
      contexto.getHandler(),
      contexto.getClass(),
    ]);
    const rol = peticionDe(contexto).usuario?.rol;
    if (permitidos && !(rol && permitidos.includes(rol))) {
      throw new ForbiddenException('Tu rol no tiene permiso para esta operación');
    }
    return true;
  }
}

/** Usuario autenticado por GuardaJwt. */
export const UsuarioActual = createParamDecorator(
  (_dato: unknown, contexto: ExecutionContext): UsuarioPublico | undefined =>
    peticionDe(contexto).usuario,
);
