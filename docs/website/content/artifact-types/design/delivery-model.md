---
title: "Delivery Model"
linkTitle: "Delivery Model"
slug: delivery-model
activity: "Design"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **Who does the work, how does it flow, and how many clients can we
serve?**

The Scope Catalog owns what is done. Runbooks own the steps of one procedure.
This artifact owns the team, the flow between them, and capacity. Its effort
figures are the cost basis for the Pricing Model, and its coverage limits what
Service Packages may promise.

## Authoring guidance

- **Staff the catalog.** Map each recurring item to a role. An item nobody
  performs is a promise nobody keeps.
- **Design for absence.** Holidays and departures happen. Coverage by one
  person is not coverage.
- **Label effort figures.** Mark each `Measured` or `Estimate` and name the
  basis. Estimates are tested in the pilot.
- **Count the hidden work.** Include onboarding, reporting, meetings, access
  reviews, and interruptions.
- **Say what automation may do alone.** For each tool or agent, state what it
  does without a person and where a person checks.
- **Stay inside the access model.** If delivery needs more access, change that
  model first.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Each Core and Optional item has a performing role and a backup
- [ ] Coverage hours match what the team can staff
- [ ] Each effort figure is labeled and has a basis
- [ ] Onboarding and exit have entry and completion conditions
- [ ] Automation has stated limits and a person who answers for it
- [ ] The capacity limit and what happens at that limit are stated

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Design</strong></a> — Decide how to build it. Capture trade-offs, contracts, and architecture decisions.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/02-design/delivery-model.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/design/service-packages/">Service Packages</a><br><a href="../../../artifact-types/design/pricing-model/">Pricing Model</a><br><a href="../../../artifact-types/test/pilot-plan/">Pilot Plan</a><br><a href="../../../artifact-types/deploy/runbook/">Runbook</a><br><a href="../../../artifact-types/deploy/engagement-template/">Engagement Template</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Delivery Model Prompt&#10;&#10;Design how a service is delivered to many clients at once by a real team.&#10;&#10;## Purpose&#10;&#10;Answers: **Who does the work, how does it flow, and how many clients can we&#10;serve?**&#10;&#10;The Scope Catalog owns what is done. Runbooks own the steps of one procedure.&#10;This artifact owns the team, the flow between them, and capacity. Its effort&#10;figures are the cost basis for the Pricing Model, and its coverage limits what&#10;Service Packages may promise.&#10;&#10;## Key Principles&#10;&#10;- **Staff the catalog.** Map each recurring item to a role. An item nobody&#10;  performs is a promise nobody keeps.&#10;- **Design for absence.** Holidays and departures happen. Coverage by one&#10;  person is not coverage.&#10;- **Label effort figures.** Mark each `Measured` or `Estimate` and name the&#10;  basis. Estimates are tested in the pilot.&#10;- **Count the hidden work.** Include onboarding, reporting, meetings, access&#10;  reviews, and interruptions.&#10;- **Say what automation may do alone.** For each tool or agent, state what it&#10;  does without a person and where a person checks.&#10;- **Stay inside the access model.** If delivery needs more access, change that&#10;  model first.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Each Core and Optional item has a performing role and a backup&#10;- [ ] Coverage hours match what the team can staff&#10;- [ ] Each effort figure is labeled and has a basis&#10;- [ ] Onboarding and exit have entry and completion conditions&#10;- [ ] Automation has stated limits and a person who answers for it&#10;- [ ] The capacity limit and what happens at that limit are stated</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: delivery-model&#10;  type: delivery-model&#10;  activity: design&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Delivery Model: [Offering Name]&#10;&#10;## Operating Shape&#10;&#10;[Two or three sentences: shared team or dedicated people, where they work, and&#10;what is standard across clients.]&#10;&#10;## Roles and Coverage&#10;&#10;| Role | Performs | Accountable for | Hours covered | Backup |&#10;|------|----------|-----------------|---------------|--------|&#10;| [role] | [SVC-01, SVC-02] | [result] | [hours and time zone] | [role] |&#10;&#10;## Client Lifecycle&#10;&#10;| Stage | Starts when | Work done | Complete when | Typical duration |&#10;|-------|-------------|-----------|---------------|------------------|&#10;| Qualify | [condition] | [work] | [condition] | [duration] |&#10;| Onboard | [condition] | [work] | [condition] | [duration] |&#10;| Operate | [condition] | [work] | [condition] | [term] |&#10;| Review or renew | [condition] | [work] | [condition] | [duration] |&#10;| Exit | [condition] | [work] | [condition] | [duration] |&#10;&#10;## Work Flow&#10;&#10;1. [Where a request or scheduled task enters]&#10;2. [Who sorts it, and by what rule]&#10;3. [Who does it, with what approval]&#10;4. [How it is checked, recorded, and closed]&#10;&#10;## Capacity&#10;&#10;| Work | Effort per client per month | Measured or Estimate | Basis |&#10;|------|-----------------------------|----------------------|-------|&#10;| [service item] | [hours] | [label] | [source] |&#10;| Reporting, meetings, and access reviews | [hours] | [label] | [source] |&#10;| Interruptions | [hours] | [label] | [source] |&#10;&#10;**Onboarding effort**: [hours, once per client]&#10;&#10;**Limit**: [clients per team, onboardings per month, and what happens when&#10;either is reached]&#10;&#10;## Tooling and Automation&#10;&#10;| Tool or agent | Does without a person | A person checks | Runs in |&#10;|---------------|-----------------------|-----------------|---------|&#10;| [tool] | [work] | [what, and when] | [client or provider environment] |&#10;&#10;## Quality and Reporting&#10;&#10;| What the client receives | Cadence | Contents | Owner |&#10;|--------------------------|---------|----------|-------|&#10;| [report or review] | [cadence] | [service items evidenced] | [role] |&#10;&#10;## Limits and Open Questions&#10;&#10;- [What this model cannot do yet, and what would change it]</code></pre></details></td></tr>
</tbody>
</table>
