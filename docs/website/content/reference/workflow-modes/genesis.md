---
title: "Genesis"
slug: genesis
weight: 110
generated: true
---

Generated from [`workflows/modes/genesis.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/genesis.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to bootstrap a brand-new project from bare intent: name it, research the prior art, draft a vision shaped by that research, and scaffold the HELIX structure so the project is governed and ready for `frame`.

1. Confirm no `.helix.yml` or `docs/helix/` already exists (if one does, stop as `BLOCKED` and route to `frame` or `backfill`). Sequence existing capabilities; invent no new artifact types.
2. Establish project name, one-paragraph intent, constraints, and explicit non-goals.
3. Research prior art before drafting the vision (unless `--no-research` is recorded): survey existing solutions, validate engine/runtime constraints, and cite findings under `00-discover/`. Mark unbacked claims as assumptions for `frame`.
4. Draft `product-vision` (`00-discover`), scaffold `.helix.yml` and `docs/helix/` activity directories, and seed applicable New-project quality defaults from `workflows/references/concern-resolution.md` (`source: shipped-default`, preserving operator overrides, presented for pruning with reasons).
   When the project is a service delivered to clients rather than software to build, write the marker with `profile: service-offering` and `root: docs/offering/` instead, create only that root, skip the product vision and the quality defaults, and put the prior-art findings in that profile's `market-analysis` and `competitive-analysis`.
5. Hand off to `frame`; stop before drafting requirements unless the operator asked for the full cascade.

## Source-Code Boundaries

Record handwritten-source applicability for the `modularity-and-encapsulation` baseline (or an unresolved question) in the Frame handoff. Genesis remains ready for Frame; detailed module boundaries and checker design belong in Design, not initial scaffolding.
