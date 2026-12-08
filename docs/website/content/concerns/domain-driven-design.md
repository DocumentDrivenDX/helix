---
title: "Domain-Driven Design"
slug: domain-driven-design
generated: true
aliases:
  - /reference/glossary/concerns/domain-driven-design
---

**Category:** Architecture · **Areas:** data, api

## Description

## Category
architecture

## Areas
data, api

## Boundary

Owns **what to model** — ubiquitous language, bounded contexts, and behavior-rich entities, value objects, and aggregates enforcing business invariants:

- **Selected `architecture-style` filler**: owns macro layering and inward dependency rule; DDD is domain content (aggregates, repositories), the filler is arrangement.
- **`design-patterns-gof`**: owns intra-process OO mechanics (Factory Method, Strategy, Observer); DDD names domain roles (Factory, Repository, Domain Event) with business meaning.
- **`enterprise-integration-patterns`**: owns cross-system messaging transport; DDD defines *what* propagates via domain events and *why* cross-aggregate rules reconcile eventually.
- **`sample-data`**: owns seed/demo generation; DDD defines the aggregates and invariants seeds must respect.

## Components

| Concept | Role in the model |
|---|---|
| Ubiquitous language & bounded contexts | One unambiguous vocabulary per context across specs and code; context map defines relations (shared kernel, customer/supplier, conformist, ACL) |
| Subdomains | **Core** (differentiating; deepest modeling), **supporting** (necessary), **generic** (solved; buy/adopt) |
| Anti-corruption layer (ACL) | Translation boundary blocking foreign/legacy models from leaking in |
| Entities & value objects | Entities hold stable identity across state changes; value objects are immutable, attribute-defined (money, date range, address), validating invariants at construction |
| Aggregates & roots | Transactional consistency cluster accessed and mutated solely through its root gatekeeper |
| Domain events | Named facts (`InvoiceIssued`, `PaymentSettled`) propagating changes across aggregates |
| Repositories | Collection-like interfaces loading/persisting whole aggregates (one per root); never ORM/row types |
| Domain services & factories | Stateless domain ops not fitting one entity/VO (e.g., two-account transfer), distinct from app/infra services; factories construct complex aggregates invariant-valid |

## Constraints

- **Invariants inside aggregates**: enforce true invariants in root methods within one transaction (never controllers, handlers, app services, or DB); mutate only through root methods.
- **Vernon's aggregate rules (defaults; ADR to deviate)**: (1) model true invariants in consistency boundaries, (2) keep aggregates small (root + VOs; no god aggregates), (3) reference other aggregates by ID only, (4) update other aggregates via domain events with eventual consistency. Corollary: **modify one aggregate per transaction**.
- **No persistence leak**: repositories deal in domain aggregates; ORM entities, row structs, query builders, ResultSets, and DB columns never appear on the domain surface.
- **No anemic domain model**: validation, calculation, and state transitions live on entities/VOs with the data they guard, not procedural service/manager classes.
- **Explicit boundaries**: unambiguous ubiquitous language per context; no silent cross-context reuse; foreign models enter via ACL.

## Drift Signals (anti-patterns to reject in review)

- Entities/VOs as getter/setter bags with logic in "service"/"manager" classes → anemic domain model; move behavior onto aggregate
- Aggregate pulling large transitive object graphs → god aggregate; split and reference by ID
- Transaction committing two+ aggregate roots → mis-drawn boundary; keep invariant in one aggregate, reconcile others eventually
- Direct object reference to another aggregate's internals → reference by ID
- Invariant checked in controller/handler/route instead of aggregate → move into domain
- ORM entities, row types, or query objects on domain surface or returned by repository → persistence leak
- Term meaning two things in one context, or model copied across contexts without ACL → tighten language / add boundary
- Value-object concepts (money, date range, email) as bare primitives with scattered checks → wrap in VO validating at construction

## When to use

**Domain-rich business applications** with non-trivial entities carrying invariants, lifecycles, and relationships (invoicing, CRM, ordering, billing, scheduling, ledgers). High autonomy auto-selects this concern (`workflows/references/concern-resolution.md`). Composable (no slot); `areas: data, api`. Compose with selected `architecture-style` filler, tech-stack concern, and `sample-data`.

Do **not** select for pure presentation/marketing sites, thin CRUD-only admin tools with no business rules, or libraries with no domain.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: aggregates/value-objects/repositories/domain-services/factories model; states the bounded-context map, subdomain classification and aggregate boundaries
- DATA_DESIGN: schema mirrors aggregate boundaries; cross-aggregate refs by identity

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **what the domain model is** — its language, boundaries,
and behavior-rich building blocks. They do **not** govern how the model is
layered into the codebase (that is the selected `architecture-style` filler), nor the reusable
object/integration mechanics that may implement a role (`design-patterns-gof`,
`enterprise-integration-patterns`). When a rule below references layering, defer
to the filler for the *how*; this concern asserts the *what*.

