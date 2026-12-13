"""Esquemas Pydantic de entrada y salida (docs/API.md, sección 3)."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StrictInt, StringConstraints

from app.base_datos import MAXIMO_ENTERO_SQLITE, Producto
from app.repositorio import DatosProducto


def _solo_numero(valor: object) -> object:
    """El precio debe llegar como número JSON: se rechazan textos ("45.5") y booleanos."""
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise ValueError("debe ser un número")
    return valor


# Máximo 99 999 999.99; decimal_places va sin max_digits para que el error diga "demasiados decimales".
Precio = Annotated[Decimal, BeforeValidator(_solo_numero), Field(gt=0, lt=100_000_000, decimal_places=2)]


class ProductoEntrada(BaseModel):
    """Cuerpo de POST y PUT: los cuatro campos, sin otros (p. ej. `id`)."""

    model_config = ConfigDict(extra="forbid")

    nombre: Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=100)]
    descripcion: Annotated[str, StringConstraints(strict=True, max_length=500)]
    precio: Precio
    stock: Annotated[StrictInt, Field(ge=0, le=MAXIMO_ENTERO_SQLITE)]

    def a_datos(self) -> DatosProducto:
        return DatosProducto(self.nombre, self.descripcion, int(self.precio * 100), self.stock)


class ProductoSalida(BaseModel):
    id: int
    nombre: str
    descripcion: str
    precio: float
    stock: int

    @classmethod
    def desde(cls, producto: Producto) -> "ProductoSalida":
        return cls(
            id=producto.id,
            nombre=producto.nombre,
            descripcion=producto.descripcion,
            precio=producto.precio_centavos / 100,
            stock=producto.stock,
        )


class ReservaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cantidad: Annotated[StrictInt, Field(ge=1, le=100)]


class ReservaSalida(BaseModel):
    producto_id: int
    cantidad_reservada: int
    stock_restante: int
