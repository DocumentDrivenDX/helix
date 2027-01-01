---
ddx:
  id: helix.workflow.ratchets
  authoring:
    home: repo
  depends_on:
    - helix.workflow
    - helix.workflow.principles
  review:
    self_hash: 9cafde017be3c506e7014f701e0f6bd9e2ea52c91f729a02b37868a370638541
    deps:
      helix.workflow: 24bc127a783c568be4813f8a7665c82abc04056dd94718eda32a51fa9191b543
      helix.workflow.principles: 2a9c7544929c1d7cf2707b447723a5d17261cd52ca1a6dfabcb3b22f9ae6b0f4
    reviewed_at: "2026-06-14T03:20:37Z"
---
# Quality Ratchets

A ratchet is a quality metric that is only allowed to improve. Once a project
reaches a measured level of quality, the floor is committed to version control
and future changes that regress below that floor are blocked until the
regression is fixed or the floor is explicitly lowered with documented
justification.

Ratchets operationalize three existing HELIX commitments:

- **Continuous validation**: tests are checked for coverage and quality. A
  coverage ratchet makes that check quantitative and persistent. The floor
  lives in the adopting project's ratchet fixture.
- **Coverage and performance**: when a project adopts these ratchets, the floor
  fixture is the target. `workflows/activities/04-build/GATE.yaml` asks the
  reviewer to verify project-adopted coverage targets and performance
  requirements where they apply to the scoped work.
- **Feedback**: ratchet trends are inputs to the next iteration
  (`workflows/modes/iterate.md`).

## Scope Boundary

This document defines the ratchet *pattern* — what it is, how it works, and
where it connects to HELIX activities and actions. It does not ship enforcement
scripts or fixture files. Those belong in the adopting project because the
measurement tools, languages, and thresholds are project-specific.

HELIX defines the contract shape. Adopting projects wire in their own
measurement commands.

## The Ratchet Pattern

Every ratchet has five components:

1. **Metric** — a quantitative measurement produced by a repeatable command
   (e.g., line coverage percentage, acceptance satisfaction ratio, I/O
   efficiency)
2. **Floor** — the committed minimum acceptable value, stored in a versioned
   fixture file in the project repository
3. **Tolerance** — a band below the floor that absorbs measurement noise
   without triggering a failure (e.g., 1% for coverage, 5% for performance)
4. **Auto-bump** — when the measured value exceeds the floor by a defined
   margin, the floor is automatically raised and committed
5. **Override protocol** — an explicit, auditable process for intentionally
   lowering the floor when a regression is justified

### Invariants

- The floor file is committed to version control. It is not ephemeral.
- The floor only increases unless the override protocol is followed.
- The override protocol requires an issue that documents the justification,
  the new floor, and the acceptance criteria for restoring the previous
  level.
- Measurement commands must be deterministic and reproducible. Flaky metrics
  make ratchets harmful.
- A check that cannot fail is not a check: prove each ratchet fails on a
  synthetic regression before trusting a green run.

### Enforcement Interface

An adopting project provides an enforcement script (or equivalent) that:

- **Inputs**: path to the floor fixture file
- **Outputs**: exit code 0 (pass) or non-zero (fail), plus a machine-readable
  summary (measured value, floor, pass/fail, delta)
- **Side effects**: when the measured value exceeds the auto-bump threshold,
  the script updates the floor fixture file in the worktree (the caller
  decides whether to stage and commit)

HELIX action prompts reference this interface. The adopting project is
responsible for the implementation.

### Floor Fixture File

The format of the floor fixture file is project-specific. Use whatever format
your toolchain naturally emits and consumes — JSON for tool-generated
measurement data, TOML for policy artifacts that humans review and maintain,
YAML if that matches your project conventions.

At minimum, the fixture must contain:

- a version field for schema evolution
- the current floor value(s)
- the tolerance
- a timestamp or commit reference for the last update

The fixture may optionally include a `metric` field referencing a shared metric
definition at `docs/helix/06-iterate/metrics/<name>.yaml`. When present, the
metric definition provides the measurement command, output pattern, and
tolerance — the floor fixture only needs to record the floor value and update
history. See `workflows/templates/metric-definition.yaml` for the schema.

## Three Ratchet Types

HELIX recognizes three ratchet types. A project may adopt any combination.

### Acceptance Criteria Ratchet

**What it measures**: the ratio of acceptance criteria classified as SATISFIED
to total active criteria, as determined by the `align` mode's acceptance
evidence check.

**How it connects to HELIX**: `align` classifies each
criterion as SATISFIED, TESTED_NOT_PASSING, UNTESTED, or UNIMPLEMENTED. The
ratchet makes that classification persistent — a committed floor prevents the
satisfaction count from silently decreasing between alignment reviews.

