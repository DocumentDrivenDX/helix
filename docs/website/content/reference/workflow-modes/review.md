---
title: "Review"
slug: review
weight: 200
generated: true
---

Generated from [`workflows/modes/review.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/review.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for an explicitly requested fresh-eyes review of a plan, artifact, change,
or implementation.

1. Define the target and keep the review within that scope. The review is
   read-only unless edits are authorized. Read the governing requirements,
   decisions, tests, and the changed material. Apply the active concern
   practices, and note redundant operations, duplicated state, and overlapping
   interfaces. A commit message or blame line is not evidence. Existing test
   success does not justify the design, and an accepted ADR does not prove
   implementation.
2. For completion reviews, trace test-source citations to assertions and
   observed results under the verification completion contract
   (`workflows/concerns/verification/practices.md`).
3. Report actionable findings first, with severity, location, and evidence.
   Verify factual claims about tests, coverage, or metrics before relying on
   them. A claim that behavior is wrong stays only when a run shows the
   command, the output, and how that output breaks the governing statement.
   A design risk or a planning gap may stay as a reasoned finding. Preserve
   security, correctness, and user-authorized stop rules.
4. Separate confirmed defects from uncertain observations and optional
   improvements.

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

## Fan-out

Apply `workflows/references/work-item-first.md` spending and review rules. One
pass is the default; additional reviewers must answer distinct risk questions
within the shared ceiling, not duplicate a full review for consensus.

Use parallel reviewers only when available and useful. Give each a distinct
question within the same scope. Default fix rounds and follow-up retries to a
fresh subagent given the original brief and prior findings (resume an existing
subagent only when live state or uncommitted work is costly to move). Resolve
duplicate or conflicting findings before reporting; no reviewer may widen the
scope or make edits without authorization.

## OpenTelemetry Diagnostics

Apply selected `o11y-otel` practices and `workflows/references/agent-diagnostics.md`.

## UX coverage

For affected interactive UI work, apply `workflows/references/ux-evidence.md`.
For a usability walkthrough of a running app or prototype, apply
`workflows/references/ux-walkthrough.md`.
