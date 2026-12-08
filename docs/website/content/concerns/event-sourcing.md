---
title: "Event Sourcing"
slug: event-sourcing
generated: true
aliases:
  - /reference/glossary/concerns/event-sourcing
---

**Category:** Architecture · **Areas:** data

## Description

## Category
architecture

## Areas
data

## Boundary

Owns **persisting a slice of state as an append-only ordered event log as the system of record**, deriving current state via replay/rehydration, snapshots, rebuildable projections, idempotent handling, and event schema evolution.

- **`domain-driven-design`**: aggregates, invariants, and emitted domain events. ES changes only load/save (replay/append); aggregate root stays invariant gatekeeper (one aggregate/tx).
- **`enterprise-integration-patterns`**: cross-context transport (channels, routers, delivery). Stored domain events (in-context truth) differ from integration messages (wire fan-out).
- **`architecture-style` filler**: layering/dependency direction; event store is an outer-ring adapter behind an inner repository port.
- **`sample-data`**: seed variety/edge cases; for ES slices, seeds are appended events (not current-state rows) so projections rehydrate.
- **`cqrs`** (companion): write side appends events, read side queries projections; ES owns the log and projections, not full CQRS.

## Components

| Component | Contract |
|---|---|
| **Event** | Immutable past-tense intent (`SeatsReserved`, `OrderCanceled`, `EmailOpened`) — not state snapshots (`RemainingSeatsChanged to 42`). |
| **Event store** | Append-only truth: per-entity eventstream, append + read-by-stream + optimistic-concurrency append (*not* a broker like Kafka). |
| **Rehydration & snapshot** | Derive state by replaying from event zero or latest snapshot (every *N* events; regenerable optimization). |
| **Projection / read model** | Disposable, rebuildable view built by handlers (never edited in place); CQRS read side. |
| **Event handler** | Updates projections, fires side effects, or publishes integration events; idempotent under at-least-once delivery (sequence tracking / repeatable mutations; at-most-once side effects). |
| **Compensating event** | Only undo/correction: append a reversal (`ReservationCanceled`), keeping history intact. |
| **Version + upcaster** | Version tag + deserialization-time upcaster converting old schemas on replay without mutating stored events. |

## Constraints

- **Log is truth, not CRUD-plus-audit**: never edit/delete stored events in place (in-place rewrite is last-resort migration only); no authoritative current-state table sits behind the log.
- **Eventual consistency & ordering**: consumers tolerate projection lag (no cross-projection read-your-write); enforce per-entity order via optimistic concurrency (reject, reload, retry).
- **PII vs. immutability**: satisfy erasure without deleting events — keep PII outside the stream (referenced by ID) or crypto-shred (delete per-subject key).

## Drift Signals (anti-patterns to reject in review)

- Stored event edited/deleted in place → append compensating event
- Authoritative current-state table with events as side audit log → CRUD-plus-audit, not ES
- Snapshot/cache treated as authority or non-regenerable → stream is truth
- Projection holding unrebuildable data or edited in place → delete and replay from event zero
- Non-idempotent handler (double-apply / duplicate side effect) → enforce idempotency
- Unversioned events or no upcasting path → add version + upcaster
- State-snapshot events (`XChangedTo42`) instead of intent (`TwoSeatsReserved`) → capture intent
- Message broker (Kafka, etc.) used as event store → use event store with per-entity streams + optimistic concurrency
- ES applied to thin lookup CRUD without history needs → use current-state storage

## When to use

Select for **domain slices where change sequence is valuable**: audit/history or temporal queries ("state as of date X"); change-stream products (ledgers, financial transactions, order/booking lifecycles, activity timelines, lead/engagement streams like open/click/bounce); high write contention; or naturally event-emitting domains.

Non-exclusive (no slot), per slice ("don't event-source everything"); `areas: data`. Composes with `domain-driven-design`, `architecture-style`, `cqrs`, `sample-data`.

