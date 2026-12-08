---
title: "UX Interaction Patterns (Radix)"
slug: ux-radix
generated: true
aliases:
  - /reference/glossary/concerns/ux-radix
---

**Category:** Quality Attributes · **Areas:** ui, frontend

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements

- Apply ux-interaction-patterns and its STP UX Coverage map to affected UI work; existing ux-radix selections load that baseline automatically.
- Use copied shadcn/ui components on Radix; preserve pattern-appropriate keyboard behavior, visible focus and modal focus return.

## Design and Implementation

- ux-radix remains the canonical owner of the Radix/shadcn prescription per
  ADR-011. Framework concerns reference the selected component owner.
- Customize copied components to project tokens without breaking Radix handlers.
- Use Dialog/AlertDialog for modal decisions; Popover defaults can be non-modal.
  Trap focus only for modal behavior; name overlays and restore focus logically.
- Use native anchors/landmarks for ordinary navigation. NavigationMenu is a
  choice, not a requirement for every nav. Use Tabs for same-page panels and
  Select/RadioGroup for matching choices. Combobox applies to selectable search
  suggestions, not every text filter. Tooltips are non-interactive hints.
- Library-specific convenience patterns (command palettes, autosave, range
  selection) require product scope; do not introduce them as baseline obligations.
- Resolve AppKit or packaged design system component ownership before implementation. No silently
  installed second library or duplicated token system.

## Testing and Quality Gates

- Apply the neutral baseline's actual runtime interaction evidence, including
  visible active nav with aria-current="page" where page navigation exists.
- Verify applicable Radix Escape, keyboard movement and modal focus-return
  behavior; a component import or screenshot alone does not prove behavior.
