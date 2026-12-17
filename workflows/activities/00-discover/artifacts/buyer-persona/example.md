---
ddx:
  id: example.buyer-persona.database-care
  type: buyer-persona
  activity: discover
  authoring:
    home: repo
---

# Buyer Personas: Database Care

This example describes a fictional provider that operates PostgreSQL databases
for mid-sized software companies. All facts and figures are invented.

## Buying Context

Software companies with 50 to 300 employees run several production databases
and have no database administrator. They hire contractors after an outage and
pay from the infrastructure budget.

## Personas

| Role | Part in the purchase | Responsible for | Pain this service addresses | What a yes requires | Evidence |
|------|----------------------|-----------------|-----------------------------|---------------------|----------|
| VP Engineering | Funds | Uptime and engineering spend | Senior engineers lose days to database incidents | A fixed monthly cost below one hire | E1 |
| Platform lead | Champions | Databases nobody else owns | On-call for a system they did not design | Clear split of who acts during an incident | E1 |
| Backend engineer | Uses | Features that depend on the database | Waits for schema and query advice | An answer within one working day | Assumption |
| Security lead | Can block | Access to production data | A third party holding standing credentials | Named, time-limited access with an audit trail | E2 |

## Buying Triggers

| Event | Who feels it first | Why it opens a purchase | Evidence |
|-------|--------------------|-------------------------|----------|
| A major version reaches end of support within 12 months | Platform lead | The upgrade has a date and no owner | E1 |
| An outage lasts longer than four hours | VP Engineering | The cost of having no owner is visible | E1 |

## Objections

| Objection | Raised by | Answer | Where the answer is proven | Evidence it is raised |
|-----------|-----------|--------|----------------------------|-----------------------|
| "Our cloud vendor already manages the database" | VP Engineering | The vendor runs the host; query tuning, upgrades, and restore tests stay with the client | scope-catalog, Responsibility Split | E1 |
| "You will have our customers' data" | Security lead | Routine work uses a role that cannot read table contents | risk-and-access-model, Access Matrix | E2 |

## Disqualifiers

- The company already employs a database administrator.
- The production database is not PostgreSQL.

## Evidence

| ID | Source type | Date | What it supports |
|----|-------------|------|------------------|
| E1 | Eight buyer interviews | 2026-03-12 | Funder and champion pains, the cost of incidents, both triggers, the cloud vendor objection |
| E2 | Two lost-deal notes | 2026-02-20 | Security review as a blocker, the customer data objection |

## Open Questions

- Do backend engineers value advice enough to renew? Ask during the pilot's
  week-six review.
