---
title: "Risk and Access Model"
linkTitle: "Risk And Access Model"
slug: risk-and-access-model
activity: "Frame"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What can the provider touch, who approves it, and what could go
wrong?**

Threat Model and Security Architecture own the security of a system the team
builds. Business Case owns investment risk. This artifact owns the risk of
working inside someone else's environment. It governs the Delivery Model: a
delivery design may not assume access that this model does not grant.

## Authoring guidance

- **Derive access from scope.** Start from service items and ask what each
  needs. Access with no item behind it is removed.
- **Prefer named, time-limited, client-controlled access.** Explain every
  shared account, standing administrator role, and credential the client cannot
  revoke alone.
- **Classify actions by consequence.** Reading is not changing. Changing is not
  deleting. Automation and AI agents get a row of their own and the same gates.
- **Plan the end.** State how access, data copies, and credentials are removed
  when a person leaves or the contract ends.
- **Write for the skeptic.** The reader is a security lead deciding whether to
  say no.
- **Keep it generic.** This describes the service. Client-specific access
  records live in the client's own system.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Every access row cites a service item and rejects a lower level
- [ ] Grant, review, emergency, departure, and exit each have an owner and limit
- [ ] Every destructive, service-stopping, or cost-raising action has an approver
- [ ] Data the provider sees, copies, and keeps is stated, including none
- [ ] Each risk has one owner
- [ ] No secret, host, account identifier, or client name appears

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: example.risk-and-access-model.database-care
  type: risk-and-access-model
  activity: frame
  authoring:
    home: repo
  links:
    - {id: example.scope-catalog.database-care, kind: informed_by}
---

# Risk and Access Model: Database Care

This example describes a fictional provider. All facts and figures are invented.

## Access Principles

- Every provider identity belongs to one named person or one named automation.
- The client can revoke all access without the provider's help.
- Routine work uses a role that cannot read table contents.

## Access Matrix

| Provider role | Access level | Service items that need it | Why a lower level is not enough | Standing or on request |
|---------------|--------------|----------------------------|---------------------------------|------------------------|
| Database engineer | Monitoring role: statistics and settings, no table contents | SVC-03 | Query statistics are hidden from ordinary users | Standing |
| Database engineer | Instance administrator | SVC-02, SVC-03, SVC-04 | Upgrades, index changes, and failover need it | On request, four hours |
| Database engineer | Administrator of a restored test instance | SVC-01, SVC-02 | Investigating a failed restore and rehearsing an upgrade need it | On request, four hours, isolated network only |
| Restore automation | Create an isolated instance from a backup, count its rows, and delete it | SVC-01, SVC-02 | Restore tests and upgrade rehearsals need a real backup | Standing, isolated network only |

## Access Lifecycle

| Stage | What happens | Owner | Time limit | Record kept |
|-------|--------------|-------|------------|-------------|
| Grant | Client adds named identities to a group it owns | Client platform lead | Before onboarding ends | Group change log |
| Review | Both parties compare the group with the staffing list | Service lead | Every quarter | Review note in the monthly report |
| Emergency use | Engineer requests administrator access and states the incident | Client on-call contact | Four hours | Access log and incident record |
| Staff departure | Provider tells the client and removes the identity | Service lead | One working day | Departure ticket |
| Contract end | Client deletes the group; provider confirms no copies remain | Client platform lead | Last contract day | Signed exit checklist |

## Action Approvals

| Action class | Examples | Who approves | Recovery path |
|--------------|----------|--------------|---------------|
| Read | Query statistics, settings | Standing approval in the contract | Not needed |
| Restored test instance | Create it, count its rows, delete it | Standing approval in the contract | Restore the backup again |
| Reversible change | Add an index, change a setting | Client platform lead, per change or by agreed list | Drop the index or restore the setting |
| Destructive, service-stopping, or cost-raising | Major upgrade, failover, larger instance | Client platform lead, each time | Restore from the latest backup; SVC-01 tests restores monthly, and SVC-02 rehearses each upgrade |

## Data Handling

| Data | Seen | Copied out of the client environment | Kept for | Protection |
|------|------|--------------------------------------|----------|------------|
| Table contents | Only during approved incident, failed-restore, or rehearsal work | No | Not kept | Time-limited access, logged |
| Query text and statistics | Yes | Yes, with literal values removed | 13 months | Encrypted store, named readers |

## Risks

| Risk | Likelihood | Impact | Owner | Mitigation | What remains |
|------|------------|--------|-------|------------|--------------|
| A provider identity is stolen | L | H | Service lead | Hardware-backed sign-in, no standing administrator access | Exposure of query statistics |
| An upgrade causes downtime | M | M | Service lead | Rehearsal on a restored copy, agreed window | Overrun beyond the window |
| The client delays an approval and support ends | M | M | Client platform lead | Dates raised 12 months ahead in each report | Unsupported version runs at the client's risk |

## Open Questions

