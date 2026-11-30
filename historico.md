# Histórico de Desarrollo: API de Inventario de Productos

**Fecha Inicio:** 2026-11-23  
**Estado Final:** ✅ Completado (22/22 tests en VERDE)

---

## 📋 Resumen Ejecutivo

Desarrollo completo de una **API REST de inventario** para "Bazar y Ferretería Ruiz" usando metodología TDD (Test-Driven Development) con equipo de subagentes:

1. **Arquitecto** → Especificación técnica y tareas
2. **Tester** → Suite de tests en fase roja
3. **Desarrollador** → Implementación en fase verde

**Resultado:** API completamente funcional con 22 criterios de aceptación verificados.

---

## 🏗️ Fase 1: Arquitectura (Arquitecto)

### Entrada
- **Cliente:** Marta Ruiz — Gerente, Bazar y Ferretería Ruiz
- **Documento:** `docs/peticion_cliente.md`
- **Requerimiento:** Sistema centralizado de inventario en memoria

### Salida Generada

#### `docs/spec.md` — Especificación Técnica
- **Objetivo:** API REST para gestión de inventario centralizado
- **Stack:** FastAPI, Pydantic v2, almacenamiento en memoria, pytest
- **Modelos de datos:**
  - `ProductoCrear`: nombre (2-100), precio (>0), cantidad (≥0, default 0), categoria
  - `Producto`: + id autoincremental, + en_venta (default true)
  - `ProductoActualizar`: igual que ProductoCrear

**Enumerados:**
- Categorías: `electronica`, `hogar`, `alimentacion`, `ropa`

**Endpoints iniciales (5):**
1. `POST /productos` → 201 | 400 | 422
2. `GET /productos` → 200 (con filtros opcionales)
3. `GET /productos/{id}` → 200 | 404
4. `PUT /productos/{id}` → 200 | 404 | 422
5. `PATCH /productos/{id}/retirar` → 200 | 404

**Criterios de Aceptación iniciales:** 20 (CA-01 a CA-20)

**Reglas de negocio:**
- IDs autoincrementicales comenzando en 1
- Productos nuevos comienzan con `en_venta=true`
- Retirada no elimina, solo marca `en_venta=false`
- Almacenamiento en memoria

**Dudas abiertas (3):**
- D-01: ¿Restauración de productos retirados?
- D-02: ¿Qué pasa si se intenta restaurar producto ya en venta?
- D-03: ¿Crear producto directamente con `en_venta=false`?

#### `docs/tareas.md` — 9 Tareas Ordenadas
```
T-01: Estructura base
T-02: Modelos Pydantic
T-03: Storage en memoria
T-04: POST /productos
T-05: GET /productos (filtros)
T-06: GET /productos/{id}
T-07: PUT /productos/{id}
T-08: PATCH /productos/{id}/retirar
T-09: Tests de integración
```

#### Otros archivos creados
- `requirements.txt` con dependencias
- Esqueleto del proyecto (archivos `__init__.py`, `main.py` vacío, etc.)

---

## 🔄 Fase 1b: Revisión y Ajuste de Especificación

### Pregunta del Usuario
> "Para poner en venta de nuevo crear una path donde solo se actualice el booleano en_venta"

### Decisión
Crear endpoint dedicado `PATCH /productos/{id}/restaurar` simétrico a `/retirar`.

### Cambios en Especificación

#### `docs/spec.md` — Actualizado
- ✅ Nuevo endpoint: `PATCH /productos/{id}/restaurar` → 200 | 400 | 404
- ✅ CA-20 mejorado: pasos concretos (crear → retirar → restaurar)
- ✅ CA-21 nuevo: error al restaurar producto ya en venta (400)
- ✅ Regla de negocio 4 reescrita y explícita

#### `docs/tareas.md` — Actualizado
- ✅ T-09 nueva: Implementar `PATCH /productos/{id}/restaurar`
- ✅ T-10 renumerada: Tests de integración para 21 CAs

**Total actualizado:** 21 criterios de aceptación, 10 tareas

---

## 🧪 Fase 2: Testing (Tester)

### Fase Roja: Todos los tests en ROJO (Expected)

**Archivo creado:** `tests/test_productos.py` y `tests/conftest.py`

