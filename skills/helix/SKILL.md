---
name: helix
description: |
  HELIX skill, the single public entrypoint for HELIX document and workflow
  work. Engage to frame, align, validate, evolve, refresh, design,
  backfill, review, polish, converge, audit, grill, or bootstrap (genesis)
  governed artifacts and work. Engage on any named HELIX artifact: PRD, ADR,
  FEAT, feature spec, architecture, technical design, implementation plan,
  test plan, runbook, release notes, user stories, roadmap, iteration plan,
  status report, requirements. Engage on "what's next", "plan the change",
  cross-flow queries, and human-iteration planning (roadmap, workstreams,
  sprint plan). Engage on desired state vs implementation, specs behind code,
  and pruning work items against specs. Engage on "grill me" or
  stress-testing a plan one question at a time. Engage on decks, briefs, and
  client-ready documents from governed artifacts, and on a repository's docs,
  guide, or site. Engage on researching or comparing options. Engage on
  defining, packaging, pricing, piloting, or launching a service for clients.
argument-hint: "[mode] [intent or scope]"
---

# HELIX Router

Use this as the HELIX entrypoint. Resolve the active scope, choose the domain
lane, route to the smallest fitting workflow mode, then load and follow that
mode's contract (§Mode Contracts).
Rule: do not add separate public `helix-*` skills. Add or refine a route inside
this skill instead.

## When to engage

Engage when the prompt names a HELIX artifact (even to review or expand one not
attached), triggers a domain lane (§Routing Axes), or matches a route below:
"what's next", "plan the change", or cross-flow query → `check`; "grill me" or
stress-testing decisions one question at a time → `grill`; deck, slides, brief,
memo, one-pager, or client-ready document → `present`; repo docs, guide,
onboarding, what's new, or documentation site → `guide`; defining, packaging,
pricing, piloting, or launching a service for clients → `frame`; researching,
reporting on, or comparing options for a decision → `frame` (research plan
first where the profile selects it). Resolve missing artifact paths from the
marker and catalog.

## Routing Axes

Route by four axes: (1) **scope instance** (`.helix.yml` `flows:` entry),
(2) **domain lane** (internal context, never a public skill name), (3) **mode**
(§Routing Rules), (4) **autonomy and stop rules** (§Autonomy).

| Lane | Triggers | Load before acting |
|---|---|---|
| `product` | Named HELIX artifact, planning verb against product/requirements, cross-flow query | Bind `.helix.yml` + graph, read relevant authorities, record supported `ddx.links` |
| `infra` | IaC verb (terraform/tofu/kubectl, provision/destroy/rotate), CI setup, credentials | `workflows/references/routing.md` §Domain Lanes + `workflows/stop-triggers.yml` (`apply`, `secret_read`) |
| `data` | Data-pipeline verb (backfill/ingest/migrate table or schema, profile source, data contract) | `workflows/references/routing.md` §Domain Lanes (`schema_migration`, `data_destruction` stop triggers) |
| `web` | Production web deploy, user-facing monitoring, page performance optimization | `workflows/references/routing.md` §Domain Lanes (`stop_at` deploy confirmation, Web Vitals/RUM) |

Skipping lane-required behavior is a routing failure even when the mode is
correct.

## Activation Discipline (in order, every time the skill engages)

1. **Locate marker**: walk up from cwd to repo root (`.git/`); the first
   `.helix.yml` governs subdirectories.
2. **Bind catalog before any write/edit**: read `.helix.yml` and bind the graph
   via §Catalog Resolution at every autonomy level.
3. **Decide activation state** (detail, profiles, and multi-flow rules:
   `workflows/references/routing.md` §Activation, Marker Profiles, and Scope):
   - **Well-formed marker**: `flows:` (legacy alias `methodologies:`) is the
     authorization boundary. `helix` listed → active for its `root:`; not
     listed → defer to the listed flow's process. Optional `profile:` binds
     `profiles/<id>.yml` (default `software-delivery`). Ambiguous multi-flow target resolves
     cwd-under-root → `defaults.flow` → single entry, else emit
     `modes/check.md` §Flow disambiguation and stop.
   - **Malformed marker**: STOP and report file and line; no heuristic fallback.
   - **No marker, heuristic present** (`docs/helix/` or `workflows/workflow.yml`):
     emit this banner first, then proceed with the shipped catalog:

         No .helix.yml found. Activating helix by heuristic (path: <heuristic-path>).
         Add a .helix.yml marker at the repository root to make this explicit.

   - **No marker, no heuristic**: report in plain language that no active flow
     was found.
