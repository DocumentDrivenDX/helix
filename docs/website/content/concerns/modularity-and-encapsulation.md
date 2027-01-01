---
title: "Modularity and Encapsulation"
slug: modularity-and-encapsulation
generated: true
aliases:
  - /reference/glossary/concerns/modularity-and-encapsulation
---

**Category:** Quality Attributes · **Areas:** all

## Description

## Category
quality-attribute

## Areas
all

## Boundary

Source-code baseline owning **module ownership, minimal public APIs, private internals, and checkable dependency rules**. Composes with any `architecture-style` without picking one or mandating rings, microservices, repository interfaces, or DI.

Neighbors: `architecture-style` (macro direction; enforces chosen rules including `classic-layered` coupling); `domain-driven-design` (modeling/invariants; this owns exposure/protection); `code-shape-ceilings` (size ≠ dependency checks); `testing` (boundary negative controls).

## Constraints

- **Ownership & minimal API**: modules own types and state; each change of state (for example closing an account, finishing a job, or applying an event) has one owning writer, and callers go through that owner rather than duplicating the transition or bypassing invariants.
- **Type separation**: separate domain types/invariants from orchestration, transport, persistence, and vendor types; prefer pure domain types (pure computational external libraries allowed).
- **Acyclic dependencies**: record allowed/forbidden edges; reject cycles. Exceptions need authority + alternative verification; never silently allow cycles or widen baselines.
- **Integration ownership**: one named module per external integration translating vendor data/errors/transport (no SDK sprawl or shared-types dumping ground).
- **Wiring policy**: document construction — composition root for inversion; `classic-layered` may use local construction/concrete data access when coupling is recorded.
- **Automated + semantic checks**: enforce via visibility/package rules, dependency checks, and allowed-writer checks. A check that cannot fail is not a check: commit the lists of allowed imports and allowed state writers so any new edge or unlisted writer fails until changed on purpose, and lists only get shorter without an explicit override. Record semantic review obligations (import checks alone do not prove encapsulation).

## Drift Signals (anti-patterns to reject in review)

- SDK/ORM/transport sprawl; vendor-owned core types or integration DTOs reused as domain models without recorded coupling
- Public mutable internals, bypassable invariants, cycles, cross-module private access, grab-bag utils
- The same change of state written in multiple files instead of one owning writer
- Unchecked boundaries, a check that cannot fail (lacking a forbidden-edge or unlisted-writer negative control), or committed allowlists/baselines widened for new violations

## When to use

All handwritten source-code projects (including libraries and single-file programs) at every autonomy level (`workflows/references/concern-resolution.md`). Exclude source-free docs or generated products with a recorded reason; resolve unknown applicability before feature work.

## Artifact Impact

- CONCERNS: applicability at all autonomy levels; source-free reason
- ARCHITECTURE: Module Boundaries map, integration ownership, construction policy, allowed/forbidden edges, check command
- CONTRACT: shared public interfaces where present
- TD: affected modules/types, public-surface impact, Contract refs, dependency rules, invariant tests
- IMPLEMENTATION_PLAN: boundary map + checker before dependent features, local/pre-commit/CI wiring, evidence
- TEST_PLAN: import controls, cycle/private checks, invariant + adapter contract tests, core isolation (if promised), review obligations

## ADR References

No ADR for selection (`concerns.md`); ADR only for scoped exceptions or deliberate coupling.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Frame

Resolve the source-code baseline in `workflows/references/concern-resolution.md`
at every autonomy level. Select this composable concern for handwritten source,
including libraries. Record applicability, source, and `areas: all`; source-free
projects record why it does not apply. Do not force an architecture-style filler.

## Design

Write `## Module Boundaries` in Architecture. Use this structural evidence format:

- `**Source Applicability**: source; <reason>` or `source-free; <reason>`.
- For source projects, a table with columns `Module`, `Responsibility / Owned Types`,
  `Public API`, `Allowed Dependencies`, and `Forbidden Dependencies`. Each row
  names actual packages/files and has nonempty values. Explicit `None; <reason>`
  is valid; a small project may have one row.
- `**Integration Owners**: <external system -> owning module; translation location>`.
  If absent, state `None; <reason>`.
- `**Construction Policy**: <wiring owner/location and approach>`. Local construction
  is valid under classic-layered; inversion styles retain their composition rules.
- `**Boundary Check**: <concrete project-local command>`; it must enforce the map.

Source-free documents need only applicability and reason in this section. Legacy
artifacts without the section remain structurally valid; current source feature
work requires adoption before execution readiness. The instance validator checks
structure and populated fields when the section exists. Review checks correctness,
including type ownership, API visibility, invariants, translation, and style fit.

Do not copy normative signatures into Architecture or TD. Shared interface details
belong in Contracts; module maps may name APIs and reference their Contract IDs.
Give each key state transition one owning module, and commit the allowed-imports
list and the allowed-writers list (the files permitted to write that state) so
the boundary check fails whenever a new edge or unlisted writer appears.

## Build

Establish the map and a stack-appropriate boundary checker before dependent
feature work. Use one command in local checks, pre-commit, and CI. A check that
cannot fail is not a check: prove that an allowed import passes, a forbidden
import fails, and an unlisted file writing a guarded state fails. Test the real
checker, not a test-only clone. Commit the lists of allowed imports and allowed
state writers; any new edge or writer fails until someone changes the list on
purpose, and committed lists only get shorter. Use compiler/package visibility
where available; supplement unsupported checks with explicitly named review
evidence.

Changes add code to its owning module, not whichever orchestrator is convenient.
Each change of state (for example closing an account, finishing a job, or
applying an event) lives in one owning writer; callers invoke that owner rather
than copying the transition. New external integrations get a named module.
Preserve minimal exports and avoid passing mutable internal state across public
interfaces.

## Test

- Run the actual boundary checker against allowed and forbidden edges and
  against an unlisted writer for a guarded state; prove cycle and private-access
  detection where the chosen tool supports them.
- Test invariants through public APIs, including mutation/invalid-state rejection
  where applicable. Check vendor/ORM/transport shapes do not leak into APIs unless
  deliberately accepted by the selected architecture style.
- Where isolation or substitution is promised, run core behavior without live
  integrations and exercise the adapter contract with a fake implementation.
- Record unsupported static checks as semantic review obligations. Do not claim
  regex presence checks prove dependency direction or runtime behavior.

## Existing-project adoption

Inventory specific violations by source and target, with remediation
work. Baseline only existing violations; unchanged debt may remain while new edges
fail. When existing code writes the same change of state in multiple files,
commit the current list of allowed writers so no new writer can appear, then
shorten the list as copies fold into the single owner. Baseline/adoption/checker
work may execute before the gate exists; dependent feature work is not ready.
Tighten the baseline as remediation lands.

Overrides may adapt enforcement mechanisms. Departures require an exception with
exact scope, governing authority, rationale, alternative verification, and
review/removal trigger. A blanket directory exclusion or larger baseline used to
hide new violations is not valid adoption.

## Review and Align

Compare current imports, public surfaces, and state-transition writers with the
map and Contracts within the requested scope. Report missing baseline,
incomplete boundary evidence, checks that cannot fail, duplicated state
transitions, and new violations as blocking readiness findings. A structural
finding beyond a mechanical gate failure must name its price today (changes
that had to be made twice, files touched per change, or faults that came from
it) and what the repair removes; without a price it is a note, not a finding.
Preserve legacy artifact validity and report adoption gaps separately from
structural validation.
