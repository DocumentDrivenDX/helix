---
title: "Feature Specification: FEAT-011 — Slider Autonomy"
slug: FEAT-011-slider-autonomy
weight: 100
activity: "Frame"
source: "01-frame/features/FEAT-011-slider-autonomy.md"
generated: true
collection: features
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `01-frame/features/FEAT-011-slider-autonomy.md`):

```yaml
ddx:
  id: FEAT-011
  authoring:
    home: repo
  status: draft
  depends_on:
    - helix.prd
    - FEAT-006
  review:
    self_hash: e4dae37114b3ca848116962cbdce7e2c6c3bfa5b41a271d3b0136740f5ae979e
    deps:
      FEAT-006: 586fb1752596bcef4e882431edcb69bf67db3ec362a482a32baab6505dca598d
      helix.prd: 0e0e39a9ec590dcc5761abd9102f9bc0a42a71799ff4c174bc67a732955706ea
    reviewed_at: "2026-12-19T00:49:57Z"
```

# Feature Specification: FEAT-011 — Slider Autonomy

**Feature ID**: FEAT-011
**Status**: Draft
**Priority**: P1
**Owner**: HELIX maintainers

## Overview

HELIX expresses an **autonomy policy**; a capable runtime supplies the agency.
This feature defines that policy as a three-position spectrum — `low`,
`medium`, `high` — that controls **how often a HELIX workflow pauses for human
confirmation** without changing **which activities run**. The vocabulary and
the per-level behavior live in `workflows/references/routing.md` §Autonomy and
Stop Triggers; this spec defines
their governing policy, concern-inference at high autonomy, resolution
precedence, and the invariants the spectrum must preserve.

HELIX ships no execution engine (PRD Non-Goals). Autonomy is a policy the
methodology defines and a runtime honors. Runtime-neutral artifacts carry the
policy; runtime-specific instruction files do not define it.

## Problem Statement

- **Current situation**: HELIX needs one policy for how autonomy levels affect
  workflow pauses. The policy must define level precedence, concern inference,
  hard stops, and the activities a workflow must complete.
- **Pain points**:
  1. **Unclear policy boundary** — autonomy must control confirmation pauses,
     not activity selection or permission to pass a hard stop.
  2. **Under-defined high autonomy** — "create without prompts" does not say
     how a workflow selects concerns when none are declared ([[FEAT-006]]).
  3. **Ambiguous precedence** — a per-invocation level, project policy, and
     runtime default need a defined order.
  4. **Risk of loop collapse** — "more autonomy" is easily misread as "skip
     activities", which would flatten the seven-activity loop the PRD forbids.
- **Desired outcome**: a governed autonomy spectrum with a defined resolution
  order, an explicit hard-stop invariant, an explicit never-collapse-the-loop
  invariant, and concern-inference defined for high autonomy.

## Autonomy Levels (canonical semantics)

These reuse the `input.md` semantics verbatim in intent. They are the single
source of truth; `input.md` and other actions implement them.

| Level | Checkpoint density | Assumption handling | Concern inference |
|-------|--------------------|---------------------|-------------------|
| `low` | Ask before each step and before creating each downstream artifact. Do not infer unconfirmed scope. | Confirm every assumption with the user. | Concern selection stays interactive — ask the user per category. |
| `medium` (default) | Create deterministic non-conflict artifacts. Pause when ambiguity or conflict blocks deterministic progress on an affected artifact. | Flag ambiguous scope in artifact/work-item text rather than inventing it. | Prompt for concern selection during framing when no `concerns.md` exists. |
| `high` | Create downstream artifacts without interactive prompts unless blocked by a hard-stop constraint. | Record assumptions as speculative work items (label `kind:speculative`) instead of asking. | **Infer concern selection** from the product's nature and record the inference, rather than pausing to ask. |

## Requirements

### FR-1: Three-position spectrum, default medium

Autonomy is `low`, `medium`, or `high`. The default when no level is supplied
is `medium`. The vocabulary is fixed — actions and the skill must not introduce
a parallel vocabulary (no `ask-first`/`guided`/`yolo` synonyms in normative
text).

### FR-2: Resolution precedence

A workflow resolves the active autonomy level in this order, first match wins:

1. **Per-invocation override** — the level passed with the request (e.g. an
   autonomy-level argument on the invocation or an explicit instruction in the prompt).
2. **Artifact frontmatter** — an `autonomy:` value in the governing artifact's
   frontmatter.
3. **Project policy** — `.helix.yml` `autonomy: <level>` or
   `autonomy.level: <level>`.
4. **Runtime default** — `medium`.

`CLAUDE.md` (or any runtime-specific instruction file) is **not** part of this
chain. The autonomy signal must be expressible in runtime-neutral artifacts so
the same project behaves identically across runtimes.

### FR-3: Concern-inference at high autonomy

When autonomy is `high` and `docs/helix/01-frame/concerns.md` does not exist,
the workflow infers the concern selection from the product's nature (e.g. a web
app implies a frontend + accessibility concern; a CLI implies a tech-stack
concern) and writes `concerns.md`, recording each inferred concern as an
assumption. At `low`/`medium`, concern selection stays interactive per
[[FEAT-006]]. Inference never silently overrides an existing `concerns.md`.

**Exclusive slots are filled deterministically.** For each *needed* exclusive
slot (the functional positions defined in `workflows/concerns/slots.yml` —
frontend-framework, language-runtime, etc.; see [[FEAT-006]]), high-autonomy
inference fills the slot by resolution order, first match wins:

