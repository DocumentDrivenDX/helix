---
title: "Story Test Plan"
linkTitle: "Story Test Plan"
slug: story-test-plan
activity: "Test"
artifactRole: "core"
weight: 11
generated: true
---

## Purpose

The story test plan names the setup, commands, and handoff for one story
before implementation starts. The test cites each acceptance criterion with
`@covers`. This plan does not restate the criterion.

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: example.story-test-plan.depositmatch.upload-csv
  authoring:
    home: repo
  depends_on:
    - example.user-story.depositmatch.upload-csv
    - example.technical-design.depositmatch.upload-csv
    - example.test-plan.depositmatch
---

# Story Test Plan: STP-001-upload-csv-files

## Story Reference

**User Story**: [[US-001-upload-csv-files]]
**Technical Design**: [[TD-001-upload-csv-files]]
**Related Solution Design**: [[SD-001-csv-import-column-mapping]]
**Project Test Plan**: [[test-plan]]

## Scope and Objective

**Goal**: Prove that a reviewer can upload one bank CSV and one invoice CSV for
a selected client, create a draft import session, reject invalid file types, and
record source file metadata.
**Blocking Gate**: `pnpm test -- importSessions && pnpm test:e2e -- upload-csv`

**In Scope**

- API-001 success response for a valid two-file upload.
- Problem-details error for non-CSV file upload.
- Draft import-session and import-file metadata persistence.
- React upload flow routing to mapping review after success.

**Out of Scope**

- Column mapping.
- Row-level validation.
- Import confirmation.
- Match suggestion generation.
- Cleanup of abandoned draft sessions.

## Executable Proof

These are planned commands, not observed passing results. At completion, link
normal reports here per the [verification contract](../../../../concerns/verification/practices.md).
Link supplemental manual file-picker observations only if normal reports cannot
capture them. Test source cites the stable criterion, for example
`// @covers US-001-AC2` on `rejects_non_csv_bank_file`.

### Primary Commands

```bash
pnpm test -- importSessions
pnpm test -- importUploadService
pnpm test -- ImportSessionUpload
pnpm test:e2e -- upload-csv
```

### Planned Test Files

- `apps/api/test/routes/importSessions.test.ts`
- `apps/api/test/services/importUploadService.test.ts`
- `apps/web/src/features/import/ImportSessionUpload.test.tsx`
- `apps/web/e2e/upload-csv.spec.ts`

### Coverage Focus

- P0: valid two-file upload, non-CSV rejection, metadata persistence, no raw
  financial row logging.
- P1: UI advisory validation for missing second file.

## Data and Setup

| Need | Required For | Source / Strategy |
|------|--------------|-------------------|
| Authenticated Maya user | API, UI, E2E | Test user factory with Acme Dental access |
| Acme Dental client | API, UI, E2E | Client factory seeded before each test |
| Valid bank CSV | Happy path | `fixtures/acme-bank-2026-05-08.csv` |
| Valid invoice CSV | Happy path | `fixtures/acme-invoices-2026-05-08.csv` |
| Invalid PDF | Error path | `fixtures/statement.pdf` |
| S3-compatible fake | Integration | Test storage adapter with failure injection |
| Log capture | Security assertion | Test logger sink scanned for raw CSV values |

## Edge Cases and Failure Modes

- Non-CSV bank file returns 415 and does not create a committed import session.
- Missing invoice file keeps the UI in draft state and does not call mapping
  review.
- Storage failure returns 503 and does not commit session metadata.
- Uploaded filenames are stored without local path components.

## Build Handoff

**Implementation Order**

1. Create API contract tests for success, missing file, non-CSV, and storage
   failure responses.
2. Create repository/service integration tests for draft-session and file
   metadata persistence.
3. Create UI component tests for successful routing and problem-details errors.
4. Create the Playwright upload flow after API/UI tests are green; drive both
   successful upload and non-CSV rejection against the running app.

**Constraints**

- API-001 is normative.
- Raw CSV row values must not appear in application logs.
- S3 storage failure must not leave partial database state.

**Done When**

- [ ] Every in-scope acceptance criterion has passing evidence.
- [ ] Named commands and test files exist and run.
- [ ] Out-of-scope mapping and row-validation coverage remains deferred to
  later story test plans.
- [ ] The story can fail red before implementation and pass green after
  implementation.

## Diagnostic Proof