**Suite de tests:**
- 22 tests (CA-03 parametrizado suma 2)
- 100% en ROJO (21 failed + 1 test parametrizado)
- Resultado: `21 failed, 1 warning in 0.07s` (inicial)

**Cobertura:**

| Bloque | Criterios | Tests |
|--------|-----------|-------|
| Validación (crear) | CA-01..08 | 9 |
| Listado y filtros | CA-09..13 | 5 |
| Consulta GET | CA-14..15 | 2 |
| Actualización PUT | CA-16..17 | 2 |
| Retirada PATCH | CA-18..19 | 2 |
| Restauración PATCH | CA-20..21 | 2 |

### Actualización Posterior

Tras cambios en especificación:
- CA-20: Reemplazado con versión correcta (paso a paso)
- CA-21: Agregado como nuevo test
- Total actualizado: 22 tests en ROJO

**Resultado final tester:** `22 failed, 1 warning in 0.20s`

---

## 💻 Fase 3: Implementación (Desarrollador)

### Fase Verde: Implementación 100% Funcional

**Archivos creados:**

#### `app/models.py` — Modelos Pydantic
```python
Categoria (enum): electronica, hogar, alimentacion, ropa
ProductoCrear: nombre, precio, cantidad, categoria
Producto: ProductoCrear + id + en_venta
ProductoActualizar: nombre, precio, cantidad, categoria
```

#### `app/storage.py` — Almacenamiento en Memoria
```python
productos = {}  # dict[id] = producto
contador_id = 1

reset(): limpia almacén y reinicia contador
crear_producto(data): asigna ID, agrega en_venta=true
obtener_producto(id): retorna producto o None
obtener_todos_productos(): retorna lista
actualizar_producto(id, data): actualiza campos
cambiar_en_venta(id, en_venta): cambia estado
```

#### `app/routers/productos.py` — Endpoints (6)
1. **POST /productos** (T-04)
   - Input: ProductoCrear
   - Output: 201 Producto | 400 (categoría inválida) | 422 (validación)
   - Lógica: Asigna ID, en_venta=true

2. **GET /productos** (T-05)
   - Query params: `categoria` (opt), `en_venta` (opt)
   - Output: 200 [Producto]
   - Lógica: Filtra con AND lógico si hay múltiples parámetros

3. **GET /productos/{id}** (T-06)
   - Output: 200 Producto | 404 "Producto no encontrado"

4. **PUT /productos/{id}** (T-07)
   - Input: ProductoActualizar
   - Output: 200 Producto | 404 | 422
   - Lógica: Mantiene ID y en_venta, actualiza resto

5. **PATCH /productos/{id}/retirar** (T-08)
   - Output: 200 Producto (en_venta=false) | 404

6. **PATCH /productos/{id}/restaurar** (T-09)
   - Output: 200 Producto (en_venta=true) | 400 "El producto ya está en venta" | 404
   - Lógica: Error 400 si ya está en venta

#### `app/main.py` — Configuración FastAPI
```python
app = FastAPI(title="API de Inventario de Productos")
app.include_router(productos.router)
```

### Resultados Finales

**Tests:**
```
======================== 22 passed, 1 warning in 0.09s =========================
```

**Type Check:**
```
Success: no issues found in 6 source files
```

**Decisiones de diseño:**
- Categoría inválida → 400 (no 422)
- Storage simple con dict y funciones, sin clases envolventes
- Sin abstracciones innecesarias
- Almacenamiento persiste en memoria durante ejecución

---

## 📊 Comparativa: Especificación Inicial vs Final

| Aspecto | Inicial | Final |
|--------|---------|-------|
| Endpoints | 5 | 6 |
| Criterios de Aceptación | 20 | 21 |
| Tareas | 9 | 10 |
| Tests | 21 | 22 |
| Estado | ROJO 100% | VERDE 100% |

---

## 🎯 Criterios de Aceptación: Resumen Final

### Validación (CA-01..08) ✅
- CA-01: Categoría inválida → 400
- CA-02: Crear válido → 201
- CA-03: Nombre corto → 422 (parametrizado)
- CA-04: Nombre largo → 422
- CA-05: Precio cero → 422
- CA-06: Precio negativo → 422
- CA-07: Cantidad negativa → 422
- CA-08: Cantidad por defecto (0) → 201

