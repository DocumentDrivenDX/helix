# Concern: Databricks Declarative Pipelines (Lakeflow / DLT)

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
