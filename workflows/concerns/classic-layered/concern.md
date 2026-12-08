# Concern: Classic Layered Architecture

## Category
architecture

## Areas
all

## Slot
architecture-style

## Boundary

Owns conventional N-tier stacking (**presentation → application/service → domain → data-access**) with strictly downward dependencies and **no enforced dependency inversion**. Fills the exclusive `architecture-style` slot as the low-ceremony baseline (structure without interface indirection or a composition root).

Single difference from its three slot-siblings (`onion-architecture`, `hexagonal-architecture`, `clean-architecture`): those invert the persistence boundary so business logic depends on nothing concrete; `classic-layered` lets domain/business logic depend **directly** on data-access. Pick it when that coupling is an acceptable price for less ceremony.

- **`domain-driven-design`**: owns *what* lives in the domain layer (aggregates, entities, value objects, invariants, ubiquitous language); tactical DDD works here, though an infrastructure-free domain composes better with inversion siblings.
- **`design-patterns-gof`**: object-level patterns inside a layer; **`enterprise-integration-patterns`**: between-system messaging.
- **`modularity-and-encapsulation`**: Boundary Check enforces import rules; this concern defines the rule only.

## Components

- **Presentation**: UI, HTTP controllers/handlers, view models, request parsing; depends on layer below.
- **Application / service**: use-case orchestration and transaction boundaries; depends on domain and DAL.
- **Domain / business logic**: business rules and domain types; depends **downward** on concrete DAL/ORMs, not domain-declared interfaces.
- **Data-access layer (DAL)**: repositories/DAOs, ORM mapping, queries, DB client; bottom of stack.
- **(Optional) shared / cross-cutting**: thin logging/config/utilities; must not become a shared-types dumping ground (`modularity-and-encapsulation` wins).

## Constraints

- **Downward, acyclic, adjacent dependencies**: each layer depends only on the layer directly beneath it (or any lower layer only if a relaxed/open-layer policy is explicitly recorded). Lower layers MUST NOT depend on higher layers. Presentation MUST NOT bypass application/domain to call DAL or touch persistence directly.
- **No enforced dependency inversion (defining trade-off)**: domain/business logic may depend directly on concrete repository/ORM types; domain-declared persistence interfaces and a composition root / DI container are optional. If this coupling is unacceptable, select an inversion sibling.
- **Behavior in the right tier**: business rules live in domain/application layers — never in controllers (fat controllers) or DAL (logic-in-SQL / fat stored procedures).

## Drift Signals (anti-patterns to reject in review)

- Presentation imports/calls DAL directly, bypassing application/domain (reach-through)
- Lower layer imports higher layer (e.g., DAL imports controller or view model)
- Business rules in controllers or SQL/stored procedures
- God-service or anemic domain with one tier holding all logic
- Domain-declared persistence interfaces + composition root for datastore swappability → paying for inversion; re-select `onion`/`hexagonal`/`clean`

## When to use

Select for `architecture-style` on thin CRUD / forms-over-data apps, throwaway/short-lived tools, or when a team wants the lowest-ceremony baseline and accepts business→DAL coupling (no datastore swap or isolated domain testing needed — KISS/YAGNI default; `areas: all`). Do **not** select when non-trivial business logic needs infrastructure independence, swappable infrastructure, or isolated domain testing — pick `onion`, `hexagonal`, or `clean`.

## Artifact Impact

- TD: presentation→application→domain→data-access tiers, downward dependencies, accepted business→data-access coupling trade-off

## ADR References

No ADR for selection or filling `architecture-style` (`concerns.md` records it); write an ADR only on constraint deviation.
