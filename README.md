# python-rest-api

API REST de inventario de productos con FastAPI, construida como ejercicio de aprendizaje con
**SDD (Spec-Driven Development)** y un equipo de subagentes de Claude Code. Es una prueba de
concepto: almacenamiento en memoria, sin autenticación ni persistencia.

## Endpoints

| Método | Ruta                          | Descripción                                  |
| ------ | ----------------------------- | -------------------------------------------- |
| POST   | `/productos`                  | Crear producto (siempre entra `en_venta`)    |
| GET    | `/productos`                  | Listar; filtros `categoria` y `en_venta`     |
| GET    | `/productos/{id}`             | Consultar uno                                |
| PUT    | `/productos/{id}`             | Actualizar datos                             |
| PATCH  | `/productos/{id}/retirar`     | Retirar de la venta (no se borra)            |
| PATCH  | `/productos/{id}/restaurar`   | Volver a poner a la venta                    |

Categorías: `electronica`, `hogar`, `alimentacion`, `ropa`. Los errores de validación devuelven
el 422 estándar de FastAPI. Ejemplos de peticiones en [curl/productos.sh](curl/productos.sh).

## Puesta en marcha

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
.venv/bin/python -m pytest -v
.venv/bin/python -m mypy app
```

## Flujo SDD y agentes

```text
arquitecto -> tester -> desarrollador -> qa-tester -> /refactor
```

Cada paso lo valida un humano antes de avanzar. La spec ([docs/spec.md](docs/spec.md)) es la única
fuente de verdad: los cambios entran por la spec, luego los tests y al final el código.

| Agente | Qué hace | Escribe en |
| ------ | -------- | ---------- |
| arquitecto | Lee `docs/peticion_cliente.md` y genera `spec.md`, `tareas.md`, `requirements.txt` y el esqueleto vacío | `docs/`, `requirements.txt` |
| tester | Escribe los tests con pytest y comprueba que todos fallan (fase roja) | `tests/` |
| desarrollador | Implementa lo mínimo para que pasen el 100 % de los tests, con tipado mínimo | `app/` |
| qa-tester | Auditoría de solo lectura (spec ↔ código, mypy, estilo); informe OK / KO / WARNING | nada |
| refactorizador | Tipado completo, `Annotated`, `response_model` y docstrings sin cambiar el comportamiento (`/refactor`) | `app/` |

Las skills `spec-template` (plantilla de spec y criterios de aceptación) y `arquitectura-skill`
(esqueleto vacío) apoyan al arquitecto. Toda la configuración está en [AGENTS.md](AGENTS.md),
[CLAUDE.md](CLAUDE.md) y [.claude/](.claude/).

## Lecciones aprendidas

- **La spec manda.** Los criterios de aceptación `CA-xx` con IDs estables unen spec, tareas y
  tests. Cuando un requisito cambió, se cambió primero la spec.
- **Ambigüedad: anotar, no inventar.** Un subagente no puede preguntar, así que registra la duda
  con la suposición más simple y la marca `(suposicion)`. Después decide el humano.
- **Cada agente tiene su zona de escritura.** El tester no toca `app/`, el desarrollador no toca
  `tests/` ni `docs/`. Si un test o la spec parecen mal, el agente para y lo explica; nunca "arregla"
  el test para que pase.
- **La fase roja debe fallar por una aserción**, no por un `ImportError`. Por eso existe un esqueleto
  vacío importable y un `storage.reset()` para aislar los tests.
- **Las reglas de estilo dependen de la fase.** El desarrollador escribe código "desnudo" a
  propósito y el refactorizador lo completa. El QA tiene que saber en qué fase está o marcará como
  error código que es correcto.
- **Refactor no es cambiar comportamiento.** Si un cambio (por ejemplo `response_model`) rompe un
  test o altera una respuesta, no se aplica: se devuelve como propuesta fuera de alcance y se
  resuelve por el flujo normal.
- **El QA independiente encuentra lo que el resto da por bueno.** Detectó un `except:` desnudo y
  una lectura manual del JSON que la spec no pedía; también contradicciones entre `AGENTS.md` y la
  spec (JSON frente a memoria).
- **Coherencia de la configuración.** Había referencias a secciones y agentes inexistentes (un
  comando que delegaba en un agente que no existía). Conviene revisar `AGENTS.md`, agentes, comandos
  y skills como un conjunto.
- **Entorno reproducible.** Cada orden de un agente corre en una shell nueva: se usa siempre
  `.venv/bin/python` por ruta, nunca `pip` o `python` globales.
- **Lo más simple en una prueba de concepto.** Un modelo Pydantic como body da validación y 422
  gratis, frente a parsear el JSON a mano.
