# Concern: Domain-Driven Design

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