For the diagnostic adoption slice, create a governing story and Contract before
claiming its tests are ready. Plan a real OTel receiver test of the upload logger
and matching span, plus untraced outcomes and concurrent attempt isolation.
Inject private CSV sentinels into messages and subprocess output and verify no
sink captures them. Test exporter outage and bounded retrieval/rotation. These
are follow-up proof obligations, not executed tests for this upload example.
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Test</strong></a> — Define how we know it works. Plans, suites, and procedures that bind specs to implementation.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/03-test/test-plans/STP-{id}-{name}.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/test/test-suites/">Test Suites</a><br><a href="../../../artifact-types/build/implementation-plan/">Implementation Plan</a></td></tr>
<tr><th>Referenced by</th><td><a href="../../../artifact-types/design/technical-design/">Technical Design</a><br><a href="../../../artifact-types/build/implementation-plan/">Implementation Plan</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Story Test Plan Generation Prompt&#10;&#10;Scope: one story&#x27;s setup, commands, fixtures, and build handoff. The test cites each criterion with `@covers`.&#10;&#10;Related:&#10;- [Test Plan](../test-plan/prompt.md) — project-wide strategy this STP inherits&#10;- [Test Suites](../test-suites/prompt.md) — where these story tests live under `tests/`&#10;- [Test Procedures](../test-procedures/prompt.md) — how tests get written and run&#10;&#10;## Reference Anchors&#10;&#10;Use these local resource summaries as grounding:&#10;&#10;- `docs/resources/cucumber-executable-specifications.md` grounds acceptance&#10;  criteria as observable executable examples.&#10;- `docs/resources/google-test-sizes.md` grounds story test levels by scope,&#10;  dependency, and execution cost.&#10;&#10;## Storage Location&#10;&#10;`docs/helix/03-test/test-plans/STP-{id}-{name}.md`&#10;&#10;## What to Include&#10;&#10;- the governing `[[US-XXX-*]]` and `[[TD-XXX-*]]` references&#10;- a tight scope statement plus explicit out-of-scope boundaries&#10;- the commands, test files, and fixtures that prove the story. Each test cites&#10;  its criterion with `@covers US-&lt;n&gt;-AC&lt;m&gt;` in the test body, name, or doc&#10;  comment. The story states the criterion; this plan does not copy it. A test&#10;  that exercises a criterion and does not cite it is `UNCITED_COVERAGE`. A&#10;  named test with no relevant assertion leaves the criterion `UNTESTED`&#10;- behavior-and-condition names per [testing practices](../../../../concerns/testing/practices.md)&#10;- planned report locations in Executable Proof; apply the&#10;  [verification contract](../../../../concerns/verification/practices.md) at completion&#10;- executable proof details: test file paths, commands, or named test cases&#10;- setup, fixtures, seed data, mocks, and environment assumptions&#10;- edge cases and error scenarios that the story must prove before build begins&#10;- build handoff notes that help implementation sequence the work&#10;&#10;## Minimum Quality Bar&#10;&#10;- Stay story-scoped. Do not drift into feature-wide strategy or generic testing doctrine.&#10;- Name runnable evidence, not just test categories.&#10;- Name runnable commands and files. Do not restate the acceptance criteria.&#10;- If an acceptance criterion is not being covered now, say why explicitly in the scope.&#10;&#10;## Boundary Test&#10;&#10;| If you are writing... | Put it in... |&#10;|---|---|&#10;| Project-wide test levels, coverage, and CI gates | Test Plan |&#10;| One story&#x27;s concrete tests, fixtures, commands, and setup | Story Test Plan |&#10;| Product behavior or acceptance criteria | User Story / Feature Specification |&#10;| Implementation file changes | Technical Design / Implementation Plan |&#10;&#10;Use template at `workflows/activities/03-test/artifacts/story-test-plan/template.md`.&#10;&#10;## Diagnostic Proof&#10;&#10;Realize applicable `o11y-otel` obligations using the Diagnostic Proof template&#10;section and adopting-project pilot in `workflows/references/agent-diagnostics.md`.&#10;Name exact receiver/failure/correlation/privacy/retrieval tests and assertions;&#10;record untested limits explicitly. Project strategy belongs in the Test Plan.&#10;Story commands and setup remain here. Do not substitute a schema parse or a mock&#10;exporter for actual OTLP receiver evidence on the real instrumentation path.&#10;&#10;## Journey Scenarios&#10;&#10;Optional. When a user flow or journey map spans this story, add one row per&#10;journey that passes through it: the journey&#x27;s name, its path as the user&#10;flow&#x27;s named transitions, the AC IDs it proves (they may belong to neighboring&#10;stories), and the end-to-end test and command that walk it. The test cites&#10;each criterion with `@covers`.&#10;&#10;## UX Coverage&#10;&#10;For affected interactive UI work, apply ux-interaction-patterns and&#10;workflows/references/ux-evidence.md. This section is optional for legacy&#10;structural validity; current affected UI handoff requires adoption. Each&#10;covered row names the stable AC IDs. The test cites them with `@covers`.&#10;Mark absent patterns not-applicable with concrete reasons.&#10;&#10;| Pattern | Disposition | AC IDs or Reason | Evidence |&#10;|---|---|---|---|&#10;| navigation | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| keyboard-overlays | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| async-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| forms | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| data-states | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| destructive-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;&#10;The Evidence column is optional. It cites the presentation or accessibility&#10;check run behind a row: a committed report by its path, or, for a run whose&#10;output is not committed, the run date, command and where the report is kept.&#10;&#10;Structure checks only declared coverage integrity. Verify real test source and&#10;observed outcomes before completion; SDK lint/audit is separate evidence.</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: STP-XXX&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Story Test Plan: STP-XXX-[story-name]&#10;&#10;## Story Reference&#10;&#10;**User Story**: [[US-XXX-[story-name]]]&#10;**Technical Design**: [[TD-XXX-[story-name]]]&#10;**Related Solution Design**: [[SD-XXX-[feature-name]]] or N/A&#10;**Project Test Plan**: [[test-plan]]&#10;&#10;## Scope and Objective&#10;&#10;**Goal**: [What this story must prove before build starts]&#10;**Blocking Gate**: [Command or suite that must pass for this story]&#10;&#10;**In Scope**&#10;- [Bounded behavior this TP governs]&#10;&#10;**Out of Scope**&#10;- [Adjacent behavior intentionally left to another TP, feature, or future slice]&#10;&#10;## Executable Proof&#10;&#10;The test cites each criterion with `@covers US-&lt;n&gt;-AC&lt;m&gt;` in the test body, name, or doc comment. The story states the criterion. This plan names commands, setup, and the handoff. It does not restate the criterion.&#10;&#10;Link completion results here under the&#10;[verification contract](../../../../concerns/verification/practices.md).&#10;No new table, column or evidence file is mandatory; passing results are required&#10;only for completion claims. At planning time, name commands and report locations.&#10;&#10;### Primary Commands&#10;&#10;```bash&#10;[command that proves this TP]&#10;```&#10;&#10;### Planned Test Files&#10;&#10;- `tests/...`&#10;- `tests/...`&#10;&#10;### Coverage Focus&#10;&#10;- P0: [Must-pass behavior]&#10;- P1: [Important secondary behavior]&#10;&#10;## Data and Setup&#10;&#10;| Need | Required For | Source / Strategy |&#10;|------|--------------|-------------------|&#10;| [Fixture / seed / mock / env var] | [Tests] | [Where it comes from] |&#10;&#10;## Edge Cases and Failure Modes&#10;&#10;- [Boundary value or empty-state handling]&#10;- [Validation failure or invalid input]&#10;- [Dependency failure, timeout, or permission edge]&#10;&#10;## Build Handoff&#10;&#10;**Implementation Order**&#10;1. [First coherent implementation slice and the existing or new proof it uses]&#10;2. [What follows once the core path passes]&#10;&#10;**Constraints**&#10;- [Constraint inherited from requirements, design, concern, or contract]&#10;&#10;**Done When**&#10;- [ ] Every in-scope acceptance criterion has passing evidence&#10;- [ ] Named commands or test files exist and run&#10;- [ ] Out-of-scope coverage remains explicitly deferred rather than silently skipped&#10;- [ ] Tests detect meaningful failures and supply observed proof of required behavior&#10;&#10;## Diagnostic Proof (when applicable)&#10;&#10;For selected `o11y-otel` practices, map relevant story criteria to tests of the&#10;real logger/capture path through an OTel receiver, correlation with a matching&#10;span and outside spans, duplicate ingestion, pre-sink privacy, bounded outage&#10;and shutdown behavior, and retrieval during concurrency/rotation. Allocate&#10;project-level strategy in the project Test Plan; put exact tests/commands here.&#10;For a diagnostic pilot, name fixture ground truth, agent evidence/accuracy and&#10;time/call/context measurements plus project-owned overhead budgets. Never claim&#10;an OTel integration works from JSONL parsing alone.&#10;&#10;## Journey Scenarios&#10;&#10;Optional. When a user flow or journey map spans this story, map each journey&#10;that passes through it to one end-to-end test. Path is the user flow&#x27;s named&#10;transitions; the ACs may belong to neighboring stories. Rows are named by&#10;journey.&#10;&#10;| Journey | Path | AC IDs | Test | File or Command |&#10;|---|---|---|---|---|&#10;| [journey name] | [UF-XXX: Action → Action → view] | [US-XXX-AC1, US-YYY-AC2] | `[test_name]` | `tests/e2e/...` |&#10;&#10;## UX Coverage&#10;&#10;For affected interactive UI work, apply ux-interaction-patterns and&#10;workflows/references/ux-evidence.md. This section is optional for legacy&#10;structural validity; current affected UI handoff requires adoption. Each&#10;covered row names the stable AC IDs. The test cites them with `@covers`.&#10;Mark absent patterns not-applicable with concrete reasons.&#10;&#10;| Pattern | Disposition | AC IDs or Reason | Evidence |&#10;|---|---|---|---|&#10;| navigation | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| keyboard-overlays | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| async-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| forms | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| data-states | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;| destructive-actions | covered / not-applicable | [stable AC IDs or exclusion reason] | [check run, or none] |&#10;&#10;The Evidence column is optional. It cites the presentation or accessibility&#10;check run behind a row: a committed report by its path, or, for a run whose&#10;output is not committed, the run date, command and where the report is kept.&#10;&#10;Structure checks only declared coverage integrity. Verify real test source and&#10;observed outcomes before completion; SDK lint/audit is separate evidence.</code></pre></details></td></tr>
</tbody>
</table>
