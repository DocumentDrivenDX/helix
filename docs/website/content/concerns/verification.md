---
title: "Verification"
slug: verification
generated: true
aliases:
  - /reference/glossary/concerns/verification
---

**Category:** Quality Attributes · **Areas:** all

## Description

## Category
quality-attribute

## Areas
all

## Boundary

The **evidence gate**, not a second test strategy.
- **`testing`**: test strategy/discipline (layers, stubs over mocks, fakers over fixtures, always-pass/trace-to-AC).
- **`e2e-framework`** (slot, default `e2e-playwright`): E2E tooling (runner, config, video/trace, run-core-flow gate).
- **`verification`**: requires observed evidence for the scoped outcome at `testing`'s chosen layer — changed runtime boundaries need real-path proof; internal changes may be satisfied by existing unit/regression tests. Adds no extra layer or tool mandate.

## Components

- **Adversarial re-review** against ACs and integration risks (never confirmatory "LGTM").
- **Runtime-boundary exercise** for changed flows/integrations (unchanged boundaries need no new campaign).
- **Requirement-linked results**: existing AC/test mappings link to observed run reports (supplemental notes for proof gaps only).
- **Verify-don't-trust**: never assert an unobserved result.

## Constraints

- **Observed evidence before done**: record `practices.md` evidence (command + exit status, target URL/env, tested revision, affected flows and material failure branches) linked from existing reports/acceptance records. Citing a test ≠ observing it pass. Catches locally-correct/globally-wrong defects without forcing every layer per AC or new matrices for mechanical changes.
- **Downstream consumer proof**: changes affecting a named consumer in another repo require observed evidence that the consumer pulled the change and ran the integration — local gate-green is insufficient.
- **Verify, don't trust** (extends `testing`'s always-pass and the **measure reference**'s M4 rule to completion claims): every "complete", "200 OK", "tests pass", or coverage claim requires a watched run. Treat self-reported/autonomous "done" as a hypothesis (passes can die mid-run).
- **Adversarial re-review**: hunt unhandled errors, untouched seams, and skirted ACs against governing ACs and integration risks — not author intent.
- **Recorded exceptions only**: internal refinements covered by unit/regression checks need no exception. For an infeasible boundary exercise, record reason + substitute proof in the existing acceptance record:
  - *Library / docs-only / non-buildable*: existing-layer evidence (tests green with command + exit status, or docs build/link-check); no full-stack E2E.
  - *Infeasible full-stack E2E* (unemulatable external service/hardware): specific reason + strongest observable proof (boundary-stub integration, recorded manual run); unrecorded "E2E is hard" is rejected.
  - Exceptions relax *which* evidence is required, never verify-don't-trust.

## Drift Signals (anti-patterns to reject in review)

- Changed runtime boundary verified by unit tests only; integration passing only in isolation
- Status code, flow outcome, or metric reported with no observed run
- Confirmatory self-review checking author intent instead of ACs + integration risks
- "E2E infeasible" with no recorded reason
- Agent/network surface (MCP server, OAuth/SSO login, remote endpoint) declared done on unit tests without a real client completing handshake/login against the real address (connection, token exchange, certs, localhost-vs-real-host)
- Affected downstream integration declared done on local gate-green without consumer pull + run

## When to use

Every **buildable** product regardless of stack/domain; auto-selected at high autonomy (`workflows/references/concern-resolution.md`). Composes with `testing` and `e2e-framework`. Libraries, docs-only repos, and unemulatable dependencies apply recorded exceptions instead of full-stack E2E.

## Artifact Impact

Apply in existing artifacts/acceptance records (no new process doc):
- STORY_TEST_PLAN: AC/test mapping links to observed run results; Notes/Executable Proof link supplemental notes for proof gaps only (other requirement types use existing acceptance records)
- TEST_PLAN: layer allocation only
- IMPLEMENTATION_PLAN: scoped validation commands, run-result references, reviewed exceptions (no shared evidence file or duplicate mapping)

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

Apply the evidence gate defined in `concern.md`.

## Plan the proof

Before Build, use `workflows/concerns/testing/practices.md` to scope proof to
the governing requirements, claimed capability and failure risk. Identify the
changed core flows, integration seams and observable outcomes. Use the layer
that detects each material failure; an internal rule may need unit coverage,
while a changed runtime boundary needs its real client and applicable
rejection/failure proof. Plan affected downstream-consumer checks and any
substitute proof. Keep a required running system reachable with its start command
and seed data. Planned proof is not a passing run.

## Acceptance coverage

Plan an exercising test for each in-scope criterion. At completion, a criterion
without an exercising test is `UNTESTED` unless a reviewed manual or
non-automatable exception supplies evidence. Every covering test cites the
criterion with `@covers US-<n>-AC<m>`. Add the missing citation to a passing,
exercising test classified as `UNCITED_COVERAGE`. A citation without a matching
assertion is `ASSERTED_UNBACKED`.

