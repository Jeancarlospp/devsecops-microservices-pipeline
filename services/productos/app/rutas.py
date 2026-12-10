"""Endpoints de /productos."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from sqlalchemy.orm import Session

from app.esquemas import ProductoSalida
from app.repositorio import ProductosRepositorio

# Un id fuera de [1, 2^63-1] es inválido (400), no inexistente: SQLite no admite enteros mayores.
IdProducto = Annotated[int, Path(gt=0, le=2**63 - 1)]


def obtener_repositorio(peticion: Request) -> Iterator[ProductosRepositorio]:
    with Session(peticion.app.state.motor) as sesion:
        yield ProductosRepositorio(sesion)


Repositorio = Annotated[ProductosRepositorio, Depends(obtener_repositorio)]

rutas = APIRouter(prefix="/productos")


def _producto_o_404(repositorio: ProductosRepositorio, producto_id: int):
    producto = repositorio.obtener(producto_id)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@rutas.get("")
def listar(repositorio: Repositorio) -> list[ProductoSalida]:
    return [ProductoSalida.desde(p) for p in repositorio.listar()]


@rutas.get("/{producto_id}")
def obtener(producto_id: IdProducto, repositorio: Repositorio) -> ProductoSalida:
    return ProductoSalida.desde(_producto_o_404(repositorio, producto_id))
