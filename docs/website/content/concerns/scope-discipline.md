---
title: "Scope Discipline"
slug: scope-discipline
generated: true
aliases:
  - /reference/glossary/concerns/scope-discipline
---

**Category:** Quality Attributes · **Areas:** all

## Description

## Category
quality-attribute

## Areas
all

## Boundary

The **scope gate**: rejects wrong-sized work — hollow (under-delivered but claimed done) or padded (over-delivered beyond what was requested). Methodology home for YAGNI / KISS / "do only what was asked".

Composes with `verification` without duplicating it: **`verification`** owns *did it run* (observed evidence); **`scope-discipline`** owns *is it the right size* (exact AC delivery, no placeholders, no unrequested extras). Passing `verification` on a happy path does not satisfy `scope-discipline`; both gates apply.

## Components

- **Completion honesty**: zero stubs, unfinished `TODO`/`FIXME`, `unimplemented!()`/`panic!("not implemented")`/`NotImplementedError`, empty handlers, or hollow "facade" wrappers on AC paths.
- **Scope fidelity**: explicit in-scope/non-goal boundaries; no gold-plating, pre-release legacy shims/fallbacks, or silent capability retreat.
- **Blast radius & stack discipline**: required caller updates and superseded-path removal without unrelated cleanup; no unapproved language, dependency, venv, package manager, or build tool; backend differences (e.g., SQLite vs. Postgres) behind interfaces, not caller conditionals.

## Constraints

