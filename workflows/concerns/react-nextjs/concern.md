# Concern: React + Next.js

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
