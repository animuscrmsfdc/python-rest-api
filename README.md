# python-rest-api

Product inventory REST API built with FastAPI, as a learning exercise in **SDD (Spec-Driven
Development)** with a team of Claude Code subagents. It is a proof of concept: in-memory storage,
no authentication, no persistence.

## Endpoints

| Method | Route                         | Description                                  |
| ------ | ----------------------------- | -------------------------------------------- |
| POST   | `/productos`                  | Create a product (always starts `en_venta`)  |
| GET    | `/productos`                  | List; filters `categoria` and `en_venta`     |
| GET    | `/productos/{id}`             | Get one                                      |
| PUT    | `/productos/{id}`             | Update data                                  |
| PATCH  | `/productos/{id}/retirar`     | Take off sale (never deleted)                |
| PATCH  | `/productos/{id}/restaurar`   | Put back on sale                             |

Categories: `electronica`, `hogar`, `alimentacion`, `ropa`. Validation errors return the standard
FastAPI 422. Example requests are in [curl/productos.sh](curl/productos.sh).

## Getting started

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
.venv/bin/python -m pytest -v
.venv/bin/python -m mypy app
```

## SDD workflow and agents

```text
arquitecto -> tester -> desarrollador -> qa-tester -> /refactor
```

A human validates each step before moving on. The spec ([docs/spec.md](docs/spec.md)) is the single
source of truth: changes enter through the spec, then the tests, and last the code.

| Agent | What it does | Writes to |
| ----- | ------------ | --------- |
| arquitecto (architect) | Reads `docs/peticion_cliente.md` and produces `spec.md`, `tareas.md`, `requirements.txt` and the empty skeleton | `docs/`, `requirements.txt` |
| tester | Writes the pytest tests and checks that all of them fail (red phase) | `tests/` |
| desarrollador (developer) | Implements the minimum needed for 100 % of the tests to pass, with minimal typing | `app/` |
| qa-tester | Read-only audit (spec vs code, mypy, style); OK / KO / WARNING report | nothing |
| refactorizador (refactorer) | Full typing, `Annotated`, `response_model` and docstrings without changing behavior (`/refactor`) | `app/` |

The `spec-template` skill (spec template and acceptance criteria) and `arquitectura-skill` (empty
skeleton) support the architect. All configuration lives in [AGENTS.md](AGENTS.md),
[CLAUDE.md](CLAUDE.md) and [.claude/](.claude/).

## Lessons learned

- **The spec rules.** Acceptance criteria `CA-xx` with stable IDs link spec, tasks and tests. When a
  requirement changed, the spec was changed first.
- **Ambiguity: record it, don't invent.** A subagent cannot ask questions, so it records the doubt
  with the simplest assumption and marks it `(suposicion)`. The human decides afterwards.
- **Each agent has its own write zone.** The tester never touches `app/`, the developer never
  touches `tests/` or `docs/`. If a test or the spec looks wrong, the agent stops and explains it;
  it never "fixes" a test to make it pass.
- **The red phase must fail on an assertion**, not on an `ImportError`. That is why there is an
  importable empty skeleton and a `storage.reset()` to isolate the tests.
- **Style rules depend on the phase.** The developer writes deliberately "bare" code and the
  refactorer completes it. QA has to know which phase it is in, or it will flag correct code as an
  error.
- **Refactoring is not changing behavior.** If a change (for example `response_model`) breaks a
  test or alters a response, it is not applied: it is returned as an out-of-scope proposal and
  resolved through the normal flow.
- **An independent QA finds what the rest takes for granted.** It caught a bare `except:` and a
  manual JSON read that the spec never asked for, plus contradictions between `AGENTS.md` and the
  spec (JSON file vs memory).
- **Keep the configuration coherent.** There were references to sections and agents that did not
  exist (a command delegating to an agent that was missing). Review `AGENTS.md`, agents, commands
  and skills as a whole.
- **Reproducible environment.** Every agent shell command runs in a fresh shell: always use
  `.venv/bin/python` by path, never a global `pip` or `python`.
- **Keep it simplest in a proof of concept.** A Pydantic model as the request body gives validation
  and the 422 for free, compared with parsing the JSON by hand.
