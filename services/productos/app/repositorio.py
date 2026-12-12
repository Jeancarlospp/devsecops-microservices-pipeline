"""Acceso a datos de productos. Todas las consultas van parametrizadas por SQLAlchemy."""

from dataclasses import dataclass

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.base_datos import Producto


class ProductoNoEncontrado(Exception):
    """El producto pedido no existe (404)."""


class StockInsuficiente(Exception):
    """La reserva pide más unidades de las disponibles; el stock no cambia (409)."""


@dataclass(frozen=True)
class DatosProducto:
    nombre: str
    descripcion: str
    precio_centavos: int
    stock: int


class ProductosRepositorio:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar(self, nombre: str | None = None) -> list[Producto]:
        """Todos los productos, o solo los que contienen `nombre` (sin distinguir mayúsculas)."""
        consulta = select(Producto).order_by(Producto.id)
        if nombre:
            # autoescape: un % o _ del texto buscado se compara literal, no como comodín de LIKE.
            consulta = consulta.where(Producto.nombre.icontains(nombre, autoescape=True))
        return list(self._sesion.scalars(consulta))

    def buscar_por_descripcion(self, texto: str) -> list[Producto]:
        """Productos cuya descripción contiene `texto`."""
        # Consulta parametrizada con el ORM; autoescape trata % y _ del texto como caracteres literales.
        consulta = select(Producto).where(Producto.descripcion.icontains(texto, autoescape=True)).order_by(Producto.id)
        return list(self._sesion.scalars(consulta))

    def obtener(self, producto_id: int) -> Producto:
        producto = self._sesion.get(Producto, producto_id)
        if producto is None:
            raise ProductoNoEncontrado
        return producto

    def crear(self, datos: DatosProducto) -> Producto:
        producto = Producto(**vars(datos))
        self._sesion.add(producto)
        self._sesion.commit()
        return producto

    def reemplazar(self, producto_id: int, datos: DatosProducto) -> Producto:
        producto = self._sesion.scalars(
            update(Producto).where(Producto.id == producto_id).values(**vars(datos)).returning(Producto)
        ).one_or_none()
        self._sesion.commit()
        if producto is None:
            raise ProductoNoEncontrado
        return producto

    def borrar(self, producto_id: int) -> None:
        borrados = self._sesion.execute(delete(Producto).where(Producto.id == producto_id)).rowcount
        self._sesion.commit()
        if borrados == 0:
            raise ProductoNoEncontrado

    def reservar(self, producto_id: int, cantidad: int) -> int:
        """Descuenta `cantidad` en una sola sentencia atómica y devuelve el stock restante."""
        restante = self._sesion.execute(
            update(Producto)
            .where(Producto.id == producto_id, Producto.stock >= cantidad)
            .values(stock=Producto.stock - cantidad)
            .returning(Producto.stock)
        ).scalar_one_or_none()
        self._sesion.commit()
        if restante is None:
            self.obtener(producto_id)  # lanza ProductoNoEncontrado si no existe
            raise StockInsuficiente
        return restante
