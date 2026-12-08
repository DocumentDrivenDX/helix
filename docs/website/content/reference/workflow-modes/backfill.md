---
title: "Backfill"
slug: backfill
weight: 20
generated: true
---

Generated from [`workflows/modes/backfill.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/backfill.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to reconstruct missing or incomplete HELIX artifacts from evidence. Confirm
the scope when none is given; do not treat backfill as an implementation audit
unless requested.

1. Read relevant HELIX artifacts first, then consult only the implementation,
   tests, delivery notes, and recorded decisions that clarify the missing
   content. Code and tests describe current behavior; they never authorize
   changing desired state.
2. Separate confirmed facts (with sources) from inference (marked with
   confidence). Never present low-confidence choices as settled fact; ask before
   canonizing an inference that materially changes the system.
3. Draft only what the evidence supports using the resolved template and
   `workflows/modes/_authoring.md`. Preserve existing content and identifiers;
   omit inapplicable optional sections rather than filling with `N/A`.
4. Check consistency against higher-authority artifacts and active concerns;
   surface conflicts rather than resolving them silently.
5. Report artifacts created or updated, evidence used, important uncertainty,
   and unresolved authority gaps. When a durable report is requested, use
   `workflows/templates/backfill-report.md`.
