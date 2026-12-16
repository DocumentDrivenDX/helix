---
ddx:
  id: example.service-packages.database-care
  type: service-packages
  activity: design
  authoring:
    home: repo
  links:
    - {id: example.scope-catalog.database-care, kind: informed_by}
    - {id: example.delivery-model.database-care, kind: informed_by}
---

# Service Packages: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Package Summary

| Package | Suits | Main promise | Reason to move up |
|---------|-------|--------------|-------------------|
| Upkeep | A team that handles its own incidents | Preventive work happens on schedule | An incident the team could not resolve |
| Operate | A team with no one on call for the database | Preventive work plus incident response at all hours | Not applicable; this is the top package |

## Package Contents

| Service item | Upkeep | Operate |
|--------------|--------|---------|
| SVC-01 Restore test | Monthly | Monthly |
| SVC-02 Version upkeep | Included | Included |
| SVC-03 Query review | Every second week | Weekly |
| SVC-04 Incident response | Not included | Included |
| SVC-05 Major migration | Quoted separately | Quoted separately |

## Severity Definitions

| Severity | Effect on the client | Example |
|----------|----------------------|---------|
| 1 | The client's product is down or losing data | Primary database does not accept connections |
| 2 | The product works but users notice | Queries take ten times longer than usual |
| 3 | No user effect yet | A replica lags behind |

## Service Levels

| Commitment | Upkeep | Operate | Clock starts | Clock stops |
|------------|--------|---------|--------------|-------------|
| First response, severity 1 | Not offered | 30 minutes, all hours | Alert fires or client calls | An engineer replies in the incident channel |
| First response, severity 2 | Next working day | Two working hours | Ticket opens | An engineer replies in the ticket |
| Monthly restore test completed | By month end | By month end | First day of the month | Restore record is attached |

No resolution time is promised. Resolution can depend on the cloud vendor or
on client approval.

## Measurement and Exclusions

- **Data source**: ticket and alert timestamps.
- **Reported**: monthly service report.
- **Clock pauses when**: the engineer is waiting for client approval.
- **Does not count**: cloud vendor outages and windows the client postponed.

## Remedies

A missed severity 1 response earns a credit against the next month's fee. Three
missed levels in a quarter start a review with the service lead. Legal reviews
the credit cap before it enters a contract.

## Changing Packages

A client can move up at the start of any month after a one-week on-call setup.
A client can move down at renewal with 60 days' notice.
