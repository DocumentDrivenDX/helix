---
ddx:
  id: example.scope-catalog.database-care
  type: scope-catalog
  activity: frame
  authoring:
    home: repo
  links:
    - {id: example.offering-definition.database-care, kind: informed_by}
---

# Scope Catalog: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Scope Summary

The service covers production PostgreSQL databases on managed cloud hosting. It
is counted per database instance.

## Service Items

| ID | Item | Class | Trigger or cadence | What is done | Evidence left | Client must provide |
|----|------|-------|--------------------|--------------|---------------|---------------------|
| SVC-01 | Restore test | Core | Monthly | Restore the latest backup to an isolated instance and check row counts | Restore record with duration | A restore target in the client's account |
| SVC-02 | Version upkeep | Core | Minor release, or 12 months before end of support | Plan, rehearse, and apply the upgrade | Change record and version table | A maintenance window |
| SVC-03 | Query review | Core | Weekly or every second week, by package | Rank slow queries and propose or apply index changes | Ranked list with actions | An engineer to review code changes |
| SVC-04 | Incident response | Optional | Alert or client call | Restore service and write the cause | Incident record | A contact who can approve emergency changes |
| SVC-05 | Major migration | Project | On request | Move a database to a new platform or region | Migration report | A named project owner |

## Exclusions

| Not included | Who does it | What we do if asked |
|--------------|-------------|---------------------|
| Application code changes | Client engineers | Describe the change needed |
| Databases other than PostgreSQL | Client or another provider | Decline |
| Data modeling for new products | Separate project | Quote |

## Responsibility Split

| Activity | Accountable | Does the work | Consulted | Informed |
|----------|-------------|---------------|-----------|----------|
| Restore testing | Provider | Provider | Client platform lead | Client VP Engineering |
| Approving a maintenance window | Client | Client platform lead | Provider | Backend engineers |
| Application code changes | Client | Client engineers | Provider | Client platform lead |

## Supported Environments

| Condition | Supported | Reason |
|-----------|-----------|--------|
| PostgreSQL version with at least 12 months of support left | Yes | Standard upkeep applies |
| PostgreSQL version with less than 12 months of support left | Yes | SVC-02 schedules the upgrade at onboarding |
| PostgreSQL version past end of support | After remediation | An upgrade project comes first |
| Self-hosted on client servers | No | Host access and tooling differ |

## Scope Changes

The service lead answers a request outside the catalog within two working days
with a quote, a referral, or a refusal. A catalog change applies to an existing
client at renewal, or sooner when the client agrees in writing.
