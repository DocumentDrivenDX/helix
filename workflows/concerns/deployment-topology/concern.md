# Concern: Deployment Topology

## Category
architecture

## Areas
infra, api

## Boundary

Owns **one TD decision: deployable unit count and split boundaries** — **modular monolith** (default), **microservices**, or **serverless / FaaS**. Non-exclusive decision guide (no slot).

- **`architecture-style` filler**: internal layering and dependency direction inside *one* deployable; composes with topology.
- **`enterprise-integration-patterns`**: cross-boundary messaging (channels, routers, idempotency, DLQ) once split; topology decides *whether* the boundary exists.
- **`k8s-kind` / `deploy-target` filler**: hosting runtime (cluster, Helm, images); topology is upstream of runtime.
- **`domain-driven-design`**: bounded contexts supplying split fault lines; topology decides in-process module vs. out-of-process deployable.

## Components

| Component | Contract |
|---|---|
| **Deployable unit** | Artifact shipped/scaled as one (monolith, microservice, or FaaS function). |
| **Module boundaries** | Modular monolith in-process seams (package visibility, per-module schemas, explicit APIs) — cheap to move. |
| **Service boundaries** | Microservice seams: independently deployable, per-service data (no shared DB), published contracts only. |
| **Function + trigger** | Serverless/FaaS: stateless event-driven unit (HTTP, queue, schedule, event), externalized state, scales to zero. |
| **Split fault line** | A `domain-driven-design` bounded context — never an arbitrary technical layer. |
| **Microservice premium** | Prerequisites *before* splitting: automated deploy, observability (`o11y-otel`), distributed-data discipline (per-service data, eventual consistency, partial failure), integration transport (`enterprise-integration-patterns`). |

## Constraints

- **Monolith first**: ship one modular monolith with enforced in-process seams; never start greenfield on microservices. Split only for **independent scaling** (materially different load profile), **team autonomy** (independent deploy cadence), or **complexity genuinely exceeding one deployable** (KISS/YAGNI), *after* paying the microservice premium; peel services off one bounded context at a time.
- **No distributed monolith**: split along bounded contexts, ban shared DBs, communicate via contracts/channels (`enterprise-integration-patterns`).
- **Serverless limits**: stateless only. Fits variable/spiky/scale-to-zero event work (webhooks, event processors, scheduled jobs, glue); poor fit for cold-start-sensitive hot paths, long-running/CPU-bound jobs hitting timeouts, or persistent connections (WebSockets). Isolate cloud SDKs behind a port (`architecture-style`) — real lock-in is in surrounding managed data/queue services.

## Drift Signals (anti-patterns to reject in review)

- Greenfield microservices with no forcing function → revert to modular monolith
- Multiple deployables without automated deploy, observability, and distributed-data discipline → premium unpaid
- Services sharing a DB or reading another's tables → distributed monolith; enforce per-service data + contract/channel
- Service boundary cutting across a bounded context, or spanning unrelated contexts → realign to bounded contexts
- Monolith without internal module seams ("big ball of mud") → enforce in-process boundaries now
- Serverless assuming cross-invocation state, warm starts, or persistent connections → make stateless or change topology
- Non-default topology without an ADR recording forcing function and premium readiness → record or revert
- Topology conflated with runtime (`k8s-kind`) or layering (`architecture-style`) → separate decisions

## When to use

Select for **every buildable product shipping a running system** to defend **modular-monolith** and gate deviations: split only for independent scaling, team autonomy, or complexity exceeding one deployable (premium paid); use **serverless/FaaS** only for variable/scale-to-zero, stateless, event-driven workloads tolerating cold starts.

Non-exclusive (no slot); `areas: infra, api`. Composes with `architecture-style`, `domain-driven-design`, `enterprise-integration-patterns`, `k8s-kind`/`deploy-target`, `o11y-otel`.

**Do not select** for a library, static/marketing site, CLI, or throwaway tool — record the trivial single-artifact default (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: deployable units, module/service boundaries, per-service data ownership, function+trigger for serverless; states the deployable count and split topology (and, for a split, the bounded-context fault lines)

## ADR References

Modular-monolith default needs no ADR (state in TD). Non-default topologies require an ADR naming the **forcing function** (scaling / team autonomy / complexity) and evidence the **microservice premium** is paid. Unknown load profile or unproven boundaries are a `tech-spike` (see `workflows/references/concern-resolution.md`).