**Granularity**: per-criterion tracking is preferred over aggregate percentages.
The floor fixture should record individual criterion states so that a
regression can be traced to a specific criterion, not just observed as a
percentage drop.

**State transitions**: criteria move through a `planned` to `active` lifecycle.
A `planned` criterion is design intent that does not yet require test coverage.
An `active` criterion must have at least one test that exercises it. The
transition from `planned` to `active` happens when implementation ships with
passing tests. Active criteria cannot revert to `planned` without the override
protocol.

**Ownership**: store measured criterion states in runtime test fixtures. Test
plans state the intended verification strategy; do not duplicate the fixture
status in those plans. Update a plan only when its intended requirements change.

**Phantom-claim sub-ratchet (claims-vs-reality, floor = 0)**: the `align` mode and the measure reference classify a
criterion as `ASSERTED_UNBACKED` when an artifact claims a test, coverage figure, or emitted metric
that does not actually exist. This is a traceability-*honesty* defect that template-conformance checks
do not catch — an artifact can be perfectly well-formed and still assert tests that were never written.
The phantom-claim count is a ratchet with a permanent floor of **zero**: any `ASSERTED_UNBACKED`
criterion is a blocking regression, resolved only by making the claim true or deleting it (never by
relaxing the check). Adopting projects enforce it in the same gate as the acceptance-criteria ratchet
(Build Step 7, Check Step 2, `align`). Rationale: external adversarial review
repeatedly surfaced "the docs claim tests that don't exist"; folding that class back in as a zero-floor
ratchet makes HELIX catch it internally instead of relying on an outside reviewer.

**Incompleteness-marker sub-ratchet (hollow-completeness, floor = 0)**: the `scope-discipline` concern
refuses a satisfied-claimed acceptance criterion whose code path still contains an incompleteness marker —
the mechanically-detectable set the 04-build `GATE.yaml` stub check greps for (`unimplemented!()`,
`todo!()`, `panic!("not implemented")`, `NotImplementedError` / `raise NotImplemented`,
`throw new Error("not implemented")`), plus the manual-review forms the grep cannot see (an empty
placeholder body, a "facade" wrapper with nothing behind it). This is the *under-delivery* twin of the phantom claim: the phantom claim asserts a
test that does not exist; the incompleteness marker asserts done over code that does not run. The count
of incompleteness markers on AC-exercised production paths is a ratchet with a permanent floor of
**zero**: any such marker is a blocking regression, resolved by finishing the implementation or by
recording an explicit phased-placeholder exception that no satisfied criterion depends on (per the
`scope-discipline` concern) — never by relaxing the check. Adopting projects enforce it in the same
gate as the acceptance-criteria and phantom-claim ratchets (Build Step 7 / the 04-build `GATE.yaml`
stub check, Check Step 2, `align`). Rationale: harvested operator sessions showed
agents repeatedly shipping stubbed or "facade" paths under a done claim, which the operator then had to
catch by hand; a zero-floor ratchet makes HELIX catch it internally.

**Code-shape ceiling sub-ratchet (ceiling only goes down)**: the `code-shape-ceilings` concern bounds
function complexity, statements, public methods per class, and file length. Each ceiling is
a ratchet whose floor is a maximum: greenfield projects start at the concern's strict defaults, adopting
projects start at the worst value in the tree today. Raising a ceiling, or adding a `noqa` /
`eslint-disable` / `biome-ignore` for one of these rules, is a blocking regression, resolved by
splitting the code, never by relaxing the check. Adopting projects enforce it in the same gate as the
other ratchets through the concern's `check_ceilings.py` and `just lint`.

**Allowlist sub-ratchet (list only gets shorter)**: the `modularity-and-encapsulation` concern enforces
module boundaries and single-owner state transitions through committed lists of allowed imports and
allowed state writers. Any new import edge or unlisted writer fails the check until someone changes the
list on purpose. The list is a ratchet: entries may only be removed as debt is eliminated, never added
without the override protocol.

### Test Coverage Ratchet

**What it measures**: source-line coverage percentage (or equivalent) produced
by the project's test suite.

**How it connects to HELIX**: the testing and verification concerns require
observed proof of governing behavior. This ratchet defines the coverage floor,
prevents it from regressing, and raises it when coverage improves.

**Measurement**: use the project's native coverage tool (e.g., `cargo llvm-cov`,
`pytest-cov`, `c8`, `jacoco`). Exclude test helper packages and E2E suites
from the coverage denominator if they inflate the number without representing
production code quality.

**Auto-bump threshold**: a typical margin is floor + 2%. When measured coverage
exceeds this, the floor is raised to the measured value. This prevents coverage
from becoming a ceiling.

### Performance Ratchet

**What it measures**: project-defined performance metrics expressed as
quantitative ratios or absolute values (e.g., I/O efficiency ratios, p99
latency, throughput).

