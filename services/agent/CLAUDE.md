# services/agent/

Python service that runs the Claude tool-use loop. Given a user message and a session's current IR, it extends the conversation, dispatches Claude's tool calls, validates them, and returns the updated IR when Claude calls `finalize`.

## Stack

- **Python 3.12+**, **`uv`** for dep management.
- **FastAPI** for health/debug HTTP; **`grpcio` + `grpcio-tools`** for the gRPC `AgentService` from `contracts/proto/cad/v1/agent.proto`.
- **`anthropic`** — Claude SDK. Default model via env `ANTHROPIC_MODEL=claude-opus-4-6`.
- **Pydantic v2** — thin adapters over the generated proto types (not a parallel source of truth).

## Layout

```
services/agent/
├── pyproject.toml
└── src/agent/
    ├── api.py           # gRPC AgentService implementation
    ├── loop.py          # Claude tool-use message loop
    ├── tools.py         # high-level IR tools (add_component, connect, set_spec, finalize)
    ├── sandbox.py       # compile_custom_part executor (subprocess-based)
    ├── ir_adapter.py    # proto ↔ Pydantic helpers
    └── prompts/         # system prompts (text files, versioned)
```

## The two tool paths

1. **High-level IR tools** — default. Typed functions that mutate an in-memory IR, validate every call against the proto schema, return structured errors to Claude when invalid.
2. **`compile_custom_part(name, python_code)`** — the escape hatch. Runs a short build123d/ezdxf snippet in a **sandboxed subprocess** with resource limits, wall-clock timeout, import whitelist, and no filesystem beyond a tmpdir. The resulting OCCT shape is registered as a `custom_part` node in the IR with a stable id.

Both paths mutate the same IR graph. The 2D↔3D bridge is a stable component id that drawing embeds into DXF attributes and glTF node extras.

## Hard rules

1. **Never `import ezdxf` or `import build123d` in this service.** CAD libraries live in drawing only. The custom-part snippet is *forwarded* to the drawing service's sandbox executor via gRPC — we don't run it here. (If we ever reconsider this, it's an explicit decision, not a drift.)
2. **Never hand-write IR types.** Use `gen/python/cad/v1/`; Pydantic classes are thin adapters.
3. **Validate every tool call.** Malformed tool arguments return an error tool-result to Claude, never raise out of the loop.
4. **Bound the sandbox.** CPU time, wall time, memory, output size, import allowlist — all enforced. If a limit isn't specified, set one.
5. **System prompt is static.** Never concatenate user input into the system prompt.

## Commands

```
uv sync
uv run python -m agent.api         # run gRPC server
uv run pytest                      # tests
uv run ruff check src tests
uv run mypy src
```

## Dispatching

Deep Claude-loop or sandbox work goes to the `agent-service-engineer` subagent (see `.claude/agents/agent-service-engineer.md`).
