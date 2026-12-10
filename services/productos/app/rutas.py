"""Endpoints de /productos."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Request, Response
from sqlalchemy.orm import Session

from app.esquemas import ProductoEntrada, ProductoSalida, ReservaEntrada, ReservaSalida
from app.repositorio import ProductosRepositorio, StockInsuficiente
from app.seguridad import SoloAdmin, SoloCliente

# Un id fuera de [1, 2^63-1] es inválido (400), no inexistente: SQLite no admite enteros mayores.
IdProducto = Annotated[int, Path(gt=0, le=2**63 - 1)]


def obtener_repositorio(peticion: Request) -> Iterator[ProductosRepositorio]:
    with Session(peticion.app.state.motor) as sesion:
        yield ProductosRepositorio(sesion)


Repositorio = Annotated[ProductosRepositorio, Depends(obtener_repositorio)]

rutas = APIRouter(prefix="/productos")


def _no_encontrado() -> HTTPException:
    return HTTPException(status_code=404, detail="Producto no encontrado")


def _producto_o_404(repositorio: ProductosRepositorio, producto_id: int):
    producto = repositorio.obtener(producto_id)
    if producto is None:
        raise _no_encontrado()
    return producto


@rutas.get("")
def listar(repositorio: Repositorio) -> list[ProductoSalida]:
    return [ProductoSalida.desde(p) for p in repositorio.listar()]


@rutas.get("/{producto_id}")
def obtener(producto_id: IdProducto, repositorio: Repositorio) -> ProductoSalida:
    return ProductoSalida.desde(_producto_o_404(repositorio, producto_id))


@rutas.post("", status_code=201)
def crear(entrada: ProductoEntrada, repositorio: Repositorio, _admin: SoloAdmin) -> ProductoSalida:
    return ProductoSalida.desde(repositorio.crear(entrada.a_datos()))


@rutas.put("/{producto_id}")
def reemplazar(
    producto_id: IdProducto, entrada: ProductoEntrada, repositorio: Repositorio, _admin: SoloAdmin
) -> ProductoSalida:
    producto = repositorio.reemplazar(producto_id, entrada.a_datos())
    if producto is None:
        raise _no_encontrado()
    return ProductoSalida.desde(producto)


@rutas.delete("/{producto_id}", status_code=204)
def borrar(producto_id: IdProducto, repositorio: Repositorio, _admin: SoloAdmin) -> Response:
    if not repositorio.borrar(producto_id):
        raise _no_encontrado()
    return Response(status_code=204)


@rutas.post("/{producto_id}/reservar")
def reservar(
    producto_id: IdProducto, entrada: ReservaEntrada, repositorio: Repositorio, _cliente: SoloCliente
) -> ReservaSalida:
    try:
        restante = repositorio.reservar(producto_id, entrada.cantidad)
    except StockInsuficiente:
        raise HTTPException(status_code=409, detail="Stock insuficiente") from None
    if restante is None:
        raise _no_encontrado()
    return ReservaSalida(producto_id=producto_id, cantidad_reservada=entrada.cantidad, stock_restante=restante)
