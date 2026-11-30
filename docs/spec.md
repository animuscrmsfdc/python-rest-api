# Especificación Técnica: API de Inventario de Productos

**Versión:** 1.2
**Estado:** Aprobado
**Última actualización:** 2026-11-30

## Objetivo

Desarrollar una API REST que permita a Bazar y Ferretería Ruiz gestionar su inventario de productos de forma centralizada, evitando conflictos al editar datos compartidos. La API almacenará productos con nombre, precio y cantidad, organizados en categorías predefinidas, con soporte para marcar productos como retirados de venta sin eliminarlos (para registros históricos).

## Stack

- **Framework:** FastAPI
- **Validación de datos:** Pydantic v2
- **Almacenamiento:** En memoria (diccionario Python)
- **Testing:** pytest + TestClient
- **Servidor:** uvicorn

## Modelo de datos

### Modelo de Entrada (ProductoCrear)

| Campo       | Tipo    | Obligatorio | Valor por defecto | Validación                           |
| ----------- | ------- | ----------- | ----------------- | ------------------------------------ |
| `nombre`    | string  | Sí          | —                 | Mínimo 2 caracteres, máximo 100      |
| `precio`    | float   | Sí          | —                 | Mayor que 0                          |
| `cantidad`  | integer | No          | 0                 | Mayor o igual a 0                    |
| `categoria` | string  | Sí          | —                 | Debe ser uno de los valores del enum |

**Justificación:** El cliente no proporciona el ID (lo asignamos nosotros) ni el estado (todos los nuevos comienzan `en_venta`). Estos campos no se envían en la creación.

### Modelo de Salida (Producto)

| Campo       | Tipo    | Obligatorio | Valor por defecto | Validación                                             |
| ----------- | ------- | ----------- | ----------------- | ------------------------------------------------------ |
| `id`        | integer | Sí          | Asignado por API  | —                                                      |
| `nombre`    | string  | Sí          | —                 | Mínimo 2 caracteres, máximo 100                        |
| `precio`    | float   | Sí          | —                 | Mayor que 0                                            |
| `cantidad`  | integer | Sí          | —                 | Mayor o igual a 0                                      |
| `categoria` | string  | Sí          | —                 | Uno de: `electronica`, `hogar`, `alimentacion`, `ropa` |
| `en_venta`  | boolean | Sí          | true              | true = a la venta, false = retirado                    |

**Justificación:** El cliente necesita ver el ID asignado por la API, el estado del producto (en venta o no), y todos los datos guardados.

### Modelo de Entrada (ProductoActualizar)

| Campo       | Tipo    | Obligatorio | Valor por defecto | Validación                                             |
| ----------- | ------- | ----------- | ----------------- | ------------------------------------------------------ |
| `nombre`    | string  | Sí          | —                 | Mínimo 2 caracteres, máximo 100                        |
| `precio`    | float   | Sí          | —                 | Mayor que 0                                            |
| `cantidad`  | integer | Sí          | —                 | Mayor o igual a 0                                      |
| `categoria` | string  | Sí          | —                 | Uno de: `electronica`, `hogar`, `alimentacion`, `ropa` |

**Justificación:** Al actualizar, el cliente envía todos los campos. El ID no se modifica (identificador único) y el estado se gestiona separadamente mediante endpoints dedicados.

## Enumerados

**Categorías (enum `Categoria`):**

| Valor interno  | Enviado/recibido |
| -------------- | ---------------- |
| `ELECTRONICA`  | `electronica`    |
| `HOGAR`        | `hogar`          |
| `ALIMENTACION` | `alimentacion`   |
| `ROPA`         | `ropa`           |

Los valores en las peticiones HTTP van en minúsculas sin tildes, tal como se especifica arriba.

## Endpoints

