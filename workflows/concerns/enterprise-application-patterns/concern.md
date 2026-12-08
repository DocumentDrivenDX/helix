# Concern: Enterprise Application Patterns (PoEAA)

## Category
architecture

## Areas
api, data

## Boundary

Owns Fowler's PoEAA organization mechanics: domain-logic organization, data-source architecture (Active Record vs Data Mapper), O/R behavioral machinery, distribution, and session state.

- **`domain-driven-design`**: domain *semantics* (aggregates, invariants, ubiquitous language); PoEAA owns *persistence/orchestration mechanics*. Seams: **Repository** (DDD = aggregates; PoEAA = Data Mapper/Query Object/Identity Map), **Service Layer** (DDD = domain services; PoEAA = operation/transaction boundary), **Data Mapper** (enables DDD's persistence-ignorant domain).
- **`design-patterns-gof`**: generic intra-process OO mechanics (Strategy, Adapter, Observer); PoEAA owns enterprise layer/data-source patterns (Data Mapper ≠ Adapter; UoW ≠ Memento).
- **`onion-architecture`** (`hexagonal`/`clean`/`classic-layered`): macro layering & dependency direction; PoEAA owns patterns filling those layers.

## Components

| Pattern | Family | Trigger / Intent |
|---|---|---|
| **Transaction Script** | Domain logic | Procedure per request; simple, independent logic (cheapest start) |
| **Domain Model** | Domain logic | Behavior-rich object web; complex rules, cases, interactions |
| **Table Module** | Domain logic | One instance/table over record set; moderate logic + tabular UI |
| **Service Layer** | Domain logic | Shared operation + transaction seam across clients (UI/API/batch) |
| **Table / Row Gateway** | Data source | Gate table access (w/ Table Module) or single row without domain logic |
| **Active Record** | Data source | Row + persistence + logic in one object; simple ~1:1 table logic |
| **Data Mapper** | Data source | Separate mapper keeping domain & DB mutually ignorant; enables Domain Model / DDD |
| **UoW / Identity Map** | O/R behavioral | Atomic commit + concurrency; load each row once/session (pairs w/ Data Mapper) |
| **Lazy Load / Query Obj** | O/R | Defer loading unused subgraphs; dynamic queries in domain terms |
| **Remote Facade / DTO** | Distribution | Coarse facade + bundled transfer object across real network boundaries |
| **Client/Server/DB Session** | Session | Client (small, stateless), Server (large, affinity OK), DB (durable/shared) |

## Constraints

- **Match complexity (KISS/YAGNI)**: select from triggers, never by habit. Transaction Script for simple ops; Domain Model only for complex rules. Never wrap thin CRUD in Domain Model + Data Mapper + UoW; refactor outgrown Transaction Scripts.
- **Record Active Record vs Data Mapper in TD**: never leave data-source choice to ORM defaults. Active Record fits simple ~1:1 logic; Data Mapper keeps rich Domain Models persistence-ignorant. Rich Domain Model on Active Record is a mismatch; under `domain-driven-design`, **Data Mapper is expected** (Active Record requires an ADR).
- **Pair UoW & Identity Map with Data Mapper**: non-trivial Domain Models on Data Mapper need UoW + Identity Map (usually via ORM) — avoid per-object immediate writes.
- **Distribute only at real remote boundaries**: Remote Facade and DTO apply only across process/network boundaries, never intra-process (First Law of Distributed Objects).
- **Stay in mechanics lane**: route business meaning to `domain-driven-design`, layering to `onion-architecture`, generic OO to `design-patterns-gof`.

## Drift Signals (anti-patterns to reject in review)

- Domain Model + Data Mapper + UoW on thin CRUD, or sprawling outgrown Transaction Script
- Active Record vs Data Mapper left implicit by ORM with no TD statement
- Rich Domain Model on Active Record, or ORM rows/gateways exposed in domain under DDD
- Data Mapper doing per-object immediate writes without UoW/Identity Map
- DTOs / Remote Facades introduced inside a single process
- PoEAA replacing `domain-driven-design`, `onion-architecture`, or `design-patterns-gof`
- Unrealized pattern name (passthrough "Service Layer"; "Repository" returning raw rows)

## When to use

Enterprise apps with non-trivial persistence and an explicit domain-logic-to-data-source mapping choice. Non-exclusive (no slot), `areas: api, data`; compose with `domain-driven-design`, `onion-architecture`, `design-patterns-gof`, and stack/ORM concern.

Do **not** select for thin CRUD admin tools, glue scripts, or read-only/marketing sites where Transaction Script or plain Active Record suffices (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: data-source layer (mapper/UoW/Identity Map), Service Layer boundary, distribution/session placement; domain-logic org and Active Record vs Data Mapper choice
- DATA_DESIGN: how the chosen pattern maps domain objects to the schema

## ADR References

No ADR to select (`concerns.md` records it); ADR only on deviation (e.g., Active Record under `domain-driven-design`). TD records domain-logic org, Active Record vs Data Mapper, UoW/Identity Map, distribution boundaries, and session placement (propagating to `technical-design` and `data-design`).
