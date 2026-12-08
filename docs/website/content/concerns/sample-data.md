---
title: "Sample Data"
slug: sample-data
generated: true
aliases:
  - /reference/glossary/concerns/sample-data
---

**Category:** Quality Attributes · **Areas:** data

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern the **app seed/demo dataset** a data-backed product ships
with — the data that makes it feel real and drives every UI state. They do not
govern test data: `testing` owns fixtures, factories, and assertion-specific
data (see the boundary in `concern.md`).

## Frame

- Use the **semantic fake-data library** that is the named default for the
  active runtime concern:
  - `typescript-bun` → `@faker-js/faker`
  - `python-uv` → `Faker`
  - `rust-cargo` → `fake`
  - other stacks → the idiomatic semantic faker for that runtime
- Add it as a project dependency at a **pinned version**. The library is the
  default generator, not the source of determinism.

## Design

Determinism comes from how the generator is driven, not from which one:

- Pass an **explicit seed** to the faker at the top of the seed script.
- Fix a **stable locale/config** so generated values do not shift with the
  environment.
- **Pin the faker version** so an upgrade cannot silently change the dataset.
- Generate in a **deterministic order** — no reliance on map/set iteration
  order or wall-clock time.
- Record/print the seed so any dataset can be reproduced exactly.
- Produce **varied** rows — vary string lengths, optional-field presence, value
  ranges, and timestamps. Never N copies of one row.
- Cover the **schema/domain-relevant edge cases** so every UI state renders:
  - **empty** — zero rows / empty collections (the empty-state UI)
  - **long** — long strings, long lists (overflow / truncation UI)
  - **large** — big numbers, large counts (formatting / pagination UI)
  - **boundary** — min/max and just-over/just-under schema limits
  - **all status/enum variants** — one record per status so every badge/branch
    renders
- Keep edge cases **bounded** — realistic extremes the schema and domain allow,
  not malformed data the product need not accept.

## Build

- The seed script is **idempotent and re-runnable**: running it again converges
  to the same governed dataset rather than appending duplicates.
- Guardrails:
  - **Explicit faker seed** — reproducible runs.
  - **Clearly synthetic, non-PII values** — never real or realistic personal
    data.
  - **Never against / mixed with production** — seed only non-production
    environments; the script must refuse a production target.
- Prefer the faker for bulk variety; add **curated literal edge-case records**
  inside the same governed script for boundary cases you must guarantee. Avoid
  thin hardcoded-only data as the *whole* dataset.

## Test

- A semantic faker library is a pinned dependency for the data-backed product.
- A governed, idempotent seed script exists and populates the running product.
- The seed dataset is varied and covers empty / long / large / boundary /
  all-status edge cases (verifiable by row-count + variety in the seeded store).
- Generation is deterministic: explicit seed, stable locale, pinned version,
  ordered generation.
- Sample data is clearly synthetic (no PII) and the seed never targets
  production.

## Cross-cutting

### Boundary with testing

- `sample-data` populates the **running product**; `testing` constructs
  throwaway data for a single assertion. Do not seed the app from test fixtures,
  and do not assert product behavior against the demo seed instead of
  purpose-built test data.