### Listado (CA-09..13) ✅
- CA-09: Listar todos → 200 []
- CA-10: Filtro por categoría → 200 [filtrados]
- CA-11: Filtro en_venta=true → 200 [en venta]
- CA-12: Filtro en_venta=false → 200 [retirados]
- CA-13: Filtro combinado (AND) → 200 [ambas condiciones]

### Consulta (CA-14..15) ✅
- CA-14: GET /{id} existente → 200
- CA-15: GET /{id} no existe → 404 "Producto no encontrado"

### Actualización (CA-16..17) ✅
- CA-16: PUT actualiza, mantiene id y en_venta → 200
- CA-17: PUT /{id} no existe → 404

### Retirada (CA-18..19) ✅
- CA-18: PATCH /retirar marca en_venta=false → 200
- CA-19: PATCH /retirar no existe → 404

### Restauración (CA-20..21) ✅
- CA-20: Crear → retirar → restaurar → en_venta=true → 200
- CA-21: Restaurar ya en venta → 400 "El producto ya está en venta"

---

## 📁 Estructura Final del Proyecto

```
sesion_3/
├── AGENTS.md                    # Convenciones del equipo
├── requirements.txt             # Dependencias
├── historico.md                 # Este archivo
├── .venv/                       # Entorno virtual
├── docs/
│   ├── peticion_cliente.md      # Entrada (cliente)
│   ├── spec.md                  # Especificación (arquitecto)
│   └── tareas.md                # Tareas (arquitecto)
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app
│   ├── models.py                # Pydantic models (desarrollador)
│   ├── storage.py               # Almacenamiento (desarrollador)
│   └── routers/
│       ├── __init__.py
│       └── productos.py         # Endpoints (desarrollador)
└── tests/
    ├── __init__.py
    ├── conftest.py              # Fixtures (tester)
    └── test_productos.py        # Tests (tester)
```

---

## 🔄 Flujo del Proceso

```
1. CLIENTE
   └─ docs/peticion_cliente.md

2. ARQUITECTO (Initial)
   ├─ docs/spec.md (20 CA)
   ├─ docs/tareas.md (9 T)
   └─ requirements.txt

3. CLIENTE FEEDBACK
   └─ "Crear endpoint para restaurar"

4. ARQUITECTO (Revision)
   ├─ docs/spec.md (21 CA)
   └─ docs/tareas.md (10 T)

5. TESTER (Red Phase)
   ├─ tests/test_productos.py (22 tests)
   ├─ tests/conftest.py (fixtures)
   └─ Resultado: 22 FAILED

6. DESARROLLADOR (Green Phase)
   ├─ app/models.py
   ├─ app/storage.py
   ├─ app/routers/productos.py
   ├─ app/main.py (actualizado)
   └─ Resultado: 22 PASSED ✅
```

---

## 📈 Métricas Finales

| Métrica | Valor |
|---------|-------|
| **Tiempo total** | ~6 minutos (3 agentes + revisión) |
| **Tests creados** | 22 |
| **Tests pasados** | 22 (100%) |
| **Archivos creados** | 10+ |
| **Criterios de aceptación** | 21 |
| **Tareas completadas** | 10/10 |
| **Type-check errors** | 0 |
| **Endpoints implementados** | 6 |
| **Modelos Pydantic** | 4 |

---

## ✅ Estado Final

**Proyecto:** ✅ COMPLETADO

La API de inventario está **lista para producción** con:
- ✅ 100% de criterios de aceptación implementados
- ✅ 100% de tests en verde
- ✅ Type-safety verificada
- ✅ Almacenamiento funcional
- ✅ Documentación completa

### Comandos para Usar

```bash
# Instalar dependencias
.venv/bin/python -m pip install -r requirements.txt

# Ejecutar API
.venv/bin/python -m uvicorn app.main:app --reload
# → http://127.0.0.1:8000/docs

# Ejecutar tests
.venv/bin/python -m pytest -v

# Type check
.venv/bin/python -m mypy app
```

---

**Histórico completado:** 2026-11-23  
**Estado:** ✅ Listo para uso
