---
title: "Runtime Handoff"
slug: runtime-handoff
weight: 210
generated: true
---

Generated from [`workflows/modes/runtime-handoff.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/runtime-handoff.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when a workflow mode concludes that the next step is execution, source
control, packaging, or a long-lived operator loop. HELIX does not own those
surfaces; the runtime does.

1. Name the implementation-ready plan, explicitly selected work item,
   artifact gap, or defect that is ready for runtime action. Follow
   `workflows/references/work-item-first.md`: a plan can govern the whole goal
   without tracker acquisition. Planning readiness does not authorize execution.
   After implementation is authorized, continue through verified completion,
   preserving continuation evidence across interruptions.
2. Name the domain lane and scope instance the runtime should preserve. Carry
   the token estimate, total spending ceiling, and available metering or
   enforcement limits from `workflows/references/work-item-first.md` in the
   existing execution contract; include verification and review in that ceiling.
3. Name test-source citations and run reports for
   completion under the verification practices. For affected runtime boundaries, include
   observable end-to-end evidence against the running system when feasible, plus a claims-vs-reality
   check with zero phantom claims. See the in-tree
   `workflows/concerns/verification/practices.md`, or the
   `references/concerns/verification/practices.md` floor — resolved via
   §Catalog Resolution (the floor always resolves).
4. For data-backed products, require governed sample or seed data with
   synthetic non-PII values and enough variation to exercise schema-relevant
   states. See the in-tree `workflows/concerns/sample-data/practices.md`, or the
   `references/concerns/sample-data/practices.md` floor — resolved via §Catalog
   Resolution (the floor always resolves).
5. Do not prescribe runtime commands from the skill body. Point to the
   runtime's install or operator guide for concrete execution, source control,
   packaging, or loop commands.

## Live Environments

Before a production rollout, confirm a recent production backup is verified and
the rollback path was tested in staging. Smoke tests against a live environment
avoid destructive operations, exercise transactions in dry-run or validation
mode, and clean up what they create. Load, stress and security tests never
target production or production data.

## Defects

Reproduce the failure and verify the fix yourself on the surface the user
hit, or under the verification practices when that surface cannot be reached.
Before editing the fix, observe a failing regression check that demonstrates
the failure, reusing one that already does. Revert a guess that fails its run.
When two or more fixes sharing one premise fail the same check, stop patching:
write down the shared premise in one sentence and test it directly before
attempting another fix.

## Source-Code Boundaries

For handwritten source, require `modularity-and-encapsulation` evidence: adopted module map, concrete boundary-check command and supported negative controls, semantic review of public APIs/type ownership/invariants, and existing-debt/exception dispositions. Do not hand dependent feature work off as ready without these prerequisites. Bounded adoption work may create them.

## OpenTelemetry Diagnostics

Apply selected `o11y-otel` practices and `workflows/references/agent-diagnostics.md`.

## UX coverage

For affected interactive UI work, apply `workflows/references/ux-evidence.md`.
