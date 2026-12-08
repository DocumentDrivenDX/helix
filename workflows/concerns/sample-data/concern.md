# Concern: Sample Data

## Category
quality-attribute

## Areas
data

## Boundary

Owns **governed app seed/demo data** — the populated dataset a running data-backed product ships with to feel real and exercise every UI state (empty, full, long, overflowing, boundary, all status/enum variants).

- Distinct from **`testing`**: `testing` owns throwaway fixtures, factories, mocks, and per-test assertions; `sample-data` produces the governed seed loaded by the running system (even when E2E runs against it).

## Components

- **Semantic faker** (runtime-matched default, **not** the determinism mechanism): `typescript-bun` → `@faker-js/faker`, `python-uv` → `Faker`, `rust-cargo` → `fake`, other stacks → idiomatic faker.
- **Seed script**: governed, idempotent, re-runnable deliverable populating the datastore.
- **Curated edge-case records**: literal rows in the seed script guaranteeing boundary cases random generation might miss.

## Constraints

- **Determinism from seed, not library**: explicit faker seed, pinned dependency version, fixed locale/config, deterministic generation order; print/record the seed. Zero rows is unseeded (not a seeded state); empty child collections on a seeded parent are seeded states.
- **Varied, bounded edge cases**: vary string lengths, optional fields, value ranges, timestamps (never N uniform copies). Cover **long** (strings/lists), **large** (numbers/counts), **boundary** (min/max, just-over/under), and **all status/enum variants**. Keep edge cases **bounded by default, not invalid-by-reflex** (schema-allowed boundaries, not malformed inputs).
- **Idempotent & safe**: re-running converges without duplicates; **synthetic non-PII only**; **never run against or mix with production** datastores. Avoid thin hardcoded-only rows; include curated literal edge-case rows inside the governed script.

## Drift Signals (anti-patterns to reject in review)

- Thin, hardcoded, uniform rows only → generate varied data + curated edge cases
- Missing long / large / boundary / all-status UI coverage
- Nondeterministic seed (no explicit seed, unstable locale, unpinned faker, unordered generation)
- Real or realistic PII in seed data → synthetic only
- Seed script able to target or mix with production

## When to use

Data-backed products whose value shows through stored/rendered data; auto-selected at high autonomy (`workflows/references/concern-resolution.md`); `areas: data`. Compose with runtime stack (fixes faker) and UX concerns. Do **not** select for stateless utilities, pure libraries, or datastore-free static sites.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- DATA_DESIGN: governed seed/demo dataset covering empty/long/large/boundary + all status-enum UI states
- IMPLEMENTATION_PLAN: idempotent re-runnable seed script with explicit faker seed; non-PII, non-production only

## ADR References
