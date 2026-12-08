---
title: "Experiment"
slug: experiment
weight: 90
generated: true
---

Generated from [`workflows/modes/experiment.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/experiment.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use for metric-driven optimization loops.

1. Define the goal, metric, baseline, intervention, and decision that the
   measurement will change. State the stopping condition before running.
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
4. Keep changes or revert/adjust based on metric evidence.
5. To validate a **methodology or skill change** (a workflow prompt, template,
   or this routing skill), use a **regression evaluation**: record a committed
   baseline, run a fixed brief from the bare prompt with the improved skill
   *installed* (never by redirecting reads), score intrinsic metrics against the
   baseline, and **keep what moved, cut what didn't**. That evaluation is the
   standing answer to "how do we know this change is impactful."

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

- **Setup**: confirm target, metric (direction + measurement command),
  correctness check (run before every benchmark), files in scope, dedicated
  branch, and baseline measurement. Keep uncommitted session files from
  `workflows/templates/autoresearch-session.md` and
  `workflows/templates/autoresearch-worklog.md`; on resume, read them first.
- **Per iteration**: hypothesize -> edit only files in scope -> run correctness
  check first (discard immediately on failure) -> benchmark -> keep or discard
  based on metric evidence -> log the run (JSONL/worklog) with confidence score.
- **Keep or discard**: commit only the in-scope files. Discard by reverting
  those tracked files by name; never `git checkout -- .`, and leave untracked
  files in place.
- **Confidence**: with three or more results besides the baseline,
  `|best improvement over baseline| / MAD`, where MAD is the median absolute
  deviation of all measured values from their median. `>= 2.0` is likely
  genuine, `1.0`-`2.0` marginal, `< 1.0` within noise. With fewer results,
  report `insufficient_data`.
- **Close**: if zero net improvement, discard cleanly and record what was
  learned; if improved, update any applicable ratchet floor
  (`workflows/ratchets.md`), merge/clean up per runtime policy, and report
  baseline vs final metric, kept/discarded runs, resource use, and status.

Statuses:

- `ITERATION_COMPLETE`: one iteration finished; the operator or outer loop
  decides whether to continue.
- `CONVERGED`: confidence `>= 2.0` for three consecutive keeps with under 1%
  change between them.
- `NO_IMPROVEMENT`: no improvement in the last five consecutive iterations.
- `RESOURCE_LIMIT`: a cumulative limit was reached or the next run cannot fit
  the remaining allowance. This is not convergence.
- `BLOCKED`: no eligible target, a failing baseline correctness check, or a
  conflict with higher authority.
- `CLOSED`: the session close above is complete.
