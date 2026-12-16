---
title: "Pilot Plan"
linkTitle: "Pilot Plan"
slug: pilot-plan
activity: "Test"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What must be true before we sell this widely, and how will we find
out?**

Test Plan owns verification of software. Feasibility Study owns whether
something can be built. This artifact owns a trial of the service with real
clients. Write it before the runbooks and engagement templates are finished,
because it says which ones the pilot needs.

## Authoring guidance

- **Test the weakest assumptions.** Collect them from the Offering Definition
  (`To prove`), the Delivery Model (`Estimate`), and the Pricing Model
  (sensitivity). Skip what is already demonstrated.
- **Set thresholds first.** A threshold written after the results is a
  description, not a test.
- **Measure effort as well as satisfaction.** A pilot clients love can still
  lose money.
- **Write all three endings.** Launch, revise, and stop each need a condition,
  and every possible result must land in exactly one.
- **Protect the participant.** They know it is a pilot, what it costs, and what
  happens at the end.
- **Keep business targets in their place.** Revenue or adoption targets inform
  the launch decision. They do not block work on unrelated deliverables.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Each assumption cites the artifact that depends on it
- [ ] Each measure has a threshold, a data source, and a date
- [ ] Every possible result lands in exactly one of launch, revise, and stop
- [ ] The runbooks and templates the pilot needs are listed
- [ ] Participants are profiles, not names

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Test</strong></a> — Define how we know it works. Plans, suites, and procedures that bind specs to implementation.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/03-test/pilot-plan.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Pilot Plan Prompt&#10;&#10;Plan a pilot that can prove the offering wrong.&#10;&#10;## Purpose&#10;&#10;Answers: **What must be true before we sell this widely, and how will we find&#10;out?**&#10;&#10;Test Plan owns verification of software. Feasibility Study owns whether&#10;something can be built. This artifact owns a trial of the service with real&#10;clients. Write it before the runbooks and engagement templates are finished,&#10;because it says which ones the pilot needs.&#10;&#10;## Key Principles&#10;&#10;- **Test the weakest assumptions.** Collect them from the Offering Definition&#10;  (`To prove`), the Delivery Model (`Estimate`), and the Pricing Model&#10;  (sensitivity). Skip what is already demonstrated.&#10;- **Set thresholds first.** A threshold written after the results is a&#10;  description, not a test.&#10;- **Measure effort as well as satisfaction.** A pilot clients love can still&#10;  lose money.&#10;- **Write all three endings.** Launch, revise, and stop each need a condition,&#10;  and every possible result must land in exactly one.&#10;- **Protect the participant.** They know it is a pilot, what it costs, and what&#10;  happens at the end.&#10;- **Keep business targets in their place.** Revenue or adoption targets inform&#10;  the launch decision. They do not block work on unrelated deliverables.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Each assumption cites the artifact that depends on it&#10;- [ ] Each measure has a threshold, a data source, and a date&#10;- [ ] Every possible result lands in exactly one of launch, revise, and stop&#10;- [ ] The runbooks and templates the pilot needs are listed&#10;- [ ] Participants are profiles, not names</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: pilot-plan&#10;  type: pilot-plan&#10;  activity: test&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Pilot Plan: [Offering Name]&#10;&#10;## Pilot Question&#10;&#10;[The one question the pilot answers, and the decision it informs.]&#10;&#10;## Assumptions Under Test&#10;&#10;| Assumption | Depends on it | If wrong | Measure |&#10;|------------|---------------|----------|---------|&#10;| [assumption] | [artifact and section] | [consequence] | [M1] |&#10;&#10;## Participants&#10;&#10;- **Number**: [count, and why that is enough]&#10;- **Profile**: [size, environment, persona]&#10;- **Not eligible**: [disqualifiers]&#10;- **Terms**: [price, length, what the participant agrees to share, and how it can&#10;  leave early]&#10;&#10;## Scope and Timeline&#10;&#10;| Phase | Dates or duration | Service items | Output |&#10;|-------|-------------------|---------------|--------|&#10;| [onboard] | [duration] | [SVC-01] | [output] |&#10;| [operate] | [duration] | [SVC-01, SVC-02] | [output] |&#10;| [review] | [duration] | None | [decision] |&#10;&#10;## Readiness&#10;&#10;| Needed before the pilot starts | Owner | Artifact |&#10;|--------------------------------|-------|----------|&#10;| [runbook, template, access, tool] | [role] | [link] |&#10;&#10;## Measures&#10;&#10;| ID | Measure | Baseline | Pass threshold | Data source | Read on |&#10;|----|---------|----------|----------------|-------------|---------|&#10;| M1 | [measure] | [value, or how it is taken] | [value] | [system] | [week or date] |&#10;&#10;## Decision Rule&#10;&#10;[How results from several participants combine into one pass or fail per measure.]&#10;&#10;| Result | Condition | Next step |&#10;|--------|-----------|-----------|&#10;| Launch | [condition citing measures] | [step] |&#10;| Revise | [condition] | [which artifact changes] |&#10;| Stop | [condition] | [how it is wound down] |&#10;&#10;**Decided by**: [role], on [date or milestone]&#10;&#10;## Exit and Transition&#10;&#10;[What happens to each participant after each result, including data and access.]&#10;&#10;## Risks&#10;&#10;| Risk | Mitigation | Pause the pilot when |&#10;|------|------------|----------------------|&#10;| [risk] | [control] | [condition] |</code></pre></details></td></tr>
</tbody>
</table>
