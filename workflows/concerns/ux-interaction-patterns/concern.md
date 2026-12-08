# Concern: UX Interaction Patterns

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
