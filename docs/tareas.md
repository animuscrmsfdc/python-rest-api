# Tareas de Implementación: API de Inventario

## Orden de Implementación

### T-01: Crear estructura base del proyecto

**Qué:** Configurar el proyecto Python, crear directorios y archivos esqueleto sin lógica.

**Ficheros:**
- `app/__init__.py` (vacío)
- `app/main.py` (solo app = FastAPI(...))
- `app/storage.py` (función reset() vacía)
- `app/routers/__init__.py` (vacío)
- `tests/__init__.py` (vacío)
- `requirements.txt` (dependencias)

**Criterios:** CA (ninguno todavía; es preparativo)

**Hecho cuando:** Todos los archivos existen, `app.main.app` puede importarse sin errores, `app.storage.reset()` existe, `python -m pytest` reconoce la carpeta tests.

---

### T-02: Definir modelos Pydantic y enums

**Qué:** Crear `app/models.py` con `Categoria` enum, `ProductoCrear`, `ProductoActualizar` y `Producto`.

**Ficheros:**
- `app/models.py` (nuevo)

**Criterios:** CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-22

**Hecho cuando:** Los modelos importan sin errores, Pydantic valida las reglas (rango de nombre, precio > 0, cantidad >= 0, categoría obligatoria), el enum `Categoria` tiene los 4 valores correctos en minúsculas.

---

### T-03: Implementar almacenamiento en memoria (storage.py)

**Qué:** Crear la clase o funciones en `storage.py` para almacenar productos, asignar IDs incrementales, y la función `reset()`.

**Ficheros:**
- `app/storage.py` (modificar)

**Criterios:** Preparativo para CA-01, CA-02, etc.

**Hecho cuando:** `reset()` limpia el almacén y reinicia el contador a 1, se pueden guardar y recuperar productos sin colisiones de ID.

---

### T-04: Endpoint POST /productos (crear producto)

**Qué:** Implementar creación de productos con validación, asignación de ID y estado `en_venta=true` por defecto.

**Ficheros:**
- `app/routers/productos.py` (nuevo)
- `app/main.py` (registrar router)

**Criterios:** CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-22, CA-23, CA-24

**Hecho cuando:** Responde con 201 para datos válidos; 422 (formato estándar, `detail` lista) para validación fallida, categoría ausente o inválida, cuerpo no JSON y cuerpo JSON no objeto (nunca 500); retorna el producto con ID asignado. El body se declara con el modelo `ProductoCrear`, sin lectura manual del JSON.

---

### T-05: Endpoint GET /productos (listar productos)

**Qué:** Implementar listado con filtros opcionales por `categoria` y `en_venta`.

**Ficheros:**
- `app/routers/productos.py` (modificar)

**Criterios:** CA-09, CA-10, CA-11, CA-12, CA-13

**Hecho cuando:** Responde con 200 y array de productos, aplica filtros correctamente (AND lógico si hay múltiples), sin filtros devuelve todos.

---

### T-06: Endpoint GET /productos/{id} (consultar producto)

**Qué:** Implementar consulta de un producto por ID con mensaje de error específico.

**Ficheros:**
- `app/routers/productos.py` (modificar)

**Criterios:** CA-14, CA-15

**Hecho cuando:** Responde con 200 y el producto si existe, 404 con mensaje "Producto no encontrado" si no existe.

---

### T-07: Endpoint PUT /productos/{id} (actualizar producto)

**Qué:** Implementar actualización de todos los datos del producto (excepto ID y en_venta).

**Ficheros:**
- `app/routers/productos.py` (modificar)

**Criterios:** CA-16, CA-17

**Hecho cuando:** Responde con 200 y el producto actualizado, 404 si no existe, mantiene ID y en_venta, valida datos igual que POST.

---

### T-08: Endpoint PATCH /productos/{id}/retirar (marcar como retirado)

**Qué:** Implementar cambio de estado `en_venta=false` sin eliminar el producto.

**Ficheros:**
- `app/routers/productos.py` (modificar)

**Criterios:** CA-18, CA-19

**Hecho cuando:** Responde con 200 y el producto con `en_venta=false`, 404 si no existe, el resto de datos se mantienen igual.

---

### T-09: Endpoint PATCH /productos/{id}/restaurar (marcar como en venta)

**Qué:** Implementar cambio de estado `en_venta=true` para restaurar productos retirados. Devuelve error si el producto ya está en venta.

**Ficheros:**
- `app/routers/productos.py` (modificar)

**Criterios:** CA-20, CA-21

**Hecho cuando:** Responde con 200 y el producto con `en_venta=true` si estaba retirado, 400 si ya está en venta con mensaje "El producto ya está en venta", 404 si no existe.

---

### T-10: Crear tests de integración

**Qué:** (Responsabilidad del Tester) Crear `tests/test_productos.py` con tests para todos los CA.

**Ficheros:**
- `tests/test_productos.py` (nuevo)
- `tests/conftest.py` (fixtures si es necesario)

**Criterios:** CA-01 a CA-24

**Hecho cuando:** `python -m pytest -v` ejecuta todos los tests y pasan al 100%.

---

## Resumen

| Tarea | Criterios cubiertos | Dependencias |
|-------|-------------------|-------------|
| T-01 | — | Ninguna |
| T-02 | CA-01..CA-08, CA-22 (modelo) | T-01 |
| T-03 | — | T-01 |
| T-04 | CA-01..CA-08, CA-22..CA-24 | T-02, T-03 |
| T-05 | CA-09..CA-13 | T-04 |
| T-06 | CA-14, CA-15 | T-04 |
| T-07 | CA-16, CA-17 | T-04 |
| T-08 | CA-18, CA-19 | T-04 |
| T-09 | CA-20, CA-21 | T-04 |
| T-10 | CA-01..CA-24 | T-04..T-09 |

**Total:** 24 Criterios de Aceptación, 10 Tareas

---

**Fecha:** 2026-11-30  
**Autor:** Arquitecto de Software
