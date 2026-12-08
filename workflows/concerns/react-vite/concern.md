# Concern: React + Vite (single-page app)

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
