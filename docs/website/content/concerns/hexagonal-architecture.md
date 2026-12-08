---
title: "Hexagonal Architecture (Ports & Adapters)"
slug: hexagonal-architecture
generated: true
aliases:
  - /reference/glossary/concerns/hexagonal-architecture
---

**Category:** Architecture · **Areas:** all

## Description

## Category
architecture

## Areas
all

## Slot
architecture-style

## Boundary

Owns **isolating the application core behind explicit ports with interchangeable adapters on both sides** (Cockburn's Ports & Adapters: driven equally by users, programs, automated tests, or batch scripts, isolated from runtime devices/databases). Exclusive `architecture-style` slot.

- **vs `onion-architecture` / `clean-architecture`**: same inward-only rule; Onion/Clean draw concentric domain rings (Clean adds named interactors), while Hexagonal draws a **flat core + port boundary** emphasizing **left/right symmetry** and **adapter plurality**.
- **vs `classic-layered`**: inverts every external boundary behind a core-owned port instead of business depending on data access.
- **vs `domain-driven-design`**: DDD owns *what* lives in the core (aggregates, invariants, ubiquitous language); Hexagonal owns *how* it is fenced. Composable.
- **vs `design-patterns-gof` / `enterprise-integration-patterns`**: object-level and inter-system messaging patterns; integration adapters are driven adapters here.
- `modularity-and-encapsulation` Boundary Check enforces imports; this concern defines the rule only.

## Components

- **Application core (hexagon)**: tech-agnostic business logic/services; no HTTP, SQL, UI, or test harness (`domain-driven-design` governs contents when selected).
- **Ports**: core-owned boundary interfaces in core terms — **driving (primary)** API offered by core; **driven (secondary)** SPI required by core.
- **Driving / primary adapters (left)**: call driving ports — HTTP controllers, CLI, queue consumers, GUI, **test harness**.
- **Driven / secondary adapters (right)**: implement driven ports — SQL/ORM repos, bus publishers, email/SMS, third-party APIs, **in-memory fakes**.
- **Composition root**: outermost startup wiring; sole place naming concrete adapters.

## Constraints

- **Inward-only dependencies**: every external interaction crosses a core-owned port; core never imports adapters, frameworks, transports, or drivers. Driven ports are declared **in the core** and implemented in secondary adapters — never declared in the adapter package.
- **Symmetry & adapter plurality**: driving adapters call driving ports; core calls driven ports; adapters never depend on adapters. Each port must support multiple adapters (UI + test harness; DB + in-memory fake) with zero core edits.
- **Configurable dependency & translation**: composition root wires concrete adapters at startup; swapping an adapter touches only that adapter and wiring. Ports speak core-owned types/DTOs; adapters translate HTTP requests, ORM rows, and transport shapes.
- **Port-driven testability**: core runs and is verified through ports with test primary + fake secondary adapters and no real devices/DBs (test craft is `testing`).

## Drift Signals (anti-patterns to reject in review)

- Core importing an adapter, framework, transport, or driver
- Driven-port interface declared in an adapter package instead of core
- Adapter depending directly on another adapter (controller → SQL repo)
- Hard-wired port preventing test harness or fake substitution
- HTTP requests or ORM rows crossing a port untranslated
- Concrete adapter types named outside the composition root
- Ports-and-adapters ceremony on thin single-UI/single-DB CRUD (prefer `classic-layered`)

## When to use

Select as `architecture-style` when **multiple symmetric driving entry points** (UI, API, CLI/batch, test harness) and/or **interchangeable driven systems** (datastore, bus, third-party APIs) surround one core. One filler per project; compose with `domain-driven-design` and tech-stack concern. `areas: all`.

Do **not** select when concentric domain rings or explicit interactors are central (`onion-architecture` / `clean-architecture`), or for thin CRUD (`classic-layered`).

## Artifact Impact

- TD: core, driving/driven ports, primary/secondary adapters, composition root, adapter-plurality rationale

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation (e.g., overriding `architecture-style` per project).

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices make Cockburn's Ports & Adapters discipline checkable in
review: **every external interaction crosses a port the application core owns,
adapters depend on the core (never the reverse), and any port can host more
than one adapter.** They govern **HOW** the codebase fences its core behind
ports — not **WHAT** sits in the core (`domain-driven-design` owns
aggregates/invariants/ubiquitous language), not object-level patterns
(`design-patterns-gof`), not between-system messaging
(`enterprise-integration-patterns`). Where DDD is also selected, its model is
exactly what lives inside the hexagon.

The differentiator versus the sibling dependency-inversion styles (`onion` /
`clean`): hexagonal review focuses on the **symmetry of driving and driven
ports** and the **plurality of adapters per port**, not on an internal
concentric ring layout.

## Discover

- Apply full ports-and-adapters only when the **selection signals** in
  `concern.md` hold — **multiple symmetric driving and/or driven adapters**
  around one core. For a thin CRUD app with one UI and one datastore and no
  prospect of a second adapter, the port ceremony is over-engineering — prefer
  `classic-layered`, recorded as the `architecture-style` choice.
- Per KISS/YAGNI, do NOT introduce a port for a boundary that has exactly one
  adapter and no realistic prospect of a second, **unless** the port is needed
  to keep the core driveable/testable in isolation.

## Design

- Code MUST be organized into an **application core** plus **adapters**, with a
  discoverable mapping from core / driving-adapter / driven-adapter to
  package/module/directory.
- Every external interaction MUST cross a **port defined in the core**, in the
  core's own terms. Adapters MUST depend on the core's ports; the **core MUST
  NOT import or reference any adapter, framework, transport, or driver** (verify
  the core package's import graph has zero edges to adapter/framework packages).
- A **driven (secondary) port** — the interface for persistence or an external
  system — MUST be declared **in the core** and implemented in a secondary
  adapter. The port interface MUST NOT live in the adapter's package.
- **Driving (primary) adapters** (HTTP, CLI, queue consumer, GUI, test harness)
  MUST call the core only through **driving ports**. **Driven (secondary)
  adapters** (SQL/ORM, message bus, email, third-party clients) MUST be invoked
  by the core only through **driven ports**.
- Adapters MUST NOT depend on other adapters — a driving adapter MUST NOT reach
  into a driven adapter directly; both talk only to the core through ports
  (verify the import graph: no adapter-to-adapter edges).
- Each port MUST be **adapter-plural by construction**: it MUST be possible to
  attach a second adapter (a test harness on a driving port; an in-memory fake
  on a driven port) without modifying the core. A port whose single
  implementation is hard-wired is a defect.
- Data crossing a port MUST be expressed in the **core's own terms** (core
  objects / DTOs the core owns). Transport shapes (HTTP request/response
  objects, ORM rows) MUST be translated **inside the adapter** and MUST NOT
  cross the port into the core.

## Build

- Concrete adapters MUST be instantiated and wired to the core's ports **at
  configuration time by the composition root** — the only place that names
  concrete adapter types. The core MUST NOT construct or `import` a concrete
  adapter.
- Swapping an adapter (different datastore, CLI instead of HTTP) MUST require
  changes only in that adapter and the wiring, never in the core.
- The core SHOULD be **exercisable through ports with no real devices or
  databases present** — driven by a test (primary) adapter and backed by fake
  (secondary) adapters. (Writing those tests is the `testing` concern; this
  practice only requires the port seams to exist on both sides.)

## Test

- Import-graph check: the application core has **zero** dependency edges to any
  adapter, framework, transport, or driver package.
- Driven-port ownership check: every persistence/external-system interface is
  declared in the core and implemented in a secondary adapter; no driven-port
  interface lives in an adapter package.
- Adapter-isolation check: **no adapter-to-adapter** dependency edge exists —
  every adapter depends only on the core's ports.
- Adapter-plurality check: at least one port demonstrably hosts a second adapter
  (e.g. the test harness as a driving adapter and/or an in-memory fake as a
  driven adapter); no port is hard-wired to a single implementation.
- Wiring check: concrete adapter types are named only in the composition root;
  the core references only ports.
- Boundary-translation check: no transport shapes (HTTP request objects, ORM
  rows) cross a port into the core — translation happens in the adapter.
- Selection-fit check: multiple symmetric driving/driven adapters justify the
  port ceremony; ports-and-adapters is not wrapped around a single-UI,
  single-datastore thin-CRUD app (else re-select `classic-layered`).

## Cross-cutting

### Boundary with sibling concerns

- The **contents** of the core are governed by `domain-driven-design`, not here.
  Verify the model sits inside the hexagon behind ports; do not restate DDD
  modeling rules.
- Object-level collaboration patterns inside a layer are `design-patterns-gof`;
  between-system integration is `enterprise-integration-patterns` (its messaging
  endpoints are driven adapters under this concern). Hexagonal governs only the
  macro port boundary across the codebase.
