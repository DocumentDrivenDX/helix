---
title: "Caching Strategy"
slug: caching-strategy
generated: true
aliases:
  - /reference/glossary/concerns/caching-strategy
---

**Category:** Architecture · **Areas:** data, api

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **the deliberate use of a cache** — its read/write
pattern, invalidation/TTL policy, staleness budget, stampede protection, and the
explicit decision of what not to cache. They do **not** restate the performance
target (that is a PRD **performance NFR** — the cache serves it), the
failure-handling policy a cache may participate in (`resilience`), or the schema
of the store the cache fronts (`relational-data-modeling` / the `datastore`
slot). A cache is always a derived, disposable copy; the origin is the truth.

## Discover

- Add a cache **only** to meet a named **performance NFR** against a **real
  read-heavy hot path or an expensive computation**. Record *which* path /
  computation and *which* NFR the cache serves. No NFR and no measured hot path
  means no cache — premature caching buys an invalidation/staleness problem for
  no gain (KISS/YAGNI).
- Before caching an expensive computation, confirm the cost is real (measured),
  not assumed; a material uncertainty is a `tech-spike`, not a silent cache.

## Frame

- Choose the read/write pattern deliberately and state **why** in the TD:
  - **cache-aside (lazy)** / **read-through** for read-heavy data tolerant of
    bounded staleness (the difference is who populates on a miss);
  - **write-through** when reads after a write must be fresh (strong cache↔store
    consistency, slower writes);
  - **write-behind** only when write latency dominates AND the
    **durability/consistency window** (the cache holds writes the store does not
    yet — data-loss risk if the cache dies before flush) is **named and
    accepted**.
- State the **consistency trade-off** the chosen pattern implies against the
  data's tolerance for staleness — never stumble into write-behind's window.
- State in the TD **what is deliberately not cached** (and why it must stay
  fresh).

## Design

- Each cached dataset has an explicit **invalidation policy** — a TTL, explicit
  invalidation on write, or both — and a **named staleness budget** (the maximum
  staleness a read may serve), justified as acceptable for that data. The TTL
  value **is** the staleness budget when TTL is the only control.
- When using explicit invalidation, identify **every write path** that affects a
  cached key and invalidate/update on each; a missed write path is a stale-read
  bug. Record the cache **keys** and their TTLs in the technical-design.
- Data where a stale read causes an **incorrect decision or side effect** —
  authorization/permission checks, balances or quotas that gate an action,
  anything needing **read-your-write** — is **not** served from a cache that can
  be stale. Either it is not cached, or it uses a strongly-consistent pattern
  (write-through with synchronous invalidation) whose freshness is proven.
- The cache is **never the system of record**: nothing of record lives only in
  the cache; on a miss, eviction, or cache failure the **origin is the truth**.

## Build

- For each hot key, ensure expiry or cold start does **not** dogpile the origin:
  apply **single-flight / request coalescing** (one loader, others wait),
  **early / probabilistic refresh** (refresh before expiry), **jittered TTLs**
  (spread expiries), and/or a brief **negative cache** for known-absent keys.
- Treat a miss storm as a real failure mode: where serving stale-on-origin-down
  is desired, record that as a `resilience` degradation decision — the cache
  composes as a fallback, it is not itself the resilience mechanism.

## Test

- Every cache **traces to a performance NFR and a real read-heavy hot path or
  expensive computation**; no cache exists without a target it serves (no
  premature caching).
- Each cached dataset has a **stated invalidation policy** (TTL and/or explicit
  invalidation) and a **named staleness budget**; no cache with entries that
  never go stale or never refresh.
- The **read/write pattern** is recorded with its **consistency trade-off**; if
  write-behind, its **durability/consistency window** is named and accepted.
- **Correctness-sensitive reads** (authz, balances/quotas gating an action,
  read-your-write) are **not** served from a stale-capable cache; verifiable that
  such data is uncached or strongly-consistent.
- The cache is **not the system of record** — on miss/eviction/failure the origin
  is authoritative; nothing of record lives only in the cache.
- **Hot keys have stampede protection** (single-flight, early refresh, jittered
  TTL, or negative cache); a hot-key expiry does not dogpile the origin.
- **What is deliberately not cached** (and why it must stay fresh) is stated in
  the TD.

## Cross-cutting

### Boundary with neighbors

See `concern.md` for the canonical Boundary (vs the performance NFR,
`resilience`, `relational-data-modeling` / `datastore`). The cache is a
performance/staleness mechanism — defer failure-handling policy to
`resilience` and the schema of the system of record to the data-modeling /
store neighbors.
