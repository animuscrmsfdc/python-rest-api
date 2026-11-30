"""Almacen en memoria de productos."""

from typing import Any

DatosProducto = dict[str, Any]

productos: dict[int, DatosProducto] = {}
contador_id: int = 1


def reset() -> None:
    """Vacia el almacen y reinicia el contador de IDs a 1."""
    global productos, contador_id
    productos = {}
    contador_id = 1


def crear_producto(producto_data: DatosProducto) -> DatosProducto:
    """Guarda un producto nuevo con ID incremental y en_venta=True."""
    global contador_id
    producto_id = contador_id
    contador_id += 1

    producto = {
        "id": producto_id,
        **producto_data,
        "en_venta": True,
    }
    productos[producto_id] = producto
    return producto


def obtener_producto(producto_id: int) -> DatosProducto | None:
    """Devuelve el producto o None si no existe."""
    return productos.get(producto_id)


def obtener_todos_productos() -> list[DatosProducto]:
    """Devuelve todos los productos almacenados."""
    return list(productos.values())


def actualizar_producto(producto_id: int, producto_data: DatosProducto) -> DatosProducto | None:
    """Actualiza los datos de un producto; None si no existe."""
    if producto_id not in productos:
        return None

    producto = productos[producto_id]
    producto.update(producto_data)
    return producto


def cambiar_en_venta(producto_id: int, en_venta: bool) -> DatosProducto | None:
    """Cambia el estado en_venta de un producto; None si no existe."""
    if producto_id not in productos:
        return None

    producto = productos[producto_id]
    producto["en_venta"] = en_venta
    return producto
