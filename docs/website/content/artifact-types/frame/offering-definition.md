---
title: "Offering Definition"
linkTitle: "Offering Definition"
slug: offering-definition
activity: "Frame"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What is this service, for whom, and what does it commit to?**

This is the top of a service-offering flow, the place Product Vision and PRD
hold in software delivery. The Scope Catalog owns the list of work. Service
Packages owns tiers and service levels. Pricing Model owns price. Do not put
any of those here.

## Authoring guidance

- **Commit to outcomes the provider controls.** "Restores are tested each
  month" can be kept. "You will have no outages" cannot.
- **Position against what buyers do today.** The common alternatives to a
  service are hiring, a contractor, the platform vendor's support plan, and
  doing nothing.
- **Draw the edges early.** Name the adjacent work buyers will assume is
  included. Boundaries here govern the Scope Catalog's exclusions.
- **Mark facts you cannot source.** Cite a discover document and section for
  each fact in Client Problem and Positioning. If none supports it yet, write
  `(Assumption)` beside it and add how to check it under Open Questions.
- **Say what is proven.** Mark each proof point `Demonstrated` or `To prove`,
  and name the pilot measure that would prove it. Change that mark only after
  the Pilot Plan records the result and the final decision.
- **Use the buyer's words.** Avoid internal delivery terms.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] The statement is one sentence a buyer would repeat correctly
- [ ] Each outcome is observable and within the provider's control
- [ ] Hiring and doing nothing are among the alternatives
- [ ] At least two adjacent services are ruled out
- [ ] Each fact cites a discover document or is marked `Assumption`
- [ ] No unproven claim reads as demonstrated

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Frame</strong></a> — Define what the system should do, for whom, and how success will be measured.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/01-frame/offering-definition.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/frame/scope-catalog/">Scope Catalog</a><br><a href="../../../artifact-types/frame/risk-and-access-model/">Risk And Access Model</a><br><a href="../../../artifact-types/design/delivery-model/">Delivery Model</a><br><a href="../../../artifact-types/design/service-packages/">Service Packages</a><br><a href="../../../artifact-types/design/pricing-model/">Pricing Model</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a><br><a href="../../../artifact-types/iterate/deliverable/">Deliverable</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Offering Definition Prompt&#10;&#10;Define one service precisely enough that scope, delivery, and price can follow&#10;from it.&#10;&#10;## Purpose&#10;&#10;Answers: **What is this service, for whom, and what does it commit to?**&#10;&#10;This is the top of a service-offering flow, the place Product Vision and PRD&#10;hold in software delivery. The Scope Catalog owns the list of work. Service&#10;Packages owns tiers and service levels. Pricing Model owns price. Do not put&#10;any of those here.&#10;&#10;## Authority&#10;&#10;This document decides what the service is and what it commits to. Every later&#10;document follows it. Discover documents are evidence for it: they establish&#10;facts about the market and buyers, and whether to invest. They do not set scope&#10;or commitments.&#10;&#10;When a discover fact contradicts this document, do not work around it. Correct&#10;this document, or ask the owner when the correction changes a commitment.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/geoffrey-moore-positioning.md` grounds the positioning&#10;  statement.&#10;&#10;## Key Principles&#10;&#10;- **Commit to outcomes the provider controls.** &quot;Restores are tested each&#10;  month&quot; can be kept. &quot;You will have no outages&quot; cannot.&#10;- **Position against what buyers do today.** The common alternatives to a&#10;  service are hiring, a contractor, the platform vendor&#x27;s support plan, and&#10;  doing nothing.&#10;- **Draw the edges early.** Name the adjacent work buyers will assume is&#10;  included. Boundaries here govern the Scope Catalog&#x27;s exclusions.&#10;- **Mark facts you cannot source.** Cite a discover document and section for&#10;  each fact in Client Problem and Positioning. If none supports it yet, write&#10;  `(Assumption)` beside it and add how to check it under Open Questions.&#10;- **Say what is proven.** Mark each proof point `Demonstrated` or `To prove`,&#10;  and name the pilot measure that would prove it. Change that mark only after&#10;  the Pilot Plan records the result and the final decision.&#10;- **Use the buyer&#x27;s words.** Avoid internal delivery terms.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] The statement is one sentence a buyer would repeat correctly&#10;- [ ] Each outcome is observable and within the provider&#x27;s control&#10;- [ ] Hiring and doing nothing are among the alternatives&#10;- [ ] At least two adjacent services are ruled out&#10;- [ ] Each fact cites a discover document or is marked `Assumption`&#10;- [ ] No unproven claim reads as demonstrated</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: offering-definition&#10;  type: offering-definition&#10;  activity: frame&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Offering Definition: [Offering Name]&#10;&#10;## Offering Statement&#10;&#10;For [buyer] who [problem], [offering name] is a [category of service] that&#10;[result]. Unlike [main alternative], it [difference that matters to the buyer].&#10;&#10;## Client Problem&#10;&#10;[What goes wrong today, how often, and what it costs. Cite the discover document&#10;and section for each fact, or mark it (Assumption).]&#10;&#10;## Outcomes&#10;&#10;| Outcome for the client | How the client sees it | What the provider controls |&#10;|------------------------|------------------------|----------------------------|&#10;| [result] | [report, measure, or event] | [the work that produces it] |&#10;&#10;## Positioning&#10;&#10;| Alternative | Why buyers choose it | Where this service is better | Where it is worse | Evidence |&#10;|-------------|----------------------|------------------------------|-------------------|----------|&#10;| Hire for the role | [reason] | [difference] | [honest limit] | [artifact and section, or Assumption] |&#10;| [Vendor support plan, contractor, competitor] | [reason] | [difference] | [honest limit] | [artifact and section, or Assumption] |&#10;| Do nothing | [reason] | [difference] | [honest limit] | [artifact and section, or Assumption] |&#10;&#10;## Boundaries&#10;&#10;- [Adjacent work buyers may assume is included, and who does it instead]&#10;- [Client or environment the service does not accept]&#10;&#10;## Proof&#10;&#10;| Claim | State | Evidence, or the measure that will prove it |&#10;|-------|-------|---------------------------------------------|&#10;| [claim] | [Demonstrated or To prove] | [source or pilot measure] |&#10;&#10;## Open Questions&#10;&#10;- [Decision still needed, who makes it, and what it blocks]</code></pre></details></td></tr>
</tbody>
</table>
