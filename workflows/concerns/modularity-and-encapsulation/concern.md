# Concern: Modularity and Encapsulation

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
