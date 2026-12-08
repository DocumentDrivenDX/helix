---
title: "Enterprise Application Patterns (PoEAA)"
slug: enterprise-application-patterns
generated: true
aliases:
  - /reference/glossary/concerns/enterprise-application-patterns
---

**Category:** Architecture · **Areas:** api, data

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **how domain logic is organized** and **how objects move
to and from a data source** in an enterprise application — the load-bearing
PoEAA choices and the machinery they pull in. They sit beside
`domain-driven-design` (domain semantics — what the model *means*),
`onion-architecture` (the layering these patterns fill), and `design-patterns-gof`
(generic OO mechanics); they do not restate those concerns. Their job is to keep
the **domain-logic and data-source patterns matched to the actual complexity,
recorded, and not over-built** (KISS/YAGNI).

## Discover

- The domain-logic pattern MUST be chosen against the **assessed complexity of
  the business logic**: **Transaction Script** for simple, mostly independent
  operations; **Domain Model** when the rules, cases, and interactions are
  genuinely complex; **Table Module** only when a record-set–centric stack/UI
  justifies it.
- You SHOULD start with the **simplest** organization the logic warrants and
  refactor *toward* a Domain Model when complexity actually arrives — not stand up
  a Domain Model speculatively for a thin surface.
- A **Service Layer** SHOULD be introduced only when **multiple clients** (UI,
  API, batch, integration) need the same operations or a single
  transaction/orchestration seam is required — not as a reflexive passthrough over
  a single caller.
- The **session-state** placement (client / server / database) SHOULD be a
  recorded choice driven by state size, statelessness/affinity needs, and
  survive-restart requirements — not an accident of the framework.

## Frame

- The chosen domain-logic organization MUST be stated in the TD.
- The **Active Record vs Data Mapper** decision MUST be made explicitly and
  **stated in the TD** — it MUST NOT be left as an implicit ORM default.
- Choose **Active Record** when domain logic is **simple and maps closely to the
  table structure** and coupling row + logic is an acceptable trade. Choose **Data
  Mapper** when the domain model is **rich and must stay independent of the
  schema/persistence**.
- When `domain-driven-design` is also selected, **Data Mapper is the expected
  data-source pattern** — it is the mechanism that keeps the domain model ignorant
  of the database and lets repositories return aggregates in domain terms.
  Choosing Active Record under DDD is a deviation and MUST be justified in an ADR.

## Design

- A rich Domain Model MUST NOT be placed on Active Record such that business rules
  bend to the table shape or SQL/row concerns leak into domain objects.
- The **technical-design** reflects the chosen data-source layer + domain-logic
  organization, and the **data-design** reflects how that pattern maps objects to
  the schema.
- **Remote Facade** and **Data Transfer Object** MUST be introduced only at a real
  **process/network boundary**; they MUST NOT be added inside a single process
  where fine-grained calls are free.

## Build

- When a Data Mapper backs a non-trivial Domain Model, **Unit of Work** (one
  coordinated commit + concurrency resolution) and **Identity Map** (one in-memory
  identity per row per session) MUST be provided — normally by the ORM, not
  hand-rolled as per-object immediate writes.
- **Lazy Load** SHOULD be used where eager-loading a whole graph is wasteful, with
  attention to N+1 read patterns.

## Test

- The **domain-logic organization** (Transaction Script vs Domain Model vs Table
  Module) is stated in the TD and matches the assessed complexity — no Domain
  Model + Data Mapper + Unit of Work wrapped around a thin CRUD surface, and no
  Transaction Script left to accrete sprawling rules it has outgrown.
- The **Active Record vs Data Mapper** decision is stated in the TD (not an
  implicit ORM default); under `domain-driven-design`, Data Mapper is used or
  Active Record is justified in an ADR.
- No **rich Domain Model on Active Record** with rules bending to the table, and
  no ORM rows / Active Record instances surfacing as the domain's public types
  under DDD (persistence not leaking into the domain).
- A Domain Model on a Data Mapper is backed by **Unit of Work + Identity Map**
  (typically the ORM) — not per-object immediate writes that reintroduce N+1
  writes, lost updates, or duplicate in-memory identities.
- **Remote Facade / DTO** appear only where a real remote boundary is crossed —
  no distribution ceremony inside a single process.
- The **technical-design** reflects the chosen data-source layer + domain-logic
  organization, and the **data-design** reflects how that pattern maps objects to
  the schema.
- Every pattern present is named to match the mechanic actually implemented (no
  one-method "Service Layer", no row-returning "Repository") and routes domain
  meaning, macro layering, and generic OO mechanics to their owning concerns.

## Cross-cutting

### Staying in your lane

- When a construct carries **business meaning** (an aggregate, an invariant, a
  ubiquitous-language name), the domain semantics belong to
  `domain-driven-design`; PoEAA describes only the persistence/orchestration
  **mechanics**. For **Repository** and **Service Layer**, name the domain meaning
  per DDD and let this concern own the persistence/orchestration machinery.
- The patterns here fill layers; **which layer code lives in and the dependency
  direction** belong to `onion-architecture` and MUST NOT be restated. A **generic
  intra-process OO collaboration** is `design-patterns-gof`, not a PoEAA pattern.
