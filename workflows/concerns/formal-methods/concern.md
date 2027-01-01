# Concern: Formal Methods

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
