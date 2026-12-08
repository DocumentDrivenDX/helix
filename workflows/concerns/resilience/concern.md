# Concern: Resilience

## Category
architecture

## Areas
api, infra

## Boundary

Owns **stability of synchronous, in-the-call-path calls across a real failure surface** (Nygard *Release It!* / cloud resiliency patterns). Composable (no slot).

- **vs `enterprise-integration-patterns` (EIP)**: synchronous blocking calls vs async channel resilience (DLQ, Invalid Message Channel, Guaranteed Delivery, Idempotent Receiver). Idempotency splits by cause: safe *synchronous* retry here vs *channel* redelivery in EIP.
- **vs `concurrency-model`**: overload/failure containment (per-dependency bulkheads, load shedding, breakers, timeouts) vs steady-state execution model and native bounds.
- **vs `verification` & `o11y-otel`**: resilience defines guard behaviors and emits breaker/timeout/shed signals; `verification` proves Open/Half-Open/timeout/fallback paths ran; `o11y-otel` owns telemetry plumbing.

## Components

Prevents **cascading failure** (timeouts + breakers + bulkheads), **retry storms** (backoff + jitter + cap + single-layer/budget), and **unbounded exhaustion** (steady state + bulkheads + timeouts):

| Pattern | Applies when | Key rule / hazard |
|---|---|---|
| **Timeout** | Every outbound call (HTTP, gRPC, DB, cache, queue client) | Connection + request deadlines (p99.9 + padding); never default-infinite |
| **Fail Fast** | Request cheaply known un-serviceable up front | Validate inputs & check breaker/resource health before allocating work |
| **Retry + backoff + jitter** | Transient blip (timeout, 503, reset) on **idempotent** op | Backoff + jitter + attempt/time cap + single layer (3×3×3 = 27× storm) + prefer token-bucket retry budget; stop on open breaker |
| **Circuit Breaker** | Slow-recovering remote dependency | Closed → Open (fail fast/fallback) → Half-Open (limited probes); threshold + reset timer |
| **Bulkhead** | Peers/consumers share finite pools | Partition thread/connection pools or semaphore permits per dependency |
| **Graceful Degradation** | Outage where reduced output works | Designed cache/default/deferred/hidden fallback — never accidental `null` |
| **Backpressure / Load Shedding** | Inbound demand exceeds capacity | Signal upstream or shed/throttle excess early, prioritizing high-value traffic |
| **Steady State** | Accumulating resources (logs, temp, caches, sessions, pools) | Bounded ceiling + automatic reclamation without human intervention |

## Constraints

- **Bound every outbound call**: Set finite connection and request timeouts on every synchronous external call.
- **Safe, single-layer retries**: Auto-retry only transient faults on idempotent ops (never plain POST/charge without idempotency key) with backoff, jitter, caps, single-layer placement (prefer retry budget), stopping on open breaker.
- **Isolate & degrade**: Front slow-recovering peers with Closed/Open/Half-Open breakers; bulkhead pools/permits per dependency (never one shared unbounded pool); serve designed fallbacks where viable.
- **Shed overload, steady state & proportionality**: Shed excess load, cap/reclaim accumulating resources, and apply guards only to remote failure surfaces — never in-process calls (KISS/YAGNI).

## Drift Signals (anti-patterns to reject in review)

- Outbound call with no timeout (default-infinite) → seeds cascading failure
- Auto-retry on non-idempotent mutation without idempotency key, or uncapped/un-jittered/nested retries → double-apply / retry storm
- Flaky remote peer without breaker, or breaker tested only on happy path → add breaker & test Open/Half-Open (`verification`)
- Shared unbounded pool across dependencies → bulkhead per dependency
- Outage fails whole request when cached/default/deferred fallback exists → add graceful degradation
- Unbounded inbound load or unbounded log/temp/cache/session growth → shed excess; bound & reclaim
- Invisible breaker trips/timeouts/shed load, or guards around in-process calls → emit via `o11y-otel`; remove in-process guards (KISS/YAGNI)

## When to use

Select for products with a real synchronous failure surface: in-request-path calls to third-party APIs, remote DBs/caches, payment/auth providers, or downstream services that can hang, flake, or fail. Composes (`areas: api, infra`) with `architecture-style`, `enterprise-integration-patterns`, `concurrency-model`, `o11y-otel`, and `verification`.

Do **not** select for thin in-process CRUD apps with no external synchronous dependency, static/marketing sites, single-process libraries, or any system without a remote failure surface (KISS/YAGNI).

## Artifact Impact

- TD: timeout + circuit-breaker + bulkhead + graceful-degradation guards at outbound-call boundary; states failure-handling strategy (per-dependency timeout/breaker/bulkhead/retry/fallback policy)
- TEST_PLAN: breaker open/half-open + timeout-fire + fallback paths exercised, not just happy path

## ADR References

Selecting this concern needs no ADR; `concerns.md` records it. State per-dependency failure-handling strategy in TD; ADR only for deviations. Material uncertainty (latency distribution, idempotency, recovery time) is a `tech-spike` (`workflows/references/concern-resolution.md`).
