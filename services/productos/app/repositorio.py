"""Acceso a datos de productos. Todas las consultas van parametrizadas por SQLAlchemy."""

from dataclasses import dataclass

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.base_datos import Producto


class StockInsuficiente(Exception):
    """La reserva pide más unidades de las disponibles; el stock no cambia."""


@dataclass(frozen=True)
class DatosProducto:
    nombre: str
    descripcion: str
    precio_centavos: int
    stock: int


class ProductosRepositorio:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar(self) -> list[Producto]:
        return list(self._sesion.scalars(select(Producto).order_by(Producto.id)))

    def obtener(self, producto_id: int) -> Producto | None:
        return self._sesion.get(Producto, producto_id)

    def crear(self, datos: DatosProducto) -> Producto:
        producto = Producto(**vars(datos))
        self._sesion.add(producto)
        self._sesion.commit()
        return producto

    def reemplazar(self, producto_id: int, datos: DatosProducto) -> Producto | None:
        producto = self.obtener(producto_id)
        if producto is None:
            return None
        for campo, valor in vars(datos).items():
            setattr(producto, campo, valor)
        self._sesion.commit()
        return producto

    def borrar(self, producto_id: int) -> bool:
        producto = self.obtener(producto_id)
        if producto is None:
            return False
        self._sesion.delete(producto)
        self._sesion.commit()
        return True

    def reservar(self, producto_id: int, cantidad: int) -> int | None:
        """Descuenta `cantidad` en una sola sentencia atómica y devuelve el stock restante.

        Devuelve None si el producto no existe y lanza StockInsuficiente si no alcanza.
        """
        restante = self._sesion.execute(
            update(Producto)
            .where(Producto.id == producto_id, Producto.stock >= cantidad)
            .values(stock=Producto.stock - cantidad)
            .returning(Producto.stock)
        ).scalar_one_or_none()
        self._sesion.commit()
        if restante is not None:
            return restante
        if self.obtener(producto_id) is None:
            return None
        raise StockInsuficiente