- **No less than requested**: not done if an AC-exercised path has incompleteness markers. Describing shipped work as "facade", "for now", "placeholder", "wire up later", or "stubbed for the demo" is a completion-honesty defect — finish it, or leave the AC unsatisfied and tracked.
- **No more than requested**: strip unrequested features, options, abstractions, or speculative generality. Do not silently narrow an AC capability under an unrequested constraint (e.g., read-only "for security" when writes are required) without a recorded tradeoff. Pre-release software deletes old paths in the same change instead of adding legacy shims/fallbacks.
- **Bounded blast radius & neutral interfaces**: propagate mechanical caller updates (don't add parallel APIs to dodge propagation) while excluding unrelated behavior changes, opportunistic cleanup, and unrequired consolidation. Keep backend differences behind interfaces and stack additions ADR/work-item-approved.
- **Recorded exceptions only** (honored in concern-resolution and at the gate):
  - *Phased placeholder*: (1) named in `IMPLEMENTATION_PLAN` as a phase boundary, (2) tracked by a follow-up item, and (3) **not** covered by a done-claimed AC.
  - *Requested scope reduction*: operator-requested or constraint-forced and recorded (`concerns.md`/ADR) with rationale.
  - Exceptions relax *what* is in scope, never honesty (a placeholder is never a satisfied AC).

## Drift Signals (anti-patterns to reject in review)

- Stub / `unimplemented!()` / unfinished `TODO` on an AC-claimed path
- "facade" / "for now" / "placeholder" / "wire up later" on shipped work
- Legacy alias, fallback, or shim with no released consumer; unrequested feature/option/abstraction (YAGNI)
- AC capability shipped disabled/read-only "for security" without recorded tradeoff
- Unrelated behavior edits (keep only required caller updates + superseded-path removals)
- Unapproved language, dependency, or extra venv/package manager without ADR/record
- Backend conditional (`if sqlite: … else: …`) at a call site instead of behind the interface

## When to use

Every **buildable** implementation work item regardless of stack or domain; auto-selected at high autonomy (`workflows/references/concern-resolution.md`). Composes with `verification` without replacing it. Non-buildable or phased/reduced work applies the recorded exceptions rather than waiving completion honesty.

## Artifact Impact

- IMPLEMENTATION_PLAN: in-scope deliverables and explicit non-goals
- TEST_PLAN: no AC satisfied by stub/placeholder path; incompleteness markers on AC-exercised code are blocking
- ADR: recorded exceptions (phased placeholder, scope reduction) with rationale; any added language, runtime dependency, or toolchain

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices define the **scope gate**: the change is the right size — neither
hollow (a placeholder claimed done) nor padded (scope nobody requested). They sit
beside `verification` (which proves the system runs) and do not restate it.

## Design

- State the scope boundary for the work item before building: the capabilities
  the acceptance criteria require (in scope) and the **explicit non-goals** the
  change must not build. Record it in the implementation plan.
- If a phase boundary is genuinely needed (a deliberate stub with a follow-up
  item), name it now — which path is phased, which follow-up item tracks it, and
  which acceptance criteria it does **not** satisfy.

## Implementation

- Build to the acceptance criteria — not short of them, not past them.
- No incompleteness marker on a path an acceptance criterion exercises: no stub,
  no `unimplemented!()` / `panic!("not implemented")` / `NotImplementedError`, no
  `TODO`/`FIXME` standing in for unfinished behavior, no empty body returning a
  placeholder.
- No unrequested scope: do not add a feature, option, abstraction layer, or
  configuration surface the criteria did not ask for. "Might be useful later" is
  a follow-up item, not this change.
- Pre-release: cut the old path in the same change that replaces it. Do not add
  backward-compat aliases, fallbacks, or deprecation shims for consumers that do
  not exist yet.
- Bound the requested outcome, then follow its consequences across affected
  producers and consumers. Mechanical caller updates and removal of superseded
  paths belong to that outcome; touching fewer files does not justify a parallel
  API. Unrelated cleanup remains separate work.
- Add no language, runtime dependency, or toolchain the stack concerns do not
  select. If one is needed, stop and get the decision recorded first.
- When more than one implementation sits behind an interface, fix a failing
  implementation behind the interface. Do not add backend-specific branches at
  call sites.

## The scope gate (before claiming "done")

A completion claim is **incomplete** if any of these hold:

1. **Hollow path** — a path covered by a satisfied-claimed acceptance criterion
   contains an incompleteness marker. Resolve by finishing it, or by leaving the
   criterion honestly unsatisfied and tracked (never both done and stubbed).
2. **Unrequested scope** — the change builds a feature, option, or abstraction no
   acceptance criterion asked for. Resolve by removing it (or filing it as its own
   governed item if it is worth doing).
3. **Unrecorded scope reduction** — a requested capability shipped narrowed
   (disabled, read-only) with no recorded tradeoff. Resolve by restoring it or
   recording the reduction in `concerns.md` / an ADR.
4. **Off-scope blast radius** — the diff changes behavior unrelated to the
   requested outcome. Remove unrelated changes; retain necessary caller updates
   and removal of paths the change superseded.
5. **Unapproved stack addition** — the diff adds a language, a runtime
   dependency, or a toolchain with no recorded decision. Resolve by removing it
   or recording the decision in an ADR.
6. **Implementation leak** — the diff adds backend- or implementation-specific
   conditionals outside the interface that owns the difference. Resolve by
   moving the difference behind the interface.

Phased placeholders and requested scope reductions are allowed only as the
**recorded exceptions** in `concern.md` — a named stub with a tracked follow-up
item that no satisfied criterion depends on, or a scope reduction with a written
reason. An unrecorded stub or silent narrowing is a defect, not a phase.

## Verify against the boundary, don't trust the summary

This is the `verification` concern's verify-don't-trust rule applied to *size*
rather than *behavior*: verification asks whether the stack ran; scope-discipline
asks whether the change is the right size.

- An autonomous pass will describe its own output as "complete". Check the diff
  against the stated scope boundary rather than trusting the summary: does every
  satisfied criterion run real code, and did the change build only what was asked?
- Words the change uses about itself — "facade", "for now", "placeholder",
  "stubbed", "wire up later" — are signals to inspect the path, not to accept.

## Quality Gates

- Zero incompleteness markers (stub / `unimplemented!` / unfinished-`TODO` /
  placeholder body) on paths that satisfied acceptance criteria exercise — or a
  recorded phased-placeholder exception covering each.
- Zero unrequested features, options, or abstraction surfaces beyond the
  acceptance criteria.
- No pre-release legacy-compat shim, alias, or fallback without a released
  consumer.
- Changes serve the bounded outcome, including necessary caller updates and
  removal of paths the change superseded.
- No unrecorded language, runtime dependency, or toolchain additions.
- No implementation-specific conditionals outside the interface that owns them.
