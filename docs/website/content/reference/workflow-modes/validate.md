---
title: "Validate"
slug: validate
weight: 230
generated: true
---

Generated from [`workflows/modes/validate.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/validate.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to check a single artifact instance against its governing template and
prompt, then edit resolvable findings in place.

1. Load the artifact instance and resolve its artifact type: read `ddx:`
   frontmatter when present (`ddx.type`, else inferred from `ddx.id`
   prefix); otherwise resolve by path or filename pattern against the
   artifact-type catalog the runtime exposes.
2. Load the artifact-type's `template.md`, `prompt.md`, `meta.yml`, and active
   voice profile from the resolved catalog path (see §Catalog Resolution and
   `workflows/modes/_authoring.md` §Voice and readers).
3. Run the deterministic floor first: `uv run --script
   scripts/validate-instance.py <instance>` (beside this skill) executes the type's
   `required_sections`, `pattern_checks`, `automated_checks`, placeholder
   scan, frontmatter checks, and, for a deliverable, the prose audit (`prose.*`,
   `workflows/references/writing-pass.md`) and prints findings with check ids. Treat its
   findings as evidence to assess, not automatic implementation gates. Report
   a blocking material gap only with its effect on the scoped outcome, decision,
   safety constraint, or completion claim. A missing heading can identify
   missing content; it does not prove that content is unavailable elsewhere.
   Lifecycle labels, stale review stamps, and missing edges alone are not
   findings. When the script cannot run (no shell, no uv, or it fails to
   start), apply the same checks by hand as
   `workflows/references/without-scripts.md` sets them out, from the type's
   `meta.yml`. In the report, say the script did not run, which checks you did
   by hand, and which you did not do.
4. Check applicable requirements from `prompt.md`. Omit optional sections
   when they do not apply; do not add `N/A` text to satisfy a template.
   Check the instance's statements of status, behavior, location, and count
   against the code, configuration, and governing artifacts: a claim one of
   them contradicts is `DIVERGENT` (cite the source). In fix-mode, correct it
   only when the contradicting source is authoritative. A corrected artifact
   makes the guide pages that cite it stale (`documentor check`, or the agent's
   own re-digest without it).
5. Run voice conformance against the active profile, then classify each finding
   keyed to the relevant template, prompt, meta.yml, or voice-profile section
   using the Align taxonomy: `ALIGNED`, `INCOMPLETE`, `DIVERGENT`,
   `UNDERSPECIFIED`, `STALE_PLAN`, or `BLOCKED`. For `artifact-signal`, flag
   filler, unscoped claims, unsupported implementation-status language in
   specifications, missing actors, hidden assumptions, and prose that smooths
   away artifact IDs, paths, commands, metrics, statuses, acceptance criteria,
   or trace links. If Sloptimizer is available, it may perform this pass using
   the active HELIX profile as constraints; otherwise apply the profile
   directly.
6. Produce updates: when the user invoked validate to fix, apply edits
   in place for every finding the template, prompt, metadata, or voice-profile
   comparison can resolve mechanically — typically `INCOMPLETE` findings
   (missing material content, unsupported filler, or unscoped claims). Do not
   normalize frontmatter, status labels, or headings solely for template parity.
   For
   findings classified as `DIVERGENT`, `UNDERSPECIFIED`, `STALE_PLAN`,
   or `BLOCKED`, resolve ordinary drift from clear higher authority when edits
   are authorized. Report evidence and ask for a decision only when unresolved
   intent materially changes the solution. When the
   user invoked validate to audit, report each material non-`ALIGNED` finding.
