---
title: "UX Interaction Patterns"
slug: ux-interaction-patterns
generated: true
aliases:
  - /reference/glossary/concerns/ux-interaction-patterns
---

**Category:** Quality Attributes · **Areas:** ui, frontend

## Description

## Category
quality-attribute

## Areas
ui, frontend

## Boundary

Owns neutral user-visible behavior (framework-, library-, brand-, hosting-agnostic). `ux-radix` and `packaged-design-system` compose it; library adoption or accessible primitives alone never prove flows work. `a11y-wcag-aa` owns compliance; `e2e-framework` owns the harness.

## Constraints

- **Nav**: native links + landmarks; visible current location + `aria-current="page"` (same-page tabs use `aria-selected` + tab pattern, not `aria-current`).
- **Keyboard**: keyboard-completable flows with visible focus; arrow keys/typeahead only on matching widgets, not nav links.
- **Overlays**: modals trap focus, have accessible names, dismiss, restore focus to trigger/successor; non-modal popovers let focus leave.
- **Async**: show progress, block duplicate submits, show success/failure with recovery, preserve input on failure.
- **Forms & data**: real labels (not placeholders), actionable errors; loading, empty, error/retry states.
- **Destructive**: confirm irreversible/high-impact (reviewed undo for low-risk reversible); never silently delete.
- **Search**: query, results/no-results, reset; plain filter needs no combobox, selectable suggestions use matching widget.

## When to use

Interactive UIs (affected surfaces only). Static content, pure APIs, and source-free prose record non-applicability instead of inventing flows. `ux-radix` inherits this baseline; select directly with other libraries without Radix.

## Artifact Impact

- USER_STORIES: UX behaviors as observable ACs
- DESIGN_SYSTEM: nav, state, modality, recovery rules
- TEST_PLAN: UX Coverage in affected STPs names cited AC IDs
- IMPLEMENTATION_PLAN: results linked from STP Executable Proof (`workflows/concerns/verification/practices.md`)

## Drift Signals

- Token audits/unit snapshots alone as interaction proof
- Active nav color without `aria-current`, invisible focus, silent failures
- Universal focus traps, arrow-key nav, or combobox filters without pattern fit
- Affected STP missing UX Coverage or unreasoned exclusion

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements

- For affected UI work, record applicable patterns and stable story AC IDs in STP UX Coverage; verify behavior on the running system, not by prose or token audit.
- Cover navigation, keyboard/overlays, async actions, forms, data states and destructive actions where applicable; exclude absent patterns with concrete reasons.
- Stories describe observable outcomes: keyboard completion, current location, failure recovery and safe destructive behavior as applicable.

## Design

- DESIGN.md names the visible active cue and semantic state, visible keyboard focus, modal/non-modal behavior, feedback and recovery conventions.
- Use native links for ordinary navigation. Composite widgets follow their own keyboard contract; do not require menu arrow keys for ordinary links.
- Trap focus only in modal overlays. Dismissal and focus return follow the chosen pattern; when a trigger is deleted, choose a logical successor.
- Confirm irreversible/high-impact actions; document reviewed undo for low-risk reversible actions. Preserve form input after failure.
- Loading, disabled, empty, error and success states apply only where they exist. Do not require autosave, global search, range selection or a particular loader style in every app.

## Implementation

- Preserve the chosen component's keyboard semantics and accessible names. Library absence of a needed widget is a documented design gap, not license to invent its API.
- Async controls signal pending state, prevent duplicate requests, and expose recovery after failure. Error feedback must be perceivable without stealing focus unnecessarily.
- Derive visible current-location styling from the semantic state or a stable bound token/class; selected tabs use aria-selected.

## Testing

- Use the STP UX Coverage format in workflows/references/ux-evidence.md. Assert actual outcomes and connect them to stable AC IDs using @covers.
- Drive relevant routes, overlays, pending and failure paths through the real surface harness. Link results from the story test plan's Executable Proof per `workflows/concerns/verification/practices.md`.
- A structural validator establishes a populated evidence plan only. Review must verify cited tests exist, cite the AC, and observed results prove the behavior; screenshots may support visual review but cannot replace semantic assertions.

## Quality Gates

- Affected new/changed UX work has a reviewed UX Coverage map before handoff; legacy omission is an adoption gap, not retroactive structural invalidity.
- Every applicable pattern has observed evidence or a reviewed exception with owner, rationale, alternative evidence and review trigger. No audit-green-only interaction claim.
