# Concern: UX Interaction Patterns (Radix)

## Category
quality-attribute

## Areas
ui, frontend

## Boundary

Owns the Radix/shadcn implementation choice (ADR-011). Composes `ux-interaction-patterns` for framework-neutral behavior (auto-included by resolver and context-digest loader; no migration or exclusive slot needed). `ux-radix` owns widgets; `a11y-wcag-aa` owns accessibility checks.

## Components

- Radix accessible primitives wrapped by copied shadcn/ui components
- WAI-ARIA patterns matched to the actual widget

## Constraints

- Copy shadcn components into `components/ui/` and theme with project tokens (not an npm dep); keep Radix semantics intact
- Use semantic nav/links for ordinary nav (`NavigationMenu` only when its interaction fits); plain text filtering is not automatically a combobox
- Use `Dialog`/`AlertDialog` for modal decisions; `Popover` may be non-modal — trap focus by modality, not unconditionally
- Match tabs, selects, menus, tooltips, and disclosure to their patterns; no interactive content in tooltips (use `Popover`)
- `packaged-design-system` and `databricks-appkit-ui` compete on component ownership; resolve any overlap in project overrides + governing ADR before build

## When to use

Projects choosing Radix/shadcn. For other component libraries, select `ux-interaction-patterns` plus that library's concern instead. Existing `ux-radix` selections inherit the neutral baseline automatically.

## Artifact Impact

- DESIGN_SYSTEM: component mappings and app conventions per `ux-interaction-patterns`
- TEST_PLAN: baseline UX Coverage + applicable Radix keyboard/focus tests
