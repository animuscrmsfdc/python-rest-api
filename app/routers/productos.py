"""Endpoints de /productos."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from app import storage
from app.models import Categoria, Producto, ProductoActualizar, ProductoCrear

router = APIRouter(prefix="/productos", tags=["productos"])


@router.post("", status_code=201, response_model=Producto)
def crear_producto(producto_crear: ProductoCrear) -> Producto:
    """Crea un producto; 422 si los datos o la categoria son invalidos."""
    producto_data = {
        "nombre": producto_crear.nombre,
        "precio": producto_crear.precio,
        "cantidad": producto_crear.cantidad,
        "categoria": producto_crear.categoria.value,
    }

    producto = storage.crear_producto(producto_data)
    return Producto(**producto)


@router.get("", response_model=list[Producto])
def listar_productos(
    categoria: Annotated[Categoria | None, Query()] = None,
    en_venta: Annotated[bool | None, Query()] = None,
) -> list[Producto]:
    """Lista productos, filtrando opcionalmente por categoria y estado."""
    productos = storage.obtener_todos_productos()

    if categoria:
        productos = [p for p in productos if p["categoria"] == categoria.value]

    if en_venta is not None:
        productos = [p for p in productos if p["en_venta"] == en_venta]

    return [Producto(**p) for p in productos]


@router.get("/{producto_id}", response_model=Producto)
def obtener_producto(producto_id: Annotated[int, Path()]) -> Producto:
    """Devuelve un producto por ID; 404 si no existe."""
    producto = storage.obtener_producto(producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return Producto(**producto)


@router.put("/{producto_id}", response_model=Producto)
def actualizar_producto(
    producto_id: Annotated[int, Path()],
    producto_actualizar: ProductoActualizar,
) -> Producto:
    """Actualiza un producto; 404 si no existe."""
    producto = storage.obtener_producto(producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    producto_data = {
        "nombre": producto_actualizar.nombre,
        "precio": producto_actualizar.precio,
        "cantidad": producto_actualizar.cantidad,
        "categoria": producto_actualizar.categoria.value,
    }

    producto_actualizado = storage.actualizar_producto(producto_id, producto_data)
    assert producto_actualizado is not None
    return Producto(**producto_actualizado)


@router.patch("/{producto_id}/retirar", response_model=Producto)
def retirar_producto(producto_id: Annotated[int, Path()]) -> Producto:
    """Marca un producto como retirado (en_venta=False); 404 si no existe."""
    producto = storage.obtener_producto(producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    producto_actualizado = storage.cambiar_en_venta(producto_id, False)
    assert producto_actualizado is not None
    return Producto(**producto_actualizado)


@router.patch("/{producto_id}/restaurar", response_model=Producto)
def restaurar_producto(producto_id: Annotated[int, Path()]) -> Producto:
    """Marca un producto como en venta; 404 si no existe, 400 si ya lo estaba."""
    producto = storage.obtener_producto(producto_id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    if producto["en_venta"]:
        raise HTTPException(status_code=400, detail="El producto ya está en venta")

    producto_actualizado = storage.cambiar_en_venta(producto_id, True)
    assert producto_actualizado is not None
    return Producto(**producto_actualizado)
