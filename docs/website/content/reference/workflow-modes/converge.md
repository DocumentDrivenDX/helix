---
title: "Converge"
slug: converge
weight: 40
generated: true
---

Generated from [`workflows/modes/converge.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/converge.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks to review a target (plan, spec, artifact, or completed
work), resolve blocking findings, and repeat the review within a stated or
agreed limit. Defaults: max 2 rounds (initial pass + fix verification), clean
streak 1 (do not repeat unchanged clean content to manufacture a streak; a
longer streak needs the user's selection and distinct evidence each round), or
review-only when edits are not authorized.

Follow `workflows/references/work-item-first.md` spending and review rules;
convergence shares the execution ceiling and does not get a fresh budget.

1. Wrap `workflows/modes/review.md` and preserve its scope. Classify a finding
   as **blocking** when it violates a governing requirement, reveals an
   unresolved correctness or security defect, or invalidates necessary
   verification; keep recommendations advisory unless a governing requirement,
   user instruction, or quality gate makes them binding.
2. Unless review-only, resolve genuine blocking findings (a fix may remove
   rather than add; never dismiss by reclassification; record the evidence for a finding judged
   inapplicable) and re-review changed
   material and affected dependencies. Advisory observations alone do not
   trigger another round. **Attack the premise**: when two or more fixes sharing
   one premise fail the same gate, stop patching—write down the shared premise
   in one sentence and test it directly with an observation before the next fix.
   When delegating a fix round or retry to a subagent, prefer a fresh subagent
   given the original brief, prior report, and branch rather than reusing stale
   context (resume only when costly live state or uncommitted work lives in it).
   Stop when the clean streak is reached, the round or spending limit is
   reached, progress stalls, or an unresolved decision requires user input.
3. Before reporting completion, apply the Closing Question in
   `workflows/modes/review.md` to the final target. Unless review-only, applying
   its simpler alternative is a fix, re-reviewed within the same limits.
4. Report the target, round count, final disposition, resolved and remaining
   findings, evidence, and the Closing Question's answer.
