---
ddx:
  id: example.risk-and-access-model.database-care
  type: risk-and-access-model
  activity: frame
  authoring:
    home: repo
  links:
    - {id: example.scope-catalog.database-care, kind: informed_by}
---

# Risk and Access Model: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Access Principles

- Every provider identity belongs to one named person or one named automation.
- The client can revoke all access without the provider's help.
- Routine work uses a role that cannot read table contents.

## Access Matrix

| Provider role | Access level | Service items that need it | Why a lower level is not enough | Standing or on request |
|---------------|--------------|----------------------------|---------------------------------|------------------------|
| Database engineer | Monitoring role: statistics and settings, no table contents | SVC-03 | Query statistics are hidden from ordinary users | Standing |
| Database engineer | Instance administrator | SVC-02, SVC-03, SVC-04 | Upgrades, index changes, and failover need it | On request, four hours |
| Database engineer | Administrator of a restored test instance | SVC-01, SVC-02 | Investigating a failed restore and rehearsing an upgrade need it | On request, four hours, isolated network only |
| Restore automation | Create an isolated instance from a backup, count its rows, and delete it | SVC-01, SVC-02 | Restore tests and upgrade rehearsals need a real backup | Standing, isolated network only |

## Access Lifecycle

| Stage | What happens | Owner | Time limit | Record kept |
|-------|--------------|-------|------------|-------------|
| Grant | Client adds named identities to a group it owns | Client platform lead | Before onboarding ends | Group change log |
| Review | Both parties compare the group with the staffing list | Service lead | Every quarter | Review note in the monthly report |
| Emergency use | Engineer requests administrator access and states the incident | Client on-call contact | Four hours | Access log and incident record |
| Staff departure | Provider tells the client and removes the identity | Service lead | One working day | Departure ticket |
| Contract end | Client deletes the group; provider confirms no copies remain | Client platform lead | Last contract day | Signed exit checklist |

## Action Approvals

| Action class | Examples | Who approves | Recovery path |
|--------------|----------|--------------|---------------|
| Read | Query statistics, settings | Standing approval in the contract | Not needed |
| Restored test instance | Create it, count its rows, delete it | Standing approval in the contract | Restore the backup again |
| Reversible change | Add an index, change a setting | Client platform lead, per change or by agreed list | Drop the index or restore the setting |
| Destructive, service-stopping, or cost-raising | Major upgrade, failover, larger instance | Client platform lead, each time | Restore from the latest backup; SVC-01 tests restores monthly, and SVC-02 rehearses each upgrade |

## Data Handling

| Data | Seen | Copied out of the client environment | Kept for | Protection |
|------|------|--------------------------------------|----------|------------|
| Table contents | Only during approved incident, failed-restore, or rehearsal work | No | Not kept | Time-limited access, logged |
| Query text and statistics | Yes | Yes, with literal values removed | 13 months | Encrypted store, named readers |

## Risks

| Risk | Likelihood | Impact | Owner | Mitigation | What remains |
|------|------------|--------|-------|------------|--------------|
| A provider identity is stolen | L | H | Service lead | Hardware-backed sign-in, no standing administrator access | Exposure of query statistics |
| An upgrade causes downtime | M | M | Service lead | Rehearsal on a restored copy, agreed window | Overrun beyond the window |
| The client delays an approval and support ends | M | M | Client platform lead | Dates raised 12 months ahead in each report | Unsupported version runs at the client's risk |

## Open Questions

- Does the provider's insurance cover data loss during approved emergency work?
  Legal confirms before the first contract is signed.