| Método | Ruta                        | Parámetros                                 | Respuesta OK (código)                | Respuesta Error (código)                                                          |
| ------ | --------------------------- | ------------------------------------------ | ------------------------------------ | --------------------------------------------------------------------------------- |
| POST   | `/productos`                | Body: ProductoCrear                        | Producto creado (201)                | Campo inválido, categoría ausente o inexistente, cuerpo no JSON o no objeto (422) |
| GET    | `/productos`                | Query: `categoria` (opt), `en_venta` (opt) | Lista de productos (200)             | —                                                                                 |
| GET    | `/productos/{id}`           | Path: `id`                                 | Producto (200)                       | Producto no encontrado (404)                                                      |
| PUT    | `/productos/{id}`           | Path: `id`, Body: ProductoActualizar       | Producto actualizado (200)           | Producto no encontrado (404), datos inválidos (422)                               |
| PATCH  | `/productos/{id}/retirar`   | Path: `id`                                 | Producto marcado como retirado (200) | Producto no encontrado (404)                                                      |
| PATCH  | `/productos/{id}/restaurar` | Path: `id`                                 | Producto marcado como en venta (200) | Producto no encontrado (404), ya está en venta (400)                              |

**Detalles de respuestas:**

- **POST `/productos`** (201): Devuelve el `Producto` creado con ID asignado y `en_venta=true`.
- **GET `/productos`**: Devuelve array de `Producto`. Si `categoria` está en query, filtra por esa categoría. Si `en_venta` está en query con valor `true` o `false`, filtra por ese estado.
- **GET `/productos/{id}`** (404): Respuesta de error: `{"detail": "Producto no encontrado"}` (código 404).
- **PUT `/productos/{id}`** (200): Devuelve el `Producto` actualizado (mantiene `en_venta` y `id`).
- **PATCH `/productos/{id}/retirar`** (200): Devuelve el `Producto` con `en_venta=false`.
- **PATCH `/productos/{id}/restaurar`** (200): Devuelve el `Producto` con `en_venta=true`. (400) Si el producto ya está en venta: `{"detail": "El producto ya está en venta"}`.

## Errores y mensajes

Idioma de los mensajes: español. Estos son los únicos errores con cuerpo propio (el 422 usa el formato estándar); el cuerpo es exacto (incluidas tildes y mayúsculas).

| Código | Cuándo                                                                                                                                                                                                             | Cuerpo exacto                                                                                                                                                                                         |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 400    | `PATCH /productos/{id}/restaurar` sobre producto ya en venta                                                                                                                                                       | `{"detail": "El producto ya está en venta"}`                                                                                                                                                          |
| 404    | `GET`, `PUT` o `PATCH` sobre un `id` inexistente                                                                                                                                                                   | `{"detail": "Producto no encontrado"}`                                                                                                                                                                |
| 422    | Validación de campos (nombre, precio, cantidad), `categoria` ausente o fuera del enum (en `POST` y `PUT`), cuerpo que no es JSON válido, cuerpo JSON que no es un objeto (p. ej. un array), `id` de ruta no entero | Formato estándar de FastAPI: `{"detail": [ ... ]}` (lista). Los textos internos de cada elemento no forman parte del contrato; los tests solo comprueban el código y que `detail` es una lista (D-05) |

No existe ningún otro mensaje de error. No hay mensaje propio para categoría inválida: es un 422 estándar.

## Reglas de negocio

1. **Asignación de ID:** El servidor asigna automáticamente un ID único e incremental (comenzando en 1) a cada producto creado. No se reutilizan IDs de productos retirados.
2. **Estado al crear:** Todos los productos nuevos comienzan con `en_venta=true`.
3. **Retirada de venta:** Al retirar un producto (`PATCH /productos/{id}/retirar`), se marca `en_venta=false` pero el producto sigue siendo consultable. No se elimina del almacenamiento.
4. **Restaurar producto:** Un producto retirado (`en_venta=false`) puede volver a ponerse a la venta mediante `PATCH /productos/{id}/restaurar`, que marca `en_venta=true`. Si se intenta restaurar un producto ya en venta, se devuelve un error 400.
5. **Combinación de filtros:** Si se envían ambos parámetros `categoria` y `en_venta`, se aplican ambos (AND lógico).
6. **Cantidad por defecto:** Si al crear un producto no se especifica `cantidad`, se toma 0.
7. **Almacenamiento:** Los datos persisten en memoria mientras la aplicación está en ejecución. Al reiniciar, se pierden todos los datos.

## Contrato para los tests

```python
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Para aislar cada test:
app.storage.reset()  # Deja el almacén vacío y reinicia el contador de IDs a 1
```

## Criterios de aceptación

