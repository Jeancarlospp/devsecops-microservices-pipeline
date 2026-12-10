"""Validación de las variables de entorno al arrancar."""

from collections.abc import Mapping
from dataclasses import dataclass

PUERTO_POR_DEFECTO = 8000
LONGITUD_MINIMA_SECRETO = 32


class ErrorConfiguracion(Exception):
    """Enumera los problemas del entorno sin incluir los valores de las variables."""

    def __init__(self, problemas: list[str]) -> None:
        super().__init__("El servicio productos no puede arrancar:\n- " + "\n- ".join(problemas))


@dataclass(frozen=True)
class Configuracion:
    puerto: int
    jwt_secret: str
    ruta_base_datos: str


def _leer_puerto(valor: str | None, problemas: list[str]) -> int:
    if not valor:
        return PUERTO_POR_DEFECTO
    if not (valor.isascii() and valor.isdigit()) or not 1 <= int(valor) <= 65535:
        problemas.append("PORT debe ser un número entero entre 1 y 65535")
        return PUERTO_POR_DEFECTO
    return int(valor)


def cargar_configuracion(entorno: Mapping[str, str]) -> Configuracion:
    problemas: list[str] = []
    jwt_secret = entorno.get("JWT_SECRET", "")
    if len(jwt_secret.strip()) < LONGITUD_MINIMA_SECRETO:
        problemas.append(f"JWT_SECRET es obligatoria y debe tener al menos {LONGITUD_MINIMA_SECRETO} caracteres")
    puerto = _leer_puerto(entorno.get("PORT"), problemas)
    if problemas:
        raise ErrorConfiguracion(problemas)
    return Configuracion(puerto=puerto, jwt_secret=jwt_secret, ruta_base_datos=entorno.get("DB_PATH") or ":memory:")