4. **Authorization boundary**: reject without engaging any prompt naming a flow
   (in words or through a runtime alias) not in `.helix.yml` `flows:` (overrides
   every engage trigger). Emit this diagnostic and stop with no reads, writes,
   routing, or offer to help:

       Cannot engage <flow-name> here — the requested flow `<flow-name>`
       is not authorized: the .helix.yml marker does not list it.
       The marker authorizes only: <comma-separated list of marker flows>.
       To proceed, either (a) add `<flow-name>` to the marker's `flows:`
       list, or (b) re-run with a flow the marker authorizes.

   Never reinterpret an unauthorized flow as an authorized one (such as routing
   `helix-infra` work through the infra lane). Runtime aliases choose among
   authorized flows; they cannot broaden the marker.
5. **Scope, authoring, and frontmatter**: every write stays inside the active
   flow's `root:` (outside scope → refuse and ask to broaden, redirect, or
   cancel). Modes that create or edit instances load
   `workflows/modes/_authoring.md` (templates, voice, principles, living
   documents, `ddx.links:`) and keep unknown/legacy frontmatter keys
   byte-equivalent. For `ddx.authoring.home: external-tool`, load
   `workflows/references/external-authoring.md` before reading or editing.

## Routing Rules

Prefer the first matching route:

| User intent | Workflow mode |
|---|---|
| Convert rough intent into governed HELIX work | input |
| Grill / interview / stress-test a plan or design until shared understanding (one question at a time) | grill |
| Create or refine product vision, PRD, feature specs, or user stories | frame |
| Define, package, price, pilot, or launch a service delivered to clients (`service-offering` profile) | frame |
| Research, report on, or compare options for a decision: a research plan first where the profile selects `research-plan` (`workflows/references/routing.md` §Research and Reports) | frame |
| Reconcile documents or a named system/component, check traceability, find drift/simplification, or place content | align |
| Check an artifact instance against its template and prompt; edit resolvable findings in place | validate |
| Bring every artifact instance up to date with the current templates and prompts | refresh |
| Repair established intent, including a failure that was never documented | runtime-handoff |
| Thread a new, changed, removed, or incident-driven requirement through existing artifacts | evolve |
| Create or update architecture, architecture models/diagrams, or technical designs before implementation | design |
| Reconstruct missing or incomplete docs from evidence | backfill |
| Fresh-eyes review of recent work, PRs, plans, or implementation | review |
| Refine work items for execution readiness | polish |
| Plan or report a human iteration (roadmap, workstreams, iteration/sprint plan, status report) | iterate |
| Decide the next safe HELIX action | check |
| Run an optimization experiment | experiment |
| Bootstrap a new project from bare intent (name, research, vision, scaffold) | genesis |
| Drive a plan or completed work to convergence (adversarial review, fix, re-review until clean) | converge |
| Explicitly audit a named scope across specs, implementation, and tests | project-audit |
| Decompose an oversized code module into encapsulated units behind a verify gate | decompose-module |
| Build end-to-end coverage as a ladder of real-client scenarios | e2e-ladder |
| Turn governed artifacts into a client/exec deck, one-pager, or brief | present |
| Build or update a repository's guide or site (developer, operator, user, data pages) | guide |
| Co-edit a governed document in a shared editing surface and land the result as a patch | shared-edit |
| Hand governed work to the runtime for execution, source control, or packaging | runtime-handoff |

Tie-breakers: take the highest-authority planning route (`frame` before
`design`; diagnostic `align` before `evolve`; `evolve` before `runtime-handoff`
when intended behavior changes without governing coverage). Repairing
established intent stays on `runtime-handoff` §Defects even when docs are
incomplete. `grill` beats `input`/`frame`/`design` when asked to interview or
stress-test (a bare "plan" is not `grill`). Roadmaps, iteration plans, status
reports, and reviews of an iteration against its plan route to `iterate` even
when a change triggers them; `review` stays fresh-eyes critique of work
products, PRs, and plans.

## Mode Contracts

Each mode's contract is one file, `modes/<mode>.md`, in the bound catalog
(§Catalog Resolution), plus shared `workflows/modes/_authoring.md` (load when
creating or editing instances) and `workflows/modes/_report.md` (load when a
structured report is requested or required). Load the routed mode file after
routing and follow it as the active interface. For a mode listed in
`workflows/references/principles-resolution.md` §When to Apply, load the active
principles, and for a mode listed in `workflows/references/concern-resolution.md`
§When to Apply, load the active concerns and practices, before making judgment
calls. `present` names the
`deliverables/` files it reads.

## Catalog Resolution

