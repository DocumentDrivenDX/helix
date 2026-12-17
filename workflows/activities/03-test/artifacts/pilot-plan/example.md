---
ddx:
  id: example.pilot-plan.database-care
  type: pilot-plan
  activity: test
  authoring:
    home: repo
  links:
    - {id: example.delivery-model.database-care, kind: informed_by}
    - {id: example.pricing-model.database-care, kind: informed_by}
---

# Pilot Plan: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Pilot Question

Can three engineers deliver the Operate package within the estimated effort, and
do clients recover enough engineer time to renew? The answer decides whether the
service launches.

## Assumptions Under Test

| Assumption | Depends on it | If wrong | Measure |
|------------|---------------|----------|---------|
| A typical client takes 18 hours a month | delivery-model, Capacity | Margin falls below the guardrail | M1 |
| Clients recover four engineer-days a quarter | offering-definition, Proof | The main outcome is not credible | M2 |
| A client security lead accepts the access model | risk-and-access-model, Access Matrix | Onboarding stalls | M3 |

## Participants

- **Number**: three, enough to see effort vary across environments.
- **Profile**: 50 to 300 employees, two to four instances, no database administrator.
- **Not eligible**: versions past end of support, or self-hosted databases.
- **Terms**: half price for 12 weeks; the participant shares incident history and
  joins two reviews. A participant may leave at any time with one week's notice.

## Scope and Timeline

| Phase | Dates or duration | Service items | Output |
|-------|-------------------|---------------|--------|
| Onboard | Weeks 1 to 3 | SVC-01 | First restore test passes |
| Operate | Weeks 4 to 11 | SVC-01, SVC-02, SVC-03, SVC-04 | Two monthly reports |
| Review | Week 12 | None | Launch, revise, or stop |

All three participants onboard together, one more than the delivery model's
limit of two a month. The head of services approved this exception because no
other client is onboarding.

## Readiness

| Needed before the pilot starts | Owner | Artifact |
|--------------------------------|-------|----------|
| Restore test runbook | Primary engineer | runbook, restore test |
| Onboarding checklist | Service lead | engagement-template, onboarding |
| Pilot agreement | Head of services | engagement-template, statement of work |

## Measures

| ID | Measure | Baseline | Pass threshold | Data source | Read on |
|----|---------|----------|----------------|-------------|---------|
| M1 | Delivery hours per client per month | 18 hours estimated | 21 hours or fewer | Time records | Week 11 |
| M2 | Client engineer-days spent on the database | Previous quarter, from tickets | At least four days fewer per quarter | Client tickets | Week 11 |
| M3 | Working days from access request to approval | None; first measurement | 10 or fewer | Onboarding checklist | Week 3 |

## Decision Rule

A measure passes when at least two of the three participants meet its threshold.

| Result | Condition | Next step |
|--------|-----------|-----------|
| Launch | M1 and M2 both pass | Finish the go-to-market plan |
| Revise | Exactly one of M1 and M2 passes | Change pricing or packages, then repeat with two clients |
| Stop | Neither M1 nor M2 passes | Complete the term and close |

M3 does not decide the result. A failure changes the access model.

**Decided by**: head of services, at the week 12 review.

## Exit and Transition

A participant that leaves early gets its runbooks, and its access grants are
removed using the exit checklist.

On launch, participants may move to a standard contract at list price. On revise
or stop, the provider completes the 12 weeks, hands over runbooks, and removes
access using the exit checklist.

## Risks

| Risk | Mitigation | Pause the pilot when |
|------|------------|----------------------|
| An upgrade harms a participant's product | Rehearse on a restored copy | Any severity 1 incident is caused by the provider |
| Engineers work unrecorded hours | Weekly review of time records | Not applicable |

## Results and Decision

This example is at week 4, so only M3 has been read.

| ID | Pass threshold | Actual result | Pass or fail | Evidence | Read on |
|----|----------------|---------------|--------------|----------|---------|
| M1 | 21 hours or fewer | Not yet measured | Not yet measured | Time records | Due week 11 |
| M2 | At least four days fewer per quarter | Not yet measured | Not yet measured | Client tickets | Due week 11 |
| M3 | 10 working days or fewer | 6, 9, and 13 working days | Pass, two of three participants | Onboarding checklists, access approval dates | Week 3 |

- **Final decision**: Not yet decided
- **Decided by**: Head of services, at the week 12 review
- **Decided on**: Not yet decided
- **Reason**: Not yet decided

Sales claims change only after the final decision is recorded.

| Claim | State before | State after | Measure | Updated in |
|-------|--------------|-------------|---------|------------|
| Clients recover four engineer-days a quarter | To prove | Not yet decided | M2 | offering-definition, Proof, after the decision |
