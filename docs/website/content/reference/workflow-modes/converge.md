---
title: "Converge"
slug: converge
weight: 40
generated: true
---

Generated from [`workflows/modes/converge.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/converge.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks to review a target, resolve blocking findings, and
repeat the review within a stated or agreed limit.

Follow `workflows/references/work-item-first.md` spending and review rules;
convergence shares the execution ceiling and does not get a fresh budget.

1. Wrap the existing review contract and preserve its scope.
2. Resolve genuine blocking findings and re-review the changed target. Stop
   when blocking findings are resolved, the round limit is reached, or an
   unresolved decision requires the user's input.
3. Keep recommendations advisory unless the governing requirement, user
   instruction, or an existing quality gate makes them binding.
4. Before reporting completion, apply the Closing Question in
   `workflows/modes/review.md` to the final target. Applying its simpler
   alternative is a fix, re-reviewed within the same limits.
5. Report the final disposition and evidence.

Procedure: `workflows/actions/converge.md` supplies additional detail.