**Do not select** for thin CRUD without history needs, static lookup data (catalogs, config), prototypes/short-lived tools, strong read-your-write views, or teams adopting event-driven patterns blind (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: event store, rehydration/replay, projections/read-models, idempotent handlers, upcasters; states the event-sourced slice, event store, snapshot/upcasting strategy and eventual-consistency window
- DATA_DESIGN: append-only eventstream as system of record; projections are rebuildable views
- TEST_PLAN: replay rebuilds state; idempotent handler (no double-apply); compensating-event correction

## ADR References

No ADR needed for selection (`concerns.md` records it); write an ADR only for constraint deviations (e.g. in-place event migration). TD records slice, audit/history/temporal justification, event store, snapshot/upcasting strategy, and projections + eventual-consistency window.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **persisting a slice of state as an append-only log of
events that is the source of truth**, deriving current state by replay. They do
**not** govern what the domain model is (`domain-driven-design`), how the code
layers (the selected `architecture-style` filler), or how messages move between systems
(`enterprise-integration-patterns`). When a rule references the aggregate, defer
to DDD for the modeling; this concern asserts how that aggregate is persisted
and rehydrated. Apply these **per domain slice** that selected event sourcing —
not to every entity in the product.

## Decide the slice before applying

- Confirm the slice **earns** event sourcing: a hard audit/history requirement,
  temporal queries, value-bearing change streams (ledger, lifecycle, activity /
  engagement timeline), or high write-contention conflict avoidance. If it is
  thin CRUD with no history need, mostly-static reference data, or a short-lived
  prototype, do **not** event-source it — use current-state storage (record the
  decision; "don't event-source everything").
- Name the **aggregate / entity** whose eventstream this is (its boundary is the
  DDD aggregate's — defer to `domain-driven-design`), the **event store**, the
  **projections** to build, and the **eventual-consistency window** consumers
  must tolerate. State these in the TD.

## Model events as immutable, intent-bearing facts

- Events are **named in the past tense** and capture **business intent**, not
  just a resulting value: `TwoSeatsReserved` / `OrderCanceled`, MUST NOT be
  `RemainingSeatsChangedTo42`. State-snapshot events reduce the store to a
  meaningless change log.
- An event, once appended, is **immutable**: its data MUST NOT be updated or its
  record deleted. (Schema *shape* may evolve via versioning/upcasting — that does
  not mutate stored events; see below.)
- Each event carries a **version** identifier (in the envelope or the type name)
  so consumers can select handling logic and upcasters can transform it.

## Append-only store as the source of truth

- The event store is the **authoritative system of record**. A state change is
  recorded **only** by **appending** a new event — never by an in-place
  update/delete of a stored event.
- **Current state is derived by replaying events, not stored as the authority.**
  Do NOT keep an authoritative current-state table behind the log; any
  current-state representation is a derived, disposable view.
- To undo or correct, **append a compensating event** (`ReservationCanceled`
  compensating `SeatsReserved`); the original event stays. In-place rewrite of
  stored events is a last-resort migration only, recorded as an ADR deviation —
  not a routine correction.
- Per-entity event **order** is preserved; concurrent appends to one stream are
  arbitrated by **optimistic concurrency** (reject-on-conflict → reload →
  reevaluate → retry), never by overwriting.

## Rehydrate from the stream; snapshot only as a cache

- Derive an entity's current state by **replaying its eventstream** in order and
  applying each event. The command path is: load (replay) → run business logic
  on the aggregate → append new events.
- Where replay cost is material, take a **snapshot** every *N* events and
  rehydrate from the latest snapshot + the tail of events after it. A snapshot
  is an **optimization, not the truth** — it MUST be regenerable from the
  eventstream, and the eventstream remains authoritative.

## Build projections that are rebuildable and idempotent

- Every projection / read model is **rebuildable from the event log alone** —
  deleting it and replaying the stream reconstructs it. Nothing of record lives
  **only** in a projection.
- Do **not** edit a projection in place to correct it; a change to a projection
  means **replaying from event zero forward**.
- Projection updates / event handlers are **idempotent** — at-least-once
  delivery means the same event can arrive twice; processing a duplicate MUST
  yield the same state and fire any side effect at most once. Track the last
  processed sequence number per consumer, or design inherently repeatable
  mutations.
- Treat projections as **eventually consistent** with the write side; design the
  UI/consumers for the lag. Do not assume read-your-write across the projection
  boundary.

## Evolve event schema by versioning + upcasting

- Handle schema evolution **without mutating stored events**:
  - **Tolerant deserialization** for additive, non-breaking changes (ignore
    unknown fields, default missing ones).
  - **Upcasting** for breaking changes — a transform from an older version to the
    current one applied **on replay/deserialization**, chainable so application
    code handles only the latest shape. Stored events stay unchanged.
- In-place migration (rewriting stored events to the new schema) breaks
  immutability and the audit trail — last resort, ADR-recorded.

## Handle personal data under immutability

- Plan erasure up front: keep personal data **outside** the eventstream
  (referenced by id, deletable independently) or **crypto-shred** (per-subject
  key, delete the key). Do NOT plan to delete events to satisfy a
  right-to-be-forgotten request.

## Boundary with neighbors

See `concern.md` for the canonical Boundary (vs `domain-driven-design`,
`enterprise-integration-patterns`, the selected `architecture-style` filler, `sample-data`, and
the **CQRS** companion). Idempotent application of events here is the same
property `enterprise-integration-patterns` requires of consumers under
at-least-once delivery — defer there for the channel-delivery rule, apply it
here to projection/read-model updates. The event store is a real event store
(per-entity stream reads + optimistic concurrency), not a message broker
standing in as the system of record.

## Quality Gates

- Stored events are **immutable and append-only** — verifiable that no code path
  performs an in-place update or delete of a stored event; corrections are
  compensating events.
- The **event log is the source of truth**: current state is **derived by
  replaying events**, not stored as the authority (no authoritative
  current-state table behind the log; snapshots are a cache, regenerable from the
  stream).
- **Projections are rebuildable from the event log alone** — deleting a
  projection and replaying reconstructs it; nothing of record lives only in a
  projection.
- **Event application is idempotent** (duplicate delivery yields the same state /
  at-most-once side effect) and **events carry a version** with an upcasting (or
  tolerant-deserialization) path so schema evolves without rewriting stored
  events.
- Per-entity event **order is preserved** and concurrent appends are arbitrated
  by **optimistic concurrency**, not overwrite.
- Projections are treated as **eventually consistent**; consumers tolerate the
  window (no read-your-write assumption across the projection boundary).
- Event sourcing is **scoped to the slice that earns it** (audit/history/temporal
  /value-bearing stream); thin-CRUD / static-reference slices use current-state
  storage instead.
