---
ddx:
  id: risk-and-access-model
  type: risk-and-access-model
  activity: frame
  authoring:
    home: repo
---

# Risk and Access Model: [Offering Name]

## Access Principles

- [Rule that holds for every client, such as named identities only]

## Access Matrix

| Provider role | Access level | Service items that need it | Why a lower level is not enough | Standing or on request |
|---------------|--------------|----------------------------|---------------------------------|------------------------|
| [role] | [level] | [SVC-01] | [reason] | [standing, or on request with a time limit] |
| [automation or agent] | [level] | [SVC-02] | [reason] | [standing, or on request with a time limit] |

## Access Lifecycle

| Stage | What happens | Owner | Time limit | Record kept |
|-------|--------------|-------|------------|-------------|
| Grant | [step] | [party] | [limit] | [record] |
| Review | [step] | [party] | [cadence] | [record] |
| Emergency use | [step] | [party] | [limit] | [record] |
| Staff departure | [step] | [party] | [limit] | [record] |
| Contract end | [step] | [party] | [limit] | [record] |

## Action Approvals

| Action class | Examples | Who approves | Recovery path |
|--------------|----------|--------------|---------------|
| Read | [examples] | [standing approval] | Not needed |
| Reversible change | [examples] | [approver] | [rollback] |
| Destructive, service-stopping, or cost-raising | [examples] | [named client role, each time] | [recovery, or state that none exists] |

## Data Handling

| Data | Seen | Copied out of the client environment | Kept for | Protection |
|------|------|--------------------------------------|----------|------------|
| [kind] | [yes or no] | [yes or no] | [period] | [control] |

## Risks

| Risk | Likelihood | Impact | Owner | Mitigation | What remains |
|------|------------|--------|-------|------------|--------------|
| [risk] | [H, M, or L] | [H, M, or L] | [Client or Provider role] | [control] | [residual risk] |

## Open Questions

- [Question for security, legal, or insurance, and what it blocks]