## Discover

- Classify the area's **subdomain** as core / supporting / generic. Concentrate
  modeling effort on **core**; do not deeply model a **generic** subdomain that a
  bought/adopted solution already solves.

## Frame

- Name the **bounded context(s)** the work lives in, and the **ubiquitous
  language** of each: the precise domain terms for the concepts, used identically
  in specs, type names, methods, and events. A term MUST NOT mean two different
  things inside one context.
- When this context consumes a foreign or legacy model, translate it through an
  **anti-corruption layer** — the foreign concepts MUST NOT leak into this
  context's model.
- Each Vernon rule is a **default**; a deliberate deviation MUST be recorded in
  an ADR with its justification.

## Design

- Model concepts with **identity and lifecycle** as **entities** (equality by
  identity); model descriptive, replaceable concepts (money, quantity, date
  range, email, address) as **immutable value objects** (equality by attributes),
  with their invariant held **at construction**.
- Behavior MUST live **with the data it guards**: an entity/value object exposes
  domain methods that enforce its rules. **No anemic domain model** — do not drain
  all logic into procedural "service"/"manager" classes leaving getters/setters
  behind.
- Use a **factory** when constructing a complex aggregate so it is born valid;
  use a **domain service** (stateless) only for logic that genuinely has no home
  on a single entity or value object (e.g. an operation spanning two aggregates).
- Draw the **aggregate boundary** around exactly the true invariant — the rule
  that MUST stay transactionally consistent — and **no more**. The aggregate
  boundary IS the transactional consistency boundary.
- **Design small aggregates** (default: a root entity + value objects). Resist
  pulling in every reachable association — that is a god aggregate.
- The **aggregate root** is the only member external code references or loads,
  and the only entry point for mutation: change internals **through root methods**
  that enforce the invariant, never by setting fields from outside.
- **Reference other aggregates by identity** (hold their id), not by direct
  object reference.
- **Modify only one aggregate per transaction.** When a command on one aggregate
  must affect another, publish a **domain event** and reconcile with **eventual
  consistency** outside the transaction — do not enlarge the transaction to span
  both roots.

## Build

- **Repositories return and accept aggregates** — one repository per aggregate
  root. ORM entities, row structs, query builders, ResultSets, and raw column
  names MUST NOT appear in the domain model's public surface or cross a
  repository boundary into the domain.
- The model is expressed in the **ubiquitous language**, not in storage terms;
  persistence conforms to the model, not the reverse. (The dependency-inversion
  mechanism that makes this hold is the selected `architecture-style` filler's practice.)
- Every true invariant is checked **inside the aggregate**, in the domain layer
  — **not** in a controller, request handler, route, or application service, and
  **not** delegated to a database constraint as the sole guard.
- An application service / handler coordinates (load aggregate → call a root
  method → save via repository); it MUST NOT contain the business rule itself.

## Test

- Each work item's bounded context and ubiquitous language are named; domain
  type/method/event names match that language (no synonym drift, no term with two
  meanings in one context).
- Aggregates enforce their invariants **in the domain layer** — verifiable that
  no invariant is checked only in a controller/handler/route or only as a DB
  constraint.
- **No anemic domain model**: entities/value objects expose behavior; logic is
  not drained into procedural service classes leaving bare getters/setters.
- Each transaction modifies **exactly one** aggregate root; cross-aggregate
  effects go through a domain event + eventual consistency (or a recorded ADR
  deviation).
- Aggregates reference other aggregates **by identity**, not by direct object
  reference; aggregates are small (root + value objects by default).
- **Repositories return aggregates**; no persistence/ORM/row types appear in the
  domain's public surface or cross a repository boundary into the domain.
- Descriptive concepts with invariants (money, ranges, identifiers) are modeled
  as immutable value objects, not bare primitives with rules scattered at call
  sites.

## Cross-cutting

### Boundary with neighbors

- For **layering** (where domain/application/infrastructure live, the dependency
  rule, who defines the repository interface) defer to the selected `architecture-style` filler; do
  not restate it here.
- A DDD **Factory** / **Domain Event** is a domain role; the GoF mechanic or the
  messaging transport that implements it belongs to `design-patterns-gof` /
  `enterprise-integration-patterns`. Name the domain role; do not specify the
  mechanic here.
