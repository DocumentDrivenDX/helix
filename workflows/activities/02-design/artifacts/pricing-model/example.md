---
ddx:
  id: example.pricing-model.database-care
  type: pricing-model
  activity: design
  authoring:
    home: repo
  links:
    - {id: example.delivery-model.database-care, kind: informed_by}
    - {id: example.service-packages.database-care, kind: informed_by}
---

# Pricing Model: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Pricing Basis

- **Unit**: one production database instance.
- **Why this unit**: effort rises with each instance, and the client can count it.
- **Billing**: monthly in advance, 12-month minimum term.
- **Compared with**: a database administrator's salary of about $12,500 a month
  with benefits (Assumption, to be checked against a salary survey).

## Cost to Serve

The figures are for a typical client with three instances on the Operate
package. The Delivery Model estimates 18 hours a month for that client.

| Component | Quantity per client per month | Unit cost | Monthly cost | Source or Assumption |
|-----------|-------------------------------|-----------|--------------|----------------------|
| Engineer time | 14 hours | $95 | $1,330 | Hours: delivery-model, Capacity. Rate: Assumption |
| Service lead time | 4 hours | $110 | $440 | Hours: delivery-model, Capacity. Rate: Assumption |
| On-call rotation share | 1 share | $600 | $600 | $12,000 a month (Assumption) across 20 clients |
| Monitoring tools | 3 instances | $40 | $120 | Assumption |
| **Total** | | | $2,490 | |

**Onboarding cost**: 30 hours at $95 is $2,850, recovered by the onboarding fee.

## Price Structure

| Package | Base price | Includes | Each extra unit | Onboarding fee |
|---------|------------|----------|-----------------|----------------|
| Upkeep | $2,400 a month | Up to three instances | $500 a month | $3,000 |
| Operate | $4,500 a month | Up to three instances | $900 a month | $3,000 |

## Scenarios

| Client | Units | Package | Monthly price | Monthly cost | Margin | Decision |
|--------|-------|---------|---------------|--------------|--------|----------|
| Small | 1 | Operate | $4,500 | $1,900 (Assumption) | 58% | Accept |
| Typical | 3 | Operate | $4,500 | $2,490 | 45% | Accept |
| Poor fit: weekly incidents from unsupported versions | 3 | Operate | $4,500 | $4,200 (Assumption) | 7% | Decline until remediated |

## Guardrails

| Rule | Limit | Exception approved by |
|------|-------|-----------------------|
| Minimum margin | 35% | Head of services |
| Maximum discount | 10% | Head of services |
| Annual price change | Published index, at most 5% | Head of services |

## Sensitivity

| If this changes | To | Typical margin becomes | Response |
|-----------------|----|------------------------|----------|
| Engineer time | 21 hours instead of 14 | 30% | Reprice or move query review to every second week |
| Clients sharing the rotation | 10 instead of 20 | 31% | Hold hiring until 15 clients are signed |

## Open Questions

- What does monitoring cost at 60 instances? The platform owner gets a quote.
- What are the loaded hourly rates and the rotation cost? Finance confirms them
  before a price is quoted.
