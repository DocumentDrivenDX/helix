---
title: "Enterprise Integration Patterns"
slug: enterprise-integration-patterns
generated: true
aliases:
  - /reference/glossary/concerns/enterprise-integration-patterns
---

**Category:** Architecture · **Areas:** api, infra

## Description

## Category
architecture

## Areas
api, infra

## Boundary

Owns **asynchronous messaging and integration across system and context boundaries** (Hohpe & Woolf EIP). Composable (no slot).

- **vs `domain-driven-design`**: domain events and aggregate invariants inside a bounded context vs the *Event Message* on a cross-boundary Message Channel, its delivery guarantee, and wire shape.
- **vs `architecture-style`**: EIP names adapters (`Messaging Gateway`, `Idempotent Receiver`); `architecture-style` owns outer-ring placement and inward dependency direction.
- **vs `design-patterns-gof`**: intra-process collaboration vs cross-process channels; **GoF Observer is not a Message Channel** (no durability, delivery guarantee, retry, or DLQ).
- **vs `resilience` & `concurrency-model`**: async channel resilience (DLQ, invalid-message quarantine, guaranteed delivery, at-least-once idempotent receiver) vs synchronous call guards (`resilience`) and in-process worker-pool concurrency (`concurrency-model`).

## Components

Root spine: **Message** over **Message Channel**, **Pipes and Filters**, **Message Router**, **Message Translator**, **Message Endpoint**.

- **Channels**: *Point-to-Point* (one consumer), *Publish-Subscribe* (fan-out), *Dead Letter Channel* (undeliverable/retry-exhausted poison messages), *Invalid Message Channel* (malformed payloads), *Guaranteed Delivery* (disk-persisted).
- **Construction**: *Command* (invoke action), *Document* (data/reply), *Event* (announce fact), *Correlation Identifier* (reply match & hop trace), *Return Address* (dynamic reply channel).
- **Routing**: *Content-Based Router* (payload routing), *Message Filter* (subset), *Splitter* (break batch), *Aggregator* (reassemble), *Resequencer* (restore order), *Routing Slip* (fixed steps), *Process Manager* (stateful branching flow).
- **Transformation**: *Envelope Wrapper* (transport headers), *Content Enricher* (add fields), *Content Filter* (strip fields), *Normalizer* (canonical schema).
- **Endpoints**: *Messaging Gateway* (domain interface hiding broker SDK), *Idempotent Receiver* (safe replay), *Competing Consumers* (parallel drain), *Message Dispatcher* (worker control), *Transactional Client* (atomic consume-and-act).
- **Management**: *Control Bus* (monitor/command), *Detour* (toggleable steps), *Wire Tap* (non-intrusive copy), *Message Store* (audit history).

## Constraints

- **Real channels, explicit semantics**: Use durable Message Channels (deliberate Point-to-Point vs Publish-Subscribe), never GoF Observer/in-process buses for cross-system integration; choose Command, Document, or Event deliberately (never couple consumers to Events as Commands).
- **At-least-once by default**: Assume duplicates/replays unless provably guaranteed otherwise; every mutating consumer is an **Idempotent Receiver**. Use **Guaranteed Delivery** where loss is unacceptable.
- **No silent drops or infinite retries**: Route delivery/retry-exhausted poison messages to **Dead Letter Channel** and malformed payloads to **Invalid Message Channel** (delivery vs content failure).
- **Traceable, decoupled, broker-shielded**: Carry a **Correlation Identifier** across hops; keep destination logic in routers (never hardcoded in senders); isolate broker SDKs behind an outer-ring **Messaging Gateway** (SQS ↔ Kafka swaps stay out of domain code).

## Drift Signals (anti-patterns to reject in review)

- Non-idempotent mutating consumer or assuming "exactly-once" on at-least-once transport → **Idempotent Receiver**
- Poison messages dropped/retried forever, or malformed payloads on main channel → **Dead Letter Channel** / **Invalid Message Channel**
- Missing correlation/trace ID → **Correlation Identifier**
- Domain code importing broker SDK directly, or sender hardcoding consumers → **Messaging Gateway** / router
- GoF Observer / in-process bus for cross-system integration → durable **Message Channel**
- Assuming order across Competing Consumers without **Resequencer**, or untracked multi-step flow → **Resequencer** / **Process Manager** / **Routing Slip**

## When to use

Select for asynchronous messaging or cross-system integration: queues, pub/sub event buses, webhook/event ingestion (e.g., SES open/click/bounce), scheduled/queued delivery (e.g., priority send queue), background job pipelines, or third-party/inter-service integration (e.g., external optimizer). Composes (`areas: api, infra`) with `domain-driven-design`, `architecture-style`, `concurrency-model`, `resilience`, tech-stack broker concerns, and `o11y-otel`.

Do **not** select for thin synchronous CRUD apps, purely in-process apps with no queue/broker/external integration, static/marketing sites, or single-process libraries (KISS/YAGNI).

## Artifact Impact

- TD: channels, routers, messaging gateway, idempotent receiver, dead-letter/invalid paths; states broker/transport and delivery guarantee (at-least-once/exactly-once, persistence, ordering)
- TEST_PLAN: idempotent-receiver test (replay applies once) + poison-message dead-letter path

## ADR References

Selecting this concern needs no ADR; `concerns.md` records it. State broker/transport and delivery guarantee in TD; ADR only for deviations. Material uncertainty (transport API, cost, delivery semantics, ordering) is a `tech-spike` (`workflows/references/concern-resolution.md`).

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **asynchronous messaging and cross-system integration** —
the channels, message shapes, routers, transformers, endpoints, and operational
patterns that carry information across a system or context boundary. They do not
govern in-process domain modeling (`domain-driven-design`), codebase layering
(the selected `architecture-style` filler), or intra-process object patterns (`design-patterns-gof`);
they reference those concerns at the seam and stay on the wire.

