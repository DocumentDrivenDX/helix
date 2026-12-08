# Concern: Concurrency Model

## Category
architecture

## Areas
backend, api

## Boundary

Owns the **in-process execution model** — concurrent execution inside one deployable, shared-state ownership, and steady-state concurrency bounds. Composable (no slot).

- **vs `enterprise-integration-patterns` (EIP)**: in-process worker concurrency and job idempotency vs cross-boundary broker channels, delivery guarantees, DLQs, and correlation IDs.
- **vs `resilience`**: steady-state execution bounds (pools, semaphores, bounded channels, `request(n)`) vs overload/failure containment (per-dependency bulkheads, load shedding, breakers, timeouts).
- **vs `deployment-topology`**: in-process concurrency per replica vs deployable count and replica scaling.

## Components

The `language-runtime` filler fixes primitives; this concern fixes model, sweet spot, hazard, and bound:

| Model | Sweet spot | Signature hazard → bound |
|---|---|---|
| **Threads + locks** | CPU-bound parallel work over shared memory; zero-copy latency paths | Data races, deadlock, contention → confine/eliminate shared state; global lock order; sized pool |
| **Async/await event loop** | High-concurrency I/O-bound servers, proxies, gateways | Blocking/CPU call stalls loop; forgotten `await`; microtask flood → offload CPU/blocking I/O |
| **Actor model** (OTP, Akka, Orleans) | Isolated stateful entities; supervision; distribution | Unbounded mailbox (OOM); cyclic-wait deadlock → bounded mailboxes + backpressure |
| **CSP / channels** (goroutines + `select`) | Pipelines, fan-out/fan-in worker coordination | Goroutine leaks, deadlock, uncapped spawn → fixed N-worker pool; buffered channel |
| **Reactive streams** (Reactor, Flowable, Flow) | Rate-mismatched async pipelines (cold vs hot) | Hot-source overflow (`MissingBackpressureException`/OOM); subscription leaks → `request(n)` + buffer/drop/latest/error |
| **Worker / background-job** | Slow, spiky, or deferred work off request path | Double-apply on retry; uncapped/singleton workers; lost jobs → bounded pool; idempotent + observable jobs (DLQ in EIP) |

## Constraints

- **Named, workload-fit choice**: State model(s) in TD; mix models (e.g., event loop + CPU worker pool) only deliberately.
- **No data races**: Eliminate shared mutable state (immutability, confinement, thread-local) before locks; enforce global lock ordering.
- **Bound all concurrency**: Cap via pool, semaphore, bounded channel, or `request(n)`; hot producers declare a backpressure policy (block/drop/latest/error).
- **Idempotent, observable background work**: State-mutating jobs run at-least-once and must be idempotent (in-process twin of EIP Idempotent Receiver), with status/reply/callback and dead-letter alerting.
- **No loop starvation or leaks**: Never block an event loop; await/schedule all coroutines; reclaim goroutines and dispose subscriptions.

## Drift Signals (anti-patterns to reject in review)

- Unsynchronized concurrent mutation → data race; confine or guard
- Inconsistent lock order → deadlock; enforce global lock order
- Blocking I/O or CPU loop on event loop → offload to worker pool
- Forgotten `await` / dropped coroutine → await or schedule explicitly
- Uncapped per-request/item spawn → bound via pool/semaphore/channel
- Unbounded mailbox/buffer or hot source without backpressure → OOM; cap + drop/block policy
- Blocked-forever goroutine or undisposed subscription → resource leak
- Non-idempotent or fire-and-forget background job → make idempotent + observable with DLQ alert
- Breaker/bulkhead/load-shedding or broker/DLQ rules restated here → `resilience` / `enterprise-integration-patterns`

## When to use

Select for real in-process concurrency, parallelism, high throughput, or background/async work (high-concurrency servers, CPU-parallel work, actors, rate-mismatched pipelines, queued/scheduled workers). Composes (`areas: backend, api`) with `language-runtime`, `architecture-style`, `enterprise-integration-patterns`, `resilience`, and `o11y-otel`.

Do **not** select for thin synchronous CRUD apps with no background work, parallelism, or high-throughput need (KISS/YAGNI), static/marketing sites, or sequential single-shot CLIs.

## Artifact Impact

- TD: state ownership/synchronization, bounded concurrency (pool/semaphore/bounded-channel/backpressure), worker model; states the in-process execution model (threads/event-loop/actors/CSP/reactive/worker), bounding strategy, and (if async) job idempotency/failure-visibility
- TEST_PLAN: no unbounded concurrency, idempotent background jobs (no double-apply on retry), no leaked processes

## ADR References

Selecting this concern needs no ADR; `concerns.md` records it. State model and bounding strategy in TD; write an ADR only for deviations. Material uncertainty (I/O vs CPU profile, contention, backpressure) is a `tech-spike` (`workflows/references/concern-resolution.md`).
