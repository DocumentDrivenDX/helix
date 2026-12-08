---
ddx:
  id: helix.workflow.concern-resolution
  authoring:
    home: repo
  depends_on:
    - helix.workflow.principles-resolution
    - FEAT-006
  review:
    self_hash: 108ccd9f48540a5fdb52001a620d1521e562abf9cd4ea33903748becd999bca1
    deps:
      FEAT-006: d2eab5444f4c023232a08e0774b6738c3d9abf6a4da48b7d59e775750ed1412a
      helix.workflow.principles-resolution: fe8bbb3f17f8f153acd66e91c48bfb775972ef271361a1c660d1c83c69f15648
    reviewed_at: "2026-05-26T17:45:37Z"
---
# Concern and Practices Resolution

This reference defines the shared pattern that HELIX action prompts follow
to load the active project concerns and their associated practices.

## Resolution Logic

### Concerns

1. Check: does `docs/helix/01-frame/concerns.md` exist and have content?
   - Yes -> load it as the active concerns document.
   - No -> no declared concerns to inject; apply the source-code baseline applicability/readiness check below rather than treating absence as readiness.

Domain and technology concerns are project-specific. The source-code baseline
below is an applicability obligation, independent of optional concern selection.
A missing concerns file does not make source feature work execution-ready.

## New-project quality defaults

Genesis and Frame seed applicable quality concerns in a new `concerns.md` with
`source: shipped-default`. Apply these to the intended product even before its
first source file exists:

| Product signal | Initial quality concerns |
|---|---|
| Software will be implemented | `testing`, `verification`, `modularity-and-encapsulation`, `code-shape-ceilings` |
| Running application or service | `o11y-otel` |
| Interactive web UI | `a11y-wcag-aa`; resolve `e2e-framework` through the slot registry (default `e2e-playwright`) |
| Relational storage | `relational-data-modeling` |

Keep operator-selected slot fillers. Present the seeded list for pruning and
record each omission with its applicability reason or selected replacement.
These defaults do not silently expand an existing project's selections.
The source-code baseline below still applies: pruning cannot waive its evidence
floor without the explicit exception contract. The initial selection source is
`shipped-default`; record baseline applicability evidence alongside it. Source-free
work records non-applicability instead of acquiring software quality obligations.

## Project-owned slot fillers

A slot without a shipped member/default is intentional: HELIX need not select a
database engine or cloud provider for every project. For Entra ID, Azure SQL,
and Azure Static Web Apps plus Functions, use project-owned fillers until a
reusable concern has verified practices. A bare row with an invented library ID
is insufficient.

1. Record `auth-provider: auth-entra-id`, `datastore: datastore-azure-sql`, and
   `deploy-target: deploy-azure-swa-functions` in `concerns.local.yml` when these
   are the operator's choices. This is an override of needed slots, not three
   additional selections alongside their defaults.
2. Create project-owned `concern.md` and `practices.md` for each under
   `docs/helix/01-frame/concerns/<id>/`. Give each concern Category, Areas, Slot,
   Boundary, Components, Drift Signals, When to use, and Artifact Impact sections.
   Link both files from the Active Concerns row and mark `source: operator-override`.
3. Resolve these explicitly linked local files before the library path when
   composing practices. A missing file is an unresolved concern, not evidence
   that the selected practice exists. Runtime loaders must support those local
   paths or the host must load them explicitly; a row alone is not automatic
   runtime integration.
4. In those practices, define and verify the project's identity boundary and
   tenant policy, database access/migrations/restore policy, hosting routes and
   configuration, and deployment/rollback evidence. Cite the project's governing
   architecture and test plan. Do not invent provider-specific guarantees.

This keeps technology choices concrete without shipping untested Azure advice
as a universal default. Library contribution is a later, independently verified
change; local fillers compose with `auth`, `authorization-model`, and
`relational-data-modeling` rather than replacing them.

## Source-code baseline (all autonomy levels)

For handwritten source, including libraries and single-file programs, select
`modularity-and-encapsulation` (`areas: all`) at low, medium, and high autonomy.
Record the applicability evidence and selection source (`shipped-default` for a new
quality-default selection; `baseline-policy` for a later baseline adoption);
autonomy changes pauses, never this obligation. Source-free projects record a
reason for non-applicability; unknown applicability must be resolved before
source feature work is ready. Genesis records applicability or an unresolved
question and hands off to Frame; detailed boundaries belong in Design.

