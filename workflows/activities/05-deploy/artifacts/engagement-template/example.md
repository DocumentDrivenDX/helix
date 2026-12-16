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
