# Concern: Unity Catalog (Databricks data governance)

## Category
data-governance

## Areas
data, api, infra

## Platform

**Platform-specific (Databricks).** Unified lakehouse governance layer.

## Boundary

Owns **Databricks data/AI governance**: `catalog.schema.object` namespace, grants, lineage, governed external storage. Composable (no slot).

- **Auth family**: [README-auth-family.md](../README-auth-family.md) — app-layer `authorization-model` and UC grants compose; neither replaces the other.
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