For a new concerns document, include the applicable baseline while selecting
optional concerns normally. For an existing selection, do not silently overwrite
it: report missing baseline as a blocking adoption/readiness gap and propose a
scoped adoption update. Frame or Evolve applies that update when authorized.
Check/Polish detect and propagate the decision; they do not re-select concerns.
Bounded baseline/adoption/checker work may execute before the floor exists;
dependent feature work may not.

Architecture includes the boundary map defined in the concern's practices.
Legacy instances without it remain structurally valid under FEAT-008, but cannot
supply current source-work readiness evidence until adopted. A present section
is mechanically checked for populated evidence; semantic correctness still
requires review. Do not manufacture a full Architecture document for source-free
work solely to record this baseline decision.

Project overrides may adapt mechanisms, but may not silently delete the evidence
floor. A departure requires exact scope, owner, governing authority, rationale,
alternative verification, and a review/removal trigger. Existing violations may
be individually baselined; new violations must fail, and widening a baseline or
exception to hide new debt is prohibited. This requirement qualifies the general
project-override precedence below. Architecture style remains signal-selected:
classic-layered may accept concrete DAL coupling/local construction explicitly;
inversion styles retain stronger core isolation. No universal interface-per-function
or mandatory DI container is introduced.

### Area Filtering

Each concern declares an `areas` field in its `concern.md`. The canonical
area taxonomy is:

| Area value | Matches work item labels | Typical concerns |
|------------|-------------------|------------------|
| `all` | Every work item | Tech stacks, security |
| `ui` | `area:ui`, `area:frontend` | a11y, i18n, design system |
| `api` | `area:api`, `area:backend` | o11y, rate limiting |
| `data` | `area:data` | Data modeling, migration |
| `infra` | `area:infra` | Deployment, monitoring |
| `cli` | `area:cli` | CLI conventions |

Concerns use comma-separated lists for multiple areas (e.g., `ui, api`).

The area taxonomy is **extensible per-project**. Projects declare their area
labels in `docs/helix/01-frame/concerns.md` under `## Area Labels`. The
defaults above cover most projects; add custom areas when needed.

Common HELIX-repo extensions include `docs`, `site`, `demo`, `testing`, and
`artifacts`. A work item may carry more than one `area:*` label when its scope spans
more than one surface.

**Matching rules**:
- `areas: all` matches every work item regardless of labels.
- `areas: ui` matches work items with `area:ui` or `area:frontend`.
- `areas: api` matches work items with `area:api` or `area:backend`.
- A work item with multiple area labels matches any concern that declares any of
  those areas.
- A work item with **no** `area:*` labels matches only concerns with `areas: all`.
- Area labels drive matching only. They are not concern names and must not be
  copied into the `<concerns>` field of a context digest.

**Triage/evolve/polish must assign area labels** before assembling the
context digest. If a work item's area is ambiguous, prefer the more inclusive
label or assign multiple labels.

### Practices

1. Parse the active concerns document for selected concerns (listed under
   `## Active Concerns`).
2. Compose `ux-interaction-patterns` when `ux-radix`,
   `packaged-design-system`, or `databricks-appkit-ui` is selected. Load its practices
   as well as the adapter practices; retain the explicit selection document.
   This bounded composition preserves existing UI selections, adds no library
   choice and is implemented by the context-digest loader.
3. Filter to concerns matching the current work item's area scope.
4. For each matched concern, load
   the explicitly linked project-owned practices when selected; otherwise load
   `workflows/concerns/<concern-name>/practices.md` from the library.
5. Apply project overrides (listed under `## Project Overrides` in the
   concerns document) on top of library practices.

Project overrides take full precedence subject to the source-code baseline evidence floor and explicit exception contract above.

## Injection Preamble

After resolving active concerns and merged practices, include them in
your working context:

```markdown
## Active Concerns

{area-matched concern names and key constraints}

## Active Practices

{merged practices from matched concerns with project overrides applied}

Use the declared concerns and practices when making choices.
When a concern specifies a tool, convention, or quality requirement,
follow it rather than choosing an alternative.
```

## When to Apply

Modes that involve technology or quality choices resolve and inject concerns
alongside principles:

| Mode | Injection Point |
|------|----------------|
| `frame` | Concern selection during framing |
| `design` | Before drafting — concerns constrain architecture and interfaces |
| `evolve` | Scope check — detect concern conflicts from new requirements |
| `align` | Concern drift across layers and per-concern tooling alignment |
| `review` | Verify implementation follows concern conventions and practices |
| `polish` | Verify area labels, context digests, and tool-consistent acceptance criteria |
| `check` | Load concerns for queue health, area coverage, and digest freshness |
| `backfill` | Discover active concerns or propose them from evidence |
| `experiment` | Experiments must use declared concerns |
| `runtime-handoff` | Execution runs concern-declared quality gates |