**CA-01:** Rechazo: categoría inválida  
Petición: `POST /productos` con `{"nombre": "Destornillador", "precio": 5.99, "cantidad": 10, "categoria": "herramientas"}` → Código 422, `detail` es una lista. No se guarda el producto.

**CA-02:** Crear un producto con categoría válida  
Petición: `POST /productos` con `{"nombre": "Microondas", "precio": 89.50, "cantidad": 3, "categoria": "hogar"}` → Código 201, respuesta incluye `id: 1`, `en_venta: true`, `nombre: "Microondas"`, etc.

**CA-03:** Rechazo: nombre demasiado corto  
Petición: `POST /productos` con `{"nombre": "A", "precio": 10.0, "categoria": "hogar"}` → Código 422 (validation error).

**CA-04:** Rechazo: nombre demasiado largo  
Petición: `POST /productos` con `{"nombre": "<101 chars>", "precio": 10.0, "categoria": "hogar"}` → Código 422.

**CA-05:** Rechazo: precio cero  
Petición: `POST /productos` con `{"nombre": "Producto", "precio": 0.0, "categoria": "hogar"}` → Código 422.

**CA-06:** Rechazo: precio negativo  
Petición: `POST /productos` con `{"nombre": "Producto", "precio": -5.0, "categoria": "hogar"}` → Código 422.

**CA-07:** Rechazo: cantidad negativa  
Petición: `POST /productos` con `{"nombre": "Producto", "precio": 10.0, "cantidad": -1, "categoria": "hogar"}` → Código 422.

**CA-08:** Cantidad por defecto  
Petición: `POST /productos` con `{"nombre": "Producto", "precio": 10.0, "categoria": "hogar"}` (sin `cantidad`) → Código 201, `cantidad: 0`.

**CA-09:** Listar todos los productos  
Petición: (crear 3 productos en diferentes categorías) → `GET /productos` → Código 200, array con 3 productos.

**CA-10:** Filtrar por categoría  
Petición: (crear 2 productos en `hogar` y 1 en `electronica`) → `GET /productos?categoria=hogar` → Código 200, array con 2 productos.

**CA-11:** Filtrar por estado en_venta=true  
Petición: (crear 2 productos, retirar 1) → `GET /productos?en_venta=true` → Código 200, array con 1 producto.

**CA-12:** Filtrar por estado en_venta=false  
Petición: (crear 2 productos, retirar 1) → `GET /productos?en_venta=false` → Código 200, array con 1 producto.

**CA-13:** Filtrar combinado (categoría + en_venta)  
Petición: (crear 2 en `hogar` en venta, 1 en `hogar` retirado, 1 en `electronica` en venta) → `GET /productos?categoria=hogar&en_venta=true` → Código 200, array con 2 productos.

**CA-14:** Consultar producto por ID  
Petición: (crear producto con id=1) → `GET /productos/1` → Código 200, devuelve el producto.

**CA-15:** Consultar producto no existente  
Petición: `GET /productos/999` → Código 404, mensaje: `{"detail": "Producto no encontrado"}`.

**CA-16:** Actualizar producto  
Petición: (crear producto id=1 con nombre="Viejo") → `PUT /productos/1` con `{"nombre": "Nuevo", "precio": 20.0, "cantidad": 5, "categoria": "hogar"}` → Código 200, `nombre: "Nuevo"`, `id: 1` (no cambia), `en_venta: true` (mantiene estado).

**CA-17:** Actualizar producto no existente  
Petición: `PUT /productos/999` con datos válidos → Código 404, mensaje: `{"detail": "Producto no encontrado"}`.

**CA-18:** Retirar producto  
Petición: (crear producto id=1) → `PATCH /productos/1/retirar` → Código 200, `en_venta: false`, resto de datos igual.

**CA-19:** Retirar producto no existente  
Petición: `PATCH /productos/999/retirar` → Código 404, mensaje: `{"detail": "Producto no encontrado"}`.

**CA-20:** Restaurar producto retirado  
Petición: (crear producto id=1 con nombre="Destornillador", precio=5.99, en_venta=true) → `PATCH /productos/1/retirar` (en_venta=false) → `PATCH /productos/1/restaurar` → Código 200, respuesta incluye `en_venta: true`, `id: 1`, `nombre: "Destornillador"`, `precio: 5.99` (datos sin cambios).

