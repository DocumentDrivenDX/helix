---
title: "Project Audit"
slug: project-audit
weight: 180
generated: true
---

Generated from [`workflows/modes/project-audit.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/project-audit.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use when the user asks for an implementation audit of what is built, or for a
standing review of the whole `main` branch. Aligning a named system or component
(`align`) already inspects its code and tests for coherence with intent; it does
not report implementation status. Confirm the requested project, component,
feature, or other scope; ask for scope when the target is ambiguous. An audit
need not inventory every artifact or surface unless comprehensive coverage is
requested.

1. Read the governing artifacts that apply to the scope and summarize intended
   behavior.
2. Inspect the implementation and tests that bear on that behavior (check
   acceptance behavior, active security and concern practices, and measurable
   targets when they apply). For a running app's user journeys and usability,
   apply `workflows/references/ux-walkthrough.md`.
3. Distinguish implemented, incomplete, divergent, and unverified behavior.
   An accepted decision establishes direction, not implementation status.
4. Report material findings, evidence, scope limits, and the most useful next
   step. Do not make edits unless separately requested.

## Standing Review

Use a standing review to inspect the whole `main` branch repeatedly (for
example, daily) so prior findings stay visible instead of starting from scratch
each run.

1. **Check the open-findings ledger first.** Read the committed ledger of open
   findings before looking for new issues. Re-check each open entry against
   current `main`, close resolved entries with evidence, and carry unresolved
   entries forward.
2. **Collect machine-measured facts first.** Run repeatable whole-tree checks
   before reading code in depth: file and function sizes, import cycles, unused
   exports, most-changed files, and the date or commit of each formal model
   against the latest change to its mapped code.
3. **Inspect one deep area per run on a fixed rotation.** After the fast
   whole-tree measurements, audit one concern or subsystem deeply per run on a
   fixed schedule so every area is covered over a cycle without shallow daily
   re-scans.
4. **Grade with one line of reason.** Give each reviewed area a grade with one
   line of concrete reason tied to measured facts and open findings.
5. **Cap findings and cost per run.** Enforce a hard ceiling on new findings
   per run and a daily cost or token budget; stop when either limit is reached
   rather than padding the list.
6. **Require a present price for structural findings.** A finding about
   structure names its price today (changes that had to be made twice, files
   touched per change, or faults that came from it) and what the repair
   removes. Without a price it is a note, not a finding.
7. **Order repairs "deletes code" before "adds code."** Rank repairs that
   delete dead code, duplicate paths, or unused exports ahead of repairs that
   add new code or abstractions.
8. **Turn decidable findings into checks.** When a program can decide a finding
   (a size, an import, a list of writers, a date), the repair includes a
   deterministic check with a committed baseline so later runs no longer spend
   a reader on it. Save the reading part of the review for what only a reader
   can judge.

Keep the run read-only on product code unless edits are separately authorized;
update only the findings ledger and review report when requested.