## Concern Selection in /helix frame

Concern **selection** happens once, during Frame, and is a **required** Frame
step (FEAT-006 FR-14): a frame pass is not complete until concerns are selected
or it is explicitly recorded that none apply. `check` and `polish` are
**propagation gates**, not selection.

When `/helix frame` runs and no `docs/helix/01-frame/concerns.md` exists,
resolve selection by the active autonomy level (FEAT-011; see
`workflows/references/routing.md` §Autonomy and Stop Triggers):

- **`low` / `medium` (interactive)**: list concerns from `workflows/concerns/`
  by category (tech stack, data, infrastructure, quality), ask about each
  category, match answers, document project overrides, and write
  `docs/helix/01-frame/concerns.md`.
- **`high` (inferred)**:
  1. Classify the product nature (web app, API service, CLI, data pipeline,
     library) and seed applicable entries from `## New-project quality defaults`
     above plus `## Source-code baseline (all autonomy levels)`.
  2. Scan `workflows/concerns/` by each concern's `## When to use` and negative
     exclusion criteria — select only on explicit product signal (e.g.,
     `sample-data` for data-backed products, `admin-console` for operator-facing
     UIs, `auth` + `auth-provider` slot for account/multi-tenant products,
     `domain-driven-design` for domain-rich business rules, and an
     `architecture-style` filler when warranted) and record one-line matching
     evidence per concern. Never match-all.
  3. Carry each selected concern's `## Artifact Impact` into `concerns.md` so
     downstream prompts realize it and `align` can verify realization.
  4. Fill every needed exclusive slot (`frontend-framework`, `e2e-framework`,
     `language-runtime`, `auth-provider`, etc.) using the resolution order in
     `workflows/modes/frame.md` §Concern slot resolution (`concerns.local.yml` →
     `slots.yml` default → recorded assumption). Filling `e2e-framework` selects
     the tool only; a UI web app still requires at least one core user flow
     running green end-to-end (browser or HTTP+HTML) against the running app.
  5. **Unmatched capability — decide by risk**: clear, evidenced low-risk
     integrations become a project-owned concern/slot filler or ADR; material
     uncertainty (assumed design-defining facts on API, data model, cost,
     permissions, or guarantees — even for a known vendor or deferred live call)
     follows `workflows/modes/design.md` step 4 (`component-profile` → bounded
     `tech-spike` or recorded blocked spike; app-side integration data for the
     current runnable slice is still built now; operator-marked "spike/unknown"
     is authoritative; business unknowns record guidance-needed).
  6. Write `docs/helix/01-frame/concerns.md` marking inferred entries as
     `assumption`, run Conflict Detection below, and never overwrite an existing
     `concerns.md` by inference.

## Conflict Detection

When a project selects multiple concerns, check for conflicting practices:

1. For each practice category (linter, formatter, testing, etc.), check
   whether multiple concerns declare different values.
2. If a conflict exists and no project override resolves it, flag it to
   the user with a concrete example.
3. Conflicts must be resolved via project overrides before the concerns
   file is considered complete.

### Composed-concern runtime friction

Some concern pairs declare individually-correct practices that nonetheless
collide at **runtime/build time** rather than at the practice-value level. These
do not show up as a "linter A vs linter B" conflict, so check for them
explicitly when composing concerns:

- **`typescript-bun` + `react-nextjs`**: `bun:*` built-ins (notably
  `bun:sqlite`) resolve only under the Bun runtime, but `next build`/`next
  start` execute under Node. The fix is to run Next.js under `bun --bun`, or to
  keep `bun:*` built-ins out of the Next.js runtime path (isolate the data layer
  in a separate Bun service). Record the chosen resolution as a project override.
  See the friction sections in both concerns' `practices.md`.
- **`python-uv` + `databricks-apps` + `react-vite` + `databricks-appkit-ui`**: a
  `requirements.txt` in the app directory (often exported "for the platform")
  silently wins over `pyproject.toml`/`uv.lock` and drops the app to pip and
  Python 3.11; delete it. The platform installs the root `package.json`
  and runs its `build` script before the Python `command`, so a `frontend/`
  with its own `package.json` needs a root `package.json` that installs and
  builds it, Vite's `outDir` must be the directory the backend serves, and the
  start command must not build or need Node.
  `databricks apps run-local` injects identity headers but not
  `x-forwarded-access-token`, so on-behalf-of paths are verified only on the
  deployed app. AppKit UI query mode is bound to AppKit server queries the
  Python backend does not serve, and its hooks are unverified without that
  server (the standalone spike); use data mode until the spike reports. Record
  each resolution as a project override. See the Constraints in
  `databricks-apps/concern.md`.

