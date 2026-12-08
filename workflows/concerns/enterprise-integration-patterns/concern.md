# Concern: Enterprise Integration Patterns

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
