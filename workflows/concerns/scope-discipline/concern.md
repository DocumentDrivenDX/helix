# Concern: Scope Discipline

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
