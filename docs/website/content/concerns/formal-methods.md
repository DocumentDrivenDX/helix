---
title: "Formal Methods"
slug: formal-methods
generated: true
aliases:
  - /reference/glossary/concerns/formal-methods
---

**Category:** Quality Attributes · **Areas:** all

## Description

## Category
quality-attribute

## Areas
all

## Boundary

Owns precise behavioral specs (state, rules, transitions, assumptions) and analysis-backed assurance linked to code; composable (no slot). Requirements/domain own behavior, Architecture/ADRs own choices, Contracts own interfaces—properties derive from them (reconcile conflicts; never weaken requirements to pass). Complements `concurrency-model`, `testing`, `verification`; a model never proves running code matches it.

## Components

- **Spec**: state, init, transitions, pre/postconditions, property IDs; safety (never) & liveness (eventually, separate fairness/env assumptions)
- **Analysis & mapping**: model checking/solving/proofs mapped to code, enforcement, tests, gaps

## Constraints

- **Scoped rigor per slice**: record scope, risk, level in Project Concerns (unaffected slices record non-applicability, skip analyzer):
  - *Precise spec*: reviewed states/transitions/properties + assumptions (no checker assurance).
  - *Executable analysis*: model, config, run → properties checked under model/assumptions/bounds.
  - *Deductive proof*: statements, proofs, checker run → obligations proved under logic/assumptions.
- **Bounded assumptions**: declare init, transitions, exclusions, abstractions, bounds, env assumptions. Liveness requires explicit fairness, availability, time—never infer from safety/finite traces.
- **Distinct outcomes**: separate violation, bounded pass, proof, unknown/incomplete/error (timeout/OOM/unsupported/unchecked ≠ pass; bounded ≠ unrestricted proof).
- **Non-vacuous models**: reachable witnesses for success and failure/recovery; weaken a guard for targeted violation (replayable counterexample where supported; crash ≠ negative control). Deductive proofs check assumption consistency + valid cases; log unsupported negative controls.
- **Correspondence & upkeep**: map each model to the production functions it stands for and the commit last confirmed, plus tests and gaps; turn counterexamples into regressions (not refinement proof). Log command, tool version, revision, coverage, bounds, result, counterexamples. After a change to mapped code, requirements, or the model, record one outcome: `in sync`, `updated`, `found a bug`, or `out of date` (blocks the assurance claim, not the merge). After an update, put a known old fault back into the code or model and show that the model fails. Remove or rename any proof of an uncalled or wrong function; never keep it as green evidence. Running `verification` stays required; illustrative models give zero assurance.

## Drift Signals

- Informal diagram as checked spec; bounded check as production proof; silent fairness; safety as liveness
- Vacuous pass (unreachable success/recovery); mutant crash instead of violation; unmapped model or stale evidence
- Proof of an uncalled or wrong function kept as green evidence; missing confirmed commit or upkeep outcome; updated model not checked by re-injecting a known old fault
- Heavy proof forced on all concurrency; excluded slice blocked on analyzer

## When to use

Bounded slice where (1) correctness depends on interacting states, event ordering, or complex rules AND (2) violation has material cost or recurring defects defeat examples (lease/fencing, conservation, authz, coordination, retry/idempotency)—or explicit assurance required. Skip concurrency alone, CRUD, UI, static sites, simple sequential logic. Propose on existing projects (never rewrite silently). Per-project tools; HELIX installs no solver/prover.

## Artifact Impact

- FEAT: critical properties + authority
- TD: spec, rigor/method, rationale, assumptions, evidence, code map
- TEST_PLAN: derived tests, witnesses, negative controls, commands
- IMPLEMENTATION_PLAN: model/enforce before readiness claims
- RUNBOOK: operational assumptions + violation response (deployed behavior)

## ADR References

No ADR for selection (`concerns.md`); ADR only for exceptions. Material uncertainty → spike. Ref: `workflows/references/formal-methods.md`.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Frame

