"""Modelos Pydantic y enumerados de la API de inventario."""

from enum import Enum
from pydantic import BaseModel, Field


class Categoria(str, Enum):
    """Categorias de producto permitidas."""

    ELECTRONICA = "electronica"
    HOGAR = "hogar"
    ALIMENTACION = "alimentacion"
    ROPA = "ropa"


class ProductoCrear(BaseModel):
    """Datos de entrada para crear un producto."""

    nombre: str = Field(..., min_length=2, max_length=100)
    precio: float = Field(..., gt=0)
    cantidad: int = Field(default=0, ge=0)
    categoria: Categoria


class Producto(BaseModel):
    """Producto almacenado, tal como se devuelve al cliente."""

    id: int
    nombre: str
    precio: float
    cantidad: int
    categoria: Categoria
    en_venta: bool = True


class ProductoActualizar(BaseModel):
    """Datos de entrada para actualizar un producto."""

    nombre: str = Field(..., min_length=2, max_length=100)
    precio: float = Field(..., gt=0)
    cantidad: int = Field(..., ge=0)
    categoria: Categoria
