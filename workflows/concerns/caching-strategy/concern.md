# Concern: Caching Strategy

## Category
architecture

## Areas
data, api

## Boundary

Owns **deliberate server-side caching** — read/write pattern, invalidation/TTL, staleness budget, stampede protection, and non-cache exclusions:

- **Performance NFR** (PRD requirement): owns the latency/throughput target; caching is one means to hit it — never cache without an NFR.
- **`resilience`**: owns degradation/failure isolation (timeouts, retries, circuit breakers, fallbacks); a cache may compose as a stale fallback or cause miss storms, but caching ≠ resilience.
- **`relational-data-modeling`** (`datastore` slot): owns the authoritative system of record; cache holds a derived, disposable copy and origin always wins.
- **`api-style`**: owns HTTP cache headers and ETags; this concern owns server-side caches.

## Components

| Mechanism | Role & trade-off |
|---|---|
| Cache-aside (lazy) | App loads origin on miss and owns invalidation; default pattern, miss-path stampede risk |
| Read-through | Cache/client loads origin transparently on miss; uniform read path |
| Write-through | Sync write through cache to origin; fresh reads, higher write latency |
| Write-behind | Async flush to origin; fast/batched writes, adds durability/consistency window (crash data-loss risk) |
| TTL / Explicit invalidation | TTL bounds staleness (TTL *is* the staleness budget); explicit write/event invalidation is tighter but must cover every write path |
| Stampede protection | Guards hot keys on expiry/cold start: single-flight/coalescing, early/probabilistic refresh, jittered TTLs, brief negative cache for absent keys |
| What NOT to cache | Always-fresh data (authz, action-gating balances/quotas, read-your-write), per-request unique data, highly volatile data |

## Constraints

- **NFR-justified**: tie every cache to a named PRD latency/throughput NFR on a measured read-heavy hot path or expensive computation; no NFR = no cache (KISS/YAGNI).
- **Explicit policy**: state invalidation/TTL, staleness budget, and consistency trade-off per dataset; explicitly name and accept write-behind's durability window.
- **Correctness first**: never serve stale-sensitive reads from a stale-capable cache (omit or prove freshness via sync write-through); cache is never system of record.
- **Stampede-safe hot keys**: guard hot keys against concurrent miss dogpiles.

## Drift Signals (anti-patterns to reject in review)

- Cache with no performance NFR or measured hot path → premature caching; remove or tie to NFR
- Cache with no invalidation policy and no TTL → define TTL/invalidation + staleness budget
- Stale-sensitive data (authz, action-gating balance/quota, read-your-write) behind stale-capable cache → omit or prove strong consistency
- Cache treated as source of truth → origin store is authoritative
- Write-behind with unstated/unaccepted durability window → name and accept or use write-through
- Hot key without stampede protection → add single-flight, early refresh, jittered TTL, or negative cache
- Caching per-request-unique or trivially cheap data → remove
- Cache framed as resilience mechanism → put failure policy in `resilience`

## When to use

Products with a **real read-heavy hot path or expensive computation where bounded staleness is tolerable** (hot lookup, expensive aggregate/derived view behind a latency/throughput NFR). High autonomy auto-selects this concern (`workflows/references/concern-resolution.md`). Composable (no slot); `areas: data, api`. Compose with performance NFR, `resilience`, and `relational-data-modeling` / `datastore`.

Do **NOT** select when correctness requires always-fresh reads (authz decisions, action-gating balances/quotas, strict read-your-write) or load is trivial with no NFR at risk — premature caching is drift (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: read/write pattern (cache-aside/read-through/write-through/write-behind), stampede protection on hot keys; states the cache pattern and why, invalidation/TTL policy, named staleness budget, consistency trade-off, and what is deliberately not cached
- TEST_PLAN: invalidation/staleness behavior + stampede protection (single-flight) on a hot key

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation. Uncertainty over whether a hot path needs caching is a `tech-spike` (measure first; see `workflows/references/concern-resolution.md`).
