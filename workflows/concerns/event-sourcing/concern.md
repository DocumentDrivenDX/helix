# Concern: Event Sourcing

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
