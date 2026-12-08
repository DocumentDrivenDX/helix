# Concern: CQRS (Command Query Responsibility Segregation)

## Category
architecture

## Areas
data, api

## Boundary

Owns **splitting writes and reads into separate models inside one bounded context**: a write model handling commands/invariants, denormalized read models returning logic-free DTOs, the sync/projection path, and the consistency model (synchronous shared-store vs. eventually-consistent separate stores).

- **`event-sourcing`**: owns append-only event-log persistence, replay, snapshots, and upcasting. Independently adoptable companion; when composed, the event store is the write side and projections are the read side.
- **`domain-driven-design`**: owns aggregates, invariants, and one-aggregate-per-transaction. CQRS's write model *is* the DDD aggregate; queries bypass it to read projections.
- **`api-style`**: owns the wire contract (REST/GraphQL/gRPC, errors, versioning). CQRS is an internal split — one API surface can front both commands and queries.

## Components

| Component | Contract |
|---|---|
| **Command & handler** | Intent-named task (`BookHotelRoom`, not `SetStatusReserved`), sized to reduce concurrent conflicts; validates/mutates the write aggregate; returns no query data (often async via queue). |
| **Write model** | Transaction-optimized DDD aggregate holding all domain logic and invariants. |
| **Query & handler** | Thin, read-only; never mutates state; bypasses aggregates and returns a DTO straight from the read model. |
| **Read model / projection** | Denormalized, query-shaped view with zero domain logic/validation (separate schema, replica, document store, or event-sourced projection). |
| **Projection updater** | Same-transaction update (shared store) or async publish-event → idempotent update (separate stores). |
| **Consistency model** | Explicit TD choice: synchronous (shared store) vs. eventually consistent (separate stores, explicit staleness window). |

## Constraints

- **Explicit consistency & fallible sync**: state synchronous vs. eventually consistent in the TD. For async separate stores, design UI/consumers for the staleness window (no cross-boundary read-your-write), make updaters idempotent for retries/duplicates, and never assume a DB+broker distributed transaction.
- **Per-context scope**: apply only to bounded contexts whose read/write needs diverge; leave simple CRUD single-model.

## Drift Signals (anti-patterns to reject in review)

- Shared model serving commands and queries in a CQRS context → split models or drop CQRS
- Mutating query or command returning a view object → enforce command/query purity
- Domain logic, invariants, or validation in the read model → thin DTOs only
- Read side loading write-model aggregates to project fields → query the read model
- Separate stores without a sync path or assuming DB+broker transactionality → define idempotent publish-and-project sync
- UI assuming read-your-write across an eventually-consistent boundary → handle staleness or choose synchronous consistency
- Non-idempotent projection updater → enforce idempotency
- Anemic field-setter commands (`SetXTo3`) → name for business intent
- CQRS applied whole-system or to thin-CRUD contexts → scope per bounded context
- CQRS selected without TD/DATA_DESIGN updates (split, consistency model, read schema) → drift

## When to use

Select per bounded context when one model compromises both sides: **collaborative domains** (concurrent edits, conflict reduction), **task-based UIs** (book/approve/cancel commands vs. CRUD edits), **asymmetric read/write shape or scale** (independent schema/scaling), or **complex domains** where command invariants and query views diverge.

Non-exclusive (no slot), per bounded context; `areas: data, api`. Composes with `domain-driven-design`, `event-sourcing`, and `api-style`.

**Do not select** for simple CRUD contexts where read and write shapes match — a single model + conventional API avoids risky complexity (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: separate command/query models, projection/read-model, eventual-consistency handling (staleness, idempotent updates); states the read/write-split decision and consistency model (synchronous shared-store vs eventually-consistent separate-store)
- DATA_DESIGN: read schema (denormalized/materialized view/replica) distinct from write schema + write→read sync
- TEST_PLAN: idempotent projection updater + read-side reflects committed writes within the staleness window

## ADR References

No ADR needed for selection (`concerns.md` records it); write an ADR only for constraint deviations. TD states bounded context, decisive signal, consistency model (plus sync path and staleness window if async), and single-model CRUD contexts. Material uncertainty over read/write divergence is a `tech-spike` (see `workflows/references/concern-resolution.md`).
