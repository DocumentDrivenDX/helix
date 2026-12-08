# Concern: Frontend Architecture

## Category
architecture

> Structural state/data/rendering decisions (`architecture`), scoped to `## Areas: ui, frontend`; `ux-radix` / `a11y-wcag-aa` own user-facing `ui` quality attributes.

## Areas
ui, frontend

## Boundary

Owns framework-agnostic **internal frontend architecture**: server-state vs client-state separation, per-route rendering strategy, component composition + state colocation, and single-schema form validation + mandatory async UI states.

- **`react-nextjs`** (`frontend-framework` slot): concrete framework, router, libraries, styling, toolchain; this owns the patterns practiced inside it (`react-nextjs` is reference impl).
- **`ux-radix` / `a11y-wcag-aa`**: design system, widgets, ARIA/keyboard behavior, visual empty/error affordances; this owns deriving and branching on loading/empty/error/success from fetch lifecycle.
- **`api-style`**: wire contract, error shape, authoritative server validation; this owns client consumption (cache, query keys, invalidation, RSC fetch) and client UX validation mirroring the server gate.

## Components

- **Server-state layer**: query cache (TanStack Query / SWR: keys, `staleTime`/`gcTime`, revalidation) or RSC server-fetch; owns remote loading/error/refetch/invalidation.
- **Client-state layer**: UI-only state (drafts, toggles, modals, wizard steps, optimistic overrides) via local state/reducers/client store — separate from server state.
- **Rendering strategy**: per-route CSR/SSR/SSG/ISR/RSC (+ PPR/streaming) chosen on freshness, personalization, SEO, interactivity.
- **Composition + colocation**: state colocated lowest, lifted only to lowest common ancestor; children/slot composition before small scoped contexts.
- **Forms + async UI states**: shared schema (e.g. Zod) on client (UX) + server (gate) with a form library (e.g. react-hook-form); discriminated status (`isLoading`/`isError`/`data`) for loading/empty/error/success.

## Constraints

- **Separate server and client state**: remote data lives in query cache or RSC, **never copied into Redux/Zustand/`useState`**; never hand-roll `useEffect`+`fetch`+loading-boolean for shared remote data.
- **Per-route rendering strategy**: decide per route/segment on freshness, personalization, SEO/first-paint, interactivity — no blind project-wide default. SSG/ISR for stable/scheduled; SSR for request-fresh/personalized (SSG cannot personalize); CSR for behind-auth interactive non-SEO; **RSC** for read-mostly data-heavy trees with `"use client"` only on interactive leaves.
- **Colocate; compose before context**: lift only to lowest common ancestor; use children/slots before small scoped contexts (no monolithic app-wide context). Global client stores hold cross-cutting *client* state only, never remote data.
- **One-schema form validation**: client validation is UX only, never the security gate (`api-style` owns server validation); reuse one shared schema on both sides; use a form library, not per-field `useState`.
- **All four async UI states**: every async view renders **loading**, **empty** (zero items), **error** (with recovery), and **success** via discriminated status — never happy-path-only or impossible boolean combos.

## Drift Signals (anti-patterns to reject in review)

- Remote data copied into Redux/Zustand/`useState`, or hand-rolled `useEffect`+`fetch`+`loading`
- Single project-wide rendering default; read-mostly SEO page shipped CSR; personalized page SSG
- Subtree state in global store; monolithic app-wide context; prop drilling where composition fits
- Client-only form validation without server check, or divergent client/server schemas
- Happy-path-only async view (missing loading/empty/error), or scattered booleans (`loading && error && data`)

## When to use

Non-trivial interactive web frontends fetching remote data, holding client state, and rendering async views (dashboards, consoles, CRUD, authenticated apps). Non-exclusive (no slot); composes with `react-nextjs`, `ux-radix` + `a11y-wcag-aa`, `api-style`, `sample-data`.

**Skip** for static/content sites (marketing, docs, blogs — Hugo/Hextra encodes static rendering) and API-only / headless backends.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: component/state/data-fetching layers, colocation, one-schema forms, async branches; per-route rendering strategy (freshness/SEO/personalization) and server-state vs client-state split
- DESIGN_SYSTEM: mandatory async UI states (loading/empty/error/success) as first-class designed surfaces
- TEST_PLAN: every async view branches on loading/empty/error/success, not only happy path

## ADR References

No ADR to select (`concerns.md` records it; does not edit `slots.yml` or `concern-resolution.md`). Forces TD updates and `DESIGN.md` async surfaces. ADR only on deviation (route departing from default rendering; client store — justify cross-cutting client state & confirm zero server state). Uncertainty → `tech-spike` (`workflows/references/concern-resolution.md`).
