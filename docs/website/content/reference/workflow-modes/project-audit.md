---
title: "Project Audit"
slug: project-audit
weight: 180
generated: true
---

Generated from [`workflows/modes/project-audit.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/project-audit.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use only when the user explicitly asks for an implementation audit of what is
built. Aligning a named system or component (`align`) already inspects its code
and tests for coherence with intent; it does not report implementation status.
Confirm the requested project, component, feature, or other scope; ask for
scope when the target is ambiguous. An audit need not inventory every artifact
or surface unless comprehensive coverage is requested.

1. Read the governing artifacts that apply to the scope and summarize intended
   behavior.
2. Inspect the implementation and tests that bear on that behavior (check
   acceptance behavior, active security and concern practices, and measurable
   targets when they apply). For a running app's user journeys and usability,
   apply `workflows/references/ux-walkthrough.md`.
3. Distinguish implemented, incomplete, divergent, and unverified behavior.
   An accepted decision establishes direction, not implementation status.
4. Report material findings, evidence, scope limits, and the most useful next
   step. Do not make edits unless separately requested.