When a composed-concern friction is identified, resolve it the same way as a
practice conflict: record the resolution as a **project override** in
`docs/helix/01-frame/concerns.md` so the build-time choice is explicit rather
than rediscovered when the build breaks.

## Relationship to ADRs and Spikes

Selecting a concern needs no ADR: `concerns.md` records the selection and its
rationale. An ADR records a **deviation** — a project override of, or departure
from, a constraint or practice in a concern.

```
Spike/POC (gather evidence)
  → finding lands in the design artifact (TD / Architecture / DATA_DESIGN)
    → ADR only if the finding drives a deviation from a concern
      → Project Overrides in concerns.md cite the ADR
```

- A spike or POC investigates a question; its finding lands in the design
  artifact, not a new ADR, unless it drives a deviation.
- An ADR for a deviation records the decision with rationale, citing the spike.
- Project overrides that depart from library defaults must cite the governing
  ADR.

When a referenced ADR is superseded, `/helix polish` must flag the
affected concern for re-evaluation.

## Propagation Completeness

When a concern is introduced or changed, it must propagate through the full
work item lifecycle. This section defines how to verify propagation completeness.

Propagation is a **gate**, distinct from selection. Selection is a one-time
Frame decision (above). The checks here detect and fix work items that a selected
concern failed to reach; a `check` run that finds an area-matched work item missing
its concern is a **blocking propagation finding**, not a prompt to re-select.

### What Must Propagate

When `docs/helix/01-frame/concerns.md` changes (concern added, removed, or
practices updated), the following must be updated for all work items whose area
matches the changed concern's scope:

1. **Context digests**: The `<context-digest>` block must include the concern
   and its key practices.
2. **Acceptance criteria**: At least one acceptance criterion must reference a
   concern-appropriate tool or practice (e.g., `bun:test` for `typescript-bun`,
   `cargo clippy` for `rust-cargo`).
3. **Quality gates**: The work item's governing action must run the concern's
   declared quality gates during the measure activity.

### How to Check

Use these steps to verify propagation completeness for a scope:

1. Load active concerns per the resolution logic above.
2. For each concern, list all work items in scope with matching area labels.
3. For each work item:
   - Check `<context-digest>` includes the concern. If missing → stale digest.
   - Check acceptance criteria reference concern-appropriate tools. If missing
     or referencing wrong tools → concern gap.
   - Check that the work item's last `<measure-results>` (if any) includes the
     concern's quality gates. If missing → unmeasured.
4. Report counts: total work items, work items with full coverage, work items with gaps.

### When to Run

| Trigger | Action |
|---------|--------|
| `/helix check` Activity 2 | Concern Health — detect propagation gaps, recommend POLISH |
| `/helix polish` Activity 2-N | Concern Propagation Verification — fix gaps during refinement |
| `/helix measure` | Verify concern gates were run and recorded |
| `/helix report` batch mode | Aggregate concern coverage across scope |

### Concern Change Detection

To detect whether concerns have changed since work items were created or last
polished:

1. Check `git log --since=<last-polish-date> -- docs/helix/01-frame/concerns.md workflows/concerns/`
2. If changes exist, the concern library has been updated and existing work items
   may have stale digests and acceptance criteria.
3. `/helix check` should recommend `POLISH` when concern changes are detected.

## Applicability Notes for Special Concerns

- **Observability (`o11y-otel`)**: consider for services and agent/CI commands
  needing persistent diagnostic evidence (`areas: all` reaches CLI/UI/data/infra
  without globally auto-selecting or mandating every service practice; exclude
  source-free prose). Record matching sections in Why Active / Key Practices;
  propose explicit adoption for existing selections (`workflows/concerns/o11y-otel/concern.md`).
- **Formal methods (`formal-methods`)**: select only for critical interacting
  state/rules with material failure cost or explicit assurance needs (never by
  inference on existing selections; concurrency alone is insufficient). Carry
  affected slices/rigor in Why Active / Project Overrides; unaffected work items
  record a concrete exclusion reason instead of running an analyzer (`workflows/references/formal-methods.md`).
- **UX & packaged design systems**: apply `workflows/references/ux-evidence.md`
  to new or changed interactive UI work (missing UX Coverage blocks readiness,
  not legacy validity; never silently re-select existing projects). When a
  suitable npm design-system package is available, adopt it under
  `packaged-design-system` with installed-version evidence; framework/hosting
  choices do not add competing component libraries; structure alone is not
  runtime proof.
