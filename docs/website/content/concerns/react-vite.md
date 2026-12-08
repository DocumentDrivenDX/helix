---
title: "React + Vite (single-page app)"
slug: react-vite
generated: true
aliases:
  - /reference/glossary/concerns/react-vite
---

**Category:** Tech Stack · **Areas:** ui

## Description

## Category
tech-stack

## Areas
ui

## Slot
frontend-framework

## Boundary

Owns a **client-rendered React SPA built with Vite + TypeScript outputting static files served by a backend** (platform-neutral).

- **`react-nextjs`**: exclusive sibling/default (SSR, RSC, route handlers); set `react-vite` via `concerns.local.yml` when SSR is unneeded.
- **Neighbors**: `frontend-architecture` (state/fetching), `api-style` (wire), `e2e-playwright` (e2e), `ux-interaction-patterns` + component owner (`ux-radix`/`packaged-design-system`) + `a11y-wcag-aa` + optional `databricks-appkit-ui`.
- **Hosting & toolchain**: backend/`deploy-target` serve static files, `index.html` fallback, and `/api/*` (`databricks-apps` builds via root `package.json`). Under `typescript-bun`, Bun/Biome/`bun:test` govern toolchain; npm/pnpm, ESLint, Vitest otherwise.

## Components

- **Core**: React 19 (function components/hooks), Vite + `@vitejs/plugin-react`, TS `strict` + `tsc --noEmit` (Vite strips types without checking).
- **Libs**: React Router client-side (declarative/data, never framework mode), TanStack Query (`/api/*`), Tailwind 4 (`@tailwindcss/vite`), react-hook-form + Zod.
- **Quality**: ESLint + `eslint-plugin-react-hooks` (or Biome); Vitest + Testing Library + jsdom + MSW (or `bun:test`); e2e per `e2e-playwright`.
- **Layout**: `frontend/` (`index.html`, `vite.config.ts`, `tsconfig.json`, `src/{main.tsx,routes/,components/,hooks/,lib/}`) + lockfile beside `package.json` (root if host builds there).

## Constraints

- **CSR only**: no SSR/RSC/meta-frameworks (Next.js, Remix, React Router framework mode, Astro); single `index.html`, `createBrowserRouter` (no hash routing), backend `index.html` fallback.
- **Single origin**: relative `/api/...` (no hardcoded host/prod CORS); dev uses Vite `server.proxy` for `/api`; `build.outDir` → backend static dir (`../backend/static`), `emptyOutDir: true`; never commit build output.
- **Client env**: `VITE_*` only via `import.meta.env`; never widen `envPrefix` or put secrets in `VITE_*`; runtime config via `/api/*`.
- **TS & React strict**: `strict: true`, `noUncheckedIndexedAccess: true`, no `any` in props/hook returns; gate on `tsc --noEmit`; no class components or `React.FC`.
- **Bundle budget**: route-level `React.lazy` + `import()`; TD sets initial-load JS budget (HELIX default 250 KB gzipped, not a Vite/platform limit) enforced in CI.
- **Component tests**: Vitest/`bun:test` + Testing Library by role/label (no test IDs/classes); mock fetch with MSW, never TanStack Query.

## Drift Signals (anti-patterns to reject in review)

- `next`, `@remix-run/*`, `@react-router/dev`; `HashRouter`; committed `dist/`/`static/`
- `process.env.X` in client code, secrets in `VITE_*`, hardcoded API host, CORS for own backend
- Missing `tsc --noEmit` gate; `class extends React.Component` or `React.FC`
- Jest, Enzyme, snapshot-only tests, Cypress/Selenium (`e2e-playwright`)
- Eager bundle over budget without `React.lazy`; re-prescribing shadcn/ui or Radix (`ux-radix`)

## When to use

Static React SPA behind a separate backend (Python, Go, JVM, Node) or static host with no SSR/SEO/first-paint need; set `frontend-framework: react-vite` under `defaults:` in `docs/helix/01-frame/concerns.local.yml`. Compose with backend `language-runtime`, UX/a11y, `frontend-architecture`, `e2e-playwright` (+ `databricks-apps` / `databricks-appkit-ui` on Databricks).

Do **not** select for SSR/RSC/SEO dynamic pages (`react-nextjs`) or content/docs sites (`hugo-hextra`).

## Artifact Impact

