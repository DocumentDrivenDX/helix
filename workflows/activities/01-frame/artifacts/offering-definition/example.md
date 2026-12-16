---
ddx:
  id: example.offering-definition.database-care
  type: offering-definition
  activity: frame
  authoring:
    home: repo
  links:
    - {id: example.buyer-persona.database-care, kind: informed_by}
---

# Offering Definition: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Offering Statement

For software companies that run production PostgreSQL without a database
administrator, Database Care is a monthly operations service that keeps
databases patched, recoverable, and tuned. Unlike a contractor called after an
outage, it does the preventive work on a schedule and shows the evidence.

## Client Problem

Nobody owns the database. Upgrades slip until support ends, backups are never
restored, and senior engineers handle incidents in systems they did not
design. Interviewed buyers put the cost at six to ten engineer-days a quarter
(buyer-persona, Evidence E1).

## Outcomes

| Outcome for the client | How the client sees it | What the provider controls |
|------------------------|------------------------|----------------------------|
| Backups are known to restore | Monthly restore-test record with duration | Running the test and fixing failures |
| No database runs an unsupported version | Version table in the monthly report | Planning and running upgrades in agreed windows |
| Slow queries are found before users report them | Ranked query list with changes made | Weekly review and tuning |

## Positioning

| Alternative | Why buyers choose it | Where this service is better | Where it is worse | Evidence |
|-------------|----------------------|------------------------------|-------------------|----------|
| Hire for the role | Full attention and deep context | Costs less than one salary; no single point of absence | Less knowledge of the client's product | Assumption |
| Cloud vendor support plan | Already on the bill | Covers queries, upgrades, and restore tests | Cannot fix the vendor's platform | buyer-persona, Objections |
| Do nothing | No new cost | Work has an owner and a date | Adds a monthly cost and a third party with access | buyer-persona, Buying Triggers |

## Boundaries

- Application code changes stay with the client's engineers.
- Databases other than PostgreSQL are not accepted.
- Data modeling for new products is separate project work.

## Proof

| Claim | State | Evidence, or the measure that will prove it |
|-------|-------|---------------------------------------------|
| Monthly restore tests are practical at this size | Demonstrated | Twelve months of tests on the provider's own databases |
| Clients recover four engineer-days a quarter | To prove | Pilot measure M2 |

## Open Questions

- Should the service accept self-hosted databases? The service owner decides
  before the Scope Catalog is final; it affects access and tooling.
- Does the service cost less than one salary? Check the Pricing Model against a
  salary survey.
