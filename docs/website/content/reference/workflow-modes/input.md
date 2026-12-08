---
title: "Input"
slug: input
weight: 140
generated: true
---

Generated from [`workflows/modes/input.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/input.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for sparse user intent that needs to become governed HELIX work. Follow
`workflows/references/work-item-first.md`; an available tracker does not select
it, and intake alone does not authorize implementation.

1. Parse core intent, affected artifact layer, and explicit constraints;
   clarify scope only when missing information would make the resulting work
   unsafe or unactionable (at `low` autonomy, confirm interpretation before
   proceeding).
2. Identify governing artifacts that already exist and determine blast radius
   across the artifact stack; prefer updating matching open work over creating
   duplicates.
3. Check for conflicts with higher-authority artifacts: at `low`/`medium` pause
   and ask; at `high` report the conflict, proceed only on non-conflicting
   parts, and record the open decision.
4. Produce a planning summary (affected artifacts, proposed changes,
   acceptance criteria, next action). Create or update tracker items only when
   explicitly requested or required by the active execution contract; when
   created, make them standalone (context digest per
   `workflows/references/context-digest.md`, acceptance criteria, labels,
   `spec-id`, dependencies, verification commands).
