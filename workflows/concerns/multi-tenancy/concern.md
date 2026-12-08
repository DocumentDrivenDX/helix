# Concern: Multi-Tenancy

## Category
security

Security because its defining failure is a **cross-tenant data leak**.

## Areas
data, api

## Boundary

Owns **tenant isolation** (tenant A never reads/mutates tenant B's data on any path) and the shared-vs-dedicated resource model. Composable (no slot).

See [README-auth-family.md](../README-auth-family.md) for family ownership (`auth` / `authorization-model` / `multi-tenancy` / `security-owasp`, `admin-console`, `unity-catalog`) and ordering invariants (tenant predicate precedes permission; authn precedes authz). Unique guarantee: **no query path resolves a record without the tenant predicate, and tenant identity derives from the authenticated principal — never a client-supplied id alone** (refining OWASP Broken Access Control / IDOR in `security-owasp`).

## Components

- **Isolation model** (TD / DATA_DESIGN; pool → bridge → silo): *shared schema + `tenant_id`* (pool: max density, weakest physical isolation), *shared schema + DB RLS* (session-scoped policy; defense in depth), *schema-per-tenant* (migration fan-out scales with tenants), *database-per-tenant* (silo: per-tenant backup/restore, encryption keys, smallest blast radius), *bridge* (pooled default, siloed for regulatory/noisy-neighbor tenants).
- **Tenant context & resolution**: resolved from authenticated principal (session/JWT claim), subdomain, path, or tenant→deployment lookup; threaded to data access.
- **Tenant-scoped data access**: single enforcement choke point (scoped repo, query helper, RLS, or per-tenant connection).
- **Per-tenant config & limits**: settings, flags, quotas, rate limits for noisy-neighbor control without forking schema/infra.
- **Tenant lifecycle**: automated provisioning (storage/schema/DB + first owner) and single-tenant offboarding (export, delete, decommission).

## Constraints

- **No unscoped path**: every tenant-owned query carries the tenant predicate; no lookup by id/slug/name (`findBySlug(slug)`) may omit it even if authz passes. Enforce at one choke point, not ad-hoc per call site.
- **Principal-derived identity**: derive tenant from authenticated principal or server-validated mapping; never trust client-supplied id/header/path alone (only validate against principal). Reject missing/mismatched tenants with 404/403 — never a default or first match.
- **Deliberate isolation model**: justify the chosen model in TD / DATA_DESIGN (isolation strength, cost/density, noisy-neighbor, backup/restore, compliance, blast radius, fan-out). Pooled models demand *stricter* enforcement diligence.
- **Tested isolation**: negative guard test proves authenticated tenant A cannot read/mutate tenant B (by id, slug, or enumeration) → 404/403 (verification gate).
- **Lifecycle**: automate provisioning beyond a handful of tenants; offboarding exports/deletes one tenant cleanly.

## Drift Signals (anti-patterns to reject in review)

- Lookup by id/slug/name omitting tenant predicate
- Client-supplied tenant header/path/body trusted for access
- Ad-hoc per-query scoping without a single choke point
- Authz check substituting for tenant isolation
- Missing negative cross-tenant guard test (tenant A vs B)
- Isolation model defaulted implicitly without TD/DATA_DESIGN tradeoffs
- Per-tenant schema/column or infra fork instead of config/flags/custom-data
- Manual per-tenant provisioning at scale without version tracking

## When to use

Multi-tenant / SaaS / account-isolated products (auto-selected at high autonomy; `workflows/references/concern-resolution.md`). Composable (no slot); `areas: data, api`. Compose with `auth`, `authorization-model`, `security-owasp`, `domain-driven-design`.

Do **not** select for single-tenant/single-user tools, anonymous public sites, or libraries without tenants.

## Artifact Impact

- TD: isolation model (shared/+RLS/schema/db/bridge), resolution, lifecycle, principal context propagation, single data-access choke point
- DATA_DESIGN: tenant discriminator + scoping (or per-schema/per-db isolation)
- TEST_PLAN: negative cross-tenant guard (tenant A cannot reach tenant B by id/slug)

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation.
