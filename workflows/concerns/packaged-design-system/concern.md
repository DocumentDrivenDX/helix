# Concern: Packaged Design System

## Category
tech-stack

## Areas
ui, frontend

## Boundary

Adopts an available npm design system instead of rebuilding its presentation/components. Verify availability, compatibility, and scope via manifests and accessible docs; HELIX names no vendor, client, scope, private repo, or API.

Composes `ux-interaction-patterns` for behavior; framework, runtime, routing, hosting, and `a11y-wcag-aa` keep their scopes. An npm dep alone isn't proof — record actual component/token owner and supported surfaces. Framework/hosting never forces `ux-radix` or `databricks-appkit-ui`; resolve conflicts via project overrides + ADR, and never drop package checks for another linter.

## Components

- Project-selected npm component/token package(s)
- Installed-version documentation, exported APIs, agent guidance
- Package-supplied lint, audit, or a11y tools (when provided)

## Constraints

- Record package names, versions, lockfile, and peer deps; never assume React version, provider, CSS import order, token names, or widget API.
- Use package components and semantic tokens; document themes, mappings, and token refs in `DESIGN.md`; never duplicate external palettes.
- Customize via documented theming/extension APIs only; internal overrides or a second component system need a scoped, reviewed decision (owner + verification).
- Follow installed-version documentation and agent guidance; record missing widgets/tokens/themes as gaps with approved extension, contribution, or a11y alternative — never invent APIs.
- Run supplied quality checks with recorded commands/reports (or define project presentation/a11y checks; no assumed binary/path); run UX interaction tests separately.
- Record route/theme coverage, exits, findings, and owner-assigned warning dispositions. Exclusions/relaxed checks need scope, rationale, owner, alt verification, and review/removal trigger; never conceal debt.

## When to use

Use when an applicable npm design system exists (record evidence; in existing projects, apply an authorized update, never switch silently). Exclude when none exists (keep alternative or author a project concern). Unresolved access/compatibility is a blocker/fit question, not license for silent substitution. Keep registry credentials out of source/artifacts.

## Artifact Impact

- `ADR`: component-owner conflicts/deviations
- `DESIGN_SYSTEM`: versioned package/token refs, themes, mappings
- `TD`: documented-API integration + gaps
- `TEST_PLAN`: quality checks + separate UX interaction proof
- `IMPLEMENTATION_PLAN`: access/compatibility, lockfile, CI evidence
