---
title: "Experiment"
slug: experiment
weight: 90
generated: true
---

Generated from [`workflows/modes/experiment.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/experiment.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for metric-driven optimization loops.

1. Define the goal, metric, baseline, intervention, and decision that the
   measurement will change. State the stopping condition before running. Confirm
   the correctness check is green and the goal does not conflict with the
   governing design; report a conflict and stop. Reuse
   the metric definition in `docs/helix/06-iterate/metrics/<name>.yaml`, or
   create it there from `workflows/templates/metric-definition.yaml`.
2. Bound the whole experiment, including retries and parallel runs: maximum
   runs, elapsed time, retained temporary storage and paid-service usage where
   applicable. Honor existing user and tool limits. With no baseline, choose a
   small probe with explicit size and duration limits before expanding.
3. Before each launch, bound its workload, timeout and outstanding parallel
   jobs to the remaining cumulative allowance. Measure results and resource
   use after each iteration, before launching another. Expand only to resolve
   a named remaining uncertainty. Stop when the decision is supported or any
   limit is reached; preserve results and stop outstanding work using available
   controls or operator intervention. Report work still running rather than
   imply successful cancellation. Resuming does not reset the allowance.
4. Keep a change only when the correctness check passes and the primary metric
   improves. Discard it when the metric is equal or worse, and discard added
   complexity whose gain does not clear the confidence floor. In an ordinary
   optimization loop, a simplification with equal performance is a keep.
5. To validate a **methodology or skill change** (a workflow prompt, template,
   or this routing skill), use a **regression evaluation**: record a committed
   baseline, run a fixed brief from the bare prompt with the improved skill
   *installed* (never by redirecting reads), score intrinsic metrics against the
   baseline, and **keep what moved, cut what didn't**: keep a change only when
   its gain clears the confidence floor; `insufficient_data` does not clear it.
   Fix the instrument before trusting its reading: a metric that disagrees with
   the artifact contract it scores is corrected before its result decides
   anything. That evaluation is the standing answer to "how do we know this
   change is impactful."

Known prices and metered usage can support a monetary estimate; unknown rates
or delayed billing cannot support a claimed dollar cap. Use available workload,
time and storage bounds instead, disclose the uncertainty once, and do not
start unbounded paid runs. Use automated enforcement and metering when available;
otherwise monitor the bounded work and arrange manual stopping with the operator.
Disclose any limits that cannot be enforced or usage that cannot be measured;
never claim a hard cap or successful stop without evidence. HELIX defines the
stopping decision independently of the execution tool. Record limits and
measured use in the existing experiment record, not a second budget document. Token
spending still follows `workflows/references/work-item-first.md`.

## Session Loop

Run the correctness check before every benchmark and discard the edit if it
fails. Edit and commit only the files in scope. Do not change test expectations
or add features. Discard by reverting those tracked files by name; never
`git checkout -- .`. Append each run's hypothesis, result and keep/discard
decision to the experiment record; on resume, reload that record and continue
from it. Next to the metric, record
the run count, the spread, and the limiter taken from a profile or counters
during the run. Say what else the number might be measuring and rule each one
out. A guess from reading the code is not a limiter.

Vet every reported number against three sanity checks:
- **Physical / Amdahl limits**: removing a 10% slice cannot speed up the whole
  run by more than ~11%—a result past the limit measured a cache, no-op, or bug.
- **Production parity**: run every compared side with production-like tuning,
  builds, and data; comparing defaults against a tuned side measures config, not
  implementation.
- **Work actually happened**: confirm outputs, rows, or bytes were produced
  inside the timed region (not skipped by lazy evaluation, JIT elimination, or
  fast error rejections).

**Confidence floor**: with three or more results besides the baseline, divide
the best improvement over baseline by the median absolute deviation of all
measured values. Below 1.0 the change is within noise: do not claim an
improvement. From 1.0 to 2.0 it is marginal; at 2.0 or above it is likely real.
With fewer than three results, report `insufficient_data`. When the deviation
is zero, any improvement clears the floor.
