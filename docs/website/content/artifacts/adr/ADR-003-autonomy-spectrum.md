---
title: "ADR-003: Autonomy is a Three-Position Spectrum, Not a Fixed Level"
slug: ADR-003-autonomy-spectrum
weight: 210
activity: "Design"
source: "02-design/adr/ADR-003-autonomy-spectrum.md"
generated: true
collection: adr
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `02-design/adr/ADR-003-autonomy-spectrum.md`):

```yaml
ddx:
  id: ADR-003
  authoring:
    home: repo
  depends_on:
    - helix.prd
    - FEAT-011
```

# ADR-003: Autonomy is a Three-Position Spectrum, Not a Fixed Level

| Date | Status | Deciders | Related | Confidence |
|------|--------|----------|---------|------------|
| 2026-05-24 | Proposed | HELIX maintainers | FEAT-011, TD-011, PRD | High |

## Context

| Aspect | Description |
|--------|-------------|
| Problem | A max-autonomy "one-shot a working app" build showed HELIX needs a governed way to say *how much* a runtime should pause for human confirmation. The `low`/`medium`/`high` vocabulary already existed in action guidance, but its governing feature and design had been removed, leaving the policy dangling and unauditable. |
| Current State | The PRD defines autonomy as a controllable spectrum and prohibits flattening the seven-activity loop into one prompt. Nothing records why the spectrum has three positions, how the active level is resolved, or what a high-autonomy run may never do. |
| Requirements | HELIX defines a fixed vocabulary, deterministic resolution order, and two invariants: no level passes a hard stop, and no level skips a required activity. The policy remains runtime-neutral and requires no runtime-specific configuration. |

## Decision

We adopt a **three-position autonomy spectrum** — `low`, `medium`, `high`,
default `medium` — that controls **checkpoint density only**. The level changes
how often a workflow pauses for confirmation; it never changes which activities
run or whether a hard stop is honored.

We fix the resolution precedence as: **per-invocation override → the
governing artifact's frontmatter `autonomy:` → project policy in `.helix.yml`
(`autonomy: <level>` or `autonomy.level: <level>`) → runtime default
(`medium`)**. When the artifact and the project policy disagree, the artifact
wins and the divergence is recorded as an alignment finding. A value other than
the three levels counts as unset; the workflow reports its source (the file, or
the invocation), the value, and the level used. The autonomy signal lives only
in runtime-neutral artifacts. `CLAUDE.md` and runtime-specific instruction
files are explicitly excluded from the chain.

We bind two invariants to every level:

- **Hard stop** — true higher/equal-authority contradictions, unauthorized
  destructive actions, and human-only decisions stop the workflow at any level.
  High autonomy raises the *pause* threshold, never the *stop* floor.
- **Never collapse the loop** — autonomy changes pause frequency, not the
  seven-activity loop. A high-autonomy run executes the same activities a
  low-autonomy run would.

At `high`, a workflow additionally **infers concern selection** when none is
declared, recording the inference as an assumption rather than pausing to ask.

**Key Points**: three fixed positions | precedence chain is override →
artifact frontmatter → `.helix.yml` → default, excludes CLAUDE.md |
checkpoint density only | hard stop + never-collapse-loop invariants | high
autonomy infers concerns

## Alternatives

| Option | Pros | Cons | Evaluation |
|--------|------|------|------------|
| Single fixed behavior (always-ask or always-autonomous) | Simplest to describe | Contradicts the PRD spectrum goal; unusable for both learning and one-shot contexts | Rejected: PRD requires a spectrum |
| Numeric/continuous slider (0–100) | Fine-grained | No meaningful semantics per value; impossible to test deterministically; invites per-step bikeshedding | Rejected: three positions are testable and sufficient |
| New vocabulary (`ask-first`/`guided`/`yolo`) | Evocative | Forks the existing `low`/`medium`/`high` already used in `input.md`, creating drift | Rejected: reuse the established vocabulary |
| Project policy only (`.helix.yml` is the sole source; artifact frontmatter excluded) | One place to look | A governing artifact cannot set a stricter level for its own work; contradicts FEAT-011, TD-011 and the skill, which read artifact frontmatter | Rejected: the nearer governing artifact wins |
| Store autonomy in `CLAUDE.md` / runtime config | Convenient per-runtime | Breaks runtime-neutrality (PRD R-4); same project would behave differently across runtimes | Rejected: signal must be runtime-neutral |
| **Three positions, precedence chain, two invariants** | Reuses existing vocab, testable, runtime-neutral, auditable | Requires restoring FEAT-011/TD-011 and re-blessing CONTRACT-002 | **Selected: smallest governed policy that satisfies the PRD** |

## Consequences

| Type | Impact |
|------|--------|
| Positive | The autonomy policy is governed, auditable, and testable. |
| Positive | The same project behaves identically across runtimes because the signal is runtime-neutral. |
| Positive | High autonomy becomes safe to use: the hard-stop and never-collapse-loop invariants bound what it may do. |
| Positive | Concern inference at high autonomy turns the previously inert concerns library into a default behavior. |
| Negative | Every action that can pause must resolve the level at bootstrap — a small recurring authoring cost. |
| Neutral | HELIX still ships no execution engine; the runtime supplies the agency the policy describes. |

## Risks

| Risk | Prob | Impact | Mitigation |
|------|------|--------|------------|
| "More autonomy" is read as "skip activities" | M | H | FR-5 never-collapse-loop invariant stated in FEAT-011, TD-011, skill, and here |
| Autonomy signal leaks into CLAUDE.md | M | M | Precedence chain explicitly excludes it; runtime-neutrality is a PRD-measured metric |
| Inferred concerns diverge from real needs | M | M | Inference recorded as an assumption; alignment review flags drift |
| High autonomy bypasses a true contradiction | L | H | Hard-stop invariant applies at every level; tested via the workflow-coverage harness |

## Validation

| Success Metric | Review Trigger |
|----------------|----------------|
| No dangling FEAT-011 / TD-011 references remain | Any action or contract still cites a missing autonomy artifact |
| Active level resolves deterministically by the precedence chain | An action resolves autonomy from `CLAUDE.md` or a runtime config, or ignores an artifact or `.helix.yml` level |
| High-autonomy runs infer concerns and still honor hard stops | A high-autonomy run overwrites `concerns.md` or passes a hard stop |
| Every required activity runs at every level | A high-autonomy run skips an activity or flattens the loop |

## References

- [PRD](/artifacts/prd/) — autonomy spectrum goal and seven-activity-loop guarantee
- [FEAT-011: Slider Autonomy](/artifacts/features/feat-011-slider-autonomy/)
- [TD-011: Slider Autonomy Implementation](/artifacts/technical-designs/td-011-slider-autonomy-implementation/)
- [Input mode](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/input.md)
