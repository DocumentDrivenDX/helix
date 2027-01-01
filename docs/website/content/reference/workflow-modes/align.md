---
title: "Align"
slug: align
weight: 10
generated: true
---

Generated from [`workflows/modes/align.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/align.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use `align` to reconcile related HELIX documents and assess whether a named
system or component coherently realizes its intent. A document target defaults
to that document and relevant authorities. A system/component target includes
its relevant implementation and tests; it does not authorize a whole-project
audit. Follow relationships only where they can affect the result.

1. Read the target, its relevant governing artifacts, and the applicable
   template or metadata. Preserve the authority order: vision, requirements,
   features and stories, architecture and ADRs, designs, tests, plans, then
   implementation.
2. Compare the affected documents for gaps affecting user outcomes,
   requirements, scope, design choices, safety, or completion evidence. Lifecycle
   labels, stale review stamps, and missing graph edges alone are not findings.
   Resolve ordinary drift from clear higher authority when edits are authorized;
   ask only for material choices that existing intent cannot resolve.
   Classify a material gap as `ALIGNED`,
   `INCOMPLETE`, `DIVERGENT`, `UNDERSPECIFIED`, `STALE_PLAN`, or `BLOCKED`.
   Keep requirements at their intended strength; code alone does not authorize
   changing them.
3. For misplaced content, state its source, destination, and the proposed
   change. Omit a migration ledger unless the user requests one.
4. Report simplification opportunities within the selected scope separately
   from classified gaps, as advisory: overlapping types or operations,
   duplicated verification, or obsolete detail. Report one only when removing
   it would materially reduce what must be understood or maintained (length
   alone is not a defect); name the redundancy, proposed removal, and evidence
   that keeps the required outcome. These take no gap classification, do not
   block readiness, and create no work items by default.

For system/component alignment or an explicitly requested implementation audit,
inspect relevant code and tests without requiring another audit invocation. Keep
document-only alignment bounded to its artifacts; a comprehensive inventory
requires explicit selection. Select the checks below where they answer the
alignment question:

- **Bidirectional traceability** (for comprehensive audits): map material scoped
  code surfaces to governing artifacts and scoped requirements/ACs to
  implementation and tests.
- **Acceptance evidence**: state whether each in-scope criterion is implemented,
  exercised by a relevant test, and passing; follow the verification completion
  contract (`workflows/concerns/verification/practices.md`) for test-source
  citations, assertions, and observed results.
- **Accepted ADRs & concerns**: compare chosen mechanisms/boundaries and active
  concern practices with scoped code. Do not infer that an accepted decision
  has been implemented; verify claims about tests, coverage, or metrics before
  relying on them, and classify an unbacked one as `ASSERTED_UNBACKED`
  (`workflows/references/measure.md` §Claims-vs-Reality Check).

## Source-Code Boundaries

Check `modularity-and-encapsulation` selection and realization across relevant Architecture, Contracts, TD, test/build plans and scoped work. Separate legacy structural validity from current source-work readiness. When implementation is in scope, compare relevant imports/public surfaces to the map and check for new violations, redundant surfaces or unsupported claims.

## OpenTelemetry and Formal Methods Alignment

- When selected `o11y-otel` practices apply, check their Artifact Impact against owning artifacts (conditional trace context, pre-sink privacy, transport ownership, bounded retrieval, capture-loss disclosures) and inspect actual receiver/correlation, duplicate-ingestion, and failure evidence (`workflows/references/agent-diagnostics.md`).
- For selected `formal-methods`, compare owning requirements, Contracts, and designs with chosen scope/rigor, current analysis results, bounds/assumptions, reachable witnesses, negative controls, mapped live production functions, confirmed commit, upkeep outcome, and model/code/test correspondence (`workflows/references/formal-methods.md`). Safety analysis does not prove liveness or production correctness.

## Fan-out

Use parallel reviewers only when the host supports them and the scope warrants
it. Give each reviewer a distinct question and the same scope. Reconcile
conflicts and duplicates in the final answer. No reviewer may widen scope or
write artifacts unless the user authorized those changes.
