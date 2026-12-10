# Reference: Measure Activity

The measure activity verifies results against the governing plan's acceptance
criteria and records evidence alongside the plan. When tracking is explicitly
selected, use the governing work item's criteria and evidence store instead.
The work-item procedure below applies only to that selected tracking path. It runs as an embedded activity within every action
and is also available as a standalone command.

## What Measure Checks

Measure runs these verification steps in order:

### 1. Acceptance Criteria

**Verify, don't trust the self-report.** Re-run the gates; never accept a pass's
self-reported "complete" as evidence.

**Tolerate transient failures.** Retry a check that fails on a transient
condition (API overload, network, flaky external dependency). If it still cannot
complete, record `PARTIAL` with the reason, not `FAIL` or `PASS`.

For each acceptance criterion (from the governing plan or named artifact, or from
the work item when tracking is selected; ask when none can be identified):

- Determine the verification method (test command, file existence, code
  inspection, or manual check, which is flagged for a person).
- Run the verification.
- Record pass/fail with evidence (command output, file path, test name).

If the work item has a `spec-id`, check for an acceptance manifest (e.g.,
`TP-SD-010.acceptance.toml`) and verify against it. If acceptance scripts exist
(`scripts/check-acceptance-traceability.sh`,
`scripts/check-acceptance-coverage.sh`), run them.

### 2. Claims-vs-Reality Check

For each target and the artifacts it touched:

- For every claim of a test, coverage figure, or emitted metric/signal, verify
  the referent exists: the named test is in the suite and runs, a real
  measurement produced the figure, the metric is emitted.
- Classify an unbacked claim as `ASSERTED_UNBACKED`. This is distinct from
  `UNTESTED`, which is an honest gap.
- The floor is **zero**: any `ASSERTED_UNBACKED` claim is blocking and makes the
  status `FAIL`, whatever the acceptance count. Make the claim true or delete
  it; never relax the check (see `workflows/ratchets.md`).

### 3. Concern-Declared Quality Gates

Load active concerns per `workflows/references/concern-resolution.md`, filtered
by the work item's area labels. For each matched concern, run the quality gates
declared in its `practices.md` under `## Quality Gates`:

| Concern | Typical gates |
|---------|--------------|
| `rust-cargo` | `cargo clippy`, `cargo fmt --check`, `cargo deny check advisories` |
| `typescript-bun` | `biome check`, `bun test` |
| `python-uv` | `ruff check`, `ruff format --check`, `ty check` |
| `go-std` | `go vet`, `golangci-lint run`, `govulncheck` |
| `security-owasp` | Per-stack dependency audit command |

Scope gate runs to changed packages, not the full workspace. Use project
overrides from `docs/helix/01-frame/concerns.md` when they specify alternative
commands.

### 4. Ratchet Enforcement

If the project has adopted quality ratchets (see `workflows/ratchets.md`):

- Load ratchet floor fixtures.
- Run the enforcement command for each applicable ratchet.
- Record measured value vs. floor.
- If auto-bump is triggered, include the updated floor fixture in the results.

### 5. Concern Propagation Check

Verify that the work item's context digest includes all active concerns for its
area scope. If the digest is stale (concerns changed since assembly), flag it. Flag acceptance
criteria that name tools inconsistent with the declared concerns.

## Recording Results

Measurement results are recorded on the work item's notes as a structured
`<measure-results>` block:

```xml
<measure-results>
  <timestamp>2026-04-06T14:30:00Z</timestamp>
  <status>PASS|FAIL|PARTIAL</status>
  <acceptance>
    <criterion name="..." status="pass|fail" evidence="..."/>
  </acceptance>
  <gates>
    <gate concern="rust-cargo" command="cargo clippy" status="pass|fail"/>
  </gates>
  <ratchets>
    <ratchet name="coverage" floor="80" measured="83" status="pass"/>
  </ratchets>
</measure-results>
```

Write this block to the work item's notes through the runtime's work-item store; for
the concrete command see its install guide.

The `<measure-results>` block is machine-parseable. `helix report` reads it
when analyzing results.

## Standalone Usage

```bash
helix measure <work-item-id>  # measure a specific work item
helix measure <scope>         # measure all work items in scope
helix measure --rerun <id>    # re-run measurement (e.g., after a fix)
```

Standalone `helix measure` is useful for:

- Re-measuring after a fix without re-running the full action.
- Batch measurement across a scope (e.g., verifying all work items in an epic).
- CI/CD integration — run measurement as a gate.

## Embedded Usage

When measure runs as an embedded activity within an action, it follows the same
steps but uses the action's already-loaded context (concerns, principles,
ratchet fixtures) rather than re-loading from scratch.

The embedded measure activity is typically Activity N+1, immediately after the
action's main execution activities and before the report activity.

## Measure Status

Measure produces one of three statuses:

- `PASS`: All acceptance criteria satisfied, no unbacked claims, all gates
  passed, all ratchets within tolerance.
- `FAIL`: One or more acceptance criteria failed, a claim is unbacked, or a
  gate/ratchet failed.
- `PARTIAL`: Some criteria passed, some could not be verified (e.g., manual
  check required, external dependency unavailable).

## Output

```
MEASURE_STATUS: PASS|FAIL|PARTIAL
CRITERIA_TOTAL: N
CRITERIA_PASSED: N
CRITERIA_FAILED: N
GATES_RUN: N
GATES_PASSED: N
RATCHETS_CHECKED: N
RATCHETS_PASSED: N
```
