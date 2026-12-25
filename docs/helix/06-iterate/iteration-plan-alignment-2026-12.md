---
ddx:
  id: iteration-plan-alignment-2026-12
  authoring:
    home: repo
---

# Iteration Plan

| | |
|---|---|
| **Iteration** | Alignment work queue, December 2026 |
| **Dates** | 2026-12-24 → open; batches of at most five pull requests |
| **Review** | Owner review and merge of each batch |
| **Lead** | Project lead agent |
| **Roadmap Slot** | None; this repository keeps no roadmap or tracker |

## Iteration Goal

> Every finding below that closes against an accepted artifact without an
> owner decision is either merged, or open as a green draft pull request, and
> the decisions that block the rest have an answer.

## Alignment Findings

Alignment of desired state (vision, PRD, FEAT-003 to FEAT-019, ADR-002 to
ADR-020, CONTRACT-001 to CONTRACT-003, SD-002, SD-003, TD-011 to TD-013,
TP-014, the 02-design and 04-build plans) against implementation (skills,
catalog, scripts, tests, CI, releases, open pull requests and branches), at
main `6f1c6c5f`.

Summary:

1. The catalog is built and consistent: all 72 artifact types have a
   template, prompt, meta and example, and the core decisions (CONTRACT-003
   leak gates, ADR-004, ADR-008, ADR-017, ADR-018, ADR-019) are realized and
   tested. Release versions agree at 0.31.0.
2. CI is broken in one place: the Pages deploy has failed on every main run
   since 2026-12-22, because the job installs uv after the script that needs
   it. Test and Website workflows are green.
3. Specs are behind the code in FEAT-004 (CLI, `bin/`, per-mode skills),
   FEAT-009 (beads), the PRD's artifact count (53, actual 72), SD-002 and
   TD-013 (removed surfaces), and several design docs carry dead or absolute
   links.
4. Specified but untested: `helix_align_check.py` findings (FEAT-016 AC1-4,
   FEAT-010 AC10), autonomy precedence (FEAT-011, ADR-003), FEAT-013
   ADAPT-01 and DOC-04, FEAT-017 routing, FEAT-008 presence; two tests exist
   that no lane runs.
5. Code is far behind spec in FEAT-014 and TP-014 (workflow scenarios) and
   FEAT-010 AC1-5 (test-strategy templates); these need an owner decision to
   build or descope.

### CI, pins and releases

| Finding | Class | Evidence |
|---|---|---|
| Pages deploy fails on main | INCOMPLETE | Runs 51106797941, 51696500445: `install-ddx.sh: line 70: uv: command not found`; `pages.yml` sets up uv after "Install DDx" |
| Two tests run by no lane | INCOMPLETE | `tests/test_genie_install_safety.py`, `tests/refresh/run.sh` are referenced by no recipe, workflow or hook; `run.sh` uses `declare -A`, which macOS bash 3.2 lacks |
| CI coverage check is weak | INCOMPLETE | `tests/test_ci_workflow_coverage.py` checks a hard-coded lane list, not that every `test-*` recipe is reachable |
| Node 20 actions deprecated | STALE | Every run warns on `actions/checkout@v4`, `actions/setup-go@v5`, `astral-sh/setup-uv@v5`/`v6`, `actions/setup-node@v4` |
| Hugo and setup-uv versions disagree | STALE | Hugo 0.159.2 in `pages.yml` and `website.yml`, 0.160.0 in `test.yml`; setup-uv v5 and v6 mixed |
| Documentor install pins | STALE | `catalog/ci/github-actions.yml:21` pins v0.19.1, `tools/documentor/README.md:17,19` and `docs/install/README.md:83` pin v0.19.0; the README itself says v0.19.1 predates schema publication |

### Specs behind code

| Finding | Class | Evidence |
|---|---|---|
| FEAT-004 describes a CLI and per-mode skills | STALE | `install-local-skills.sh`, `bin/`, `commands/`, `scripts/helix`, `skills/helix-foo/` do not exist; PRD: no CLI, one skill |
| FEAT-009 FR-3 "Self-Documenting Beads" | STALE | Bead tracker retired; this repository keeps no tracker |
| PRD artifact count | STALE | `prd.md:16` says 53; catalog has 72 |
| SD-002 principles injection table | STALE | Cites `workflows/actions/*.md` and `skills/helix-frame/`, both removed |
| TD-013 per-host install guides | STALE_PLAN | Cites `docs/install/claude-code.md`, `codex.md`, `copilot.md` (folded into `README.md`); says five install scenarios, six exist |
| Dead and absolute links in design docs | STALE | ADR-003, TD-011, CONTRACT-002, CONTRACT-003 use three `../` where four are needed; ADR-002, ADR-006, ADR-012 link absolute home paths; ADR-004, ADR-005, data-design link plans moved to `docs/archive/`; SD-003 cites a moved `render-deck.js` |
| Finished plans read as open | STALE_PLAN | `modularity-execution-plan.md` (dead `validate-actions.sh` gate, all slices done); `plan-research-report-feedback.md` (proposals A, B, C shipped) |
| `reconcile-alignment` mode name | STALE | 55 files, including catalog prompts, name a mode that is now `align` |
| ADR-002 built-in tracker | DIVERGENT | Proposed; contradicts CONTRACT-003 and the vision's runtime boundary |
| R-8, R-9, R-14 have no acceptance sketch | UNDERSPECIFIED | Prose tooling (`prose_audit.py`, Vale) and UMF checks exist with no PRD acceptance text |