- Does the provider's insurance cover data loss during approved emergency work?
  Legal confirms before the first contract is signed.
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Frame</strong></a> — Define what the system should do, for whom, and how success will be measured.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/01-frame/risk-and-access-model.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/design/delivery-model/">Delivery Model</a><br><a href="../../../artifact-types/design/service-packages/">Service Packages</a><br><a href="../../../artifact-types/test/pilot-plan/">Pilot Plan</a><br><a href="../../../artifact-types/deploy/runbook/">Runbook</a><br><a href="../../../artifact-types/deploy/engagement-template/">Engagement Template</a><br><a href="../../../artifact-types/deploy/go-to-market-plan/">Go To Market Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Risk and Access Model Prompt&#10;&#10;Define the access a service needs in client environments and the risks that&#10;come with it, so a client&#x27;s security reviewer can approve or refuse it.&#10;&#10;## Purpose&#10;&#10;Answers: **What can the provider touch, who approves it, and what could go&#10;wrong?**&#10;&#10;Threat Model and Security Architecture own the security of a system the team&#10;builds. Business Case owns investment risk. This artifact owns the risk of&#10;working inside someone else&#x27;s environment. It governs the Delivery Model: a&#10;delivery design may not assume access that this model does not grant.&#10;&#10;## Reference Anchors&#10;&#10;- `docs/resources/nist-privacy-framework.md` grounds data handling.&#10;&#10;## Key Principles&#10;&#10;- **Derive access from scope.** Start from service items and ask what each&#10;  needs. Access with no item behind it is removed.&#10;- **Prefer named, time-limited, client-controlled access.** Explain every&#10;  shared account, standing administrator role, and credential the client cannot&#10;  revoke alone.&#10;- **Classify actions by consequence.** Reading is not changing. Changing is not&#10;  deleting. Automation and AI agents get a row of their own and the same gates.&#10;- **Plan the end.** State how access, data copies, and credentials are removed&#10;  when a person leaves or the contract ends.&#10;- **Write for the skeptic.** The reader is a security lead deciding whether to&#10;  say no.&#10;- **Keep it generic.** This describes the service. Client-specific access&#10;  records live in the client&#x27;s own system.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Every access row cites a service item and rejects a lower level&#10;- [ ] Grant, review, emergency, departure, and exit each have an owner and limit&#10;- [ ] Every destructive, service-stopping, or cost-raising action has an approver&#10;- [ ] Data the provider sees, copies, and keeps is stated, including none&#10;- [ ] Each risk has one owner&#10;- [ ] No secret, host, account identifier, or client name appears</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: risk-and-access-model&#10;  type: risk-and-access-model&#10;  activity: frame&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Risk and Access Model: [Offering Name]&#10;&#10;## Access Principles&#10;&#10;- [Rule that holds for every client, such as named identities only]&#10;&#10;## Access Matrix&#10;&#10;| Provider role | Access level | Service items that need it | Why a lower level is not enough | Standing or on request |&#10;|---------------|--------------|----------------------------|---------------------------------|------------------------|&#10;| [role] | [level] | [SVC-01] | [reason] | [standing, or on request with a time limit] |&#10;| [automation or agent] | [level] | [SVC-02] | [reason] | [standing, or on request with a time limit] |&#10;&#10;## Access Lifecycle&#10;&#10;| Stage | What happens | Owner | Time limit | Record kept |&#10;|-------|--------------|-------|------------|-------------|&#10;| Grant | [step] | [party] | [limit] | [record] |&#10;| Review | [step] | [party] | [cadence] | [record] |&#10;| Emergency use | [step] | [party] | [limit] | [record] |&#10;| Staff departure | [step] | [party] | [limit] | [record] |&#10;| Contract end | [step] | [party] | [limit] | [record] |&#10;&#10;## Action Approvals&#10;&#10;| Action class | Examples | Who approves | Recovery path |&#10;|--------------|----------|--------------|---------------|&#10;| Read | [examples] | [standing approval] | Not needed |&#10;| Reversible change | [examples] | [approver] | [rollback] |&#10;| Destructive, service-stopping, or cost-raising | [examples] | [named client role, each time] | [recovery, or state that none exists] |&#10;&#10;## Data Handling&#10;&#10;| Data | Seen | Copied out of the client environment | Kept for | Protection |&#10;|------|------|--------------------------------------|----------|------------|&#10;| [kind] | [yes or no] | [yes or no] | [period] | [control] |&#10;&#10;## Risks&#10;&#10;| Risk | Likelihood | Impact | Owner | Mitigation | What remains |&#10;|------|------------|--------|-------|------------|--------------|&#10;| [risk] | [H, M, or L] | [H, M, or L] | [Client or Provider role] | [control] | [residual risk] |&#10;&#10;## Open Questions&#10;&#10;- [Question for security, legal, or insurance, and what it blocks]</code></pre></details></td></tr>
</tbody>
</table>
