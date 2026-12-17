---
title: "Go-to-Market Plan"
linkTitle: "Go-to-Market Plan"
slug: go-to-market-plan
activity: "Deploy"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **Who do we approach first, with what message, and how will we know it
works?**

Offering Definition owns positioning. Buyer Persona owns who buys. Roadmap owns
the order of future work. This artifact owns the launch. Deliverables such as a
one-page summary or sales deck are separate artifacts listed here and built
with the `present` mode.

## Authoring guidance

- **Start where trust exists.** Existing clients and partners usually buy a new
  service before strangers do.
- **Claim only what is proven or promised.** Give each message one state.
  `Demonstrated` is a result the Offering Definition marks that way.
  `Commitment` is work the provider promises in the Scope Catalog, Service
  Packages, or Risk and Access Model; it says what the provider will do, never
  what the client will gain. A claim marked `To prove` stays out until the Pilot
  Plan records the final decision and the Offering Definition marks the claim
  `Demonstrated`.
- **Match demand to capacity.** For each month, compare planned client starts with
  the onboarding slots the Delivery Model allows, less any already taken. When
  starts exceed slots, move the start or add capacity first. Do not promise a
  start date in a month with no open slot.
- **Make each sales step a decision.** State what the buyer decides and what
  disqualifies them.

_Additional guidance continues in the full prompt below._

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Every message is `Demonstrated` or `Commitment` and cites its source
- [ ] Every month's planned starts fit its available onboarding slots
- [ ] Active clients stay within the Delivery Model's client limit
- [ ] Every sales step has a buyer decision
- [ ] Every sequence step has one owner and a date or condition
- [ ] No client or prospect is named

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
    - {id: example.delivery-model.database-care, kind: informed_by}
    - {id: example.pilot-plan.database-care, kind: informed_by}
---

# Go-to-Market Plan: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Launch Goal

Sign and start six clients in the first two quarters after the pilot.

## Onboarding Capacity

Month 1 starts when the pilot ends. The plan assumes all three participants
convert. They are already onboarded, so they take no slot.

| Month | Planned client starts | Available onboarding slots | Active clients at month end | Client limit | Fits |
|-------|-----------------------|----------------------------|-----------------------------|--------------|------|
| 1 | 0 | 2 | 3 | 18 | Yes |
| 2 | 1 | 2 | 4 | 18 | Yes |
| 3 | 1 | 2 | 5 | 18 | Yes |
| 4 | 2 | 2 | 7 | 18 | Yes, no slot left |
| 5 | 1 | 2 | 8 | 18 | Yes |
| 6 | 1 | 2 | 9 | 18 | Yes |

A third buyer ready in month 4 gets a month 5 start date.

**Source**: delivery-model, Capacity. Onboarding stops at 18 clients until
another engineer is trained.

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

The time-saving claim is left out until pilot measure M2 passes and the pilot's
final decision is recorded.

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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Deploy</strong></a> — Ship to users with appropriate operational support, monitoring, and rollback plans.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/05-deploy/go-to-market-plan.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/iterate/deliverable/">Deliverable</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Go-to-Market Plan Prompt&#10;&#10;Plan how a service finds its first buyers and what the team does each week to&#10;reach them.&#10;&#10;## Purpose&#10;&#10;Answers: **Who do we approach first, with what message, and how will we know it&#10;works?**&#10;&#10;Offering Definition owns positioning. Buyer Persona owns who buys. Roadmap owns&#10;the order of future work. This artifact owns the launch. Deliverables such as a&#10;one-page summary or sales deck are separate artifacts listed here and built&#10;with the `present` mode.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/geoffrey-moore-positioning.md` grounds message consistency.&#10;&#10;## Key Principles&#10;&#10;- **Start where trust exists.** Existing clients and partners usually buy a new&#10;  service before strangers do.&#10;- **Claim only what is proven or promised.** Give each message one state.&#10;  `Demonstrated` is a result the Offering Definition marks that way.&#10;  `Commitment` is work the provider promises in the Scope Catalog, Service&#10;  Packages, or Risk and Access Model; it says what the provider will do, never&#10;  what the client will gain. A claim marked `To prove` stays out until the Pilot&#10;  Plan records the final decision and the Offering Definition marks the claim&#10;  `Demonstrated`.&#10;- **Match demand to capacity.** For each month, compare planned client starts with&#10;  the onboarding slots the Delivery Model allows, less any already taken. When&#10;  starts exceed slots, move the start or add capacity first. Do not promise a&#10;  start date in a month with no open slot.&#10;- **Make each sales step a decision.** State what the buyer decides and what&#10;  disqualifies them.&#10;- **Keep names out.** Describe account profiles. Named lists stay in the sales&#10;  system.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Every message is `Demonstrated` or `Commitment` and cites its source&#10;- [ ] Every month&#x27;s planned starts fit its available onboarding slots&#10;- [ ] Active clients stay within the Delivery Model&#x27;s client limit&#10;- [ ] Every sales step has a buyer decision&#10;- [ ] Every sequence step has one owner and a date or condition&#10;- [ ] No client or prospect is named</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: go-to-market-plan&#10;  type: go-to-market-plan&#10;  activity: deploy&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Go-to-Market Plan: [Offering Name]&#10;&#10;## Launch Goal&#10;&#10;[Signed clients by a date.]&#10;&#10;## Onboarding Capacity&#10;&#10;| Month | Planned client starts | Available onboarding slots | Active clients at month end | Client limit | Fits |&#10;|-------|-----------------------|----------------------------|-----------------------------|--------------|------|&#10;| [month] | [count] | [slots from the Delivery Model, less those taken] | [count] | [limit] | [yes, or what changes] |&#10;&#10;**Source**: [delivery-model, Capacity]&#10;&#10;## Target Accounts&#10;&#10;| Priority | Account profile | Why they buy first | How we reach them |&#10;|----------|-----------------|--------------------|-------------------|&#10;| 1 | [profile] | [trigger or existing trust] | [route] |&#10;| 2 | [profile] | [trigger] | [route] |&#10;&#10;## Message&#10;&#10;| For | Message | State | Source |&#10;|-----|---------|-------|--------|&#10;| [persona role] | [one sentence] | [Demonstrated or Commitment] | [artifact and section] |&#10;&#10;## Channels&#10;&#10;| Channel | Used for | Owner | Cost or effort |&#10;|---------|----------|-------|----------------|&#10;| [existing clients, partner, event, search] | [purpose] | [role] | [estimate] |&#10;&#10;## Sales Steps&#10;&#10;| Step | The buyer decides | Material used | Stop when |&#10;|------|-------------------|---------------|-----------|&#10;| [first conversation] | [decision] | [material] | [disqualifier] |&#10;&#10;## Launch Materials&#10;&#10;| Material | Audience | Built from | Owner |&#10;|----------|----------|------------|-------|&#10;| [one-page summary] | [persona] | [artifacts] | [role] |&#10;&#10;## Sequence&#10;&#10;| Step | Owner | Date or condition |&#10;|------|-------|-------------------|&#10;| [step] | [role] | [date, or what must be true] |&#10;&#10;## Measures&#10;&#10;| Measure | Target | Read | If it misses |&#10;|---------|--------|------|--------------|&#10;| [first conversations, proposals, signed clients, time to sign] | [value] | [cadence] | [change made] |&#10;&#10;## Open Questions&#10;&#10;- [Question, owner, and what it blocks]</code></pre></details></td></tr>
</tbody>
</table>
