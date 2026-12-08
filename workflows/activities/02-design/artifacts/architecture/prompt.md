# Architecture Documentation Generation Prompt

Document the architecture views that the team actually needs to build, review,
operate, and evolve the system.

## Purpose

Architecture is the **highest-authority structural artifact** in the Design
activity. Its unique job is to describe the durable system shape: boundaries,
containers, externally visible integrations, deployment topology, critical data
flows, quality attributes, and structural tradeoffs.

For what belongs at this level versus Solution Design and Technical Design, see
the zoom-stack matrix in `workflows/modes/design.md`.

## Reference Anchors

Use these local resource summaries as grounding:

- `docs/resources/c4-model.md` grounds context, container, component, and
  deployment views as audience-specific structural diagrams.
- `docs/resources/sei-quality-attribute-scenarios.md` grounds measurable
  quality attributes and tradeoff reasoning.
- `docs/resources/microsoft-azure-well-architected-framework.md` grounds
  cross-cutting reliability, security, operations, performance, and cost
  tradeoffs.

## Focus
- Include only the C4 views that add information; omit empty or duplicate views.
- Keep boundaries, deployment shape, data flow, and quality attributes visible.
- Annotate major tradeoffs or constraints directly on the relevant view or summary.
- Remove generic architecture commentary.

## Boundary Test

See the zoom-stack matrix in `workflows/modes/design.md` for
which decisions belong at the system, feature, and story levels.

## Completion Criteria
- The views are understandable at a glance.
- Key boundaries and tradeoffs are visible.
- The document stays implementation-relevant.
- Containers name real technologies, not generic roles.
- Quality attributes have measurable targets and verification methods.
- Deployment names actual infrastructure shape, scaling, and backup approach.
- Major decisions link to ADRs or include an inline decision note.

## Module Boundary Evidence

For handwritten source, include Module Boundaries using the evidence format in
`workflows/concerns/modularity-and-encapsulation/practices.md`. Name actual
modules, responsibilities and owned types, minimal public APIs, permitted and
forbidden imports, integration owners/translation locations, construction policy,
and a concrete project-local boundary-check command. Classify domain types,
service orchestration, and integration representations separately. Apply the
selected architecture style without imposing inversion on classic-layered.
Source-free projects record applicability and reason; a tiny source project may
use one row. Legacy artifacts remain structurally valid without this section,
but current source feature readiness requires explicit adoption. Validate populated
fields; review semantics and confirm the check command exists before handoff.

## Explain a critical flow

When a new developer cannot follow the main flow from structural views alone,
include or link one end-to-end architecture walkthrough. Name its reader question,
current/proposed state, and diagram legend. Trace a concrete user action through
entrypoint, components, state changes, external interactions, failure handling,
and proving tests; link source locations and describe each check's limits.
For content systems, show content reads/writes and runtime actors without
inventing services. Distinguish an illustrative contract trace from an observed
runtime session. Name update triggers; avoid duplicating structural authority.

## Architecture Model and Visuals (`umf.visual` 1.5.0)

Maintain `docs/helix/02-design/architecture-model.toml` (`workflows/references/architecture-model.md`)
as the evidence-checked single source of truth so architecture diagrams never drift from code.
For tiered system architecture diagrams, emit validated `umf.visual` 1.5.0 `flow/architecture`
JSON (`workflows/references/visuals.md`, up to 40 nodes before splitting) with
`source: { path: "docs/helix/02-design/architecture-model.toml", view: "<id>" }`:

- Model horizontal tiers with `groups[]` (`tier: 1..N`, `role: "zone" | "boundary" | "foundation"`
  for full-width cross-cutting foundation bars, optional `layout: { kind: "flow", order: [...] }`).
- Name real suppliers via open symbolic `node.provider` (`postgres`, `s3`, `kafka`, `rust`, `aws`,
  `gcp`, `azure`, `databricks`, `umf`, `custom`, `external`, `user`; falls back to `node.role`
  when omitted) and pack internal sub-modules inside edge-bearing boxes with `node.parts[]`
  instead of multiplying nodes and wires.
- Classify edges with `kind` (`action`, `data`, `control`, `return`, `forbidden`),
  `bidirectional: true`, `presentation: "implicit"` for cross-cutting foundation bindings without
  hairball wires, `emphasis: "focus" | "muted"`, and `status` (`built`, `placeholder`, `decided`,
  `unknown` — non-`built` renders dashed on both nodes and edges).
- Keep progressive-disclosure detail off the static SVG canvas (`summary`, `statusLabel`,
  `attributes[]`, `artifacts[]`, `evidence[]`, `node.drilldown`, root `invariants[]`, and named
  `flows[]`) so interactive viewers surface authority, failure behavior, and walkthroughs on demand.
- Render deterministically with zero browser dependency via `@documentdrivendx/umf-visual/presentation`
  (`renderArchitectureSvg` for static standalone SVG; `renderArchitectureHtml` in `standalone` mode
  for a full explorer with invariant pills, side inspector, and flow stepper, or `inline` mode for
  a compact multi-view widget with tabs, planned-links toggle, bottom detail strip, and cross-view
  `drilldown`).

## Presentation visual quality

For conference or flagship visuals, apply `workflows/references/diagram-design.md`.
Start with the audience, one question, one takeaway, and semantic entities/edges.
Generate from `architecture-model.toml` via `umf.visual` 1.5.0 `flow/architecture`
(`renderArchitectureSvg` / `renderArchitectureHtml`) first; keep a maintainable
semantic view and create a hand-edited vector view only when custom composition
is needed. Use a named boundary, deliberate hierarchy, readable labels, and
consistent color/connector roles. Retain source paths in adjacent prose. Render
and inspect at full and preview sizes; correct collisions before delivery. Record
export provenance, semantic parity, deliberate omissions, review evidence, and
limits. Do not equate a successful export with readability or an unperformed
audience trial. This is an optional delivery profile, not a new requirement for
every reference diagram.

For a developer-facing HTML architecture field guide, prefer
`renderArchitectureHtml` (`mode: "standalone"` for a full explorer or
`mode: "inline"` for a compact multi-view widget) from `flow/architecture` JSON
emitted by `architecture-model.toml`; use the hand-authored `architecture-plate.html`
scaffold in `diagram-design.md` only when no model or renderer is available. Pair
the map with named walkthroughs, sources, and limits; separate dense internals
from the overview; review connector routing, mobile overflow, offline use, and
print output.
