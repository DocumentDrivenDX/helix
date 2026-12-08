---
title: "Admin Console (operator backend)"
slug: admin-console
generated: true
aliases:
  - /reference/glossary/concerns/admin-console
---

**Category:** Quality Attributes · **Areas:** ui, api

## Description

## Category
quality-attribute

## Areas
ui, api

## Boundary

Owns the **operator UI surface and workflow-coverage target**: human operators must perform CRUD over core domain objects plus lifecycle/control actions through usable UI, with the primary operator workflow exercised end-to-end through that UI (read-only dashboards over a backend pipeline fail). Composable (no slot).

Access gating: `auth` ([README-auth-family.md](../readme-auth-family/)). Defers evidence (`verification`), E2E form (`e2e-framework`), interaction quality (`ux-radix`), stack (`frontend-framework`), and hardening (`security-owasp`).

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices realize the `admin-console` concern: the operator's
jobs-to-be-done built as usable UI, with the primary operator workflow exercised
end-to-end through that UI. Access gating defers to `auth` — see
[README-auth-family.md](../readme-auth-family/) for the auth family ownership
table. Evidence rules (`verification`), the e2e tool (`e2e-framework`),
interaction quality (`ux-radix`), the stack (`frontend-framework`), and
hardening (`security-owasp`) each live in their own concerns.

## Design

- Name the **primary user(s)** and, for the operator, their **jobs-to-be-done**:
  the core domain objects they manage and the lifecycle/control actions they
  perform.
- Identify the **primary operator workflow** — the main end-to-end job (e.g.
  "create a list → create a template → schedule a campaign → watch delivery →
  pause it"). This is the workflow the e2e must cover through the UI.
- Scope which operator workflows are in the runnable slice; record deferrals
  (parking-lot), never drop them silently.

## Implementation

- Build **CRUD screens** for the core domain objects (create/edit/delete, not
  just list/detail views) wired to the engine.
- Build the **lifecycle/control actions** the domain needs as UI controls —
  schedule, pause, cancel, resume, retry, archive, revoke, approve — and wire
  them to the engine (add the engine capability if missing, e.g. pause/cancel).
- Make the **primary operator workflow** a navigable sequence of screens an
  operator can complete start to finish.
- Gate the console behind `auth` (authenticated, role-appropriate, tenant-scoped).

## Verification (composes with `verification` + `e2e-framework`)

- The **primary operator workflow** has an e2e that **starts from the rendered
  UI surface and drives the same controls an operator would use**, running green
  against the live system. Direct API-only exercise does not count.
- Form per the `verification` concern: a browser e2e for client-rendered /
  interactivity-heavy UIs; live-server HTTP + rendered-markup assertions for
  server-rendered flows (both first-class).
- The control actions (e.g. pause/cancel) are exercised through the UI as part
  of, or alongside, the primary workflow.

## Quality Gates

- The operator can perform the core CRUD **and** the domain's lifecycle/control
  actions from the UI (not API-only, not read-only).
- The primary operator workflow runs green **end-to-end through the UI** against
  the running system (recorded as verification evidence).
- No "read-only dashboard + backend pipeline" standing in for the operator
  console; deferred operator workflows are recorded, not silently dropped.