- Apply formal methods only to recorded affected slices; preserve scope and rigor in context, with a reasoned non-applicability disposition elsewhere.
- Specify state, transitions, safety/liveness, assumptions and bounds; follow workflows/references/formal-methods.md and keep properties subordinate to requirements and Contracts.
- Record reproducible evidence and model/code correspondence; a bounded model pass is not production proof and never replaces running-system verification.
- Require meaningful success/recovery examples; executable analysis adds reachable witnesses and targeted negative controls, while error/timeout/incomplete analysis is not a pass.
- Recheck affected evidence when requirements, model, assumptions, tool/config or mapped code change; choose precise specification, executable analysis or deductive proof per slice.

Record scope, risk signal, owner and chosen level in Project Concerns Why Active /
Key Practices. Existing Project Overrides can carry project-specific scope and
rigor into compact context; point to the owning design for complete details.
Do not introduce slots, profile fields or an automatic resolver mechanism.

## Design

Write the conditional Formal Specification section of the owning technical
design. Shared interface definitions remain in Contracts; cross-component
policy remains in Architecture/SD/ADR. Give each property a stable identifier,
requirement reference and assurance level. Place executable model/config/proof
files beside the design or in its referenced repository directory.

Specify initial state, guards, transitions, effects and invalid transitions.
State safety separately from liveness and name fairness/environment assumptions.
Record bounds, excluded behavior and why the abstraction preserves properties
of interest. For executable analysis or deductive proof, choose an established
analyzer/proof checker appropriate to the slice; precise-only work requires
semantic review. Unresolved feasibility/correspondence questions go to a bounded spike.

## Test

The Test Plan names each property, analysis command and expected evidence at the
chosen level, plus implementation tests and residual gaps. Exercise meaningful
success, failure and recovery witnesses. For executable analysis, verify a
deliberately broken mechanism produces its intended property violation and
replay the trace where supported. Capture useful traces as regression scenarios.
For precise-only work, record semantic review instead of inventing a tool pass.

## Build

Implement the enforcing guards, record the production functions each model
stands for and the commit at which that mapping is confirmed, and map actual
code locations/tests to model elements. Review the mapping and rerun affected
analysis before claiming its level satisfied. Keep run metadata and results
with verification evidence. Do not substitute model-green for tests or
full-system exercise. A fenced landing model does not establish that external
side effects are fenced.

## Deploy

For deployed affected behavior, check the environment meets assumptions (for
example lease authority, timer scheduling, delivery and storage atomicity).
Carry observable assumptions, violation symptoms and recovery into the Runbook
and monitoring plan. An assumption that cannot be observed needs reviewed
justification and residual risk; deployment does not automatically prove it.

## Iterate

Incidents and counterexamples refine governing requirements, model and tests.
After a change to mapped code, requirements, model, assumptions, bounds, or
tool/config, record exactly one upkeep outcome: `in sync`, `updated`,
`found a bug`, or `out of date` (which blocks the formal assurance claim, not
the merge). After any update, put a known old fault back into the code or model
and show that the model fails, then remove it and re-verify. Remove or rename
any model that proves an uncalled or wrong function rather than keeping it as
green evidence. Keep old results as history, clearly stale for current claims.
Revisit the selected level when risk or complexity changes.

## Review and Align

Check property authority, applicability and chosen level, non-vacuity,
reproducibility, live mapped production functions, confirmed commit, upkeep
outcome, and correspondence. Separate model findings, implementation findings
and missing evidence. Preserve legacy artifact validity: adoption gaps block
dependent scoped readiness, not unrelated work or all old documents.

## Quality Gates

- Affected slices: chosen-level evidence is complete and current; failures, unknown/incomplete outcomes, and `out of date` models block that assurance claim (an `out of date` model blocks the claim, not unrelated merges).
- Upkeep: every model names the live production functions it stands for and its last-confirmed commit; updated models show a failing check when a known old fault is re-injected; proofs of uncalled or wrong functions are removed or renamed, never kept green.
- Precise-only: semantic review records states/transitions, property authority and assumptions; no machine-checked claim.
- Executable/proof: observed command and tool/config revision, checked properties, bounds/assumptions, witnesses and applicable negative controls.
- Implementation claim: reviewed correspondence and implementation verification remain required; model-only evidence is insufficient.
- Unaffected slices: recorded non-applicability reason in acceptance/evidence satisfies propagation; no analyzer/proof run is required.
