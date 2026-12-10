"""Esquemas Pydantic de entrada y salida (docs/API.md, sección 3)."""

from pydantic import BaseModel

from app.base_datos import Producto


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
