---
title: "CQRS (Command Query Responsibility Segregation)"
slug: cqrs
generated: true
aliases:
  - /reference/glossary/concerns/cqrs
---

**Category:** Architecture · **Areas:** data, api

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **separating the write model (commands) from the read
model(s) (queries) within a bounded context, and managing the consistency
between them**. They do **not** govern what the domain model is
(`domain-driven-design` — the write model IS the aggregate), how state is
persisted as truth (`event-sourcing` — the event log and its replay/projection
rules), or how the service exposes itself on the wire (`api-style` — the
read/write split is internal, not the contract). When a rule references the
aggregate, defer to DDD; when it references the event store / projections as the
source of truth, defer to event sourcing. Apply these **per bounded context**
that selected CQRS — not to every context in the product.

## Discover

- Confirm the context **earns** CQRS: a **collaborative** domain (many concurrent
  writers), a **task-based UI** (intents map to commands), **divergent read vs.
  write shape/scale**, or a genuinely **complex** domain where one model serves
  neither side. If it is simple CRUD read the same way it is written, do **NOT**
  apply CQRS — use a single model (record the decision; Fowler: CQRS adds risky
  complexity, it is difficult to use well).

## Frame

- Choose and **state the consistency model in the TD**: **synchronous**
  (read model updated in the write transaction — strongly consistent, simpler,
  same store) vs. **eventually consistent** (read model updated out-of-band,
  separate store — scalable, but a stale-read window). Name the **bounded
  context**, the **decisive signal**, and (if eventually consistent) the
  **synchronization path** and the **staleness window** consumers must tolerate.
- A **synchronous** consistency model (read model updated in the write
  transaction, same store) is the simpler choice when strong read-after-write is
  required; prefer it unless the asymmetry/scale signal justifies the
  eventually-consistent separation. Whichever is chosen MUST match the TD.
- The selection MUST drive the artifacts: the **technical-design** SHOULD show
  separate command/query models, the projection/read-model, and the
  eventual-consistency handling; the **data-design** SHOULD show the read schema
  distinct from the write schema and how they stay in sync.

## Design

- The model handling **commands** (state changes) MUST be **distinct** from the
  model serving **queries** (reads) within the CQRS-selected context — not one
  model doing both.
- A **command** MUST change state and return **no query data**; a **query** MUST
  return data and **never** change state. An operation is one or the other — a
  method that mutates *and* returns the mutated view conflates the sides.
- Queries MUST read from the **read model / projection**, NOT by loading
  write-model aggregates to read fields off them.
- The **write model** carries the full command-processing stack — input
  validation, business validation, invariants — and IS the
  `domain-driven-design` aggregate (defer there: a command loads the aggregate,
  calls a root method that guards the invariant, persists; one aggregate per
  transaction).
- The **read model MUST return DTOs / view objects with no domain logic** — no
  invariants, no business rules, no validation stack. It is denormalized and
  query-shaped, optimized for retrieval.
- Commands MUST be named for the **business task / intent** (`BookHotelRoom`,
  `RateProduct`, `SubmitOrder`), capturing user intent — NOT anemic field
  setters (`SetReservationStatusToReserved`).
- Command **granularity SHOULD be chosen to reduce conflicting concurrent
  requests** in collaborative domains (a command scoped to a meaningful task
  conflicts less than a coarse "save everything").

## Build

- When the read model is **eventually consistent**, the UI/consumers MUST be
  designed for the **staleness window**: no read-your-write assumption across the
  read/write boundary; acting on a possibly-stale read is handled deliberately
  (re-validate on the command side, optimistic UI with reconciliation, etc.).
- When read and write use **separate stores**, a defined synchronization path
  MUST keep them in sync (commonly: the write side publishes an update event the
  read side consumes). Because a broker and a database usually cannot enlist in
  one distributed transaction, the path MUST tolerate failures, duplicates, and
  retries.
- Projection / read-model update handlers MUST be **idempotent** — applying the
  same update event twice yields the same read-model state and fires any side
  effect at most once.

## Test

- CQRS is **scoped to the bounded context(s) that earn it** (collaborative /
  task-based UI / divergent read-write shape-or-scale / complex domain);
  simple-CRUD contexts use a single model — verifiable that CQRS is not applied
  whole-system or to thin CRUD.
- **Commands and queries are segregated and pure** within the context: no command
  returns query data, no query mutates state, and queries read the **read model**
  rather than loading write-model aggregates.
- The **write model holds the logic** (validation + invariants, as the DDD
  aggregate) and the **read model holds none** (denormalized DTO/projection, no
  domain logic) — verifiable that no business rule lives in the read side.
- Commands are **named for the business task** (intent-bearing), not anemic field
  setters.
- The **consistency model is stated in the TD** (synchronous shared-store vs.
  eventually-consistent separate-store) and the implementation matches it.
- When **eventually consistent**, consumers tolerate the **staleness window** (no
  read-your-write assumption across the boundary) and the **projection updater is
  idempotent** and failure/duplicate-tolerant; separate stores have a defined
  synchronization path.
- Selecting CQRS is reflected in the artifacts: the **technical-design** (read/write split +
  consistency model, separate command/query models + projection +
  eventual-consistency handling), and the **data-design** (read schema distinct
  from write schema + sync path) — verifiable that the selection is not silent
  drift.

## Cross-cutting

### Boundary with neighbors

See `concern.md` for the canonical Boundary (vs `domain-driven-design`,
`event-sourcing`, `api-style`). Idempotent projection updates here are the
same property `enterprise-integration-patterns` requires of consumers under
at-least-once delivery — defer there for the cause, apply it here to the
read-model update path. When composed with event sourcing, the event store
becomes the write model / source of truth and the projections the read side;
the immutability/replay/rebuild rules are `event-sourcing`'s — not restated
here.
