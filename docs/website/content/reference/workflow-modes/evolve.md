---
title: "Evolve"
slug: evolve
weight: 80
generated: true
---

Generated from [`workflows/modes/evolve.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/evolve.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks to add, amend, remove, or thread a requirement through
existing artifacts.

1. Start with the named entry artifact and the relevant authority; clarify
   before editing if either is ambiguous. Follow `ddx.links` only where a
   relationship can affect this change; use the activity hierarchy when links
   are absent. Do not traverse the whole project by default. Include code or
   tests only when implementation work or an audit is requested.
2. Find the owning specification and affected downstream artifacts. Apply
   `workflows/modes/_authoring.md` §One statement of each behavior. Preserve
   legacy relationship fields.
3. Resolve ordinary lower-layer drift from clear higher authority within the
   authorized scope. Surface a material choice only when existing intent cannot
   resolve it. An ADR establishes direction, not implementation completion;
   never change desired state just to match existing implementation.
4. Revise from highest authority to lowest under that rule. Preserve the
   user's intended requirement strength, limits, and exceptions, and edit only
   within the authorized scope. Do not cite repository history in artifacts or
   reports.
5. Summarize changed, unchanged, and unresolved artifacts with evidence.
