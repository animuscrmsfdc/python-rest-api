"""Punto de entrada: crea la aplicacion FastAPI y registra los routers."""

from fastapi import FastAPI
from app.routers import productos

app = FastAPI(title="API de Inventario de Productos")
app.include_router(productos.router)
