---
title: "Packaged Design System"
slug: packaged-design-system
generated: true
aliases:
  - /reference/glossary/concerns/packaged-design-system
---

**Category:** Tech Stack · **Areas:** ui, frontend

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements

- Use the available applicable npm design system and installed-version documentation; its components/tokens own presentation. Run supplied quality checks (or project-defined checks when absent) plus separate UX interaction proof.
- Record actual package versions, documented component/token mappings, concrete check commands/reports and scoped findings; no specific client, vendor, package API or audit tool is prescribed.
- Record availability and compatibility evidence before adoption. Resolve competing component owners and styling/toolchain defaults in project overrides before handoff.

## Design

- DESIGN.md names the installed package versions, supported themes/appearances,
  token roles and component mappings verified in package documentation. It
  references externally owned values rather than duplicating them.
- Follow documented stylesheet/provider/theme integration. If a host supplies
  resolved tokens or owns branding, record that actual contract. Do not invent
  a theme switcher, mandatory dark mode, bundled fonts or provider semantics.
- Missing widgets/tokens need a recorded owner and reviewed contribution,
  extension or accessible alternative. An npm package does not prove fit for
  every interaction pattern.

## Implementation

- Add the selected packages and commit the lockfile. Registry access uses the
  project's secret handling; never put credentials in tracked configuration.
  A starter is optional and cannot overwrite an existing app.
- Use exported APIs and documented customization points, not unsupported widget
  internals. Apply package-supplied quality tools where available and relevant;
  adapt framework lint/styling defaults explicitly instead of bypassing them.
- If the package supplies no lint/audit tooling, the project defines concrete
  presentation/accessibility checks and evidence commands in the test plan.
  CI retains the reports actually produced; no fixed command or output path.

## Testing and Quality Gates

- Apply ux-interaction-patterns and the STP UX Coverage map. Presentation or
  accessibility audits do not replace actual keyboard, focus, duplicate-action,
  validation and recovery tests.
- The project's declared checks and acceptance criteria govern completion.
  Record command exits, affected routes and supported themes/appearances,
  actual report paths, finding ownership and reviewed exception dispositions.
- No ignored finding without scope, rationale, owner, alternative observed
  evidence and review/removal trigger. HELIX catalog tests establish no
  consumer-app runtime result.
