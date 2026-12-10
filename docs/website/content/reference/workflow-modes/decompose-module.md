---
title: "Decompose Module"
slug: decompose-module
weight: 50
generated: true
---

Generated from [`workflows/modes/decompose-module.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/decompose-module.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to decompose an oversized, poorly encapsulated code module into focused units, iteratively, behind a per-iteration verification gate. This is code-structure decomposition, distinct from decomposing requirements into work items (`frame` / `polish`).

1. **Green baseline & target manifest**: name the module, the target unit boundaries, and the verification command before the first extraction. Confirm the test suite passes before any extraction (no green baseline = `BLOCKED`). Measure oversized modules and commit a persistent target manifest (threshold, current sizes, `done` list) as a size ratchet (`workflows/ratchets.md`).
2. **One extraction per iteration**: pick the largest module over threshold, split along cohesive responsibility seams (not arbitrary line counts), and move code + tests rather than leaving forwarding shims. Update callers in the same change and preserve public behavior; record any interface change as a design decision.
3. **Verification gate every iteration**: run tests, lint/format, and the size guard before committing. The size guard passes only when the touched module is under threshold and no other module grew past its manifest floor. Revert or fix any failing iteration; never advance the manifest over a red gate. On green, update the manifest sizes and `done` list in the same commit as the extraction.
4. **Loop or stop**: continue until every unit is under threshold and the gate is green. If a cohesive unit genuinely cannot split without breaking its contract, record an explicit ratchet override exception in the manifest.
