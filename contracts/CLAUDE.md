# contracts/

The single source of truth for the IR schema and all inter-service RPCs. Everything under here is consumed by the Kotlin backend, both Python services, and the TypeScript frontend via code generation.

## The rule

**No IR or RPC types exist anywhere outside `proto/cad/v1/`.** Anyone finding themselves hand-writing a Kotlin data class, a Pydantic model, or a TS type that represents IR data is doing it wrong. Edit the proto, run `just buf-gen`, use the generated types.

## Layout

```
contracts/
└── proto/
    ├── buf.yaml             # lint + breaking-change config
    ├── buf.gen.yaml         # codegen targets: kotlin, python, ts
    └── cad/v1/
        ├── ir.proto         # Component, Connection, Port, CustomPart, IR envelope
        ├── agent.proto      # AgentService: StartSession, SendMessage, Finalize
        └── drawing.proto    # DrawingService: GenerateArtifacts, CompileCustomPart
```

`buf.yaml` lives at the proto root (`contracts/proto/`) so imports like `cad/v1/ir.proto` resolve correctly.

Generated output lands under `gen/{kotlin,python,ts}/` (gitignored).

## Commands

Run from the repo root:

```
just buf-gen       # regenerate all three clients
just buf-lint      # lint the proto files
just buf-breaking  # detect breaking changes against main
```

Or directly from `contracts/proto/` (where `buf.yaml` lives):

```
cd contracts/proto
buf lint
buf breaking --against '.git#branch=main'
buf generate
```

## Conventions

- `proto3`, package `cad.v1`.
- snake_case field names; PascalCase messages; SCREAMING_SNAKE_CASE enums with a `_UNSPECIFIED = 0` zero value.
- Never renumber or repurpose an existing field. Deprecated fields get `[deprecated = true]`, they are not removed.
- One message, one responsibility. If a message is growing more than ~10 fields, split it.
- Every new message and service needs a one-line leading comment describing its role.
- Streaming RPCs only when there's a concrete need — MVP is unary.

## When changing IR

1. Edit the relevant `.proto` file.
2. `buf lint` — fix warnings, don't suppress.
3. `buf breaking` — if it fails, you have a decision to make (new optional field vs. v2 package). Do not force-merge.
4. `just buf-gen` from the repo root.
5. Sanity-check consumers compile: backend `./gradlew :backend:build`, agent/drawing `uv run mypy src`, frontend `tsc --noEmit`.

## Dispatching

For any non-trivial edit here, dispatch to the `contracts-keeper` subagent (see `.claude/agents/contracts-keeper.md`). It knows the style rules and runs the checks.
