# Concern: Onion Architecture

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
