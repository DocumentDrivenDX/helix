---
title: "Pricing Model"
linkTitle: "Pricing Model"
slug: pricing-model
activity: "Design"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What do we charge, does it make money, and where do we walk away?**

Business Case owns whether to invest in the service at all. Service Packages
owns what each package contains. This artifact owns price, cost to serve, and
margin. Confirm where it may be stored before writing: cost and margin are
usually more restricted than the rest of the offering.

## Authoring guidance

- **Choose a unit the client understands and cannot dispute.** It should grow
  with the cost to serve.
- **Start from delivery effort.** Take hours from the Delivery Model's Capacity
  table. Include reporting, interruptions, and onboarding.
- **Price against alternatives.** Compare with hiring, a vendor plan, and
  competitors. Cite the source of each comparison.
- **Work real scenarios.** Include one client the service should decline or
  reprice. If every scenario makes money, the range is too narrow.
- **Test the weakest assumption.** Show the margin when effort is higher than
  estimated.
- **Never invent a rate.** A missing rate or cost is an open question for its
  owner, not a guess presented as a figure.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] The unit and the reason for it are stated
- [ ] Cost to serve cites the Delivery Model and shows the arithmetic
- [ ] Small, typical, and declined clients are each worked through
- [ ] Each guardrail names who may approve an exception
- [ ] Assumptions are marked and the riskiest one is tested

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Design</strong></a> — Decide how to build it. Capture trade-offs, contracts, and architecture decisions.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/02-design/pricing-model.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/test/pilot-plan/">Pilot Plan</a><br><a href="../../../artifact-types/deploy/engagement-template/">Engagement Template</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Pricing Model Prompt&#10;&#10;Set a price for each package from the cost to serve and the value to the buyer,&#10;and show the arithmetic.&#10;&#10;## Purpose&#10;&#10;Answers: **What do we charge, does it make money, and where do we walk away?**&#10;&#10;Business Case owns whether to invest in the service at all. Service Packages&#10;owns what each package contains. This artifact owns price, cost to serve, and&#10;margin. Confirm where it may be stored before writing: cost and margin are&#10;usually more restricted than the rest of the offering.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/sba-market-research-competitive-analysis.md` grounds pricing&#10;  evidence.&#10;&#10;## Key Principles&#10;&#10;- **Choose a unit the client understands and cannot dispute.** It should grow&#10;  with the cost to serve.&#10;- **Start from delivery effort.** Take hours from the Delivery Model&#x27;s Capacity&#10;  table. Include reporting, interruptions, and onboarding.&#10;- **Price against alternatives.** Compare with hiring, a vendor plan, and&#10;  competitors. Cite the source of each comparison.&#10;- **Work real scenarios.** Include one client the service should decline or&#10;  reprice. If every scenario makes money, the range is too narrow.&#10;- **Test the weakest assumption.** Show the margin when effort is higher than&#10;  estimated.&#10;- **Never invent a rate.** A missing rate or cost is an open question for its&#10;  owner, not a guess presented as a figure.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] The unit and the reason for it are stated&#10;- [ ] Cost to serve cites the Delivery Model and shows the arithmetic&#10;- [ ] Small, typical, and declined clients are each worked through&#10;- [ ] Each guardrail names who may approve an exception&#10;- [ ] Assumptions are marked and the riskiest one is tested</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: pricing-model&#10;  type: pricing-model&#10;  activity: design&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Pricing Model: [Offering Name]&#10;&#10;## Pricing Basis&#10;&#10;- **Unit**: [what is counted]&#10;- **Why this unit**: [how it tracks cost and value]&#10;- **Billing**: [monthly or annual, in advance or arrears, minimum term]&#10;- **Compared with**: [price of each alternative, with source]&#10;&#10;## Cost to Serve&#10;&#10;| Component | Quantity per client per month | Unit cost | Monthly cost | Source or Assumption |&#10;|-----------|-------------------------------|-----------|--------------|----------------------|&#10;| [labor by role] | [hours] | [rate] | [product] | [delivery-model, Capacity] |&#10;| [tools] | [quantity] | [cost] | [product] | [source] |&#10;| **Total** | | | [sum] | |&#10;&#10;**Onboarding cost**: [amount, and how it is recovered]&#10;&#10;## Price Structure&#10;&#10;| Package | Base price | Includes | Each extra unit | Onboarding fee |&#10;|---------|------------|----------|-----------------|----------------|&#10;| [name] | [price] | [units] | [price] | [price] |&#10;&#10;## Scenarios&#10;&#10;| Client | Units | Package | Monthly price | Monthly cost | Margin | Decision |&#10;|--------|-------|---------|---------------|--------------|--------|----------|&#10;| Small | [n] | [package] | [price] | [cost] | [percent] | [accept] |&#10;| Typical | [n] | [package] | [price] | [cost] | [percent] | [accept] |&#10;| Poor fit | [n] | [package] | [price] | [cost] | [percent] | [decline or reprice] |&#10;&#10;## Guardrails&#10;&#10;| Rule | Limit | Exception approved by |&#10;|------|-------|-----------------------|&#10;| Minimum margin | [percent] | [role] |&#10;| Maximum discount | [percent] | [role] |&#10;| Annual price change | [rule] | [role] |&#10;&#10;## Sensitivity&#10;&#10;| If this changes | To | Typical margin becomes | Response |&#10;|-----------------|----|------------------------|----------|&#10;| [riskiest assumption] | [value] | [percent] | [action] |&#10;&#10;## Open Questions&#10;&#10;- [Missing rate, cost, or approval, and who supplies it]</code></pre></details></td></tr>
</tbody>
</table>
