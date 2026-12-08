---
title: "React + Next.js"
slug: react-nextjs
generated: true
aliases:
  - /reference/glossary/concerns/react-nextjs
---

**Category:** Tech Stack · **Areas:** web, ui

## Description

## Category
tech-stack

## Areas
web, ui

## Slot
frontend-framework

## Components

- **Framework**: React 19; Next.js 15 App Router
- **Component library**: Deferred to selected owner (`ux-radix` or `packaged-design-system`) — NOT prescribed here
- **Styling**: Tailwind CSS 4 (utility-first; extends design-system tokens: colors, spacing, typography)
- **Forms / Tables / Validation**: `react-hook-form` + `@hookform/resolvers` + shared Zod schemas; TanStack React Table 8 (headless)
- **E2E**: Playwright

## Constraints

- App Router (`app/`) only; prefer React Server Components for data-heavy views, `"use client"` only for interactivity.
- Functional components with plain typed signatures only — no classes, no `React.FC`/`React.FunctionComponent`.
- Uncontrolled forms via `react-hook-form` (no per-field `useState`); shared Zod schemas in a shared package for frontend + backend.
- Compose `ux-interaction-patterns` + chosen component owner (`ux-radix` or `packaged-design-system`); installed-version package docs govern integration. With `packaged-design-system`, use its components/tokens and mark conflicting Tailwind defaults overridden; with `typescript-bun`, run supplied checks alongside the linter (or define project checks).
- Server config reads only via `typescript-bun`'s central env schema (no `process.env` in route handlers/RSC; env module may read it). Only `NEXT_PUBLIC_*` vars reach the browser (never secrets); client code uses literal `process.env.NEXT_PUBLIC_X` (Next inlines literal reads only) in a dedicated client env module with `noProcessEnv` suppressed.

## Drift Signals

- `pages/`, `getServerSideProps`, `getStaticProps` → `app/` App Router, RSC, route handlers
- `class extends React.Component`, `React.FC`/`FunctionComponent` → plain typed functions
- Per-field form `useState` → `react-hook-form`
- `styled-components`/`emotion`/`css-modules` → Tailwind utilities
- Prescribing shadcn/ui or Radix here → defer to `ux-radix`
- `cypress`/`selenium` → Playwright
- Bare component `fetch` without loading/error states → Suspense-backed fetching

## When to use

React + Next.js frontends; compose with `typescript-bun`, `ux-interaction-patterns`, and chosen component owner. Does **not** prescribe a component library.

## Artifact Impact

- `TD`: App Router + RSC, `react-hook-form` + Zod, shared schemas
- `DESIGN_SYSTEM`: Tailwind extends tokens (library conventions stay with component owner)
- `TEST_PLAN`: Playwright E2E

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- User stories involving UI must specify which pages or components are affected
- Acceptance criteria for UI features must include Playwright E2E coverage
- Data-heavy views (tables, dashboards) must specify expected row counts for virtualization decisions

## Design
- Use Next.js App Router: layouts in `app/layout.tsx`, pages in `app/page.tsx`, route groups with `(groupName)/`
- Default to React Server Components — add `"use client"` only for interactive components (forms, modals, dropdowns, client state)
- Component hierarchy: page (server) → layout (server) → interactive widget (client)
- UI behavior comes from ux-interaction-patterns; component primitives come
  from the selected library owner: ux-radix for copied shadcn/Radix,
  packaged-design-system for an available npm design system, or another explicitly selected adapter.
- Design tokens (colors, spacing, typography) in Tailwind 4 CSS-first `@theme` — components reference tokens, not raw values
- Forms: one Zod schema per entity in the shared package, resolved via `@hookform/resolvers/zod`
- Configuration: import the typed config from the shared `env.ts` (see `typescript-bun`); never read `process.env` directly in route handlers, Server Components, or actions (only the env modules do)
- Data tables: TanStack React Table with column definitions typed against shared schemas
- State management: server state via TanStack Query (when added), client state via Zustand (when added), form state via react-hook-form — no Redux

