# UX coverage and runtime evidence

## Scope

For affected interactive UI work, apply `ux-interaction-patterns` and the
selected component owner, and add the optional UX Coverage section to the
story test plan. Check, polish, and handoff require that section for readiness.
A missing section on affected new UI work is an adoption gap. Legacy omission
stays structurally valid. Pure API or static-content stories need no invented
interactions. Apply the six categories to the affected scope, not every screen
or control in the product. For an exploratory journey walkthrough and heuristic
inspection of a running app (including AI journeys), see
[ux-walkthrough.md](ux-walkthrough.md).

## Coverage format

| Pattern | Disposition | AC IDs or Reason | Evidence |
|---|---|---|---|
| navigation | covered | US-001-AC1 | 2026-10-28 · `pnpm check:ui --route /imports` · CI artifact `ui-check`, kept 400 days |
| keyboard-overlays | covered | US-001-AC1 | 2026-10-28 · `pnpm check:a11y` · DDx execution record `20261028T141200-ab12cd34` |
| async-actions | not-applicable | No mutation or network action in this slice | none |
| forms | not-applicable | No form in this slice | none |
| data-states | not-applicable | Static content only | none |
| destructive-actions | not-applicable | No destructive operation | none |

Use exactly one row for each category and one UX Coverage section. A covered
row names one or more stable `US-<n>-AC<m>` IDs, comma-separated and unique.
The test that exercises each ID cites it with `@covers`. The story states the
criterion. This section does not restate it and does not carry a per-criterion
test matrix. A not-applicable row explains the absent pattern in this bounded
slice. A category may name multiple acceptance criteria.

The Evidence column is optional, and tables without it stay valid. It cites
the presentation or accessibility check run behind a row, so the run can be
found again:

- a report committed to the repo: its path;
- a run whose output is not committed: the run date, the exact command, and
  where the report is kept (a CI artifact, a DDx execution record, a shared
  store).

Either way the report must stay open to reviewers for the project's review
retention period, as the [verification contract](../concerns/verification/practices.md)
asks of run references. A local or gitignored folder alone is not a citation:
copy the report to a durable location before citing it. `none` is right for a
not-applicable row and for a covered row whose proof is the cited tests alone.

The instance validator checks row completeness and well-formed AC IDs. It does
not establish that a referenced test exists, uses `@covers`, ran, or verifies
the behavior. Semantic review must assess the assertion and each exclusion. A
present but incomplete section blocks structural validation. Legacy absence
passes structure and cannot establish readiness for affected new UX work.

At planning and readiness, resolve every covered ID to a criterion in the
governing story or a referenced journey story. Find the named test and command
for that ID in Executable Proof. An unresolved ID or missing check blocks
readiness. Review component ownership, unresolved gaps, and planned evidence
capture. Planned checks can be new.

At completion, follow the verification contract for each cited test and its
observed results.

## Runtime proof and exceptions

Review verifies the test source, the `@covers` citation, and the assertion.
Build drives the affected flow and failure branches through the appropriate
real-surface harness. Link results from the story test plan's Executable Proof
under the [verification contract](../concerns/verification/practices.md).
For navigation assert semantic current location and check a visible bound cue;
for modals test focus entry/containment/return; for async actions test pending,
duplicate guard and failure recovery. Non-modal and native navigation behavior
follow their actual patterns. No screenshot-only semantic proof.

With packaged-design-system, review package availability, compatibility,
installed-version documentation, token references, and component ownership.
Plan applicable presentation and accessibility checks. At completion record
installed versions, actual commands and exits, supported routes and themes,
and report paths. Use supplied package tools where applicable; if
none exist, define project checks. Never assume a specific audit executable,
report format or a second appearance. These checks do not replace behavioral
flows. Reviewed exceptions identify scope, owner, rationale, alternative observed
evidence and review/removal trigger; no silent suppression. Package-owned
findings go to its owner. Catalog validation is not a consumer integration run;
never claim the latter from the former.
