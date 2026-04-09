# ECS — HVAC CAD Agent
# Common commands for the polyglot monorepo.
# Run `just` (no args) to see this list.

set shell := ["bash", "-uc"]

default:
    @just --list

# ---------------------------------------------------------------------------
# Dev stack
# ---------------------------------------------------------------------------

# Bring up all four services via docker-compose.
dev:
    docker-compose up --build

# Bring the stack down, removing containers and volumes.
dev-down:
    docker-compose down -v

# Tail logs for a specific service (frontend, backend, agent, drawing).
logs SERVICE:
    docker-compose logs -f {{SERVICE}}

# ---------------------------------------------------------------------------
# Contracts (Buf + proto)
# ---------------------------------------------------------------------------

# Regenerate Kotlin, Python, and TypeScript clients from the proto files.
buf-gen:
    cd contracts/proto && buf generate

# Lint the proto files.
buf-lint:
    cd contracts/proto && buf lint

# Detect breaking changes against the main branch.
buf-breaking:
    cd contracts/proto && buf breaking --against '../../.git#branch=main'

# Format proto files in place.
buf-fmt:
    cd contracts/proto && buf format -w

# ---------------------------------------------------------------------------
# Per-service commands
# ---------------------------------------------------------------------------

# Frontend (Vite + React + TS)
fe-install:
    cd apps/frontend && pnpm install

fe-dev:
    cd apps/frontend && pnpm dev

fe-build:
    cd apps/frontend && pnpm build

fe-test:
    cd apps/frontend && pnpm test

fe-typecheck:
    cd apps/frontend && pnpm typecheck

# Backend (Kotlin + Spring Boot)
be-build:
    cd apps/backend && ./gradlew build

be-run:
    cd apps/backend && ./gradlew bootRun

be-test:
    cd apps/backend && ./gradlew test

be-fmt:
    cd apps/backend && ./gradlew ktlintFormat

# Agent service (Python)
agent-install:
    cd services/agent && uv sync

agent-run:
    cd services/agent && uv run python -m agent.api

agent-test:
    cd services/agent && uv run pytest

agent-lint:
    cd services/agent && uv run ruff check src tests && uv run mypy src

# Drawing service (Python)
drawing-install:
    cd services/drawing && uv sync

drawing-run:
    cd services/drawing && uv run python -m drawing.api

drawing-test:
    cd services/drawing && uv run pytest

drawing-lint:
    cd services/drawing && uv run ruff check src tests && uv run mypy src

# ---------------------------------------------------------------------------
# Aggregate commands
# ---------------------------------------------------------------------------

# Run all test suites.
test: fe-test be-test agent-test drawing-test

# Format everything.
fmt: buf-fmt be-fmt
    cd apps/frontend && pnpm prettier --write .
    cd services/agent && uv run ruff format src tests
    cd services/drawing && uv run ruff format src tests

# Static checks across the repo.
lint: buf-lint fe-typecheck agent-lint drawing-lint

# Full build + test pass (what CI runs).
ci: buf-lint buf-breaking lint test
