# ECS — HVAC CAD Agent

An agent that turns natural-language HVAC descriptions into a correlated 2D schematic and 3D model, viewable live in the browser and downloadable as DXF/STEP.

## Architecture at a glance

Four services in a plain polyglot monorepo:

```
┌──────────┐    ┌────────────┐    ┌────────────┐    ┌────────────┐
│ frontend │───►│  backend   │───►│   agent    │───►│  drawing   │
│  React   │    │   Kotlin   │    │   Python   │    │   Python   │
└──────────┘    └────────────┘    └────────────┘    └────────────┘
  Vite+TS,       Spring Boot,       Anthropic         ezdxf,
  TanStack       gateway, auth,     SDK tool-use      build123d,
  Router,        sessions, IR       loop, IR          OCCT, STEP+
  3D viewer      persistence        mutation          glTF export
```

- **apps/frontend** — Vite + React + TypeScript + TanStack Router + TanStack Query + `connect-es` + `@google/model-viewer` for 3D.
- **apps/backend** — Kotlin + Spring Boot + `grpc-kotlin`. The gateway. Owns sessions, auth, IR persistence, request routing.
- **services/agent** — Python + FastAPI + Anthropic SDK. Runs the Claude tool-use loop, mutates the IR, owns the sandboxed `compile_custom_part` escape hatch.
- **services/drawing** — Python + FastAPI + `ezdxf` + `build123d` + OCCT. Pure CAD: turns a finalized IR into DXF, STEP, and glTF.

## The contract-first rule (non-negotiable)

**The IR and every RPC are defined once, in `contracts/proto/cad/v1/*.proto`.** Never hand-write IR types in any language. Any change to the IR or an RPC is a proto change followed by `just buf-gen` to regenerate Kotlin, Python, and TypeScript clients.

If you find yourself editing a Kotlin data class, a Pydantic model, or a TS type that represents IR — stop. Edit the proto instead. Then regenerate.

Buf's breaking-change detection runs in CI; schema drift across the four services is the top risk and this rule is how we prevent it.

## Why this split, briefly

- Drawing *must* be Python — the entire open-source CAD ecosystem (ezdxf, build123d, pythonocc-core) is Python-first, and OCCT underneath is already native C++.
- Agent is *also* Python so it can share the Claude tool-use loop's natural ergonomics and reuse the generated Python IR types with the drawing service.
- Agent and drawing are *separate* services because agent is I/O-bound on LLM latency and drawing is CPU-bound on OCCT tessellation — opposite scaling profiles.
- Backend is Kotlin because stateful gateway work (sessions, auth, routing) wants a strongly-typed long-lived service, and the Anthropic Java SDK gives us JVM interop if we ever need it.
- Frontend is plain Vite/React because Next.js SSR buys nothing for a single-page tool UI.

## Agent interaction model

The agent service exposes **two kinds** of tools to Claude:

1. **High-level IR tools** (the default path) — `add_component`, `connect`, `set_spec`, `finalize`. Claude thinks in HVAC terms; each tool validates against the proto schema; errors flow back to the model's next turn. Covers standard HVAC systems with fast, deterministic, verified output.

2. **Sandboxed code execution** (the escape hatch) — `compile_custom_part(name, python_code)`. For novel geometry the IR doesn't anticipate. Claude writes a short build123d/ezdxf snippet, which runs in a sandboxed Python subprocess with resource limits and an import whitelist. The resulting OCCT shape is registered as a `custom_part` node in the IR with a stable id.

Both paths mutate the same IR graph. The 2D↔3D bridge is a stable component `id` embedded as DXF attributes and as glTF node `extras`.

## Repo layout

```
ecs/
├── .claude/
│   └── agents/              # subagents dispatched by the main session (Agent tool)
├── CLAUDE.md                # this file
├── apps/
│   ├── frontend/            # React UI
│   └── backend/             # Kotlin gateway
├── services/
│   ├── agent/               # Claude tool-use loop
│   └── drawing/             # ezdxf + build123d CAD generation
├── contracts/
│   └── proto/               # buf.yaml lives here (proto root)
│       ├── buf.yaml
│       ├── buf.gen.yaml
│       └── cad/v1/          # single source of truth
│           ├── ir.proto
│           ├── agent.proto
│           └── drawing.proto
├── data/sessions/           # per-session IR + artifact cache (gitignored)
├── justfile
└── docker-compose.yml
```

## Context loading

Claude Code auto-loads `CLAUDE.md` walking up from the current working directory. That means:
- Editing in `services/drawing/` surfaces this file **plus** `services/drawing/CLAUDE.md`.
- Editing in `contracts/` surfaces this file **plus** `contracts/CLAUDE.md`.

Per-service `CLAUDE.md` files capture conventions specific to that service (dependencies, patterns, how to run/test). Check them before writing code in a service.

## Delegating to subagents

`.claude/agents/` holds specialist subagents you can dispatch to via the Agent tool for focused deep work:

| Subagent | Use when |
|---|---|
| `contracts-keeper` | Any change under `contracts/`. Runs buf lint/breaking checks. Every schema change flows through here. |
| `backend-engineer` | Kotlin/Spring work in `apps/backend/` — sessions, auth, gateway routing, IR persistence. |
| `frontend-engineer` | React/TanStack work in `apps/frontend/` — UI, 3D viewer, 2D preview. |
| `agent-service-engineer` | Python work in `services/agent/` — Claude tool-use loop, IR mutation, sandbox. |
| `drawing-service-engineer` | Python work in `services/drawing/` — ezdxf/build123d/OCCT, STEP/glTF export, 3D routing. |

Use them for work bounded to a single service. For cross-service changes (e.g. adding a new component type end-to-end), sequence: `contracts-keeper` → the affected service agents.

## Local dev commands (justfile)

```
just dev          # docker-compose up --build — all four services
just buf-gen      # regenerate Kotlin, Python, TS clients from proto/
just buf-lint     # buf lint
just buf-breaking # buf breaking against main
just test         # run all test suites
just fmt          # format all code
```

## Service boundaries (what must NOT cross)

- **Frontend** never talks directly to agent or drawing. Only the backend.
- **Backend** owns all state. Agent and drawing are stateless workers.
- **Drawing** never calls Claude. Pure IR → artifacts.
- **Agent** never touches CAD libraries directly. For custom parts it hands a snippet to the drawing service's sandbox executor; build123d/ezdxf imports live in drawing only.
- **IR types** are never hand-written. They come from `just buf-gen`.

## The MVP goal

Thin slice end-to-end: "one AHU, 20ft of 10in round duct, one diffuser" →
1. Agent turns it into a valid IR via tool-use.
2. Backend persists the session and asks drawing to generate.
3. Drawing produces DXF + STEP + glTF from a single OCCT shape.
4. Frontend renders the 3D model via model-viewer and a 2D SVG preview.
5. Same component `id` is present in the DXF attribute, glTF extras, and IR JSON.

Fidelity (bigger symbol library, better routing, more component types, tighter sandbox) is all incremental once the thin slice works.
