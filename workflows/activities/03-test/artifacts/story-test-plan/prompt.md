# Story Test Plan Generation Prompt

Scope: one story's setup, commands, fixtures, and build handoff. The test cites each criterion with `@covers`.

Related:
- [Test Plan](../test-plan/prompt.md) — project-wide strategy this STP inherits
- [Test Suites](../test-suites/prompt.md) — where these story tests live under `tests/`
- [Test Procedures](../test-procedures/prompt.md) — how tests get written and run

## Reference Anchors

Use these local resource summaries as grounding:

- `docs/resources/cucumber-executable-specifications.md` grounds acceptance
  criteria as observable executable examples.
- `docs/resources/google-test-sizes.md` grounds story test levels by scope,
  dependency, and execution cost.

## Storage Location

`docs/helix/03-test/test-plans/STP-{id}-{name}.md`

## What to Include

- the governing `[[US-XXX-*]]` and `[[TD-XXX-*]]` references
- a tight scope statement plus explicit out-of-scope boundaries
- named tests, commands, and report locations in Executable Proof. Cite the
  governing criterion IDs beside the planned UX checks. Apply
  [testing practices](../../../../concerns/testing/practices.md) and the
  [verification contract](../../../../concerns/verification/practices.md).
- setup, fixtures, seed data, mocks, and environment assumptions
- edge cases and error scenarios that the story must prove before build begins
- build handoff notes that help implementation sequence the work

## Minimum Quality Bar

- Stay story-scoped. Do not drift into feature-wide strategy or generic testing doctrine.
- Name runnable evidence, not just test categories.
- Name runnable commands and files. Do not restate the acceptance criteria.
- If an acceptance criterion is not being covered now, say why explicitly in the scope.

## Boundary Test

| If you are writing... | Put it in... |
|---|---|
| Project-wide test levels, coverage, and CI gates | Test Plan |
| One story's concrete tests, fixtures, commands, and setup | Story Test Plan |
| Product behavior or acceptance criteria | User Story / Feature Specification |
| Implementation file changes | Technical Design / Implementation Plan |

Use template at `workflows/activities/03-test/artifacts/story-test-plan/template.md`.

## Diagnostic Proof

Realize applicable `o11y-otel` obligations using the Diagnostic Proof template
section and adopting-project pilot in `workflows/references/agent-diagnostics.md`.
Name exact receiver/failure/correlation/privacy/retrieval tests and assertions;
record untested limits explicitly. Project strategy belongs in the Test Plan.
Story commands and setup remain here. Do not substitute a schema parse or a mock
exporter for actual OTLP receiver evidence on the real instrumentation path.

## Journey Scenarios

Optional. When a user flow or journey map spans this story, add one row per
journey that passes through it: the journey's name, its path as the user
flow's named transitions, the AC IDs it proves (they may belong to neighboring
stories), and the end-to-end test and command that walk it. The test cites
each criterion with `@covers`.

## UX Coverage

For affected interactive UI work, use the template's UX Coverage section and
apply `workflows/references/ux-evidence.md`.
