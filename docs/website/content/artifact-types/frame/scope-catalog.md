---
title: "Scope Catalog"
linkTitle: "Scope Catalog"
slug: scope-catalog
activity: "Frame"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What exactly do we do, how often, and what is not included?**

The Offering Definition owns outcomes and boundaries. This catalog turns them
into numbered items. Service Packages decides which items each tier includes.
Runbooks say how to perform an item. Do not set tiers, response times, or
prices here.

## Authoring guidance

- **Make each item checkable.** State the trigger or cadence, the work, and the
  evidence left behind. An item with no evidence cannot be shown to a client.
- **Keep IDs stable.** Number items `SVC-01` upward. Never reuse a number;
  contracts and runbooks cite it.
- **Class each item.** `Core` recurs for every client. `Optional` recurs when
  bought. `Project` is quoted separately.
- **State what the client must do.** A dependency the client does not know
  about becomes a missed commitment.
- **Exclude in plain words.** Write the exclusion a seller can read aloud.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Every item has a trigger or cadence and evidence
- [ ] Every item supports an outcome in the Offering Definition
- [ ] Each activity has exactly one accountable party
- [ ] Exclusions covers every boundary in the Offering Definition
- [ ] A request outside the catalog has a stated path

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: example.scope-catalog.database-care
  type: scope-catalog
  activity: frame
  authoring:
    home: repo
  links:
    - {id: example.offering-definition.database-care, kind: informed_by}
---

# Scope Catalog: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Scope Summary

The service covers production PostgreSQL databases on managed cloud hosting. It
is counted per database instance.

## Service Items

| ID | Item | Class | Trigger or cadence | What is done | Evidence left | Client must provide |
|----|------|-------|--------------------|--------------|---------------|---------------------|
| SVC-01 | Restore test | Core | Monthly | Restore the latest backup to an isolated instance and check row counts | Restore record with duration | A restore target in the client's account |
| SVC-02 | Version upkeep | Core | Minor release, or 12 months before end of support | Plan, rehearse, and apply the upgrade | Change record and version table | A maintenance window |
| SVC-03 | Query review | Core | Weekly or every second week, by package | Rank slow queries and propose or apply index changes | Ranked list with actions | An engineer to review code changes |
| SVC-04 | Incident response | Optional | Alert or client call | Restore service and write the cause | Incident record | A contact who can approve emergency changes |
| SVC-05 | Major migration | Project | On request | Move a database to a new platform or region | Migration report | A named project owner |

## Exclusions

| Not included | Who does it | What we do if asked |
|--------------|-------------|---------------------|
| Application code changes | Client engineers | Describe the change needed |
| Databases other than PostgreSQL | Client or another provider | Decline |
| Data modeling for new products | Separate project | Quote |

## Responsibility Split

| Activity | Accountable | Does the work | Consulted | Informed |
|----------|-------------|---------------|-----------|----------|
| Restore testing | Provider | Provider | Client platform lead | Client VP Engineering |
| Approving a maintenance window | Client | Client platform lead | Provider | Backend engineers |
| Application code changes | Client | Client engineers | Provider | Client platform lead |

## Supported Environments

| Condition | Supported | Reason |
|-----------|-----------|--------|
| PostgreSQL version with at least 12 months of support left | Yes | Standard upkeep applies |
| PostgreSQL version with less than 12 months of support left | Yes | SVC-02 schedules the upgrade at onboarding |
| PostgreSQL version past end of support | After remediation | An upgrade project comes first |
| Self-hosted on client servers | No | Host access and tooling differ |

## Scope Changes

The service lead answers a request outside the catalog within two working days
with a quote, a referral, or a refusal. A catalog change applies to an existing
client at renewal, or sooner when the client agrees in writing.
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Frame</strong></a> — Define what the system should do, for whom, and how success will be measured.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/01-frame/scope-catalog.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/frame/risk-and-access-model/">Risk And Access Model</a><br><a href="../../../artifact-types/design/delivery-model/">Delivery Model</a><br><a href="../../../artifact-types/design/service-packages/">Service Packages</a><br><a href="../../../artifact-types/design/pricing-model/">Pricing Model</a><br><a href="../../../artifact-types/deploy/runbook/">Runbook</a><br><a href="../../../artifact-types/deploy/engagement-template/">Engagement Template</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Scope Catalog Prompt&#10;&#10;List the work a service performs so that a client, a seller, and a delivery&#10;engineer would agree on whether a request is covered.&#10;&#10;## Purpose&#10;&#10;Answers: **What exactly do we do, how often, and what is not included?**&#10;&#10;The Offering Definition owns outcomes and boundaries. This catalog turns them&#10;into numbered items. Service Packages decides which items each tier includes.&#10;Runbooks say how to perform an item. Do not set tiers, response times, or&#10;prices here.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/atlassian-raci-chart.md` grounds the responsibility split.&#10;&#10;## Key Principles&#10;&#10;- **Make each item checkable.** State the trigger or cadence, the work, and the&#10;  evidence left behind. An item with no evidence cannot be shown to a client.&#10;- **Keep IDs stable.** Number items `SVC-01` upward. Never reuse a number;&#10;  contracts and runbooks cite it.&#10;- **Class each item.** `Core` recurs for every client. `Optional` recurs when&#10;  bought. `Project` is quoted separately.&#10;- **State what the client must do.** A dependency the client does not know&#10;  about becomes a missed commitment.&#10;- **Exclude in plain words.** Write the exclusion a seller can read aloud.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Every item has a trigger or cadence and evidence&#10;- [ ] Every item supports an outcome in the Offering Definition&#10;- [ ] Each activity has exactly one accountable party&#10;- [ ] Exclusions covers every boundary in the Offering Definition&#10;- [ ] A request outside the catalog has a stated path</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: scope-catalog&#10;  type: scope-catalog&#10;  activity: frame&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Scope Catalog: [Offering Name]&#10;&#10;## Scope Summary&#10;&#10;[Two or three sentences: what the service covers and the unit it is counted in,&#10;such as a database, a site, or an account.]&#10;&#10;## Service Items&#10;&#10;| ID | Item | Class | Trigger or cadence | What is done | Evidence left | Client must provide |&#10;|----|------|-------|--------------------|--------------|---------------|---------------------|&#10;| SVC-01 | [item] | Core | [monthly, or event] | [work] | [record] | [access, window, decision] |&#10;| SVC-02 | [item] | Optional | [cadence] | [work] | [record] | [dependency] |&#10;| SVC-03 | [item] | Project | [on request] | [work] | [record] | [dependency] |&#10;&#10;## Exclusions&#10;&#10;| Not included | Who does it | What we do if asked |&#10;|--------------|-------------|---------------------|&#10;| [work] | [client, vendor, or separate project] | [quote, refer, or decline] |&#10;&#10;## Responsibility Split&#10;&#10;| Activity | Accountable | Does the work | Consulted | Informed |&#10;|----------|-------------|---------------|-----------|----------|&#10;| [activity] | [Client or Provider] | [party] | [party] | [party] |&#10;&#10;## Supported Environments&#10;&#10;| Condition | Supported | Reason |&#10;|-----------|-----------|--------|&#10;| [version, platform, size, region] | [yes, no, or after remediation] | [reason] |&#10;&#10;## Scope Changes&#10;&#10;[How a request outside the catalog is handled: who decides, how fast, and how&#10;it is priced. How a catalog change reaches existing clients.]</code></pre></details></td></tr>
</tbody>
</table>
