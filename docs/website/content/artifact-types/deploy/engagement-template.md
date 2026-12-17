---
title: "Engagement Template"
linkTitle: "Engagement Template"
slug: engagement-template
activity: "Deploy"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **What do we send or complete at this moment, and how do we know it is
right?**

One file holds one template. Runbook owns technical procedures the provider
performs. Deliverable owns a finished document for a named audience. This
artifact owns the blank form. A completed copy belongs in the client's record,
never beside the template.

## Authoring guidance

- **Repeat commitments exactly.** Copy scope and service levels from their
  governing artifact. Never restate them from memory. Name the artifact and
  section under Checks Before Sending, not in the text a client reads.
- **Mark every blank the same way.** Use `{{input_name}}` in the body, with one
  row per input.
- **Leave client facts out.** No client name, agreed price, or environment
  detail.
- **Route legal text to legal.** Mark clauses a lawyer must supply or approve.
  Do not draft liability, indemnity, or data-protection terms as final.

<details>
<summary>Quality checklist from the prompt</summary>

- [ ] Every `{{input_name}}` has an Inputs row with a source
- [ ] Checks Before Sending names the source of every commitment
- [ ] The template holds no client data
- [ ] A binding document names its approver
- [ ] Legal clauses are marked for legal review

</details>

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: example.engagement-template.database-care-onboarding
  type: engagement-template
  activity: deploy
  authoring:
    home: repo
  links:
    - {id: example.delivery-model.database-care, kind: informed_by}
    - {id: example.risk-and-access-model.database-care, kind: informed_by}
---

# Engagement Template: Onboarding Checklist

This example describes a fictional provider. All facts and figures are invented.

## Use

- **Stage**: Onboard
- **Completed by**: Service lead
- **Received by**: Client platform lead
- **Binds the provider**: No; the signed statement of work does.
- **Completed copy is kept in**: the client's engagement record

## Inputs

| Input | Source | Required |
|-------|--------|----------|
| `{{client_contact}}` | Signed statement of work | Yes |
| `{{package}}` | Signed statement of work | Yes |
| `{{instances}}` | Client platform lead | Yes |
| `{{start_date}}` | Signed statement of work | Yes |

## Template Body

### Summary

Onboarding for `{{package}}`, starting `{{start_date}}`. Client contact:
`{{client_contact}}`. Databases in scope: `{{instances}}`.

### Access

- [ ] The client created the provider group and added named identities
- [ ] The monitoring role cannot read table contents (tested with one query)
- [ ] Administrator access was requested, granted for four hours, and expired

### Service start

- [ ] Alerts reach the on-call engineer (test alert sent)
- [ ] The first restore test passed and its record is attached
- [ ] The client knows how to report an incident

## Checks Before Sending

- [ ] Every blank is filled
- [ ] Access items match risk-and-access-model, Access Matrix
- [ ] Alerting and incident items match delivery-model, Roles and Coverage
- [ ] The completion condition matches delivery-model, Client Lifecycle: the first
  restore test passes
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Deploy</strong></a> — Ship to users with appropriate operational support, monitoring, and rollback plans.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/05-deploy/engagement/{template-name}.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Engagement Template Prompt&#10;&#10;Write one reusable client document and what a person needs to fill it in&#10;correctly.&#10;&#10;## Purpose&#10;&#10;Answers: **What do we send or complete at this moment, and how do we know it is&#10;right?**&#10;&#10;One file holds one template. Runbook owns technical procedures the provider&#10;performs. Deliverable owns a finished document for a named audience. This&#10;artifact owns the blank form. A completed copy belongs in the client&#x27;s record,&#10;never beside the template.&#10;&#10;## Usual Set&#10;&#10;Create the ones the Delivery Model&#x27;s Client Lifecycle needs:&#10;&#10;| Stage | Template |&#10;|-------|----------|&#10;| Qualify | Fit assessment |&#10;| Contract | Statement of work |&#10;| Onboard | Onboarding checklist, access request |&#10;| Operate | Service report, change approval, incident report |&#10;| Review | Service review agenda |&#10;| Exit | Exit checklist |&#10;&#10;## Key Principles&#10;&#10;- **Repeat commitments exactly.** Copy scope and service levels from their&#10;  governing artifact. Never restate them from memory. Name the artifact and&#10;  section under Checks Before Sending, not in the text a client reads.&#10;- **Mark every blank the same way.** Use `{{input_name}}` in the body, with one&#10;  row per input.&#10;- **Leave client facts out.** No client name, agreed price, or environment&#10;  detail.&#10;- **Route legal text to legal.** Mark clauses a lawyer must supply or approve.&#10;  Do not draft liability, indemnity, or data-protection terms as final.&#10;&#10;## Quality Checklist&#10;&#10;- [ ] Every `{{input_name}}` has an Inputs row with a source&#10;- [ ] Checks Before Sending names the source of every commitment&#10;- [ ] The template holds no client data&#10;- [ ] A binding document names its approver&#10;- [ ] Legal clauses are marked for legal review</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: engagement-template-[template-name]&#10;  type: engagement-template&#10;  activity: deploy&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Engagement Template: [Document Name]&#10;&#10;## Use&#10;&#10;- **Stage**: [client lifecycle stage]&#10;- **Completed by**: [role]&#10;- **Received by**: [client role]&#10;- **Binds the provider**: [yes, approved by role; or no]&#10;- **Completed copy is kept in**: [client record system]&#10;&#10;## Inputs&#10;&#10;| Input | Source | Required |&#10;|-------|--------|----------|&#10;| `{{input_name}}` | [artifact section or client] | [yes or no] |&#10;&#10;## Template Body&#10;&#10;### [First part of the document]&#10;&#10;[Fixed text with `{{input_name}}` blanks. Use level-three headings here.]&#10;&#10;## Checks Before Sending&#10;&#10;- [ ] Every blank is filled or removed&#10;- [ ] [Commitment] matches [governing artifact and section]&#10;- [ ] [Approver role] has approved, when the document binds the provider</code></pre></details></td></tr>
</tbody>
</table>
