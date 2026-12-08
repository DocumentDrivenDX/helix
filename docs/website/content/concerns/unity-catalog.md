---
title: "Unity Catalog (Databricks data governance)"
slug: unity-catalog
generated: true
aliases:
  - /reference/glossary/concerns/unity-catalog
---

**Category:** Data-Governance · **Areas:** data, api, infra

## Description

## Category
data-governance

## Areas
data, api, infra

## Platform

**Platform-specific (Databricks).** Unified lakehouse governance layer.

## Boundary

Owns **Databricks data/AI governance**: `catalog.schema.object` namespace, grants, lineage, governed external storage. Composable (no slot).

- **Auth family**: [README-auth-family.md](../readme-auth-family/) — app-layer `authorization-model` and UC grants compose; neither replaces the other.
- **`domain-driven-design`**: logical entities/aggregates; UC registers/governs `catalog.schema.object`.
- **`databricks-declarative-pipelines`** produces datasets (UC governs grants/ownership/lineage); **`databricks-apps`** consumes them (through UC grants, never around them).

## Components

- **Namespace** (regional **metastore** → **catalog** [env/BU isolation] → **schema** → **objects**: tables, views, **volumes** [files], ML **models**, **functions**/UDFs; **managed** [preferred: governance + storage lifecycle] vs **external** [governance only]).
- **Grants & ownership**: downward inheritance (`catalog → schema → objects`) to users/SPs/groups; every securable has an **owner**. Privileges: `USE CATALOG`/`USE SCHEMA` (prerequisites), `SELECT`, `MODIFY`, `READ`/`WRITE VOLUME`, `EXECUTE`, `BROWSE` (metadata+lineage, no data), `CREATE TABLE|SCHEMA|CATALOG|VOLUME|FUNCTION|MODEL`, `MANAGE` (grants/ownership/delete, no auto data), `ALL PRIVILEGES` (avoid), `EXTERNAL USE SCHEMA` (open-API engines).
- **External storage**: **storage credential** + **external location** (URI + `READ`/`WRITE FILES`).
- **Policies & observability**: query-time **row filters** / **column masks**; cross-workspace **lineage** (table/column/notebook/job; visible via `BROWSE`/`SELECT`); **audit logging**.

## Constraints

- **Registered & granted**: all lakehouse assets live in `catalog.schema.object` (Lakebase Postgres under `databricks-apps` exempt) — no Hive metastore, no-isolation tables, or DBFS mounts; require `USE CATALOG` + `USE SCHEMA` + data privilege.
- **Groups, least privilege, prod ownership**: grant to IdP/SCIM **groups** (not individuals); avoid `ALL PRIVILEGES` and broad `READ`/`WRITE FILES` to end users. Prod catalogs/schemas are **group-owned**; prod jobs run as a **service principal**.
- **Managed first; governed external**: prefer **managed** tables/volumes; access external data only via **external location** + **storage credential**; never place external objects at an external location root or overlap DBFS mounts with external locations.
- **Catalog isolation & policies**: isolate by **catalog**; use **row filters** / **column masks** instead of per-audience copies.
- **Composes with app authz**: UC grants never replace app authz (`security-owasp`); apps read **through** UC grants, never around them (`databricks-apps`).

## Drift Signals (anti-patterns to reject in review)

- Asset outside `catalog.schema.object` (Hive metastore, raw DBFS mount, anonymous path)
- Grants to individuals instead of IdP groups; `ALL PRIVILEGES` or broad `READ`/`WRITE FILES` to end users
- Individual-owned prod catalog/schema, or prod job running as a personal identity
- External table/volume at external location root, or DBFS mount overlapping external location
- Audience-forked data copies instead of row filters / column masks
- App or pipeline bypassing UC via hardcoded cloud path or direct credential

## When to use

Products with **Databricks lakehouse data/AI assets**; pair with `databricks-apps` and/or `databricks-declarative-pipelines`. Composable (no slot); `areas: data, api, infra`.

