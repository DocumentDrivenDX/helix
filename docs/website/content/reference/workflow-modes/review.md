---
title: "Review"
slug: review
weight: 200
generated: true
---

Generated from [`workflows/modes/review.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/review.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for an explicitly requested fresh-eyes review of a plan, artifact, change,
or implementation.

1. Define the target and keep the review within that scope. Read the governing
   requirements, decisions, tests, and changed material that bear on it. Assess
   cohesion, redundant mechanisms and consequential operations or costs where
   relevant. Existing test success alone does not justify the design.
2. Report actionable findings first, with severity, location, and evidence.
   Verify factual claims about tests, coverage, or metrics before relying on
   them. Preserve security, correctness, and user-authorized stop rules.
3. Separate defects from optional improvements.

## Closing Question

When the target includes an implementation, ask before completing the review
cycle: "is this implementation the simplest it can be, touching the fewest lines
of code and minimizing impact on external interfaces and dependencies?" Fewer
lines never justify a parallel path or weaker required behavior or evidence.
Answer with evidence; a "no" names the simpler alternative. Do not report the
review complete until a "no" is resolved or its remaining reason is stated. The
question adds no review round and raises no spending limit.

## Source-Code Boundaries

For source changes, review `modularity-and-encapsulation` against Architecture, Contracts, and the project checker evidence. Inspect relevant imports, exports, mutable state/invariants, vendor-type leakage, integration translation and construction ownership. Respect the chosen style and authorized exceptions. Report missing adoption or new violations; do not infer semantics from a populated table.

Procedure: `workflows/actions/fresh-eyes-review.md` supplies additional detail.

## Fan-out

Apply `workflows/references/work-item-first.md` spending and review rules. One
pass is the default; additional reviewers must answer distinct risk questions
within the shared ceiling, not duplicate a full review for consensus.

Use parallel reviewers only when available and useful. Give each a distinct
question within the same scope. Resolve duplicate or conflicting findings
before reporting; no reviewer may widen the scope or make edits without
authorization.

## OpenTelemetry Diagnostics

Apply selected `o11y-otel` practice sections, including agent run diagnostics
where commands/tests need persistent evidence. Preserve applicability without
silently re-selecting concerns. Require safe run/attempt evidence references,
verification outcome and capture limits at execution closeout; a quiet console
is not a pass. Shared schemas stay in Contracts, with actual OTel receiver proof
for claimed integrations. See `workflows/references/agent-diagnostics.md`.

## UX coverage

For affected interactive UI work, apply ux-interaction-patterns and the selected
component owner. Use workflows/references/ux-evidence.md: a missing STP UX
Coverage map is an adoption/readiness gap, not retroactive invalidity. Require
populated AC mappings and review exclusion reasons. For planning/readiness,
check named planned tests, commands, component gaps and evidence capture; do
not demand future passing results. For implementation/completion claims,
check actual test source and observed runtime results; SDK audit evidence
cannot prove interaction flows.