1. **Operator override** — the slot's value in
   `docs/helix/01-frame/concerns.local.yml` (read before `concerns.md` exists),
   if present.
2. **Shipped default** — the slot's value in `slots.yml` `defaults:`.
3. **Recorded assumption** — if neither supplies a filler, record an assumption
   to revisit; never make a silent pick.

The chosen filler and its source ("concerns.local.yml override", "slots.yml
default", or "assumption") are recorded in `concerns.md`. **A web app must fill
the `frontend-framework` slot** — leaving it empty (raw-served HTML with no
supported framework) is the failure this requirement exists to prevent; the
shipped default `react-nextjs` takes effect with no operator configuration. This
slot-filling only fills *absent* selections; it never overrides an existing
`concerns.md`.

### FR-4: Hard-stop invariant (all levels)

Autonomy raises or lowers the **pause threshold**, never the **stop floor**.
Regardless of level, a workflow must stop and surface to a human when:

- two higher-or-equal-authority artifacts **truly contradict** (a physics-level
  conflict the authority hierarchy cannot reconcile);
- the next action is destructive or irreversible (data loss, history rewrite,
  external publish) and was not explicitly authorized;
- a decision is required that only a human can make (product direction, an
  external contract change).

High autonomy proceeds through *resolvable* conflicts (recording assumptions);
it never proceeds through a hard stop. A runtime preserve/abort outcome is an
execution result handed back to HELIX, not a license to bypass a hard stop.

### FR-5: Never-collapse-the-loop invariant (all levels)

Autonomy changes checkpoint density only. It must never collapse the
seven-activity loop (discover → frame → design → test → build → deploy →
iterate) into a single generic prompt, and must never skip an activity that the
work requires. A high-autonomy run executes the same activities a low-autonomy
run would; it simply pauses less often between and within them. This is the
feature-level binding of PRD Non-Goal "HELIX will not flatten the
seven-activity loop into one generic prompt."

## Acceptance Criteria

| AC ID | Given | When | Then |
|-------|-------|------|------|
| FEAT-011-AC1 | a request with no autonomy argument, no frontmatter `autonomy:`, and no `.helix.yml` autonomy level | a HELIX action resolves the level | the level is `medium` |
| FEAT-011-AC2 | a request carrying `--autonomy high` and a governing artifact whose frontmatter says `autonomy: low` | the level is resolved | the per-invocation override wins (`high`) |
| FEAT-011-AC3 | autonomy `high` and no `concerns.md` for a web-app product | a frame/input pass runs | `concerns.md` is created with inferred concerns recorded as assumptions, with no interactive prompt |
| FEAT-011-AC4 | autonomy `high` and two equal-authority artifacts that truly contradict | the workflow reaches the conflict | the workflow stops and surfaces the contradiction (hard stop), it does not pick a side silently |
| FEAT-011-AC5 | any autonomy level | a workflow runs end to end | every activity the work requires still runs; no activity is skipped and the loop is not flattened |
| FEAT-011-AC6 | an action or contract uses the autonomy policy | its governing references are followed | they resolve to this feature and use consistent level semantics |

## Edge Cases and Error Handling

- **Conflicting precedence sources** — if an artifact frontmatter value and a
  project policy value disagree, the nearer governing artifact's frontmatter
  wins; record the divergence as an alignment finding.
- **High autonomy with an existing `concerns.md`** — never overwrite it;
  inference only fills an absent selection.
- **Unknown level token** — treat any value other than `low`/`medium`/`high`
  as unset and fall through to the next precedence source; report its source
  (the file, or the invocation), the value, and the level used.

## Success Metrics

- Action and contract references resolve to this feature and use its level semantics.
- Autonomy behavior is auditable: alignment review can classify an autonomy
  precedence or loop-collapse violation as a finding.
- High-autonomy runs select concerns without a human prompt while never
  bypassing a hard stop (measured by the FEAT-011-AC4 / AC5 scenarios).

## Constraints and Assumptions

- HELIX ships the policy, not the agency. The runtime executes; HELIX states
  how often it should pause and what it may never skip.
- The autonomy signal lives only in runtime-neutral places: the invocation, a
  governing artifact's frontmatter, and `.helix.yml`. No `CLAUDE.md`
  dependency, no separate slider-config file, no CLI flag owned by HELIX.

## Dependencies

- **helix.prd** — autonomy first-class goal (Non-Goals) and the
  seven-activity-loop guarantee.
- **[[FEAT-006]]** — concern selection that high autonomy infers.
- **ADR-003** — the autonomy-spectrum decision record (ADR-003 depends on this feature).

## Out of Scope

- A runtime autonomy UI or config schema (runtime-owned).
- Per-step autonomy beyond the three positions (no numeric slider).
- Replacing human judgment on hard-stop decisions.

## References

- [Autonomy Spectrum ADR](/artifacts/adr/adr-003-autonomy-spectrum/)
- [TD-011: Slider Autonomy Implementation](/artifacts/technical-designs/td-011-slider-autonomy-implementation/)
- [CONTRACT-002: HELIX Execution-Document Conventions](/artifacts/contracts/contract-002-helix-execution-doc-conventions/)
- [Routing reference, §Autonomy and Stop Triggers](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/references/routing.md) — implements the level semantics
