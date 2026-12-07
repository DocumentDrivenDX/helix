---
ddx:
  id: STP-XXX
  authoring:
    home: repo
---

# Story Test Plan: STP-XXX-[story-name]

## Story Reference

**User Story**: [[US-XXX-[story-name]]]
**Technical Design**: [[TD-XXX-[story-name]]]
**Related Solution Design**: [[SD-XXX-[feature-name]]] or N/A
**Project Test Plan**: [[test-plan]]

## Scope and Objective

**Goal**: [What this story must prove before build starts]
**Blocking Gate**: [Command or suite that must pass for this story]

**In Scope**
- [Bounded behavior this TP governs]

**Out of Scope**
- [Adjacent behavior intentionally left to another TP, feature, or future slice]

## Executable Proof

The test cites each criterion with `@covers US-<n>-AC<m>` in the test body, name, or doc comment. The story states the criterion. This plan names commands, setup, and the handoff. It does not restate the criterion.

Link completion results here under the
[verification contract](../../../../concerns/verification/practices.md).
No new table, column or evidence file is mandatory; passing results are required
only for completion claims. At planning time, name commands and report locations.

### Primary Commands

```bash
[command that proves this TP]
```

### Planned Test Files

- `tests/...`
- `tests/...`

### Coverage Focus

- P0: [Must-pass behavior]
- P1: [Important secondary behavior]

## Data and Setup

| Need | Required For | Source / Strategy |
|------|--------------|-------------------|
| [Fixture / seed / mock / env var] | [Tests] | [Where it comes from] |

## Edge Cases and Failure Modes

- [Boundary value or empty-state handling]
- [Validation failure or invalid input]
- [Dependency failure, timeout, or permission edge]

## Build Handoff

**Implementation Order**
1. [First coherent implementation slice and the existing or new proof it uses]
2. [What follows once the core path passes]

**Constraints**
- [Constraint inherited from requirements, design, concern, or contract]

**Done When**
- [ ] Every in-scope acceptance criterion has passing evidence
- [ ] Named commands or test files exist and run
- [ ] Out-of-scope coverage remains explicitly deferred rather than silently skipped
- [ ] Tests detect meaningful failures and supply observed proof of required behavior

## Diagnostic Proof (when applicable)

For selected `o11y-otel` practices, map relevant story criteria to tests of the
real logger/capture path through an OTel receiver, correlation with a matching
span and outside spans, duplicate ingestion, pre-sink privacy, bounded outage
and shutdown behavior, and retrieval during concurrency/rotation. Allocate
project-level strategy in the project Test Plan; put exact tests/commands here.
For a diagnostic pilot, name fixture ground truth, agent evidence/accuracy and
time/call/context measurements plus project-owned overhead budgets. Never claim
an OTel integration works from JSONL parsing alone.

## Journey Scenarios

Optional. When a user flow or journey map spans this story, map each journey
that passes through it to one end-to-end test. Path is the user flow's named
transitions; the ACs may belong to neighboring stories. Rows are named by
journey.

| Journey | Path | AC IDs | Test | File or Command |
|---|---|---|---|---|
| [journey name] | [UF-XXX: Action → Action → view] | [US-XXX-AC1, US-YYY-AC2] | `[test_name]` | `tests/e2e/...` |

## UX Coverage

For affected interactive UI work, apply ux-interaction-patterns and
workflows/references/ux-evidence.md. This section is optional for legacy
structural validity; current affected UI handoff requires adoption. Each
covered row names the stable AC IDs. The test cites them with `@covers`.
Mark absent patterns not-applicable with concrete reasons.

| Pattern | Disposition | AC IDs or Reason | Evidence |
|---|---|---|---|
| navigation | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |
| keyboard-overlays | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |
| async-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |
| forms | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |
| data-states | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |
| destructive-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |

The Evidence column is optional. It cites the presentation or accessibility
check run behind a row: a committed report by its path, or, for a run whose
output is not committed, the run date, command and where the report is kept.

Structure checks only declared coverage integrity. Verify real test source and
observed outcomes before completion; SDK lint/audit is separate evidence.
