---
ddx:
  id: example.go-to-market-plan.database-care
  type: go-to-market-plan
  activity: deploy
  authoring:
    home: repo
  links:
    - {id: example.offering-definition.database-care, kind: informed_by}
    - {id: example.buyer-persona.database-care, kind: informed_by}
    - {id: example.scope-catalog.database-care, kind: informed_by}
    - {id: example.risk-and-access-model.database-care, kind: informed_by}
    - {id: example.pilot-plan.database-care, kind: informed_by}
---

# Go-to-Market Plan: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Launch Goal

Sign six clients in the first two quarters after the pilot. The team can onboard
two clients a month and serve 20, so six leaves room for pilot conversions.

## Target Accounts

| Priority | Account profile | Why they buy first | How we reach them |
|----------|-----------------|--------------------|-------------------|
| 1 | Existing project clients that run PostgreSQL | They already trust the provider | Their account lead |
| 2 | Companies whose version loses support within 12 months | The upgrade has a date | Partner referrals and an upgrade guide |

## Message

| For | Message | State | Source |
|-----|---------|-------|--------|
| VP Engineering | We have restored and checked our own backups every month for a year, and will do the same with yours | Demonstrated | offering-definition, Proof |
| Platform lead | Upgrades have an owner and a date | Commitment | scope-catalog, SVC-02 |
| Security lead | Routine work cannot read your table contents | Commitment | risk-and-access-model, Access Matrix |

The time-saving claim is left out until pilot measure M2 passes.

## Channels

| Channel | Used for | Owner | Cost or effort |
|---------|----------|-------|----------------|
| Existing clients | First four contracts | Account leads | Two hours a week |
| Cloud partner referrals | Accounts facing an upgrade | Partner manager | One meeting a month |

## Sales Steps

| Step | The buyer decides | Material used | Stop when |
|------|-------------------|---------------|-----------|
| First conversation | Whether the database lacks an owner | One-page summary | They employ a database administrator |
| Fit assessment | Whether to share version and size facts | Fit assessment template | The database is not PostgreSQL |
| Security review | Whether the access model is acceptable | Risk and Access Model summary | Named access is refused |
| Proposal | Which package to buy | Statement of work | The price breaks a guardrail |

## Launch Materials

| Material | Audience | Built from | Owner |
|----------|----------|------------|-------|
| One-page summary | VP Engineering | offering-definition, service-packages | Service lead |
| Security brief | Security lead | risk-and-access-model | Service lead |

## Sequence

| Step | Owner | Date or condition |
|------|-------|-------------------|
| Build both materials | Service lead | Pilot result is launch |
| Brief account leads | Head of services | Both materials are approved |
| Contact existing clients | Account leads | Two weeks after the briefing |

## Measures

| Measure | Target | Read | If it misses |
|---------|--------|------|--------------|
| First conversations | Eight a month | Monthly | Add a second partner |
| Proposals signed | One in three | Quarterly | Review objections and packages |

## Open Questions

- Does the cloud partner pay for referrals? The partner manager confirms before
  partner outreach starts.
