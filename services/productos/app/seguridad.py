"""Validación del JWT emitido por auth y autorización por rol (docs/API.md, sección 1.1)."""

import re
from dataclasses import dataclass
from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException, Request

ALGORITMO_JWT = "HS256"
ROLES = ("admin", "cliente")
MAXIMO_ID = 2**53 - 1  # el mismo límite que usa auth (entero seguro de JavaScript)

# El esquema de autenticación HTTP no distingue mayúsculas (RFC 9110).
_CABECERA_BEARER = re.compile(r"Bearer\s+(\S+)", re.IGNORECASE)
_ID_EN_TEXTO = re.compile(r"[1-9][0-9]*")  # solo dígitos ASCII, como en auth


@dataclass(frozen=True)
class Usuario:
    id: int
    email: str
    rol: str


def verificar_token(token: str, secreto: str) -> Usuario | None:
    """Usuario del token, o None si fallan la firma, el algoritmo, la expiración o los claims."""
    try:
        claims = jwt.decode(token, secreto, algorithms=[ALGORITMO_JWT])
    except jwt.PyJWTError:
        return None
    # PyJWT solo comprueba exp si existe; aquí se exige junto con los demás claims (igual que en auth).
    sub, email, rol, exp = claims.get("sub"), claims.get("email"), claims.get("rol"), claims.get("exp")
    if not isinstance(exp, int | float) or isinstance(exp, bool) or not isinstance(email, str) or rol not in ROLES:
        return None
    if not (isinstance(sub, str) and _ID_EN_TEXTO.fullmatch(sub) and int(sub) <= MAXIMO_ID):
        return None
    return Usuario(id=int(sub), email=email, rol=rol)


async def usuario_actual(peticion: Request, authorization: Annotated[str | None, Header()] = None) -> Usuario:
    """Exige `Authorization: Bearer <jwt>` válido; si no, 401."""
    coincidencia = _CABECERA_BEARER.fullmatch(authorization or "")
    usuario = coincidencia and verificar_token(coincidencia[1], peticion.app.state.configuracion.jwt_secret)
    if not usuario:
        raise HTTPException(status_code=401, detail="Token ausente o inválido", headers={"WWW-Authenticate": "Bearer"})
    return usuario


def _requiere_rol(rol: str):
    async def verificar(usuario: Annotated[Usuario, Depends(usuario_actual)]) -> Usuario:
        if usuario.rol != rol:
            raise HTTPException(status_code=403, detail="Tu rol no tiene permiso para esta operación")
        return usuario

    return verificar


SoloAdmin = Annotated[Usuario, Depends(_requiere_rol("admin"))]
SoloCliente = Annotated[Usuario, Depends(_requiere_rol("cliente"))]
