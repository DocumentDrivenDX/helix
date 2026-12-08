---
title: "Design"
slug: design
weight: 60
generated: true
---

Generated from [`workflows/modes/design.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/design.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the requested change needs design authority before implementation.

1. Read the requested scope and the governing artifacts that can affect it.
   Inspect the affected implementation, producers, consumers, tests and existing
   work before proposing interfaces or mechanisms. Keep the outcome bounded;
   mechanical propagation across callers is part of completing that outcome.
   Prefer evolving a clear existing concept over adding an overlapping one.
   Before defining a schema, structured interface, or domain model, apply
   `workflows/references/umf-schemas.md`: inspect UMF core, extensions, and domain
   packs; reuse or compose suitable definitions by default, and record specific
   gaps for alternatives. Declare applicable schema references for publication.
2. Draft the applicable requirements, decisions, interfaces, failure behavior,
   security, tests, dependencies, risks, and observability. Omit sections that
   do not apply; do not add empty data-model or security sections for ceremony.
3. Preserve acceptance criteria and give each implementation slice a
   verifiable outcome. Resolve dependencies that materially affect the slice;
   missing graph edges alone do not delay writing or implementation handoff.
4. **De-risk unknowns before committing**: name the top 1–3 design-defining
   decisions (API shape, data model, pricing/cost, security/permissions,
   operational guarantees, decomposition). If any is assumed rather than
   evidenced (operator statement, governing artifact, existing code, docs/API
   proof, or completed spike), write a `component-profile` (00-discover) for
   unchosen third-party candidates and run a bounded `tech-spike` or
   `proof-of-concept` first — or record a blocked spike / provisional
   assumption when reversible. Check governing authority before asking; if a
   decision only the operator can make blocks the design, ask at any autonomy
   level following `workflows/references/routing.md` §Autonomy and Stop Triggers. Route to `grill` when
   the operator asks for an interview or several open decisions interlock.
5. **Numbering & links**: before creating an SD or TD, scan existing
   `SD-*.md` / `TD-*.md` for `max + 1` (never reuse an ID) and verify every
   `depends_on` / `ddx.links` target exists on disk. Include concern-mandated
   sections when active (`security-owasp` threat model, `o11y-otel`
   observability plan, `a11y-wcag-aa` accessibility). Write standalone plans to
   `docs/helix/02-design/plan-YYYY-MM-DD[-scope].md`.
6. Stop when the design is implementable and no material ambiguity remains.
   Treat a requested round count as an upper bound, not a minimum.
7. Hand an implementation-ready plan directly to the runtime without mandatory
   issue decomposition; derive ordered work items only when the user requests
   them or the runtime requires them.

## Source-Code Boundaries

For handwritten source, apply `modularity-and-encapsulation`: Architecture records Module Boundaries per its practices; Contracts own exact shared interfaces, and TD applies the map. Name actual modules, owned types, public APIs, allowed/forbidden imports, integration owners, construction policy, and a concrete project boundary command. Review semantic correctness; instance structure alone cannot establish readiness.

## Architecture Models and Visuals

When creating or updating system architecture or architecture diagrams, keep `docs/helix/02-design/architecture-model.toml` (`workflows/references/architecture-model.md`) as the evidence-checked source of truth: add or retire the elements and relations the change touches, each citing the code that shows it, and regenerate the views rather than hand-drawing diagrams. For tiered architecture visuals, emit validated `umf.visual` 1.5.0 `flow/architecture` JSON (`workflows/references/visuals.md`) bound via `source: { path: "docs/helix/02-design/architecture-model.toml", view: "<id>" }`, and render deterministic zero-browser static SVGs (`renderArchitectureSvg`) and self-contained interactive HTML (`renderArchitectureHtml`, `standalone` explorer or `inline` multi-view widget) via `@documentdrivendx/umf-visual/presentation`. Apply `workflows/references/diagram-design.md` when presentation-grade review is requested.

## Zoom-Stack: What Belongs at Each Level

Architecture (system), Solution Design (feature), and Technical Design (story)
form one zoom stack; each level owns its scope and inherits higher levels. If a
lower level needs a higher-level decision or missing shared interface, update
the governing artifact or Contract first rather than redeciding it inline.

| Decision | Architecture (system) | Solution Design (feature) | Technical Design (story) |
|---|---|---|---|
| System boundaries, containers, external integrations, topology, scaling, system-wide NFRs, cross-cutting data flow | Owns | Inherits | Inherits |
| Feature technical approach, option choice, domain model, component decomposition, cross-component interaction, feature traceability | Inherits | Owns | Inherits |
| Story AC-to-code mapping, file/module/interface changes, story tests, rollback, sequence | Inherits | Inherits | Owns |
| Architecturally significant decision with alternatives | ADR | ADR | ADR |
| Exact external interface, command, schema, config, telemetry, event format, error semantics, compatibility | Contract | Contract | Contract |