### Specified and untested

| Finding | Class | Evidence |
|---|---|---|
| FEAT-016 AC1-4, FEAT-010 AC10 | SPECIFIED_UNTESTED | `scripts/helix_align_check.py:257-317` emits the findings; no test references the script |
| FEAT-011 AC1, AC2, AC6; ADR-003 validation | ASSERTED_UNBACKED | Precedence lives only in `SKILL.md` prose; no deterministic check |
| FEAT-013 ADAPT-01, DOC-04 | SPECIFIED_UNTESTED | No test greps the plugin description or no-fork wording; `databricks-genie.md:247` runs `git clone` |
| FEAT-017 AC-1 | SPECIFIED_UNTESTED | Routing row at `SKILL.md`; no assertion |
| FEAT-008 AC1-4 | SPECIFIED_UNTESTED | Holds today (72 of 72) with no test |
| ADR-019 shared-edit obligations | SPECIFIED_UNTESTED | `shared-edit.md` has no check that it names the guard, hash report, and no-frontmatter rule |
| PRD R-6 acceptance | ASSERTED_UNBACKED | Says instance validation passes on every `docs/helix/` artifact; `validate-instance.sh` covers only catalog examples and fixtures |

### Code behind specs

| Finding | Class | Evidence |
|---|---|---|
| FEAT-014 and TP-014 workflow scenarios | INCOMPLETE | No `tests/workflows/shared/`, `run-all.sh`, `workflow-test` recipes, or scenarios; each runtime has three install prompts |
| FEAT-010 AC1-5 test-strategy templates | INCOMPLETE | No acceptance-test, property-based, integration or performance artifact types in 03-test |
| R-10 catalog versioning | INCOMPLETE | No catalog version distinct from the plugin version |
| R-11 onboarding review as release criterion | ASSERTED_UNBACKED | No checklist item or recorded run |

### In flight

Open pull request #179 changes the comment gate (`check-comments.py`,
`tests/test_comment_standard.py`, `without-scripts.md`); no slice below
touches those files. Unmerged remote branches from October to December
(documentor evidence, voice rules, pin sources, derived figures, version
guard) are not this session's and are left alone; the owner question below
covers them.

## Committed Outcomes

| Tier | Outcome | Acceptance evidence |
|---|---|---|
| Good | Batch 1 (slices 1-5) open as green draft pull requests | Pull request numbers and head commits reported |
| Better | Batch 2 (slices 6-10) open as green draft pull requests after batch 1 merges | Same |
| Best | Owner questions answered and the decided slices queued | Answers recorded here |

## Trade Rules

- Best drops first, then Better.
- A slice that turns out to need an owner decision leaves the batch and
  becomes a question below; it is not built on an assumption.
- One concern per pull request, based on main; slices that regenerate the
  same website pages go in sequence, not in parallel.

## Tasks

Ranked. Size: S under 100 changed lines, M under 400. Model: who builds it.
"Generated" means the pull request also carries pages regenerated with
`documentor record`.

