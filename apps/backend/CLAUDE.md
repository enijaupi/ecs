# apps/backend/

Kotlin + Spring Boot gateway. The only service the frontend talks to; the only service that holds state. Agent and drawing are stateless workers it delegates to.

## Stack

- **Kotlin** (latest stable), **Gradle Kotlin DSL**.
- **Spring Boot 4.0.5** (current stable as of March 2026 — pinned in `build.gradle.kts`, bump deliberately). Spring Boot 4 is built on Spring Framework 7 and requires JDK 17+ (prefer 21 LTS). WebFlux (reactive) unless there's a clear reason to pick MVC.
- **grpc-kotlin** for generated stubs from `contracts/proto/cad/v1/`.
- **Connect protocol** for the frontend-facing endpoints (so the browser can use plain HTTP+JSON).
- **Jackson** for config / error payload JSON (never for IR — IR is proto only).
- **JUnit 5** + **MockK** + **Testcontainers** (when real infra shows up).

## Layout

```
apps/backend/
├── build.gradle.kts
├── settings.gradle.kts
└── src/
    ├── main/kotlin/com/ecs/backend/
    │   ├── api/         # Connect controllers + DTOs for the frontend
    │   ├── app/         # Spring @Service classes (use cases)
    │   ├── domain/      # pure Kotlin — no Spring, no gRPC
    │   └── infra/       # filesystem / gRPC client / config adapters
    └── test/kotlin/com/ecs/backend/
```

## Responsibilities

- Accept Connect requests from the frontend: create session, send message, finalize, fetch artifacts.
- Call `AgentService` over gRPC to let Claude mutate the IR.
- Call `DrawingService` over gRPC to generate artifacts once the IR is finalized.
- Persist sessions under `data/sessions/<id>/`: `ir.json`, `messages.jsonl`, and artifact files.
- Serve artifact files via download endpoints.

## Hard rules

1. **No hand-written IR types.** Generated Kotlin types from `buf generate` only.
2. **No Anthropic SDK.** Backend never calls Claude directly.
3. **No CAD libraries.** No ezdxf/build123d/OCCT dependencies.
4. **Controllers marshal, services decide.** No business logic in controllers.
5. **Everything external goes through an interface.** Filesystem, agent gRPC, drawing gRPC — all behind ports so tests can fake them.
6. **Coroutines on the request path.** No blocking calls.

## Commands

```
./gradlew :backend:bootRun    # run locally
./gradlew :backend:build      # full build + tests
./gradlew :backend:test       # tests only
./gradlew :backend:ktlintFormat
```

## Dispatching

Deep Kotlin/Spring work goes to the `backend-engineer` subagent (see `.claude/agents/backend-engineer.md`).