Do **not** select if data is not in Databricks (use generic data-governance / data-modeling).

## Artifact Impact

- TD: `catalog.schema.object` registration, access through UC grants, metastore/catalog layout, managed-vs-external, prod group/ownership model
- DATA_DESIGN: namespace placement, grant model, row filters/column masks, governed external locations

## ADR References

No ADR for selection (`concerns.md` records it); ADR only on deviation. Topology/credential/cross-region uncertainties → `tech-spike` (`workflows/references/concern-resolution.md`).

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **how data and AI assets are registered, granted, and
lineage-tracked on Databricks**. They are the Databricks realization of data
governance. For the boundary (composition with `authorization-model` /
`security-owasp`, `domain-driven-design`, `databricks-apps`,
`databricks-declarative-pipelines`) see `concern.md` and the auth family
ownership table at [README-auth-family.md](../readme-auth-family/).

## Requirements (Frame activity)

- Decide the **catalog isolation boundary** up front: catalogs per environment
  (dev/staging/prod), per business unit, or both.
- Identify every dataset, volume, model, and function the product reads or
  writes, and the **groups** that need access to each.

## Design

- Lay out the **three-level namespace** (`catalog.schema.object`) for the
  product's assets; state the metastore/catalog topology in the TD.
- Decide **managed vs external** per asset — prefer managed; for external data,
  design the **external location + storage credential** rather than raw cloud
  paths or DBFS mounts.
- Design grants as **group-based, least-privilege**: list `USE CATALOG` /
  `USE SCHEMA` plus the specific data privilege (`SELECT`, `MODIFY`,
  `READ VOLUME`, `EXECUTE`, …) each consumer group needs.
- Design **production ownership** as group ownership, and production job
  identity as a **service principal** (app runtime identity: `databricks-apps`).
- Where row-/column-level access differs by audience, design **row filters** and
  **column masks** instead of forked data copies.

## Implementation

- Register every asset in Unity Catalog — no Hive-metastore / no-isolation
  tables, no DBFS-mount-as-data, no anonymous cloud paths.
- `GRANT` to **groups** (IdP-provisioned via account-level SCIM), never to
  individual users; grant the **narrowest** privilege (no reflexive
  `ALL PRIVILEGES`, no broad `READ FILES`/`WRITE FILES` to end users).
- Create external tables/volumes **beneath** a governed external location, never
  at its root.
- Assign **group ownership** to production catalogs/schemas; run production jobs
  under a **service principal** (app runtime identity: `databricks-apps`).
- Apply **row filters** / **column masks** for fine-grained access.
- Let consuming pipelines and apps read through the catalog — no hardcoded cloud
  paths or embedded credentials that bypass grants.

## Testing / Verification

- Verify the namespace: every product asset resolves as
  `catalog.schema.object` (no legacy/Hive/DBFS path).
- Verify access control: a principal **without** the required grant is **denied**
  (negative control), and a principal **with** the grant succeeds — observed,
  not assumed.
- Verify grants are **group-scoped** (no individual-user grants) and production
  assets are **group-owned**.
- Verify **lineage** is captured for the product's key tables (upstream →
  downstream visible in Unity Catalog lineage).

## Quality Gates

- All tables, views, volumes, and models the product uses are **registered in
  Unity Catalog** under `catalog.schema.object` — **no unmanaged or anonymous
  data access** (no Hive metastore, no DBFS-mount data, no raw cloud paths).
- Access is granted **explicitly** and **to groups** (not individual users),
  least-privilege (no reflexive `ALL PRIVILEGES`); verified by a **negative
  control** — an ungranted principal is denied.
- **Production** catalogs/schemas are **group-owned** and production jobs
  run under a **service principal**, not a personal identity.
- External data is reached through a governed **external location** (+ storage
  credential), not a DBFS mount or raw cloud path; nothing is created at an
  external location root.
- Fine-grained access (where required) uses **row filters / column masks**, and
  **lineage** is captured for the product's key datasets.