Source comments follow the short rule and allowlist in `workflows/principles.md`
§Make Intent Explicit: comment lines stay under 1.0% of SLOC; keep only
URL-backed quirks, `// SAFETY:`, durable `@covers US-<n>-AC<m>` and non-obvious
`ADR-`/`CONTRACT-`/`TD-` anchors, minimal public-boundary API docs, legal/build
directives, and reasoned suppressions with proven evidence (fix code or types
first). Durable anchors only: move tracker/bead IDs, slices, waves, batches,
milestones, review rounds, "Finding N", PR/item numbers and change history to
the commit or tracker. Ban narration, workaround or "do not remove" prose,
rationale prose, dividers, commented-out code or tests, unlinked TODO/FIXME/HACK
and signature-echo docstrings.

## Completion contract

Use test-source `@covers` citations and observed run reports. Other requirement
types use their existing acceptance records and stable IDs; do not create a
second per-criterion matrix. Reuse tests that already supply the required proof; one test can cover
multiple criteria. Adding another layer or matrix requires a distinct unresolved
risk or claim. Simplifying a mechanism can remove the need for its private-detail
tests while retaining proof of the governing outcomes. Test names follow
`workflows/concerns/testing/practices.md`.

Before claiming completion, make an adversarial review pass against the
governing criteria and integration risks, and apply the Closing Question in
`workflows/modes/review.md`. Check:

- Each cited test exists, cites its criterion, asserts its actual outcome and
  ran successfully at the required layer. Names, citations and a green aggregate
  exit do not prove a skipped, deselected or unreported test ran.
- Changed core flows and integration boundaries ran on the running system via
  the appropriate harness in `workflows/concerns/testing/practices.md`, including
  each applicable material guard/negative branch. Internal rules, refactors and
  mechanical updates may use sufficient regression, unit or compile checks.
  Do not duplicate every criterion at runtime or invent a rejection branch.
  Missing required proof leaves the affected claim `UNTESTED`.
- When the change affects a named downstream integration, that consumer pulled
  the change and exercised its integration.
  An external/client-facing boundary needs its real client handshake/login on
  the real address; a localhost stub cannot prove that boundary works.
- The build honors selected concerns and slots. An affected UI core flow ran green using
  browser E2E for client-rendered UI or HTTP+HTML assertions against the live
  server for server-rendered UI. Both are valid. Where page navigation exists,
  assert a visible active cue and `aria-current="page"` on at least one route;
  otherwise record a concrete scoped exclusion. See `workflows/references/ux-evidence.md`.
- Every claimed result came from an actual run observed to finish, never asserted
  from memory or another agent's completion claim. Investigate non-zero exits;
  distinguish transient failures from genuine defects before recording outcomes.

Changing a selected stack requires updating `concerns.md`, stating the reason
against an acceptance constraint, updating the verification plan and running the
substitute proof. A silent abandonment of a selected slot is a defect.

## Run references

Reuse normal CI/test/runtime reports and their metadata for the tested revision,
exact command and exit status, environment/data state (URL/port and seed inputs
where applicable), executed tests and outcomes. For a dirty checkout, identify
the tested diff and its base commit. Link the run from the story test plan's
Executable Proof or the acceptance or closeout record; keep metadata in its report.

An older run verifies a newer revision only when review establishes unchanged
relevant code, tests and environment. Otherwise rerun. Missing, failing, skipped
or stale results leave the claim unverified. Accepted references must remain
accessible for the project's review/audit retention period: retain needed reports
in an existing durable location before ephemeral CI artifacts expire. Missing or
expired results are unknown until recovered or rerun. Keep safe reproduction
references, without credentials, tokens or sensitive seed data.

Automated real-surface tests can supply all required proof. When normal reports
capture it, no supplemental record is needed. A real-client integration report
also suffices for external or downstream observations it captures.

## Supplemental observations and exceptions

Add a concise linked observation only when normal reporting cannot capture the
required proof, such as a manual interaction, hardware observation, external
handshake, downstream exercise or reviewed exception. Use existing Notes/
Executable Proof, a review/acceptance record or a per-change evidence README
beside its assets. A separate per-change record is optional. Identify the
criterion/change, tested revision/diff, command or manual procedure, environment,
observed outcome and supporting artifacts.

For library / docs-only / non-buildable work, use the applicable library suite or
docs build/link-check; there is no running stack to invent. Selecting sufficient
proof for internal or mechanical work is ordinary scoping, not an exception that
needs a record. If required full-stack E2E is
genuinely infeasible or a branch is not applicable/automatable, record scope,
owner, rationale, reviewer/decision, strongest observable evidence available and
review/removal trigger. Substitute proof may be a boundary-stub integration or
manual run, but it too must be observed. An unrecorded "E2E is hard" is not an
exception.

HELIX requires no `verification-evidence.md`, replacement directory, index or
new evidence artifact. Preserve existing evidence and links as history; stop
mandatory appends. Migrate old sections only deliberately, repairing inbound
links. File existence proves no outcome: the runtime or
adopting project runs checks and reviewers assess their meaning.

## UX and package proof

For affected interactive UI work, apply `workflows/references/ux-evidence.md`.
