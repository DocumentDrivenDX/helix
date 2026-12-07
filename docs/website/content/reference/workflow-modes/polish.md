---
title: "Polish"
slug: polish
weight: 160
generated: true
---

Generated from [`workflows/modes/polish.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/polish.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks to decompose or refine work items for a named scope.
Infer the scope from the task; ask when it is unclear. Do not select all open
work by default.

1. **Evidence gate first**: before keeping or filing `activity:build` items,
   check code and tests; close or re-scope items whose acceptance criteria are
   already met by passing tests or recorded exceptions. If only story/AC docs
   lag shipped code, prefer framing items over new build items.
2. **Decomposition (when requested)**: prefer one item per coherent goal; split
   only for independent scheduling, ownership, parallel execution, or deferred
   work, wiring dependencies to match the governing plan.
3. **Refinement passes**: deduplicate overlapping items (preserving
   dependencies), sharpen acceptance criteria, verify dependency chains and
   `spec-id` targets, split oversized items, enforce `helix` + single
   `activity:*` + inferred `area:*` labels, and refresh context digests so
   matched concerns and concern-specific tools propagate to acceptance criteria.
4. Stop when requested decomposition is complete, scoped items are ready, and
   no material ambiguity remains. A requested round limit is an upper bound.

Require execution-ready work items to name exact files, commands, checks, fields,
or observable outcomes that establish success.
Treat "works", "correct", "complete", "aligned", or similar adjectives without a named check as
non-measurable acceptance text. If governing artifacts do not let you sharpen
the item into explicit measurement criteria, flag the work item as
not execution-ready and route it back through planning.

## Source-Code Boundaries

Apply `modularity-and-encapsulation` and the source-code baseline in `workflows/references/concern-resolution.md`. Feature work is not execution-ready without baseline selection, populated boundary evidence, and sequenced project-local enforcement. Name destination modules and applicable check commands in scoped work items. Bounded adoption/checker work may establish those prerequisites; do not block it on the gate it creates.

## UX coverage

For affected interactive UI work, apply `workflows/references/ux-evidence.md`.

When structured output is requested, emit `POLISH_STATUS: CONVERGED|IN_PROGRESS`, `DECOMPOSITION: YES|NO|PARTIAL`, `POLISH_ROUNDS`, item counts, and `MEASURE_STATUS`.