**How it connects to HELIX**: a project performance requirement, when one
exists, is the target. This ratchet records the floor and prevents it from
regressing. The build enforcer does not set a separate performance exit.

**Baseline awareness**: performance measurements are often hardware-dependent.
Projects with performance ratchets should cache a hardware baseline (keyed by
machine identity) and express ratchet floors as ratios to that baseline, not
as absolute values. This prevents false failures when benchmarks run on
different hardware.

**Opt-in**: not every project has meaningful performance metrics. Do not create
an empty performance ratchet fixture. Introduce it only when the project
defines concrete metrics to track.

## Integration with HELIX Activities and Actions

### Implementation Action

- **Step 0 (Bootstrap)**: load ratchet floor fixtures from the project if they
  exist, alongside other project quality gates.
- **Step 7 (Verification)**: run ratchet enforcement commands as part of
  verification. A ratchet failure blocks issue closure. If the measured value
  exceeds the auto-bump threshold, update the floor fixture and include the
  change in the issue commit.

### Check Action

Inspect ratchets only when the requested status or audit depends on them.
Ordinary document authoring does not require measuring implementation floors.

- **Step 2 (Artifact Health)**: report ratchet status (current measured value
  vs. floor, trend direction) as part of the artifact-health assessment. A
  ratchet that is trending downward toward the floor is a signal worth
  surfacing even if it has not yet failed.

### Align Mode

- **Acceptance evidence**: the acceptance criteria
  classification that this activity already performs is the measurement input for
  the acceptance criteria ratchet. When a ratchet floor fixture exists,
  compare the current satisfaction count against the floor and flag any
  regression.
- **Reporting**: if a ratchet regression is detected, report
  the specific criteria or metrics that dropped below the floor. Create a
  regression issue only when the user requests it or the runtime requires it.

### Build gate

`workflows/activities/04-build/GATE.yaml` asks the reviewer to verify
project-adopted coverage targets and performance requirements. When the
project has adopted a coverage or performance ratchet, the floor fixture
defines the target.

### Iterate Activity

Ratchet floor trends are iterate-activity metrics. The iterate activity should:

- compare current floors to floors at the start of the cycle
- include floor deltas in the canonical iterate outputs (`metrics-dashboard`
  and `security-metrics` when relevant)
- use ratchet trends to prioritize next-cycle work (e.g., a stagnant coverage
  floor suggests the test strategy needs attention)
- feed ratchet observations back into requirements updates (feedback integration)

## Override Protocol

To intentionally lower a ratchet floor:

1. Record the change where the floor is defined (the governing artifact or
   ratchet definition). For a consequential change, record it in an ADR. The
   record states:
   - which ratchet and metric are being lowered
   - the current floor and the proposed new floor
   - the justification (e.g., feature removal, architectural change,
     intentional scope reduction)
   - the criteria for restoring the previous level (or rationale for why
     restoration is not needed)
2. Lower the floor in the fixture file using the project's override mechanism
   (typically a `--force` flag on the enforcement script).
3. Commit the floor change and its record together.

The override protocol exists to prevent ratchets from becoming immovable
obstacles. But the recorded justification ensures that every regression is
intentional and traceable. A tracker issue for restoring the floor is optional
runtime follow-up.

## Adopting Ratchets in a Project

A project adopts ratchets incrementally:

1. **Choose one ratchet type** to start with. Coverage is often simplest
   because it requires only a coverage tool and a single number.
2. **Create the enforcement script** that measures, compares, auto-bumps, and
   reports.
3. **Create the floor fixture file** with the initial measured value as the
   floor.
4. **Wire the script into CI** (mandatory) and pre-commit hooks (recommended
   but optional locally).
5. **Add ratchet awareness to HELIX action prompts** if using the HELIX
   workflow — the integration points are documented above.
6. **Add more ratchet types** as the project matures.

## Worked Example: Niflheim

The [niflheim](../../../) project implements all three ratchet types:

- **Acceptance criteria**: TOML manifests (`TP-*.acceptance.toml`) with
  per-criterion state tracking, enforced by three shell scripts
  (`check-acceptance-policy.sh`, `check-acceptance-traceability.sh`,
  `check-acceptance-coverage.sh`) running in CI via
  `phase0-architecture-gates.yml`.
- **Test coverage**: JSON fixture (`coverage-ratchet.json`) with a 40% floor
  and 1% tolerance, enforced by `coverage-check.sh` using `cargo llvm-cov`,
  running in CI via `coverage-gate.yml`.
- **Performance**: JSON fixture (`perf-ratchets.json`) with four I/O
  efficiency ratios against an `fio`-measured hardware baseline, enforced by
  `perf-regression-check.sh`.

The format choices reflect the problem: TOML for acceptance criteria because
they are policy documents that humans review and maintain; JSON for coverage
and performance because they are tool-generated measurement data.