**CA-21:** Restaurar producto ya en venta  
Petición: (crear producto id=1) → sin retirar → `PATCH /productos/1/restaurar` → Código 400, mensaje: `{"detail": "El producto ya está en venta"}`.

**CA-22:** Rechazo: categoría ausente  
Petición: `POST /productos` con `{"nombre": "Producto", "precio": 10.0}` → Código 422, `detail` es una lista.

**CA-23:** Rechazo: cuerpo que no es JSON válido  
Petición: `POST /productos` con cabecera `Content-Type: application/json` y cuerpo de texto `{nombre` → Código 422, `detail` es una lista.

**CA-24:** Rechazo: cuerpo JSON que no es un objeto  
Petición: `POST /productos` con cuerpo JSON `[1, 2]` → Código 422, `detail` es una lista (nunca 500).

## Fuera de alcance

- Autenticación y autorización de usuarios.
- Registro de entradas y salidas de mercancía (historial de movimientos).
- Persistencia en base de datos (se usa almacenamiento en memoria).
- API de gestión de categorías (categorías fijas).
- Búsqueda por nombre o filtros avanzados.
- Paginación de resultados.
- Documentación OpenAPI personalizada.

## Dudas abiertas y suposiciones

**D-01:** ¿Los productos retirados deben poder restaurarse a través de un endpoint dedicado?  
_Pregunta al cliente:_ "Confirmamos que existe un endpoint PATCH dedicado `/productos/{id}/restaurar` que cambia `en_venta` de false a true, ¿es correcto?"  
_Suposición:_ Sí. Se implementa un endpoint simétrico a `/retirar` para restaurar productos.

**D-02:** ¿Qué pasa si se intenta restaurar un producto que ya está en venta?  
_Pregunta al cliente:_ "¿Debe devolver error 400 o ignorarse (200 silencioso)?"  
_Suposición:_ Devuelve error 400 con mensaje `"El producto ya está en venta"`. Es más explícito y ayuda al cliente a depurar.

**D-03:** ¿Se puede crear un producto directamente con `en_venta=false`?  
_Suposición:_ No. Todos los productos nuevos comienzan con `en_venta=true`. Solo se pueden crear en ese estado.

**D-04 (resuelta):** `POST /productos` con categoría inválida o ausente.  
_Decisión:_ 422 estándar en todos los casos, igual que `PUT`. Es lo más simple (el modelo `ProductoCrear` tipado con el enum valida solo) y evita un 400 con validación manual. CA-01 pasa de 400 a 422.

**D-05 (resuelta):** cuerpo que no es JSON válido o no es un objeto.  
_Decisión:_ 422 estándar de FastAPI, igual en `POST` y `PUT`. Nunca 500.

**D-06 (resuelta):** almacenamiento.  
_Decisión:_ solo en memoria, como pide el cliente. No existe `app/db/inventario.json`; se eliminó de `AGENTS.md`.

---

## Historial de cambios

| Versión | Fecha      | Cambio                                                                                                                                                                                                                                                                                                                      | CA afectados                                            |
| ------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 1.0     | 2026-11-23 | Versión inicial                                                                                                                                                                                                                                                                                                             | CA-01..CA-21                                            |
| 1.1     | 2026-11-30 | Corregida la redacción de CA-01 (título y contrato 400 con cuerpo exacto); marcado `(suposicion)`. Añadida sección "Errores y mensajes" con textos exactos en español. Nuevos CA-22 (categoría ausente), CA-23 (JSON inválido), CA-24 (JSON no objeto). Nuevas dudas D-04, D-05, D-06. Añadidos versión, estado e historial | CA-01 (modificado), CA-22, CA-23, CA-24 (nuevos)        |
| 1.2     | 2026-11-30 | Resueltas D-04, D-05 y D-06: categoría inválida o ausente pasa a 422 estándar (CA-01 cambia de 400 a 422); eliminado el mensaje `Categoría inválida`; sin persistencia en JSON                                                                                                                                              | CA-01 (modificado), CA-22..CA-24 (ya no son suposición) |

**Fecha:** 2026-11-30  
**Autor:** Arquitecto de Software
