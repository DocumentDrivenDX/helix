# Concern: Databricks AppKit UI (React component layer)

## Category
tech-stack

## Areas
ui

## Platform

**Databricks-specific** (2026-10-01): standalone `@databricks/appkit-ui` in `react-vite` (or other `frontend-framework`) with a non-Node backend (e.g., Python on `databricks-apps`). Excludes `@databricks/appkit` (Node/Express SDK).

## Boundary

Owns `@databricks/appkit-ui` as the React component layer: package inclusion (never Node SDK), exact pin, standalone surface, OKLCH tokens/themes, and standalone spike.

- **`ux-interaction-patterns`**: neutral keyboard/navigation/focus (auto-composed); `ux-radix`: copied shadcn/Radix (not needed for behavioral rules); `packaged-design-system`: other npm owners. Resolve conflicts in project overrides.
- **`frontend-framework`** (`react-vite`): build/routing/env/tests; **`frontend-architecture`**: server-state; **`databricks-apps`**: hosting/identity/`/api/*` (no AppKit server routes); **`a11y-wcag-aa`**: compliance (Radix ≠ proof).
- **`@databricks/appkit`** (Node SDK, plugins, `/api/<plugin>`, `/health`): out of scope; needs an ADR to adopt.

## Components

- `@databricks/appkit-ui` (`0.82.0`, 0.x, React 18/19 peer dep); excludes `@databricks/appkit`, plugins, generated types.
- shadcn/Radix primitives; Tailwind CSS 4; `@databricks/appkit-ui/styles.css` OKLCH tokens (`--background`, `--primary`, `--destructive`, `--success`, `--warning`, `--chart-1`–`--chart-5`, `--sidebar-*`, `--radius`) for light/dark.
- ECharts components (**data mode** only; **query mode** unused); query/stream hooks (spike-gated).

## Constraints

- **Component layer only**: `package.json` lists `@databricks/appkit-ui`, never `@databricks/appkit`; zero `@databricks/appkit` imports.
- **Exact pin, isolated upgrades**: exact `"0.82.0"` (no `^`/`~`) + committed lockfile (0.x minors break). Upgrade alone: read release notes, run component tests, verify affected screens in both themes.
- **Data mode via project API**: feed data components from server-state calling `/api/*`. Never use query mode; use query/stream hooks only if spike proves `/api/*` compatibility.
- **Tokens & dual themes**: import `styles.css` once at root; override CSS variables (never internals) for **both** light and dark; use tokens (`--chart-1`–`--chart-5`), never raw colors; record overrides + theme switch in `DESIGN_SYSTEM`.
- **Single library**: fill gaps with copied shadcn themed via AppKit tokens — never a second library (MUI, Chakra, Mantine, Ant Design) or parallel tokens.
- **Mandatory standalone spike**: undocumented/unendorsed standalone (2026-10-01). Before design commits, run and record the **AppKit UI standalone spike** (`react-vite` + AppKit UI, no server): bundle size, Tailwind 4 steps, components/hooks calling `/api/<plugin>` or `/health`, theme switching.

## Drift Signals (anti-patterns to reject in review)

- `@databricks/appkit` in `package.json`/imports; `^`/`~` pins; upgrades bundled into features
- Query-mode component/hook calling unserved `/api/<plugin>/...`
- Second library, parallel tokens, or copied shadcn duplicating AppKit UI
- Raw hex/`rgb()`/`oklch()` colors; light-only override; custom keyboard/focus overriding Radix
- Standalone support assumed with no recorded spike

## When to use

Databricks-hosted apps (`databricks-apps`) with a React SPA (`react-vite`) and non-Node backend needing native Databricks UI/charts. Do **not** select for off-Databricks apps, `databricks apps init` TypeScript AppKit apps, or Streamlit/Dash/Gradio apps.

## Artifact Impact

- TD: `@databricks/appkit-ui` (exact pin, no Node SDK) citing spike; data-mode from `/api/*`; no AppKit server routes
- IMPLEMENTATION_PLAN: standalone spike before UI build-out; exact pin + upgrade procedure
- DESIGN_SYSTEM: OKLCH tokens, light/dark overrides, chart series tokens, themed shadcn gaps
- TEST_PLAN: affected screens in both themes; keyboard/focus per `ux-interaction-patterns`

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation.
- ADR-011: `ux-radix` owns Radix/shadcn; AppKit UI is the installed distribution (copy-vs-install resolved as project override).
