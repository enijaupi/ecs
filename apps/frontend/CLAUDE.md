# apps/frontend/

Vite + React + TypeScript single-page app. The user's entire window into the system: chat with the agent, watch the 2D schematic update, rotate the 3D model, download CAD files.

## Stack

- **Vite** + **React** + **TypeScript** (`strict: true`).
- **TanStack Router** for type-safe routing.
- **TanStack Query** for server state — never fetch directly inside a component.
- **`connect-es`** for the Connect/HTTP client against the Kotlin backend, generated from `contracts/` by `just buf-gen`.
- **`@google/model-viewer`** as a web component for the 3D pane. Raw Three.js is a migration target only when we need schematic↔3D selection sync.
- **Package manager:** pnpm.

## Layout

```
apps/frontend/
├── src/
│   ├── routes/          # TanStack Router route modules
│   ├── panes/           # ChatPane, SchematicPane, ViewerPane
│   ├── components/      # shared UI components
│   ├── hooks/           # TanStack Query hooks
│   └── lib/             # Connect client, utilities
├── public/
├── index.html
├── package.json
└── vite.config.ts
```

## Hard rules

1. **Frontend only talks to the backend.** Never reach agent or drawing directly.
2. **No hand-written IR types.** Import from the generated TS client; do not re-declare component/connection types.
3. **No `any`, no `as`** except at documented boundaries.
4. **No business logic in components.** Render state, dispatch actions; the server decides.
5. **One CSS approach.** Pick Tailwind or CSS modules early and stay consistent.

## Commands

```
pnpm install
pnpm dev          # Vite dev server
pnpm build        # production build
pnpm test         # vitest
pnpm typecheck    # tsc --noEmit
```

From the repo root: `just dev` brings up the backend stack via docker-compose so the frontend has something to talk to.

## Dispatching

Deep React/3D viewer work goes to the `frontend-engineer` subagent (see `.claude/agents/frontend-engineer.md`).
