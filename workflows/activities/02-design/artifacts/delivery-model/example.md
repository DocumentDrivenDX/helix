---
ddx:
  id: example.delivery-model.database-care
  type: delivery-model
  activity: design
  authoring:
    home: repo
  links:
    - {id: example.scope-catalog.database-care, kind: informed_by}
    - {id: example.risk-and-access-model.database-care, kind: informed_by}
---

# Delivery Model: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Operating Shape

A shared team of three database engineers and one service lead serves all
clients remotely. Every client gets the same monitoring setup, runbooks, and
monthly report.

## Roles and Coverage

| Role | Performs | Accountable for | Hours covered | Backup |
|------|----------|-----------------|---------------|--------|
| Primary engineer | SVC-01, SVC-02, SVC-03 | The client's databases | Weekdays 08:00 to 18:00 client time | Second engineer |
| On-call engineer | SVC-04 | Restoring service | All hours, weekly rotation | Next engineer in the rotation |
| Service lead | Reports, reviews, scope decisions | Client satisfaction and renewal | Weekdays 08:00 to 18:00 client time | Primary engineer |

## Client Lifecycle

| Stage | Starts when | Work done | Complete when | Typical duration |
|-------|-------------|-----------|---------------|------------------|
| Qualify | Buyer asks for a proposal | Check supported environments | Databases accepted or declined | One week |
| Onboard | Contract is signed | Access, monitoring, first restore test | First restore test passes | Three weeks |
| Operate | Onboarding is complete | Scheduled items and requests | Notice is given | 12-month term |
| Review or renew | 60 days before term end | Review results and package | Renewal signed or exit started | Four weeks |
| Exit | Notice is given | Hand over runbooks and remove access | Exit checklist is signed | Two weeks |

## Work Flow

1. A scheduled task, alert, or client request opens a ticket.
2. The primary engineer sorts it by severity within the package's response time.
3. The engineer does the work with the approval its action class requires.
4. A second engineer reviews any change; the ticket closes with its evidence.

## Capacity

| Work | Effort per client per month | Measured or Estimate | Basis |
|------|-----------------------------|----------------------|-------|
| SVC-01 Restore test | 1 hour | Measured | Twelve internal tests |
| SVC-02 Version upkeep | 3 hours | Estimate | Two upgrades a year, averaged |
| SVC-03 Query review | 6 hours | Estimate | One internal database |
| Reporting, meetings, and access reviews | 4 hours | Estimate | Planned agenda |
| Interruptions | 4 hours | Estimate | Interview reports of incident frequency |

**Onboarding effort**: 30 hours, once per client (Estimate).

**Limit**: 20 clients for this team, and two onboardings a month. The provider stops onboarding at 18 until
another engineer is trained.

## Tooling and Automation

| Tool or agent | Does without a person | A person checks | Runs in |
|---------------|-----------------------|-----------------|---------|
| Restore automation | Restores and compares row counts | Every failure, and one pass a quarter | Client environment |
| Query report | Ranks slow queries | Every proposed change | Provider environment |

## Quality and Reporting

| What the client receives | Cadence | Contents | Owner |
|--------------------------|---------|----------|-------|
| Service report | Monthly | Restore record, version table, query changes, incidents | Service lead |
| Service review | Quarterly | Trends, upcoming risks, access review | Service lead |

## Limits and Open Questions

- The rotation covers one incident at a time. A second one waits for the backup.
- Does query review take six hours? The pilot measures it.