Resolve contracts, templates, prompts, meta, voice, concerns, slots, principles,
stop triggers, references, and the graph in order (first match wins; local/checkout
ranks never demote below an installed plugin):

1. **Marker `graph:` pointer**: `graph:` (or `catalog:`) in `.helix.yml` (warn
   once and fall through if broken).
2. **In-tree project catalog**: `workflows/graph.yml`, `workflows/modes/`, and
   `workflows/activities/<NN>-<activity>/artifacts/<type>/`, walking up from
   cwd to the marker directory (skip when no marker).
3. **Source-checkout / full plugin-dir catalog**: `../../workflows/...` from
   this `SKILL.md`'s realpath inside a HELIX checkout or full plugin tree.
4. **Plugin env root (additive)**: if steps 2–3 did not bind and the host
   exposes a plugin root through its environment, `<plugin-root>/workflows/...`
   then `<plugin-root>/skills/helix/references/...`.
5. **Generated `references/` floor** beside this `SKILL.md` in plugin packages
   and skill bundles. When it binds, read every `workflows/<path>` as
   `references/<path>` (`workflows/references/routing.md` →
   `references/references/routing.md`).
6. **Fail closed**: stop listing every attempted path; never invent contracts
   or templates from training data.

Same-source rule: load everything from the bound source and name it when it is
not the floor. Artifact types live under `<activity>/artifacts/`,
enumerated in `graph.yml` (`template.md`, `prompt.md`, `meta.yml`; example files
exist only in source checkouts).

## Project Root Resolution

When enumerating project instances, resolve the project HELIX root in order:
(1) explicit path at invocation; (2) runtime-supplied project config; (3)
`docs/helix/` under cwd with `00-discover` … `06-iterate` subdirectories. If
none resolves, surface a setup gap rather than improvising (chat-only runtimes
require option 1).

## Autonomy

Three levels (`low`: ask before each step; `medium` default: pause on ambiguity
or conflict; `high`: proceed recording assumptions unless a hard stop blocks)
govern pause threshold, never which activities run. Precedence: per-invocation
override → governing artifact frontmatter `autonomy:` → project policy
(`.helix.yml` `autonomy:` or `autonomy.level:`) → `medium`. A value other
than the three levels counts as unset: say so in the first text block, naming
its source (the file, or the invocation), the value, and the level used. When an
artifact and project policy disagree, the artifact wins; record the conflict as
an alignment finding.

Hard stops apply at every level. Stop and surface to a human when two
higher-or-equal-authority artifacts have a material conflict that existing
intent cannot resolve, when the next action is destructive or irreversible and
unauthorized, or when only a human can decide. Load the stop triggers
(`workflows/stop-triggers.yml`, floor `references/stop-triggers.yml`, plus repo
`stop_at_extensions:`) when the skill engages and consult them before every
state-changing action. On a match, name the trigger and action and wait for
explicit approval. Load `workflows/references/routing.md` §Autonomy and Stop
Triggers for full planning-pause and stop-trigger protocol. Name any silent `defaults.flow`
routing in the first text block.

## Scripts Are Optional

No mode requires running code; `workflows/references/without-scripts.md` (floor
`references/references/without-scripts.md`) documents the by-hand route for
every helper script beside this skill. Run scripts only via
`uv run --script scripts/<name>.py` from this skill's directory; if unavailable,
work by hand and state which checks were skipped.

## Operating Discipline

- Prefer the product unit (or behavior-changing methodology content) over
  process redesign; never skip real defect checks.
- Follow `workflows/references/work-item-first.md` for execution handoff and
  optional tracking: an authorized implementation-ready plan is sufficient; do
  not discover tracker tools from binaries or metadata.
- Never silently start implementation during planning, alignment, review, or
  routing; use `check` when the route is unclear (`check` returns status only).
- Preserve authority hierarchy: vision, PRD, features/stories, architecture and
  ADRs, designs, tests, implementation plans, code.
- Short affirmations ("do it", "yes") inherit the prior turn's offered scope;
  scope complaints and pasted-evidence reactions route to `align` or
  `evolve`, never to direct edits of the pasted code.
- Operator pushback on a blocker calls for reviewing the relevant artifact and
  evidence before retrying or changing direction.
- Source comments follow `workflows/principles.md` §Make Intent Explicit: under
  1.0% of SLOC, allowlist only, durable anchors only, reasoned suppressions
  with proven evidence after fixing code or types; no narration, workaround or
  do-not-remove prose, rationale prose, dividers, commented-out code, unlinked
  TODO or signature echoes. Check with
  `uv run --locked --script <skill-dir>/scripts/check-comments.py --base <base-rev>` (by hand:
  `workflows/references/without-scripts.md`).
