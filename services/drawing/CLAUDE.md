# services/drawing/

The pure-CAD service. Stateless: IR in, artifacts out. Produces DXF (2D), STEP (3D interop), and glTF (3D viewer) from a single OCCT shape.

## Stack

- **Python 3.12+**, **`uv`** for dep management.
- **ezdxf** — 2D DXF writer.
- **build123d** — 3D parametric modeling (OCCT under the hood).
- **OCP** — direct OCCT access when build123d doesn't cover something.
- **grpcio** + **grpcio-tools** for the `DrawingService` from `contracts/proto/cad/v1/drawing.proto`.
- **Pint** for units.
- **Docker from day one** — OCCT install is flaky across platforms; the canonical local dev path is `docker-compose up`.

## Layout

```
services/drawing/
├── pyproject.toml
├── Dockerfile
└── src/drawing/
    ├── api.py              # gRPC DrawingService implementation
    ├── dxf_gen.py          # IR → DXF
    ├── cad3d_gen.py        # IR → OCCT Compound (build123d)
    ├── export.py           # OCCT Compound → STEP and glTF
    ├── custom_part.py      # sandboxed executor for compile_custom_part
    ├── routing/
    │   └── grid.py         # deterministic grid-based Manhattan routing
    └── symbols/            # one module per HVAC component type
        ├── ahu.py
        ├── fan.py
        ├── cooling_coil.py
        ├── heating_coil.py
        ├── vav.py
        ├── damper.py
        ├── filter.py
        ├── diffuser.py
        ├── return_grille.py
        └── thermostat.py
```

## Pipeline

```
IR (proto) ──► cad3d_gen ──► OCCT Compound ──► export.py ──► STEP + glTF
            └► dxf_gen   ──► ezdxf Drawing ──► export ──► DXF
```

Key property: the OCCT compound is built **once** and exports both STEP and glTF — no STEP→glTF round-trip.

## Hard rules

1. **No Claude API calls.** Zero Anthropic SDK usage.
2. **No session state.** Every request carries its IR; produce artifacts and return.
3. **Never hand-write IR types.** Use `gen/python/cad/v1/`.
4. **Single OCCT shape for STEP + glTF.** Tessellate from the in-memory shape.
5. **Component id everywhere.** DXF XDATA on every block insertion; glTF node `name` + `extras`; STEP entity name. The id bridge is the MVP verification target.
6. **Never mutate the input IR.** Treat it as immutable.
7. **Sandbox is not optional.** `compile_custom_part` always enforces resource limits, import whitelist, and tmpdir isolation.

## Commands

```
uv sync
uv run python -m drawing.api         # gRPC server (Docker recommended for deps)
uv run pytest                        # tests (golden IR → artifact hash)
uv run ruff check src tests
uv run mypy src

docker build -t ecs-drawing .
docker run --rm -p 50052:50052 ecs-drawing
```

## Verification

When touching export paths, check artifacts manually: DXF opens cleanly in LibreCAD, STEP opens in FreeCAD, glTF passes `gltf-validator`.

## Dispatching

Deep CAD work goes to the `drawing-service-engineer` subagent (see `.claude/agents/drawing-service-engineer.md`).
