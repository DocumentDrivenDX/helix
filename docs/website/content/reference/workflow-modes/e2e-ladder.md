---
title: "E2E Ladder"
slug: e2e-ladder
weight: 70
generated: true
---

Generated from [`workflows/modes/e2e-ladder.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/e2e-ladder.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to build end-to-end coverage as a ladder of scenarios of increasing complexity, each rung a durable automated test that drives the real runtime boundary and stays in CI.

1. **Confirm real-client reachability**: the running system must be launchable (with seed data) and reachable by the surface-appropriate real client (browser, HTTP client, shell for a CLI, a real agent completing the handshake and invoking the tools for an MCP server). If unreachable, report `BLOCKED`; a unit suite never substitutes.
2. **Define or load the progression spec** in the test plan, ordered by complexity: (1) setup-only, (2) single happy path, (3) multi-step composition, (4) scheduled/deferred/edge + guard/negative branches required by `verification`. Record covered ACs and `DONE` state per rung.
3. **Climb one rung per iteration**: implement the lowest unbuilt rung as a committed automated test citing covered ACs with `@covers`, run it green against the running system, capture command, exit, target environment and outcome as evidence, and mark it `DONE`. Continue with the next unbuilt rung, or report `IN_PROGRESS` with the rungs left.
4. **Infeasible boundary**: if a rung genuinely cannot be driven by a real client, record a `verification` exception with substitute evidence rather than silently downgrading to a unit test. A rung is done only when it runs green in CI. A green ladder is not the whole verification gate: apply the project's completion gate before claiming the work is done.
