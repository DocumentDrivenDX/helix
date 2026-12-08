# Concern: Clean Architecture

## Category
architecture

## Areas
all

## Slot
architecture-style

## Boundary

Owns **concentric rings governed by the Dependency Rule, with explicit use-case interactors** (Robert C. Martin: *"source code dependencies can only point inwards"*). Exclusive `architecture-style` slot.

- **vs `onion-architecture`**: both use concentric rings around an infra-free domain; Clean adds a **Use Cases ring** of individually named interactors with I/O boundary interfaces and request/response DTOs.
- **vs `hexagonal-architecture`**: Hexagonal emphasizes port/adapter symmetry around a flat core; Clean prescribes four rings (`Entities → Use Cases → Interface Adapters → Frameworks/Drivers`).
- **vs `classic-layered`**: inverts inward boundaries via Dependency Rule + DTOs instead of business depending on data access.
- **vs `domain-driven-design`**: DDD owns *what* sits in Entities (aggregates, invariants, ubiquitous language); Clean owns ring layout and orchestration. Composable.
- **vs `design-patterns-gof` / `enterprise-integration-patterns`**: object-level and inter-system messaging; Clean is macro ring discipline.
- `modularity-and-encapsulation` Boundary Check enforces imports; this concern defines the rule only.

## Components

- **Entities (innermost)**: enterprise business rules; zero outward dependencies (`domain-driven-design` when selected).
- **Use Cases / interactors**: application rules orchestrating entities (one per operation); declare **input boundary** (called by controllers), **output boundary** (implemented by presenters), and **request/response DTOs**.
- **Interface Adapters**: controllers, presenters, gateways, view models, repo impls, ORM mappers translating between inner and external formats.
- **Frameworks & Drivers (outermost)**: web framework, DB, UI toolkit, external devices.
- **Composition root**: outermost wiring injecting concrete outer types behind inner boundary interfaces.

## Constraints

- **Dependency Rule (inward only)**: source dependencies point strictly inward. Entities depend on nothing outside; Use Cases depend only on Entities. Inner rings never name, import, or reference outer types/formats.
- **Dependency Inversion on outward flow**: inner rings declare boundary interfaces (input/output/persistence); outer rings implement them (controllers → input; presenters → output; gateways → persistence).
- **First-class use cases**: application logic lives in named interactors (one per operation), never in controllers or entities.
- **Simple boundary DTOs only**: only inner-owned request/response DTOs cross boundaries; entities, ORM rows, and framework objects MUST NOT cross — translate at the boundary.
- **Outer-ring independence**: entities and use cases run and test without frameworks, UI, or DB (test craft is `testing`).

## Drift Signals (anti-patterns to reject in review)

- Inner ring (Entities/Use Cases) importing framework, ORM, web, or outer package
- Application logic in controllers or entities instead of a named interactor
- Entity, ORM row, or framework request/response object crossing a ring boundary
- Persistence/gateway or output-boundary interface declared in Interface Adapters instead of the use case
- Use case or entity depending on a presenter or controller
- Concrete outer-ring types named outside the composition root
- Four-ring + interactor + DTO ceremony on thin CRUD (prefer `classic-layered`)

## When to use

Select as `architecture-style` for **larger/longer-lived systems needing individually named use-case interactors**, per-boundary DTOs, and strict outer-ring confinement. One filler per project; compose with `domain-driven-design` and tech-stack concern. `areas: all`.

Do **not** select when concentric inversion suffices without interactor/DTO ceremony (`onion-architecture`), when adapter symmetry/plurality is central (`hexagonal-architecture`), or for thin CRUD (`classic-layered`).

## Artifact Impact

- TD: Entities/Use-Cases/Interface-Adapters/Frameworks rings, interactors, boundary DTOs, composition root, size/longevity justification

## ADR References

No ADR for selection or filling `architecture-style` (`concerns.md` records it); ADR only on deviation.