| # | Slice | Closes | Proof | Size | Model | Depends on | Files | Ready |
|---|---|---|---|---|---|---|---|---|
| 1 | Set up uv before installing DDx in Pages | Pages deploy fails | New ordering test in `test_ci_install_ddx.py` fails before, passes after; Pages green on next main run | S | Sonnet | — | `.github/workflows/pages.yml`, `tests/test_ci_install_ddx.py` | Built: #181 |
| 2 | Wire the two orphan tests into `just test`; make `refresh/run.sh` bash-3.2 portable | Two tests run by no lane | Both recipes pass locally and in CI | S | Sonnet | — | `justfile`, `tests/refresh/run.sh`, `tests/test_ci_workflow_coverage.py` | Yes |
| 3 | Repair dead and absolute links in design docs | Dead links | Link resolver over `docs/helix/02-design` finds none; generated gate green | S | Sonnet | — | ADR-002/003/004/005/006/012, TD-011, CONTRACT-002/003, SD-003, data-design; generated | Yes |
| 4 | Test `helix_align_check.py` findings | FEAT-016 AC1-4, FEAT-010 AC10 untested | `tests/test_align_check.py` in `just test` | M | Sonnet | — | `tests/test_align_check.py`, `justfile`, `tests/test_ci_workflow_coverage.py` | Yes |
| 5 | Bring FEAT-004, FEAT-009 and the PRD count up to the shipped plugin | Specs behind code | Grep for removed paths and bead vocabulary is empty; generated gate green | S | Sonnet | after 3 if generated pages collide | FEAT-004, FEAT-009, `prd.md`; generated | Yes |
| 6 | Rewrite SD-002 injection table and TD-013 install sections to current surfaces | SD-002, TD-013 stale | Grep finds no removed paths; each injection row verified against its mode | M | Opus | 3 | SD-002, TD-013; generated | Yes |
| 7 | Close out finished plans | Finished plans read as open | Dead gate removed; status tables cite merged pull requests | S | Sonnet | 3 | `04-build/modularity-execution-plan.md`, `02-design/plan-research-report-feedback.md`; generated | Yes |
| 8 | Static checks for autonomy precedence, FEAT-017 routing, shared-edit obligations, FEAT-008 presence | Specified and untested | New assertions in `validate-skills.sh` pass and fail on a mutated copy | M | Sonnet | 2 (justfile) | `tests/validate-skills.sh` | Yes |
| 9 | FEAT-013 ADAPT-01 and DOC-04 checks | FEAT-013 untested | Assertion in `validate-plugin-package.sh`; no-fork grep with `databricks-genie.md:247` reworded or allow-listed | S | Sonnet | — | `tests/validate-plugin-package.sh`, `docs/install/databricks-genie.md` | Yes |
| 10 | Rename `reconcile-alignment` to `align` in live content | Stale mode name | `git grep reconcile-alignment` outside `docs/archive` is empty; reference regenerated | M | Sonnet | 5, 6 | Catalog prompts, FEATs, concerns, `scripts/helix_align_check.py` docstring; generated | Yes |
| 11 | Move all workflows to Node 24 action majors; one Hugo and one setup-uv version | Stale pins | Every workflow green on the pull request and next main run | S | Sonnet | 1 | `.github/workflows/*.yml` except release workflows | Yes |
| 12 | Strengthen CI coverage check: every `test-*` recipe in the aggregate or an allowlist | Weak coverage check | Test fails on a recipe added outside the aggregate | S | Sonnet | 2, 4 | `tests/test_ci_workflow_coverage.py` | Yes |
| 13 | Validate `docs/helix/` instances in `validate-instance.sh` | R-6 unbacked | Loop over instances passes after fixes | M | Opus | 3, 5, 6, 7 | `tests/validate-instance.sh`, findings across `docs/helix/` | Yes, likely to grow |
| 14 | Acceptance sketches for R-8, R-9, R-14 in the PRD | UNDERSPECIFIED | Each sketch names an existing test | S | Opus | 5 | `prd.md`; generated | Yes |
| 15 | FEAT-014 static pieces: shared verifiers, expectations, `run-all.sh` | FEAT-014 VER, ENT | Verifiers pass on `fixtures/recipe-app/baseline` | M | Opus | Owner Q2 | `tests/workflows/**`, `justfile` | No |
| 16 | Documentor install pins track the current release | Stale pins | Pins match the latest tag; release script updates them | S | Sonnet | Owner Q4 | `catalog/ci/github-actions.yml`, `tools/documentor/README.md`, `docs/install/README.md`, maybe `scripts/release-version.py` | No |
| 17 | Resolve ADR-002 | DIVERGENT | ADR status and a link to CONTRACT-003 | S | Sonnet | Owner Q1 | ADR-002; generated | No |

## Risks

- Slices 3, 5, 6, 7, 10, 13 and 14 regenerate published pages; run them in
  sequence or rebase and regenerate after each merge.
- Slice 13 may surface many instance findings; split it by activity if so.
- The Pages fix can only be proved on main, because that workflow does not
  run on pull requests.

## Owner Questions

1. ADR-002 proposes a built-in tracker that CONTRACT-003 and the vision
   rule out. Mark it rejected and superseded by CONTRACT-003? Recommendation:
   yes.
2. FEAT-014 and TP-014 specify 10 to 18 LLM-driven workflow scenarios per
   runtime; three install prompts exist. Build them, or descope the specs to
   the install harness plus static verifiers (slice 15)? Recommendation:
   descope, build slice 15.
3. FEAT-010 AC1-5 call for four test-strategy templates that the catalog
   covers through story-test-plan and the verification and e2e concerns.
   Retire those criteria? Recommendation: retire them.
4. The documentor CI template pins an old tag and the Pages template uses a
   placeholder. Should both track the current release, set by the release
   script? Recommendation: yes, through `release-version.py`.
5. R-10 asks for a pinnable catalog version. Declare the plugin version to be
   the catalog version? Recommendation: yes, one sentence in the PRD.
6. R-11 makes a new-teammate review a release criterion. Add it to the
   deployment checklist as a manual item, or soften the requirement?
   Recommendation: manual checklist item.
7. `scripts/helix_align_check.py` is referenced by no mode. Wire it into
   `align` as an optional floor, or delete it? Recommendation: wire it in
   with a by-hand route in `without-scripts.md`; slice 4 tests it either way.
8. Eleven unmerged remote branches from October to December look
   superseded. Delete them? Recommendation: the owner reviews and deletes;
   this session does not.
9. ADR-020 stays proposed while docsync settles? Recommendation: yes.
