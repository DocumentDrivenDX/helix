# Concern: Hexagonal Architecture (Ports & Adapters)

## Category
architecture

## Areas
all

## Slot
architecture-style

## Boundary

Owns **isolating the application core behind explicit ports with interchangeable adapters on both sides** (Cockburn's Ports & Adapters: driven equally by users, programs, automated tests, or batch scripts, isolated from runtime devices/databases). Exclusive `architecture-style` slot.

- **vs `onion-architecture` / `clean-architecture`**: same inward-only rule; Onion/Clean draw concentric domain rings (Clean adds named interactors), while Hexagonal draws a **flat core + port boundary** emphasizing **left/right symmetry** and **adapter plurality**.
- **vs `classic-layered`**: inverts every external boundary behind a core-owned port instead of business depending on data access.
- **vs `domain-driven-design`**: DDD owns *what* lives in the core (aggregates, invariants, ubiquitous language); Hexagonal owns *how* it is fenced. Composable.
- **vs `design-patterns-gof` / `enterprise-integration-patterns`**: object-level and inter-system messaging patterns; integration adapters are driven adapters here.
- `modularity-and-encapsulation` Boundary Check enforces imports; this concern defines the rule only.

## Components

- **Application core (hexagon)**: tech-agnostic business logic/services; no HTTP, SQL, UI, or test harness (`domain-driven-design` governs contents when selected).
- **Ports**: core-owned boundary interfaces in core terms — **driving (primary)** API offered by core; **driven (secondary)** SPI required by core.
- **Driving / primary adapters (left)**: call driving ports — HTTP controllers, CLI, queue consumers, GUI, **test harness**.
- **Driven / secondary adapters (right)**: implement driven ports — SQL/ORM repos, bus publishers, email/SMS, third-party APIs, **in-memory fakes**.
- **Composition root**: outermost startup wiring; sole place naming concrete adapters.

## Constraints

- **Inward-only dependencies**: every external interaction crosses a core-owned port; core never imports adapters, frameworks, transports, or drivers. Driven ports are declared **in the core** and implemented in secondary adapters — never declared in the adapter package.
- **Symmetry & adapter plurality**: driving adapters call driving ports; core calls driven ports; adapters never depend on adapters. Each port must support multiple adapters (UI + test harness; DB + in-memory fake) with zero core edits.
- **Configurable dependency & translation**: composition root wires concrete adapters at startup; swapping an adapter touches only that adapter and wiring. Ports speak core-owned types/DTOs; adapters translate HTTP requests, ORM rows, and transport shapes.
- **Port-driven testability**: core runs and is verified through ports with test primary + fake secondary adapters and no real devices/DBs (test craft is `testing`).

## Drift Signals (anti-patterns to reject in review)

- Core importing an adapter, framework, transport, or driver
- Driven-port interface declared in an adapter package instead of core
- Adapter depending directly on another adapter (controller → SQL repo)
- Hard-wired port preventing test harness or fake substitution
- HTTP requests or ORM rows crossing a port untranslated
- Concrete adapter types named outside the composition root
- Ports-and-adapters ceremony on thin single-UI/single-DB CRUD (prefer `classic-layered`)

## When to use

Select as `architecture-style` when **multiple symmetric driving entry points** (UI, API, CLI/batch, test harness) and/or **interchangeable driven systems** (datastore, bus, third-party APIs) surround one core. One filler per project; compose with `domain-driven-design` and tech-stack concern. `areas: all`.

Do **not** select when concentric domain rings or explicit interactors are central (`onion-architecture` / `clean-architecture`), or for thin CRUD (`classic-layered`).

## Artifact Impact

- TD: core, driving/driven ports, primary/secondary adapters, composition root, adapter-plurality rationale

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation (e.g., overriding `architecture-style` per project).