## Design

- For each integration, name the **boundary** it crosses (which system / context
  to which) and pick the **message type** deliberately: a **Command Message**
  invokes behavior, a **Document Message** transfers data, an **Event Message**
  announces a fact. Record the choice — a consumer must not treat an event as a
  command it owns the follow-up to.
- Choose the **channel semantics** explicitly: **Point-to-Point** (work done
  once by one consumer) vs **Publish-Subscribe** (a fact fanned out to many).
  Do not inherit the broker's default by accident.
- State the **delivery guarantee** the design assumes. Default to
  **at-least-once** unless the transport provably guarantees otherwise; where
  loss is unacceptable, require **Guaranteed Delivery** (persisted messages).
- Define the **failure destinations** up front: a **Dead Letter Channel** for
  undeliverable / poison messages and (where the receiver can be handed
  malformed input) an **Invalid Message Channel** for unprocessable content,
  with a retry cap before dead-lettering.
- A material uncertainty about the transport (unknown/changing broker API, cost,
  delivery/ordering semantics, credentials) is a `tech-spike` to de-risk before
  committing the design — not a silent assumption (see
  `workflows/references/concern-resolution.md`).

## Implementation

- Hide the broker behind a **Messaging Gateway**: domain/application code calls a
  domain-shaped publish/handle interface, never the broker SDK directly. The
  concrete client is an outer-ring adapter (the selected `architecture-style` filler).
- Put routing in **routers** (Content-Based Router, Message Filter, Recipient
  List), not in the sender. The sender publishes to a channel; it does not know
  its consumers.
- Use **Splitter / Aggregator / Resequencer** for composite or ordered flows,
  and a **Process Manager** (or **Routing Slip**) for a multi-step orchestration
  whose state and branching a single message cannot carry.
- Transform at the boundary: **Envelope Wrapper** for transport headers,
  **Content Enricher** to add missing fields, **Content Filter** to drop fields
  the receiver should not get, **Normalizer** to fold many incoming formats into
  one canonical shape.

## MUST

- **Every async consumer that mutates state is idempotent** (Idempotent
  Receiver) — replaying the same message does **not** double-apply (no double
  charge, double send, double insert). Idempotency is achieved by explicit
  de-duplication (a processed-message key) or by semantically idempotent
  operations, and is verified by replaying a delivered message and observing one
  effect.
- **A poison / undeliverable message goes to a Dead Letter Channel** — never
  silently dropped and never retried infinitely. Retries are capped; on
  exhaustion the message is dead-lettered with enough context to diagnose it.
- **A malformed / unprocessable message is quarantined** on an Invalid Message
  Channel (or dead-lettered) rather than crashing the consumer or poisoning the
  main channel.
- **Every message carries a Correlation Identifier** so a reply matches its
  request and a single logical flow is traceable across every hop. The
  correlation id is propagated, not regenerated, at each hop.
- **Application/domain code does not import the broker SDK** — it depends on a
  Messaging Gateway interface; the broker client lives in the outer ring.
- **Channel delivery semantics are explicit** — point-to-point vs
  publish-subscribe is a recorded choice, and the assumed delivery guarantee
  (at-least-once / guaranteed) is stated, not implied.
- **The sender does not hardcode its consumers** — routing lives in a router or
  the channel topology, so adding a consumer does not change the sender.

## SHOULD

- **Prefer Guaranteed Delivery where message loss is unacceptable** — persist
  messages so a broker crash does not lose them, rather than relying on
  best-effort in-memory transport.
- **Use Competing Consumers for throughput** on a point-to-point channel, and a
  **Resequencer** when order matters but parallel/competing consumption can
  scramble it — do not assume order on a parallel channel.
- **Use a Transactional Client** when consume-and-act must commit or roll back
  together (a crash mid-process must not lose or double-apply the work).
- **Add a Wire Tap / Message Store** for auditability of high-value flows, and a
  **Control Bus** to manage/monitor the running messaging system, rather than
  bolting observability on after an incident.
- **Choose the message type to match intent** — emit an Event Message for a fact
  others may react to (keeping systems independent), a Command Message only when
  you genuinely intend to invoke behavior on a specific receiver.
- **Carry the correlation id into traces/logs** (compose with `o11y-otel`) so the
  message flow and the distributed trace line up.

## Boundary with neighbors

See `concern.md` for the canonical Boundary (vs `domain-driven-design`,
the selected `architecture-style` filler, `design-patterns-gof`). EIP owns the at-least-once
channel-delivery model that *causes* the redelivery downstream consumers must
absorb — `concurrency-model` (in-process workers), `event-sourcing` (event
handlers), and `cqrs` (projection updaters) each apply the resulting
idempotency requirement at their own surface; this concern does not restate
their application of it.

## Quality Gates

- Every state-mutating async consumer is idempotent, verified by a **replay
  test**: delivering the same message twice yields exactly one effect.
- A Dead Letter Channel exists and is reached on retry exhaustion; a poison
  message is observably dead-lettered (not dropped, not infinitely retried),
  verified by feeding a failing message and observing it land in the DLC.
- Malformed input is quarantined (Invalid Message Channel / dead-lettered)
  without crashing the consumer, verified by feeding a malformed message.
- Messages carry a propagated Correlation Identifier; a single flow is traceable
  end-to-end across hops from message metadata (or correlated traces).
- No domain/application module imports the broker SDK — messaging is behind a
  Messaging Gateway (grep/import-graph check).
- Channel semantics (point-to-point vs pub-sub) and the assumed delivery
  guarantee are recorded for each integration.
