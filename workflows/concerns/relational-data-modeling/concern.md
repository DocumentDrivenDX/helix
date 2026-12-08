# Concern: Relational Data Modeling

## Category
architecture

## Areas
data

## Boundary

Owns **the relational schema as a deliberate, constraint-enforced, versioned artifact**: tables, columns, types, PKs/FKs, DB-enforced integrity (`NOT NULL`/`UNIQUE`/`CHECK`/referential actions), normalization + deliberate denormalization, indexing, and versioned migrations.

- **`domain-driven-design`**: aggregates, entities, value objects, invariants; this concern owns their relational realization (FKs often mirror aggregate boundaries — child FK to root, cross-aggregate refs by ID).
- **`datastore` slot**: SQL engine (Postgres/MySQL/SQLite) and dialect features (RLS, partitioning); this concern is engine-agnostic schema design.
- **`enterprise-application-patterns`**: domain↔row mapping (Data Mapper, Active Record, Unit of Work, Identity Map); this concern owns the schema.
- **`event-sourcing`**: append-only event log; this concern is current-state relational storage (for ES slices, governs only relational projections).

## Components

| Component | Contract |
|---|---|
| **Normalization** | **3NF/BCNF default** (1NF no repeating groups, 2NF no partial-key, 3NF no transitive, BCNF no non-superkey deps); each fact lives once. |
| **Denormalization** | Any departure needs an ADR tied to a measured read pattern + named sync (trigger, app write, scheduled refresh). |
| **Primary keys** | Required on every table: **surrogate** (generated ID/UUID) default; natural only if immutable/never reused; composite only for compound identity (join table). |
| **Foreign keys** | Declared FKs with deliberate `ON DELETE`/`ON UPDATE` (`CASCADE`/`RESTRICT`/`SET NULL`); never bare orphan-able IDs. |
| **Constraints** | `NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY` enforced in DB against bypass paths (aggregate invariants stay in `domain-driven-design`). |
| **Indexes** | Justified by `DATA_DESIGN` access patterns or PK/`UNIQUE`; composite order matches predicate/sort; deliberate covering vs. lookup; drop unused. |
| **Migrations** | Versioned, ordered, committed with code, reversible (tested down-path) unless impossible (recorded forward-fix), forward-only in prod. |

## Constraints

- **Forward-only migrations**: never hand-edit live schemas or modify an already-applied migration — roll forward with a new ordered migration.
- **Expand-then-contract**: never drop/narrow a column/table, tighten a constraint over live data, or rename a live column in one step — use **expand → backfill/dual-write → switch reads → contract** so rollbacks never strand data and deploys don't break running versions. Document a forward-fix path for any irreversible migration.

## Drift Signals (anti-patterns to reject in review)

- Duplicated fact without denormalization ADR or sync → normalize or record ADR + sync
- Bare ID column with no FK (orphan-able data) → declare FK + `ON DELETE` action
- Table without PK, or mutable/reusable natural key as PK → surrogate PK or immutable natural key
- Required/unique/range rules only in app code → add `NOT NULL`/`UNIQUE`/`CHECK` in schema
- Reflexive or missing indexes unlinked to queries → justify against access patterns; drop unused, add hot-path indexes
- Manual schema edits or editing an applied migration → ship new ordered migration; roll forward
- Single-step destructive change (drop/narrow/tighten/rename) → expand → backfill → contract
- Irreversible migration without recorded forward-fix path → document recovery first

## When to use

Select for **any product persisting structured/relational data in SQL** (users, accounts, orders, invoices, line items, memberships). High autonomy auto-selects it (see `workflows/references/concern-resolution.md`). Composable (no slot); `areas: data`. Composes with `domain-driven-design`, `datastore`, `enterprise-application-patterns`, `event-sourcing` (relational projections only).

**Do not select** for schemaless/document-only or pure key-value stores without relational integrity, or stateless products with no persistence (tools, pure computation, static sites) (KISS/YAGNI).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: schema-enforced integrity (NOT NULL/UNIQUE/CHECK/FK), indexing from access patterns; states the normalization level, key choices, and migration discipline
- DATA_DESIGN: tables/columns/types, primary + foreign keys, normalization, indexes
- IMPLEMENTATION_PLAN: versioned reversible migrations; destructive changes via expand→backfill→contract

## ADR References

No ADR needed for selection (`concerns.md` records it). Design artifacts state normalization level, key choices (surrogate/natural/composite), and migration discipline (expand-contract/backfill, forward-fix for irreversible migrations). Write an ADR only for deviations like **deliberate denormalization** (read pattern + sync). Material uncertainty over denormalization is a `tech-spike` (see `workflows/references/concern-resolution.md`).
