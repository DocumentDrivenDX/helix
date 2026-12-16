---
title: "Buyer Persona"
linkTitle: "Buyer Persona"
slug: buyer-persona
activity: "Discover"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **Who buys this, what makes them start, and what stops them?**

Market Analysis owns segment size. Competitive Analysis owns alternatives.
User Journey Map and User Stories own how people use a product. This artifact
owns the purchase: roles, triggers, objections, and disqualifiers.

## Authoring guidance

- **Cover the buying group.** A service sold to an organization has a funder, a
  champion, daily users, and at least one role that can block it, often
  security, legal, or procurement. Record a missing role as missing.
- **Write roles, not people.** Never name a real person or client. Evidence from
  a conversation is cited by type and date.
- **Separate evidence from inference.** Mark an unsupported claim
  `Assumption` in the Evidence column, and list how to test it under Open
  Questions.
- **Record triggers as events.** "A renewal is due in 90 days" is a trigger.
  "Wants efficiency" is not.
- **Name who not to sell to.** A disqualifier saves more than another persona.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Funder, champion, user, and blocker are each covered or stated as absent
- [ ] No real person or client is named
- [ ] Each trigger is an observable event
- [ ] Each claim cites evidence or is marked as an assumption
- [ ] Each disqualifier can be checked in a first conversation

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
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
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Discover</strong></a> — Validate that an opportunity is worth pursuing before committing to a development cycle.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/00-discover/buyer-personas.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/frame/offering-definition/">Offering Definition</a><br><a href="../../../artifact-types/design/service-packages/">Service Packages</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Buyer Persona Prompt&#10;&#10;Describe the roles involved in buying one service, and what each needs to say yes.&#10;&#10;## Purpose&#10;&#10;Answers: **Who buys this, what makes them start, and what stops them?**&#10;&#10;Market Analysis owns segment size. Competitive Analysis owns alternatives.&#10;User Journey Map and User Stories own how people use a product. This artifact&#10;owns the purchase: roles, triggers, objections, and disqualifiers.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/sba-market-research-competitive-analysis.md` grounds demand&#10;  and customer evidence expectations.&#10;&#10;## Key Principles&#10;&#10;- **Cover the buying group.** A service sold to an organization has a funder, a&#10;  champion, daily users, and at least one role that can block it, often&#10;  security, legal, or procurement. Record a missing role as missing.&#10;- **Write roles, not people.** Never name a real person or client. Evidence from&#10;  a conversation is cited by type and date.&#10;- **Separate evidence from inference.** Mark an unsupported claim&#10;  `Assumption` in the Evidence column, and list how to test it under Open&#10;  Questions.&#10;- **Record triggers as events.** &quot;A renewal is due in 90 days&quot; is a trigger.&#10;  &quot;Wants efficiency&quot; is not.&#10;- **Name who not to sell to.** A disqualifier saves more than another persona.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Funder, champion, user, and blocker are each covered or stated as absent&#10;- [ ] No real person or client is named&#10;- [ ] Each trigger is an observable event&#10;- [ ] Each claim cites evidence or is marked as an assumption&#10;- [ ] Each disqualifier can be checked in a first conversation</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: buyer-persona&#10;  type: buyer-persona&#10;  activity: discover&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Buyer Personas: [Offering Name]&#10;&#10;## Buying Context&#10;&#10;[Two or three sentences: what kind of organization buys, how it buys services&#10;like this today, and which budget pays.]&#10;&#10;## Personas&#10;&#10;| Role | Part in the purchase | Responsible for | Pain this service addresses | What a yes requires | Evidence |&#10;|------|----------------------|-----------------|-----------------------------|---------------------|----------|&#10;| [Role title] | Funds | [accountability] | [pain] | [proof or term] | [E1 or Assumption] |&#10;| [Role title] | Champions | [accountability] | [pain] | [proof or term] | [E1 or Assumption] |&#10;| [Role title] | Uses | [accountability] | [pain] | [proof or term] | [E1 or Assumption] |&#10;| [Role title] | Can block | [accountability] | [concern] | [proof or term] | [E1 or Assumption] |&#10;&#10;## Buying Triggers&#10;&#10;| Event | Who feels it first | Why it opens a purchase | Evidence |&#10;|-------|--------------------|-------------------------|----------|&#10;| [observable event] | [role] | [reason] | [E1 or Assumption] |&#10;&#10;## Objections&#10;&#10;| Objection | Raised by | Answer | Where the answer is proven | Evidence it is raised |&#10;|-----------|-----------|--------|----------------------------|-----------------------|&#10;| [objection in the buyer&#x27;s words] | [role] | [answer] | [artifact and section] | [E1 or Assumption] |&#10;&#10;## Disqualifiers&#10;&#10;- [Fact, checkable in a first conversation, that means this buyer is a poor fit]&#10;&#10;## Evidence&#10;&#10;| ID | Source type | Date | What it supports |&#10;|----|-------------|------|------------------|&#10;| E1 | [interview, survey, lost-deal note, published report] | [YYYY-MM-DD] | [claim] |&#10;&#10;## Open Questions&#10;&#10;- [Assumption to test, and how it will be tested]</code></pre></details></td></tr>
</tbody>
</table>
