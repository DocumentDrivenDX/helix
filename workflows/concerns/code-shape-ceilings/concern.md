# Concern: Code Shape Ceilings

## Category
quality-attribute

## Areas
all

## Boundary

Mechanical, global **shape gate** bounding function complexity/size, class size, and file length at edit time, pre-commit, and CI—no per-file exceptions. Composes cleanly: `scope-discipline` (change size), `verification`/`testing` (runtime evidence/tests), stack concerns (`python-uv`, `typescript-bun`, `react-vite` own ruff/ty/Biome/ESLint; this owns strict defaults in `practices.md`), `architecture-style` (layers), `modularity-and-encapsulation` (integration placement), `workflows/ratchets.md` (ratchet pattern).

## Components

- **Ceilings**: function cyclomatic complexity, branches, returns, statements (linter config); max public methods/class; file-length script (separate test cap)
- **Ratchet & hooks**: merge-base diff check failing raised ceilings/silencers; Claude Code `PostToolUse` (lint + length on edit), `Stop` (full lint), and git pre-commit sharing CI's recipe

## Constraints

- **Greenfield strict; brownfield ratchets**: new projects apply `practices.md` strict defaults from commit 1. Existing projects cap at current worst, record baselines in `concerns.md`, and lower as code splits.
- **Global, zero hand-written exceptions**: tree-wide—no per-file ignore, `noqa`, `eslint-disable`, `biome-ignore`, or `# ty: ignore` for complexity/size; split by responsibility (`modularity-and-encapsulation`). Path-exclude generated/vendored code and lockfiles once in the gate configuration, not with source comments.
- **Parameter counts**: review for cohesion (not a default hard cap); evolve operations and update callers rather than adding wrappers, parameter objects, or duplicate methods to dodge limits.
- **Ceilings only go down** (`workflows/ratchets.md`): raised ceilings or silencers fail the gate; lowering is encouraged after splits.
- **Single edit-time entry point**: wire one recipe (`just lint` or equivalent) across `PostToolUse`/`Stop`, pre-commit, and CI so gates cannot drift and god objects fail before CI.

## Drift Signals

- Missing complexity/size rules (ruff without `C901`/`PLR`, ESLint without `complexity`/`max-lines-per-function`) → enable strict defaults
- Raised ceiling or `noqa`/`eslint-disable`/`biome-ignore` on complexity/size → split and revert
- Per-file or module type-checker `ignore` list → split files, delete excuse list
- File past ceiling, or class mixing persistence, rules, and external client → split by responsibility
- Growing catch-alls (`harness.py`, `utils.py`, `helpers.ts`, `manager`, `service`, `index`) → name and split
- CI-only lint or commands missing from `just lint`/hooks → wire one recipe

## When to use

Every project with hand-written source code from commit 1; auto-selected at high autonomy for buildable products with `scope-discipline` and `verification` (`workflows/references/concern-resolution.md`). Omit for libraries, docs-only, or non-buildable repos with no source code.

## Artifact Impact

Apply in existing artifacts/acceptance record (no new doc required):
- TD: per-stack ceilings, file-size caps, gate recipe, hook wiring
- IMPLEMENTATION_PLAN: scaffold lint config, size/ceilings scripts, hooks, `just lint` before feature work
- TEST_PLAN: `just lint` in CI fails build; raised ceiling or silencer blocks
- `concerns.md`: adoption baseline (starting values) for existing projects
