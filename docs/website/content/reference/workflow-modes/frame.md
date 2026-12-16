---
title: "Frame"
slug: frame
weight: 100
generated: true
---

Generated from [`workflows/modes/frame.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/frame.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for creating or refining product vision, PRD, feature specs, and user
stories.

1. Read existing Frame artifacts first.
2. **Select concerns — this is a required Frame step.** A frame pass is not
   complete until the project's concerns are selected (or it is explicitly
   recorded that none apply to source-free work with a reason); shipping feature specs with no concern decision is
   a framing gap, not an acceptable default-empty state. At `low`/`medium`,
   drive selection interactively by category (tech stack, data, infrastructure,
   quality), explaining the choices and recommending applicable selections
   under the skill's planning-question discipline. At `high`, infer the selection from the product's nature and record
   each inferred concern as an assumption. Fill each needed exclusive slot per
   the Concern slot resolution section below and record the chosen filler plus its source in
   `concerns.md`. Selection signals: a UI web app needs `frontend-framework`
   and `e2e-framework` (selecting the tool is not coverage — at least one core
   user flow must have a whole-stack e2e that runs green against the running
   app); an **operator-facing** product (a human manages mutable domain objects
   or lifecycle state through a UI) selects `admin-console`, with the primary
   operator workflow exercised end-to-end through the UI; an **account-based /
   multi-tenant** product selects `auth` (real signup, login/sessions,
   server-side RBAC, isolation through the principal) and fills the
   `auth-provider` slot (an external IdP is a swappable filler, never
   hardcoded). Neither is selected for pure APIs, CLIs, libraries, static
   content sites, or read-only dashboards unless an operator UI is explicitly
   required. Selection happens here, once; propagation to work items is a
   later gate owned by `check`/`polish`, not a re-selection.
   For a new selection, seed the applicable New-project quality defaults in
   `workflows/references/concern-resolution.md` with `source: shipped-default`;
   offer pruning with recorded reasons and retain operator-selected slot fillers.
   Planned software counts even before code exists. Existing selections require
   explicit adoption; do not silently append defaults.
3. Read the relevant artifact template, prompt, meta.yml, and active voice
   profile before drafting.
4. Keep each artifact in its lane:
   - Product Vision is direction.
   - PRD is product scope: capabilities, outcomes, priorities, metrics, and
     non-goals.
   - Feature specs are feature behavior, boundaries, edge cases, and
     decomposition.
   - User stories are vertical user journeys and observable acceptance
     criteria.
   - Contracts are exact shared interface surface: API/CLI/event/schema/config/
     telemetry/adapter commands, flags, fields, payloads, status codes, error
     semantics, versioning rules, stability rules, and examples.
   - Solution Design is the feature-level technical approach, domain model,
     component decomposition, and interface usage.
   - Technical Design is the story-level implementation design: files,
     component changes, tests, rollback, sequence, and references to governing
     Contracts.
   Exact shared interface surface belongs in Contract, not PRD, Feature Spec,
   User Story, Solution Design, or Technical Design. Those artifacts may name or
   reference the need for an interface; they do not define the normative
   surface inline.
5. Give each user-story acceptance criterion a stable `US-<n>-AC<m>` ID
   in Given/When/Then form. Map every PRD functional requirement (`FR-n`) to at
   least one story. Record a justification for bundling unrelated requirements.
   Apply the acceptance-coverage rules in
   `workflows/concerns/verification/practices.md`.
   Before creating a feature spec, scan existing `FEAT-*.md` for `max + 1`
   (`001` when none exist; never reuse an ID) and verify every `depends_on` /
   `ddx.links` target exists on disk; if one does not, remove the link or ask
   before writing.
6. Validate blocking template checks before treating the artifact as ready. If
   the project has no `docs/helix/01-frame/principles.md`, create it before
   downstream design by following `workflows/references/principles-resolution.md`
   §Bootstrap in frame mode.
7. Create follow-up design or implementation work only after the framing
   artifact can govern it.

## Flows with another profile

When the flow's `profile:` is not `software-delivery`, read the profile file
before drafting. It replaces the software-delivery specifics above:

- Author only the types it selects, at its `locations:`. Use the same steps for
  a selected type from any activity, not only Frame.
- Each type's `prompt.md` sets that artifact's lane in place of step 4. Step 5
  applies only to the software-delivery types it names.
- If the profile does not select `concerns`, skip concern selection (step 2);
  the profile already records that none apply. If it does not select
  `principles`, do not create a `principles.md` (step 6). Do not create either
  file under the flow root.

For `service-offering`, the profile's `types:` list is the writing order and
`offering-definition` is the top authority (`workflows/artifact-hierarchy.md`
§Service-Offering Authority). Write each `runbook` at `ddx.scope: procedure`. Start from the facts the operator supplies. Mark
each missing figure, rate, or commitment as an assumption or open question, and
never invent one.

## Concern slot resolution

A **slot** is an exclusive functional position a project must fill exactly
once (one frontend framework, one language runtime, one e2e tool, one auth
backend). Slots are declared in the shipped catalog at `concerns/slots.yml`, resolved
via §Catalog Resolution — the in-tree `workflows/concerns/slots.yml` when a
vendored tree is present, otherwise the `references/concerns/slots.yml` floor
beside this SKILL.md (which always resolves). The file declares exclusive slots
plus shipped defaults; membership in a slot is **derived** from each concern's
own `## Slot` section, never listed in `slots.yml`.

For every needed exclusive slot, resolve the filler in this fixed order
(first match wins):

1. **Operator override** — `docs/helix/01-frame/concerns.local.yml` in the
   project tree. Read this BEFORE concerns.md exists, during high-autonomy
   concern selection.
2. **Shipped default** — the `defaults:` map in `slots.yml`.
3. **Recorded assumption** — if neither source resolves, infer from the
   product's nature and record it as an assumption in `concerns.md`.

The exclusive slots and any shipped defaults are declared in `slots.yml`;
read them there rather than from this skill. Defaults are starting points a
project overrides, not technology choices HELIX imposes.

**Contract**: select each needed slot **once per session** during step 2
above, and record the chosen filler PLUS its source (`operator-override`,
`shipped-default`, or `assumption`) in `concerns.md`. Propagation to work
items and downstream artifacts is a later gate (owned by `check`/`polish`),
never a re-selection.

## Source-Code Boundaries

Apply the all-autonomy source-code baseline in `workflows/references/concern-resolution.md`: select `modularity-and-encapsulation` for handwritten source, including libraries; record source-free non-applicability with a reason. Existing selections require explicit adoption rather than silent replacement.

## OpenTelemetry Diagnostics

Apply selected `o11y-otel` practices and `workflows/references/agent-diagnostics.md`.
