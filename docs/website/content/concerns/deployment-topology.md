---
title: "Deployment Topology"
slug: deployment-topology
generated: true
aliases:
  - /reference/glossary/concerns/deployment-topology
---

**Category:** Architecture · **Areas:** infra, api

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices make the **topology decision** (how many independently
deployable units, and where their seams fall) checkable in review. They govern
**how many deployables and where the boundaries are** — not the internal
layering of any one deployable (the selected `architecture-style` filler),
not how services talk once split (`enterprise-integration-patterns`), and not
the runtime that hosts them (`k8s-kind` / the `deploy-target` filler). The
default stance is **modular-monolith**; most of the review work is confirming
the default was kept or that a split was justified and the premium paid.

## Decide and record the topology

- The TD MUST state the topology decision, naming whether the product ships as
  a modular monolith, microservices, or serverless/FaaS. The default is
  **modular-monolith**; any other choice is a deviation and MUST cite a specific
  forcing function in an ADR.
- For any topology other than the modular-monolith default, the ADR MUST name:
  the **forcing function** (independent scaling / team autonomy / complexity
  exceeding one deployable), evidence the **microservice premium is paid**
  (automated deployment, observability, distributed-data discipline), and the
  **bounded-context fault lines** each deployable sits on.
- A library / static site / CLI / throwaway tool MUST record the trivial
  single-artifact default and apply none of the splitting machinery.

## Default: ship a modular monolith with enforced module boundaries

- A monolith MUST have **internal module boundaries enforced by the
  language/module system** (package visibility, per-module schema, an explicit
  module API) — not a "big ball of mud" defended as "split later". An
  un-modularized monolith cannot be peeled apart and is a defect.
- Module boundaries MUST follow **bounded-context fault lines**
  (`domain-driven-design`), so they are the same seams a future split would
  follow — drawn first in-process where they are cheap to move.
- The monolith SHOULD stay one deployable until a recorded forcing function
  justifies splitting; boundaries are matured in-process before any service is
  peeled off the edge.

## If split into microservices: independence and data ownership

- Each service MUST be **independently deployable** — deployable without
  lock-step release of another service.
- Each service MUST **own its own data**. No service reaches into another
  service's database/tables; cross-boundary access goes over the published
  contract or a channel (`enterprise-integration-patterns`). A shared database
  across a service boundary is a **distributed monolith** and MUST be rejected.
- A service boundary MUST sit on a **bounded context** — not an arbitrary
  technical layer, and never cutting a single context across deployables.
- The microservice premium MUST be **in place before the split ships**:
  automated deployment, observability/monitoring (`o11y-otel`), and an explicit
  distributed-data / partial-failure strategy (eventual consistency, designed
  failure handling). A split without these is rejected.

## If serverless / FaaS: stateless, event-driven, workload-fit

- Each function MUST be **stateless** — no state carried in-memory across
  invocations; all state lives in external services (database, object store,
  cache, queue). A function relying on warm in-memory state is a defect.
- Functions MUST be invoked by an explicit **trigger** (HTTP, queue, schedule,
  event) and MUST tolerate **cold starts** and the platform's execution-time /
  connection limits.
- Serverless MUST only be chosen for workloads that fit it: variable / spiky /
  scale-to-zero, event-driven work that can absorb cold-start latency. It MUST
  NOT be chosen for latency-sensitive hot paths that cannot absorb cold-start
  spikes, long-running / CPU-intensive work that hits execution-time limits, or
  workloads needing persistent connections (e.g. WebSockets).
- Provider-specific SDKs (functions and the managed data/queue services they
  use) SHOULD be isolated behind a port (the selected `architecture-style` filler) so the
  real lock-in surface — the surrounding managed services — is contained.

## Stay in your lane (boundary with sibling concerns)

- Do **not** review the internal layering of a deployable here — that is
  the selected `architecture-style` filler. Verify only the count and seams
  of deployables.
- Do **not** review channel / idempotency / dead-letter / delivery-guarantee
  rules here — that is `enterprise-integration-patterns`, which applies once a
  split creates a boundary.
- Do **not** review cluster / Helm / image-build mechanics here — that is
  `k8s-kind` / the `deploy-target` filler. The topology decision is upstream of
  the runtime.

## Quality Gates

- The TD states the topology decision; the default is modular-monolith and any
  other choice is recorded in an ADR citing a specific forcing function plus
  evidence the microservice premium is paid.
- A **monolith has enforced internal module boundaries** following
  bounded-context fault lines — no un-modularized "big ball of mud".
- **No distributed monolith**: every service is independently deployable and
  owns its own data; no shared database or cross-boundary table access; every
  service boundary sits on a bounded context.
- The **microservice premium is in place before any multi-deployable split
  ships**: automated deployment, observability, distributed-data discipline.
- Every **serverless function is stateless and trigger-driven**, fits a
  variable/scale-to-zero event-driven workload, and tolerates cold-start and
  execution-time limits; provider SDKs are isolated behind a port.
- The topology decision is **not conflated** with internal layering
  (`architecture-style`), inter-service communication
  (`enterprise-integration-patterns`), or the runtime (`k8s-kind`).
