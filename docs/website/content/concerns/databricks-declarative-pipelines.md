---
title: "Databricks Declarative Pipelines (Lakeflow / DLT)"
slug: databricks-declarative-pipelines
generated: true
aliases:
  - /reference/glossary/concerns/databricks-declarative-pipelines
---

**Category:** Data-Pipeline · **Areas:** data, infra

## Description

## Category
data-pipeline

## Areas
data, infra

## Platform

**Platform-specific (Databricks).** Lakeflow Spark Declarative Pipelines (SDP, formerly DLT), with Lakeflow Connect (ingestion) and Lakeflow Jobs (orchestration, formerly Workflows). Legacy DLT runs unchanged; prefer current APIs.

## Boundary

Owns **declarative ETL on Databricks**: datasets, transforms, and expectations with framework-managed DAG and incremental processing. Composable (no slot).

- **`domain-driven-design` / data modeling**: logical data meaning; SDP owns declarative execution.
- **`enterprise-integration-patterns` (EIP)**: cross-system async messaging (channels, routers, idempotent receivers, DLQ); SDP owns in-pipeline transforms/expectations/DAG (broker edges still honor EIP at-least-once/idempotency).
- **`unity-catalog`** governs outputs (`catalog.schema`, grants, lineage); **`testing` / `verification`** own test strategy/evidence gate (expectations complement, never replace, unit/e2e tests).

## Components

- **Datasets** (framework builds DAG and runs incrementally; `from pyspark import pipelines as dp`, legacy `import dlt`): *streaming table* (incremental/append: `@dp.table` / `@dlt.table` / `CREATE OR REFRESH STREAMING TABLE`); *materialized view* (kept-fresh: `@materialized_view` / batch `@dlt.table` / `CREATE OR REFRESH MATERIALIZED VIEW`); *temporary view* (unpublished: `@temporary_view` / `@dlt.view`).
- **Expectations** (row-level; metrics in Data Quality tab / event log): *warn* (default retain+metric: `@dp.expect("name", "pred")` / `CONSTRAINT name EXPECT (pred)`), *drop* (drop+metric: `@dp.expect_or_drop(...)` / `ON VIOLATION DROP ROW`), *fail* (halt run: `@dp.expect_or_fail(...)` / `ON VIOLATION FAIL UPDATE`), grouped `@dp.expect_all[_or_drop|_or_fail](dict)`.
- **Framework-managed**: DAG resolution, incremental state, CDC (**AUTO CDC / `APPLY CHANGES`**), lineage (`unity-catalog`), **dev** (reused compute) vs **prod** (fresh compute, retries) modes, transformation unit tests.

## Constraints

- **Declarative datasets & DAG**: choose streaming table vs materialized view deliberately; let SDP own DAG, ordering, and incremental state — no hand-rolled orchestration or bookkeeping.
- **Expectations on every published dataset**: match action to intent — **warn** (observe-only), **drop** (quarantine bad rows without halting), **fail** (must-not-pass invariants only; halts run). No expectation-less published datasets.
- **Framework CDC**: use **AUTO CDC / `APPLY CHANGES`**, not hand-rolled merges.
- **Governed output**: publish to Unity Catalog `catalog.schema` (`unity-catalog`), never ungoverned/legacy locations.
- **Dev vs prod**: iterate in dev mode; run scheduled prod pipelines in prod mode (fresh compute, retries).

## Drift Signals (anti-patterns to reject in review)

- Hand-rolled orchestration, dependency wiring, or incremental bookkeeping
- Published dataset lacking expectations; `fail` where rows should drop, or `warn` on must-not-pass invariants
- Hand-written CDC merge instead of AUTO CDC / `APPLY CHANGES`
- Output outside Unity Catalog `catalog.schema`
- Dev-mode shortcuts (reused compute, skipped retries) shipped to production
- Expectations substituting for unit/e2e tests (`testing` / `verification`)

## When to use

Products running **Databricks lakehouse ETL as declarative pipelines**; pair with `unity-catalog` and (if app-consumed) `databricks-apps`. Composable (no slot); `areas: data, infra`.

Do **not** select for non-Databricks ETL or thin apps without pipelines (use generic data-modeling / EIP).

## Artifact Impact

