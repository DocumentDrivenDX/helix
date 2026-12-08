# Concern: Usage Metering (usage-based billing)

## Category

revenue-integrity

Financial-grade, **not** `observability`: telemetry is best-effort/sampled, whereas billing miscounts lose revenue (under-count) or overcharge (over-count).

## Areas

api, backend, data

## Boundary

Owns **exact, idempotent, auditable metering of every billable action and reconciliation against billing**. Composable (no slot):

- **`o11y-otel`**: operational traces/metrics/logs (best-effort, sampled); `log.info(...)` or Prometheus counters are **not** meter events — emit both separately on billable paths.
- **`event-sourcing`**: append-only persistence (recommended immutable ledger, optional/composable); this concern owns reconstructibility/replayability.
- **`enterprise-integration-patterns`**: integration transport (idempotent-receiver, at-least-once emission); this concern owns financial exactness across that edge.
- **`domain-driven-design`**: names usage events (`ApiCallMetered`, `SeatProvisioned`) in ubiquitous language; this concern adds financial capture, idempotency, and reconciliation rules.

## Components

| Stage | Obligation & gotcha |
|---|---|
| Capture | Emit on the **live billable completion path** (never an uncalled helper): subject (customer/tenant), quantity, meter/event name, timestamp, **dedupe key** |
| Idempotency key | Stable deterministic key or persisted UUID end-to-end across retries/at-least-once delivery (Stripe `identifier` ≥24h rolling window; OpenMeter CloudEvents `id`+`source`) |
| Aggregation | Rollup via `SUM`, `COUNT`, `MAX`, `UNIQUE_COUNT`, `LAST` — **gotcha**: `MIN`/`MAX` tolerate duplicates; `SUM`/`COUNT` do **not** and require capture-time dedupe |
| Rating / pricing | Deterministic, reconstructible pricing over aggregates (tiers, volume, included quotas, overage) |
| Billing emission | Idempotent push (Stripe meter events/usage records, Lago, OpenMeter) carrying dedupe key; prefer **delta writes** so re-emits never re-bill |
| Reconciliation | Scheduled check of metered total vs independent count (raw ledger or billing total) with tolerance alerts; billed quantities trace to retained source events |

## Constraints

- **Financial-grade & live-wired**: exact, idempotent, auditable meter events on the real completion path; logs/counters never substitute and an uncalled helper is a silent revenue leak.
- **Idempotent replay**: enforce dedupe at capture (ledger uniqueness) and emission (`identifier` window) so retries meter once.
- **Invoice-parity reconciliation**: reconcile against an independent count before invoice close, alert past tolerance, and retain raw usage records for audit/dispute.
- **Late/out-of-order & corrections**: handle late events via a defined lateness window or explicit adjustment (never silently drop/mis-attribute); backfills are recorded compensating adjustments, never in-place mutations.

## Drift Signals (anti-patterns to reject in review)

- `recordUsage` / `meter()` / `trackUsage` defined but uncalled on live request/job path → revenue leak; wire and verify live
- Billable action completes without emitting a meter event → revenue leak; add capture
- Missing or retry-unstable dedupe key → double-count risk; carry stable key end-to-end
- Retried/duplicate action meters twice → enforce capture + emission dedupe
- `log.info(...)` or metrics counter used as billing truth → emit real meter event
- No reconciliation vs independent count, or un-triaged divergence → add loop + tolerance alarm
- Late/out-of-order events silently dropped or mis-attributed → apply lateness window or adjustment
- Backfill/correction mutates past usage in place → record compensating adjustment
- `SUM`/`COUNT` built over non-deduped capture → fix dedupe first

## When to use

Products with **usage-based, consumption, metered, or seat-overage billing** (API calls, tokens, compute-seconds, events processed, storage, active seats with overage). Composable (no slot); `areas: api, backend, data`. Compose with `enterprise-integration-patterns`, `domain-driven-design`, optional `event-sourcing`, and `verification` (proves live wiring).

Do **not** select for flat-fee or seat-only-with-no-overage subscriptions, free products, or non-commercial/internal tools where usage does not drive a charge.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: capture on real path / idempotency key / aggregation / rating / emit / reconcile; states the metering + billing model (aggregation function, idempotency, emission, reconciliation)
- FEAT: which actions are billable and the meter each emits
- DATA_DESIGN: usage/meter event ledger with dedupe key, retained for audit
- TEST_PLAN: retried action meters once (idempotency) + metered-total reconciliation

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation.