- TD: Vite layout, `/api` dev proxy, `build.outDir`, `VITE_` env rule, initial-load bundle budget
- IMPLEMENTATION_PLAN: scaffold, static-dir wiring, `tsc --noEmit` & bundle-budget gates
- DESIGN_SYSTEM: Tailwind 4 tokens (component conventions with owner)
- TEST_PLAN: Vitest/`bun:test` + Testing Library; e2e per `e2e-playwright`

## Component ownership and package integration

Framework choice does not pick a component library: apply `ux-interaction-patterns` + chosen owner (`ux-radix` refs are non-binding). With `packaged-design-system`, use its components/tokens and record Tailwind overrides. With `typescript-bun`, run supplied checks alongside the linter or define project checks. Installed-version docs govern integration.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)

- Confirm no page needs server rendering for SEO or first-paint data; if one does, the slot filler is `react-nextjs`, not this concern.
- Name the backend that serves the build and confirm it can serve a static directory with an `index.html` fallback on the same origin as its `/api/*` routes.
- Set `build.outDir` to the backend's static directory with `emptyOutDir: true`; the backend owns serving it.
- Configure `server.proxy` to forward `/api` to the backend's local port; all API calls use relative `/api/...` URLs.
- State the initial-load JavaScript budget if the HELIX default (250 KB gzipped) does not fit the product.
- User stories involving UI must specify which routes or components are affected.
- Acceptance criteria for UI features must include browser e2e coverage per `e2e-playwright`.

## Design

- Keep the SPA in a `frontend/` directory with `vite.config.ts`, `tsconfig.json`, `index.html`, and `src/`; its `package.json` sits where the host's build installs from (`frontend/`, or the repo root).
- Define routes with React Router's `createBrowserRouter` as a client-side library; lazy-load each route module.
- Fetch server state with TanStack Query; keep client-only UI state in components (patterns per `frontend-architecture`).
- Validate forms with react-hook-form and Zod; mirror, never replace, the backend's validation.
- Reference design tokens through Tailwind 4 theme variables; UI behavior comes from `ux-interaction-patterns`; the selected component owner supplies primitives (Radix/shadcn, AppKit, or packaged-design-system).
- Backend configuration follows its `language-runtime` concern's central-config rule; the SPA never reads it directly.
- Expose to the client only `VITE_`-prefixed variables that are safe to publish; serve runtime configuration from an `/api/*` route.

## Implementation

- Write function components with typed props (`type Props = { ... }`); no class components, no `React.FC`.
- Component files are `ComponentName.tsx` in PascalCase; hooks use the `use` prefix, one per file in `hooks/`.
- Read client configuration only from `import.meta.env.VITE_*`; never reference `process.env` in client code.
- Wrap each lazy route in a Suspense boundary and an error boundary, so every route renders loading and error states.
- Keep `tsconfig.json` at `strict: true` with `noUncheckedIndexedAccess: true`; no `any` in props or hook return types.
- Commit the package manager's lockfile; never commit the build output.
- Use a `cn()` helper for conditional Tailwind classes; no inline styles.

## Testing / Verification

- Component and hook tests use Vitest + Testing Library in jsdom (`bun:test` under `typescript-bun`), querying by role, label, and text.
- Mock the network at the fetch boundary with MSW; do not mock TanStack Query or the router.
- Test each route's loading, empty, error, and success states.
- Verify a production build served by the real backend: a deep link to a client route loads the SPA, and `/api/*` reaches the backend.
- Browser e2e of core flows runs per `e2e-playwright` against the running backend, not the Vite dev server alone.

## Quality Gates

- `tsc --noEmit` passes for the frontend.
- The lint gate passes (Biome under `typescript-bun`, otherwise ESLint with the React hooks rules).
- The ESLint config sets the complexity, function-length, and depth ceilings and a file-size cap per `code-shape-ceilings`; no ceiling is raised and no `eslint-disable` is added for them.
- The component test suite passes (`vitest run`, or `bun test` under `typescript-bun`).
- `vite build` succeeds and the initial-load JavaScript stays within the TD budget.
- No `VITE_` variable holds a secret, and no client code references `process.env`.
- No absolute API host in client code; all API calls are relative `/api/...`.

## Component ownership and package integration

Framework selection does not select a component library. Apply the neutral
ux-interaction-patterns baseline and the project's chosen component owner.
References above to ux-radix describe the Radix/shadcn choice only; they do not
require that choice. With packaged-design-system, use its documented components and tokens;
record Tailwind defaults as overridden where they prescribe independent tokens
or widget styling. With typescript-bun, run applicable supplied checks alongside the
selected linter, or define project checks when the package provides none. Installed-version package documentation controls integration.