- TD: declarative datasets + DAG/incremental, AUTO CDC / APPLY CHANGES, dev vs prod modes, dataset shape, expectation policy (warn/drop/fail), CDC strategy
- DATA_DESIGN: streaming tables/materialized views in governed `catalog.schema`
- data-quality-expectations: per-dataset expectations
- TEST_PLAN: transformation-logic unit tests

## ADR References

No ADR for selection (`concerns.md` records it); ADR only on deviation. Source semantics, volume, or CDC ordering uncertainties → `tech-spike` (`workflows/references/concern-resolution.md`).

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **declarative ETL on Databricks** — declaring datasets,
transformations, and data-quality expectations and letting the framework manage
orchestration and incremental processing. They do not restate the logical data
model (`domain-driven-design`), the grant model (`unity-catalog`), or
cross-system messaging (`enterprise-integration-patterns`) — see the boundary in
`concern.md`.

## Requirements (Frame activity)

- Confirm ETL runs **on Databricks as declarative pipelines** (Lakeflow / SDP,
  formerly DLT).
- Identify the **sources** (cloud storage, Kafka/Kinesis/etc.) and the
  **published datasets** the product needs, plus the data-quality invariants per
  dataset.

## Design

- Decide each dataset's shape: **streaming table** (incremental/append source)
  vs **materialized view** (kept-fresh transformation) vs **temporary view**
  (intermediate, unpublished).
- Design the **data-quality expectation policy** per dataset, choosing
  warn/drop/fail to match intent (observe-and-keep / quarantine / must-not-pass).
- Design **CDC** via **AUTO CDC / `APPLY CHANGES`** where upserts from a change
  feed are needed — not a hand-rolled merge.
- Target the pipeline output at a governed **Unity Catalog `catalog.schema`**.

## Implementation

- Import `from pyspark import pipelines as dp` (legacy `import dlt` still runs).
- Declare datasets with `@dp.table` (streaming table) / `@materialized_view` /
  `@temporary_view`, or the SQL `CREATE OR REFRESH STREAMING TABLE` /
  `MATERIALIZED VIEW` — let the framework build the dependency DAG and process
  incrementally. Do not hand-roll orchestration or incremental bookkeeping.
- Declare **expectations** on each published dataset:
  - warn: `@dp.expect("name", "predicate")` / `CONSTRAINT ... EXPECT (...)`
  - drop: `@dp.expect_or_drop(...)` / `... ON VIOLATION DROP ROW`
  - fail: `@dp.expect_or_fail(...)` / `... ON VIOLATION FAIL UPDATE`
  - grouped: `@dp.expect_all` / `expect_all_or_drop` / `expect_all_or_fail`
- Use **AUTO CDC / `APPLY CHANGES`** for change-data-capture upserts.
- Run scheduled pipelines in **production** mode (fresh compute, retries); use
  **development** mode only for iteration.

## Testing / Verification

- **Unit-test** the transformation logic (the framework supports this).
- Verify expectations behave: feed a row that violates a **drop** expectation
  and confirm it is **dropped** from the target (and counted in metrics); feed a
  row that violates a **fail** expectation and confirm the update **halts** —
  observed in the Data Quality tab / event log, not assumed.
- Verify the published datasets land in the governed **Unity Catalog
  `catalog.schema`** and lineage is captured.

## Boundary with neighbors

See `concern.md` for the canonical Boundary (vs domain modeling,
`enterprise-integration-patterns`, `unity-catalog`, `testing` /
`verification`). Composition in the Databricks family: this concern produces
the data; `unity-catalog` governs it; `databricks-apps` hosts apps that
consume it — each owns its piece, none restates the others.

## Quality Gates

- ETL is expressed as **declarative datasets** (streaming tables / materialized
  views) with the framework owning the **dependency DAG** and **incremental
  processing** — no hand-rolled orchestration.
- **Every published dataset declares data-quality expectations**, with the
  action (warn/drop/fail) chosen to match intent; **fail** is reserved for
  must-not-pass invariants.
- A **drop** expectation is verified to drop violating rows from the target (with
  metrics), and a **fail** expectation is verified to halt the update — observed
  in the event log / Data Quality tab.
- CDC upserts use **AUTO CDC / `APPLY CHANGES`**, not a hand-written merge.
- Published datasets land in a governed **Unity Catalog `catalog.schema`** (not a
  legacy/ungoverned location); scheduled runs use **production** mode.
