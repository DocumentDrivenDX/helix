---
title: "Onion Architecture"
slug: onion-architecture
generated: true
aliases:
  - /reference/glossary/concerns/onion-architecture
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

Owns **codebase layering and inward-only source-code dependencies**. Fills the exclusive `architecture-style` slot (`hexagonal`, `clean`, `classic-layered` are siblings). Member of the dependency-inversion family alongside Hexagonal and Clean Architecture; picks Onion's ring vocabulary while sharing the inward-only rule.

- **`domain-driven-design`**: owns *what* lives in the core (aggregates, entities, value objects, invariants, ubiquitous language); Onion owns *how* rings arrange and invert dependencies. Composes directly.
- **`design-patterns-gof`**: object-level patterns inside a layer; **`enterprise-integration-patterns`**: between-system messaging (adapters live in the outer ring).
- **`modularity-and-encapsulation`**: Boundary Check enforces import rules; this concern defines the rule only.

## Components

- **Domain model core**: entities, value objects, pure domain logic; zero external dependencies.
- **Domain services**: pure cross-entity domain behavior outside the core.
- **Application services**: use-case/workflow orchestration; declares required external interfaces.
- **Inner-declared interfaces**: repository/gateway/port abstractions in domain terms.
- **Outer ring (infrastructure / UI / tests)**: persistence, HTTP controllers/handlers, queue/external clients, UI, test harness; implements inner interfaces.
- **Composition root**: single outermost entrypoint (DI container / `main`) wiring concrete implementations into inner layers.

## Constraints

- **Dependency Rule (inward only)**: source dependencies point strictly toward the center. Domain core depends on nothing outside itself (no framework, ORM, web library, DB driver, or outer package); DB, UI, and frameworks are outer details.
- **Dependency inversion**: inner rings declare interfaces in domain terms; outer rings implement them and are injected at runtime by the composition root — never constructed or imported inward.
- **Inner-owned boundary shapes**: cross-boundary data uses domain objects or inner DTOs — never ORM rows or framework request objects.
- **Control vs. dependency**: control flows inward (controller → application service) and results flow out; source dependencies always point inward.
- **Testability seam**: domain and application layers stay exercisable without infrastructure via fake/stub adapters (`testing` owns test strategy; Onion guarantees the seam).

## Drift Signals (anti-patterns to reject in review)

- Inner-ring file imports infrastructure, framework, or ORM package
- Repository/gateway interface declared in outer ring or beside SQL implementation
- Application service instantiates concrete DB/HTTP client instead of injecting via composition root
- Domain/application depends on controller/handler
- ORM rows or framework request objects leaked into domain core
- Ring ceremony around thin CRUD with no real domain logic (re-select `architecture-style`)

## When to use

Select for `architecture-style` when the product has non-trivial business logic needing infrastructure independence, swappable adapters/datastores/delivery mechanisms, or an isolated testable domain (`areas: all`; composes with `domain-driven-design` and tech-stack import checks). Do **not** select for thin CRUD / forms-over-data apps, throwaway/short-lived tools, or small teams unfamiliar with the discipline — per KISS/YAGNI, pick `classic-layered` (or no explicit `architecture-style`). Siblings: `onion`, `hexagonal`, `clean`, `classic-layered`.

## Artifact Impact

- TD: ring layout, inner-declared ports, outer-ring adapters, composition root

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation (e.g., overriding the `architecture-style` default per project).

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices make the **Dependency Rule** (source-code dependencies point
only inward, toward the domain) checkable in review. They govern **HOW** the
codebase layers and inverts dependencies — not **WHAT** sits in the core
(`domain-driven-design` owns aggregates/invariants/ubiquitous language), not
object-level patterns (`design-patterns-gof`), not between-system messaging
(`enterprise-integration-patterns`). Where DDD is also selected, its domain
model is exactly what lives in the core ring described here.

## Discover

- Apply the full ring layering only when the **selection signals** in
  `concern.md` hold (non-trivial domain logic, swappable infrastructure, or a
  testable-domain requirement). For **thin CRUD / forms-over-data** with little
  behavior, the ring ceremony is over-engineering — prefer the
  `classic-layered` slot filler, recorded as the `architecture-style` choice.
- Per KISS/YAGNI, do not introduce an interface for a boundary that has exactly
  one implementation and no realistic prospect of a second **unless** it is
  needed to keep the domain testable in isolation.

## Design

- The code MUST be organized into concentric rings — **domain model core →
  domain services → application services → outer ring (infrastructure / UI /
  tests)** — with a discoverable mapping from ring to package/module/directory.
- Source-code dependencies MUST point **only inward**: any ring may depend on a
  more central ring; **no ring may depend on a ring further out** (verify the
  import graph).
- The **domain layer MUST import nothing** from infrastructure, framework, ORM,
  web, or any outer-ring package (verify the domain package's import graph has
  zero edges to those packages).
- Control may flow inward and results flow back out, but the **source-code
  dependency still points inward** — a controller/handler depends on an
  application service; the application/domain layers MUST NOT depend on the
  controller.
- Interfaces the core needs (repositories, gateways, ports, notifiers) MUST be
  **declared in the inner layer** (domain or application) in domain terms, and
  **implemented in the outer ring**. The interface and its concrete
  implementation MUST NOT live in the same outer-ring package.
- Inner-layer code MUST depend on these interfaces, never on the concrete
  outer-ring class. Inner code MUST NOT `new`/construct or `import` a concrete
  infrastructure implementation directly.
- Data crossing a boundary MUST be expressed in **inner-layer terms** — domain
  objects or DTOs the inner layer owns. ORM rows, framework request/response
  objects, and other outer-ring shapes MUST NOT leak into the domain or
  application layers; translate at the boundary.

## Build

- Concrete outer-ring implementations MUST be **injected at runtime by the
  composition root** (the entrypoint / DI container / `main`). The composition
  root is the **only** place that names concrete infrastructure types.
- The domain and application layers SHOULD be **buildable/exercisable without
  any infrastructure present** — substituting a fake/stub adapter for each
  inner-layer interface should compile and run. (Writing those tests is the
  `testing` concern's job; this practice only requires the seam to exist.)
- The database, UI, and framework MUST be treated as **replaceable details** in
  the outer ring — swapping one (a different datastore, a different web
  framework) SHOULD require changes only in the outer ring and the composition
  root, not in the core.

## Test

- Import-graph check: the domain layer has **zero** dependency edges to
  infrastructure / framework / ORM / web / outer-ring packages.
- Every cross-boundary dependency points **inward**; no inner ring depends on a
  more-outer ring (verify the import graph across all ring boundaries).
- Every infrastructure adapter **implements an interface declared in an inner
  layer**; no inner-layer code constructs or imports a concrete infrastructure
  implementation.
- Controllers/handlers depend on application services, **never the reverse**.
- Concrete infrastructure types are named only in the **composition root**;
  inner layers reference only the interfaces.
- No outer-ring shapes (ORM rows, framework request objects) appear in the
  domain or application layers — boundary translation is present.
- The `architecture-style` selection fits the product: ring layering is not
  wrapped around a thin-CRUD app (else re-select `classic-layered`).

## Cross-cutting

### Boundary with sibling concerns

- The **contents** of the core (aggregates, entities, value objects,
  invariants, ubiquitous language) are governed by `domain-driven-design`, not
  here. Do not restate DDD modeling rules in Onion review; do verify the model
  sits in the core ring with inward-only dependencies.
- Object-level collaboration patterns inside a layer are `design-patterns-gof`;
  between-system integration is `enterprise-integration-patterns`. Onion only
  governs the macro dependency structure across the codebase.
