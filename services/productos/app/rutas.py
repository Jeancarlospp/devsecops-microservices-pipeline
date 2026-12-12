"""Endpoints de /productos. ProductoNoEncontrado y StockInsuficiente se traducen a 404 y 409 en main.py."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.orm import Session

from app.base_datos import MAXIMO_ENTERO_SQLITE
from app.esquemas import ProductoEntrada, ProductoSalida, ReservaEntrada, ReservaSalida
from app.repositorio import ProductosRepositorio
from app.seguridad import SoloAdmin, SoloCliente

IdProducto = Annotated[int, Path(gt=0, le=MAXIMO_ENTERO_SQLITE)]
# Mismo límite que el nombre de un producto: no tiene sentido buscar un texto más largo.
TextoBuscado = Annotated[str | None, Query(min_length=1, max_length=100)]


def obtener_repositorio(peticion: Request) -> Iterator[ProductosRepositorio]:
    # Sin expirar al confirmar: la respuesta usa los datos ya cargados, sin un SELECT extra.
    with Session(peticion.app.state.motor, expire_on_commit=False) as sesion:
        yield ProductosRepositorio(sesion)


Repositorio = Annotated[ProductosRepositorio, Depends(obtener_repositorio)]

rutas = APIRouter(prefix="/productos")


@rutas.get("")
def listar(repositorio: Repositorio, nombre: TextoBuscado = None) -> list[ProductoSalida]:
    return [ProductoSalida.desde(p) for p in repositorio.listar(nombre)]


@rutas.get("/buscar")
def buscar(descripcion: str, repositorio: Repositorio) -> list[ProductoSalida]:
    return [ProductoSalida.desde(p) for p in repositorio.buscar_por_descripcion(descripcion)]


@rutas.get("/{producto_id}")
def obtener(producto_id: IdProducto, repositorio: Repositorio) -> ProductoSalida:
    return ProductoSalida.desde(repositorio.obtener(producto_id))


@rutas.post("", status_code=201)
def crear(entrada: ProductoEntrada, repositorio: Repositorio, _admin: SoloAdmin) -> ProductoSalida:
    return ProductoSalida.desde(repositorio.crear(entrada.a_datos()))


@rutas.put("/{producto_id}")
def reemplazar(
    producto_id: IdProducto, entrada: ProductoEntrada, repositorio: Repositorio, _admin: SoloAdmin
) -> ProductoSalida:
    return ProductoSalida.desde(repositorio.reemplazar(producto_id, entrada.a_datos()))


@rutas.delete("/{producto_id}", status_code=204)
def borrar(producto_id: IdProducto, repositorio: Repositorio, _admin: SoloAdmin) -> None:
    repositorio.borrar(producto_id)


@rutas.post("/{producto_id}/reservar")
def reservar(
    producto_id: IdProducto, entrada: ReservaEntrada, repositorio: Repositorio, _cliente: SoloCliente
) -> ReservaSalida:
    restante = repositorio.reservar(producto_id, entrada.cantidad)
    return ReservaSalida(producto_id=producto_id, cantidad_reservada=entrada.cantidad, stock_restante=restante)
