---
title: "Service Packages"
linkTitle: "Service Packages"
slug: service-packages
activity: "Design"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What can a client buy, and what are we bound to?**

The Scope Catalog owns the items. The Delivery Model owns coverage. This
artifact combines them into commitments. Pricing Model owns every price, so
this document can be shared with buyers.

## Authoring guidance

- **Offer few packages.** Two or three is usual. Each suits a different buyer
  from the Buyer Persona, and each has a reason to exist.
- **Promise only what is staffed.** Check each level against coverage hours,
  backups, and the capacity limit. A round-the-clock level needs a
  round-the-clock rotation.
- **Separate response from resolution.** Response is in the provider's control.
  Resolution often depends on the client or a vendor.
- **Define the clock.** State when it starts, what pauses it, and which system
  records it.
- **Define severity by effect on the client**, not by the provider's effort.
- **State the remedy and its limit.** Legal terms belong in the contract; name
  the intent here and mark it for legal review.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Every included item cites an `SVC` ID
- [ ] Every level has a clock, a start, a stop, and a data source
- [ ] Every level fits the Delivery Model's coverage and capacity
- [ ] Severity is defined by client effect with an example
- [ ] No price appears

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Design</strong></a> — Decide how to build it. Capture trade-offs, contracts, and architecture decisions.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/02-design/service-packages.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/design/pricing-model/">Pricing Model</a><br><a href="../../../artifact-types/test/pilot-plan/">Pilot Plan</a><br><a href="../../../artifact-types/deploy/engagement-template/">Engagement Template</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a><br><a href="../../../artifact-types/iterate/deliverable/">Deliverable</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Service Packages Prompt&#10;&#10;Group service items into packages a buyer can choose between, and set service&#10;levels the team can keep.&#10;&#10;## Purpose&#10;&#10;Answers: **What can a client buy, and what are we bound to?**&#10;&#10;The Scope Catalog owns the items. The Delivery Model owns coverage. This&#10;artifact combines them into commitments. Pricing Model owns every price, so&#10;this document can be shared with buyers.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/google-sre-incident-management-guide.md` grounds severity and&#10;  response definitions.&#10;&#10;## Key Principles&#10;&#10;- **Offer few packages.** Two or three is usual. Each suits a different buyer&#10;  from the Buyer Persona, and each has a reason to exist.&#10;- **Promise only what is staffed.** Check each level against coverage hours,&#10;  backups, and the capacity limit. A round-the-clock level needs a&#10;  round-the-clock rotation.&#10;- **Separate response from resolution.** Response is in the provider&#x27;s control.&#10;  Resolution often depends on the client or a vendor.&#10;- **Define the clock.** State when it starts, what pauses it, and which system&#10;  records it.&#10;- **Define severity by effect on the client**, not by the provider&#x27;s effort.&#10;- **State the remedy and its limit.** Legal terms belong in the contract; name&#10;  the intent here and mark it for legal review.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Every included item cites an `SVC` ID&#10;- [ ] Every level has a clock, a start, a stop, and a data source&#10;- [ ] Every level fits the Delivery Model&#x27;s coverage and capacity&#10;- [ ] Severity is defined by client effect with an example&#10;- [ ] No price appears</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: service-packages&#10;  type: service-packages&#10;  activity: design&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Service Packages: [Offering Name]&#10;&#10;## Package Summary&#10;&#10;| Package | Suits | Main promise | Reason to move up |&#10;|---------|-------|--------------|-------------------|&#10;| [name] | [buyer and situation] | [promise] | [event] |&#10;&#10;## Package Contents&#10;&#10;| Service item | [Package A] | [Package B] |&#10;|--------------|-------------|-------------|&#10;| SVC-01 [item] | [included, with quantity or cadence] | [included] |&#10;| SVC-02 [item] | [not included] | [included] |&#10;&#10;## Severity Definitions&#10;&#10;| Severity | Effect on the client | Example |&#10;|----------|----------------------|---------|&#10;| 1 | [effect] | [example] |&#10;| 2 | [effect] | [example] |&#10;| 3 | [effect] | [example] |&#10;&#10;## Service Levels&#10;&#10;| Commitment | [Package A] | [Package B] | Clock starts | Clock stops |&#10;|------------|-------------|-------------|--------------|-------------|&#10;| First response, severity 1 | [time and hours] | [time and hours] | [event] | [event] |&#10;| [Scheduled work completed] | [target] | [target] | [event] | [event] |&#10;&#10;## Measurement and Exclusions&#10;&#10;- **Data source**: [system of record]&#10;- **Reported**: [where and how often]&#10;- **Clock pauses when**: [waiting on client approval or a vendor]&#10;- **Does not count**: [planned maintenance, unsupported environment]&#10;&#10;## Remedies&#10;&#10;[What the client receives when a level is missed, the limit, and what triggers&#10;a review. Mark terms that need legal review.]&#10;&#10;## Changing Packages&#10;&#10;[When a client can move up or down, the notice needed, and what changes first.]</code></pre></details></td></tr>
</tbody>
</table>
