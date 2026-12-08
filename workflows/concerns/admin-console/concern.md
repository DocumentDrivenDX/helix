# Concern: Admin Console (operator backend)

## Category
quality-attribute

## Areas
ui, api

## Boundary

Owns the **operator UI surface and workflow-coverage target**: human operators must perform CRUD over core domain objects plus lifecycle/control actions through usable UI, with the primary operator workflow exercised end-to-end through that UI (read-only dashboards over a backend pipeline fail). Composable (no slot).

Access gating: `auth` ([README-auth-family.md](../README-auth-family.md)). Defers evidence (`verification`), E2E form (`e2e-framework`), interaction quality (`ux-radix`), stack (`frontend-framework`), and hardening (`security-owasp`).

## Components

- **Core CRUD**: create/read/update/delete primary entities (lists, records, templates, campaigns) via UI.
- **Lifecycle/control actions**: UI state controls (schedule, pause, cancel, resume, retry, archive, revoke, approve).
- **Primary operator workflow**: navigable UI flow wired to the engine for the main job-to-be-done.

## Constraints

- **Act, not observe**: real UI screens for CRUD + control actions wired to the engine.
- **Through-the-UI E2E**: drive the primary workflow from rendered UI controls; API-only E2E fails (`e2e-framework` supplies browser E2E for interactive UIs or live HTTP + rendered-markup assertions for server-rendered flows; `verification` records evidence).
- **Stay in lane**: require surface + workflow coverage; never re-specify `auth`, `verification`, `e2e-framework`, `ux-radix`, `frontend-framework`, or `security-owasp`.

## Drift Signals (anti-patterns to reject in review)

- Read-only dashboard + backend pipeline with no operator actions
- API-only CRUD with no UI, or controllable state missing pause/cancel/etc. controls
- Programmatic / API-only E2E skipping the UI; backend-only slice deferring operator UI

## When to use

Operator-facing / back-office / admin apps managing mutable objects or lifecycle state via UI; auto-selected at high autonomy (`workflows/references/concern-resolution.md`). Compose with `frontend-framework`, `ux-radix`, `verification`, `e2e-framework`, and usually `auth`. Exclude pure APIs, CLIs, libraries, public/marketing sites, or read-only dashboards unless operator UI is required.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- FEAT: operator CRUD over core domain objects + lifecycle/control actions + the primary operator workflow as usable UI; states which operator workflows are in the slice vs deferred (deferral recorded, not silent)
- DESIGN_SYSTEM: operator UI screens for manage + control actions (not a read-only dashboard)

## ADR References

No ADR for selection (`concerns.md` records it); ADR only on constraint deviation.