## Implementation
- Component files: `ComponentName.tsx` in PascalCase
- Props: define inline or as `type Props = { ... }` — no `interface` for props, no `React.FC`
- Hooks: `use` prefix, one file per hook in `hooks/` directory
- Server Components: default export async functions, fetch data directly
- Client Components: `"use client"` directive at top of file, minimize scope
- Tailwind classes: use a `cn()` utility for conditional classes — no
  `classnames` or `clsx` used separately
- Forms pattern:
  ```tsx
  const form = useForm<SchemaType>({ resolver: zodResolver(schema) });
  ```
- Error boundaries: wrap route segments with `error.tsx` files
- Loading states: use `loading.tsx` files or Suspense boundaries
- Images: use `next/image` with explicit width/height — no unoptimized `<img>` tags
- Links: use `next/link` — no `<a>` tags for internal navigation

## Testing
- Unit tests: `bun:test` for component logic, hooks, and utilities
- E2E tests: Playwright in `tests/e2e/` directory
- Playwright config: headless Chromium, 30s timeout, screenshots on failure
- Test naming: `feature-name.spec.ts`
- Use page object pattern for complex flows
- Run E2E: `bun run test:e2e` (headless) or `bun run test:e2e:headed` (visible browser)
- Do not mock API responses in E2E — test against real backend with seeded data

## Quality Gates (pre-commit / CI)
- `bun run typecheck` — tsc passes for web package (includes JSX type checking)
- `bun run lint` — Biome passes (includes JSX/TSX rules)
- `bun test` — unit tests pass
- `bun run test:e2e` — Playwright E2E tests pass (CI only, requires running backend)
- No `any` in component props or hook return types
- No inline styles — use Tailwind classes

## Composed-Concern Friction with typescript-bun (known)
- **`next build`/`next start` run under Node, not Bun.** Even when launched with
  `bun run`, Next.js hands execution to Node. Any Bun-native import in a path
  Next.js builds or runs — most commonly `import { Database } from "bun:sqlite"`
  for a colocated data layer — fails to resolve at build time.
- **Fix: run Next.js under `bun --bun`.** Use `bun --bun run next build` /
  `bun --bun run dev` so `bun:*` built-ins resolve in the Next.js process.
  Wire this into the package scripts (e.g. `"dev": "bun --bun next dev"`) so it
  is not forgotten on CI.
- **Alternative**: keep `bun:sqlite` (and other `bun:*` built-ins) out of the
  Next.js runtime — put the data layer in a separate Bun service the Next.js app
  calls over an API, leaving the frontend free to build under plain Node.
- Record the chosen resolution as a project override in
  `docs/helix/01-frame/concerns.md` when both `react-nextjs` and `typescript-bun`
  are active. See the `typescript-bun` practices "Composed-Concern Friction"
  section for the runtime-side detail.

## Accessibility
- All interactive elements must have accessible labels (aria-label, aria-labelledby, or visible text)
- Accessible UI-primitive behavior (keyboard, focus, screen reader) is
  governed by ux-interaction-patterns and the selected component owner — preserve its keyboard/focus handlers
  without breaking the WAI-ARIA contract
- Color contrast: see `a11y-wcag-aa`
- Forms must associate labels with inputs and display validation errors accessibly

## Component ownership and package integration

Framework selection does not select a component library. Apply the neutral
ux-interaction-patterns baseline and the project's chosen component owner.
References above to ux-radix describe the Radix/shadcn choice only; they do not
require that choice. With packaged-design-system, use its documented components and tokens;
record Tailwind defaults as overridden where they prescribe independent tokens
or widget styling. With typescript-bun, run applicable supplied checks alongside the
selected linter, or define project checks when the package provides none. Installed-version package documentation controls integration.
