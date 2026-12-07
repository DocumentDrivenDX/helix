---
title: "Evolve"
slug: evolve
weight: 80
generated: true
---

Generated from [`workflows/modes/evolve.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/evolve.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks to add, amend, remove, or thread a requirement through
existing artifacts.

1. Start with the named entry artifact and the relevant authority. Follow
   `ddx.links` only where a relationship can affect this change; use the
   activity hierarchy when links are absent. Do not traverse the whole project
   by default.
2. Identify the specification that owns the behavior. A downstream artifact is
   affected when it holds a decision or constraint that specification does not.
   A document that only restates the behavior is a repetition to remove, not a
   second copy to update. Preserve legacy relationship fields as written; do
   not migrate them incidentally.
3. Resolve ordinary lower-layer drift from clear higher authority within the
   authorized scope. Surface a material choice only when existing intent cannot
   resolve it. An ADR establishes direction, not implementation completion.
4. Revise the owning specification first, then any affected artifact that holds
   a decision the revised specification does not, from highest authority to
   lowest. Preserve the user's intended requirement strength and edit only
   within the authorized scope. Apply `workflows/modes/_authoring.md` §One
   statement of each behavior: delete a repetition instead of copying the
   revised statement into it. Source control keeps the history.
5. Summarize changed, unchanged, and unresolved artifacts with evidence.

Procedure: `workflows/actions/evolve.md` supplies additional detail.
