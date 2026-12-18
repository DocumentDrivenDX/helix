---
title: "Research-and-report feedback: triage and proposals"
slug: plan-research-report-feedback
weight: 540
activity: "Design"
source: "02-design/plan-research-report-feedback.md"
generated: true
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `02-design/plan-research-report-feedback.md`):

```yaml
ddx:
  id: plan-research-report-feedback
  authoring:
    home: repo
```

# Research-and-report feedback: triage and proposals

## Source

A research-and-report project in another repository used HELIX (research
plan, two decision briefs, an owner-brief deliverable) with a citation tool
for sourcing, the report build, and the PDF. Its author wrote 16
suggestions: 12 from the report's method appendix and 4 from a follow-up
edit. This note checks each one against this repository at v0.29.0.

## Triage

| # | Suggestion | Verdict | Evidence in this repo |
|---|---|---|---|
| 1 | Route research requests to a research plan first, with dated amendments | Real | `skills/helix/SKILL.md` §Routing Rules has no row for "research, report on, or compare options"; no mode file names `research-plan`; it is reachable only as a named 01-frame artifact (`workflows/graph.yml`), and the technology-atlas profile does not select it. The research-plan template has no place for scope changes that arrive later. |
| 2 | A research-report route that wraps the citation tool, and says where the report lives | Real in part | No mode runs plan → sources → brief → deliverable; `backfill` was the nearest fit. HELIX must not wrap a tool (content plus one skill; the runtime and tools own execution), but it can name the path. Scope enforcement in `workflows/references/routing.md` refuses writes outside the flow root and gives no guidance for linking a non-governed report. |
| 3 | Tier sources (primary, vendor, benchmark, press, aggregator) | Citation tool | Search, capture and source classification are the tool's job. |
| 4 | Price records with currency, seller and observed date | Citation tool | Same. Proposal B adds an "observed on" rule to decision briefs. |
| 5 | Tie derived estimates to their inputs and formula | Real for HELIX, also the tool | `decision-brief` prompt asks for cited evidence but says nothing about derived figures (cost per token, break-even). |
| 6 | Retry failed fetches | Citation tool | Not in HELIX. |
| 7 | Document the report syntax | Citation tool | Not in HELIX. |
| 8 | Suggest table-row capture | Citation tool | Not in HELIX. |
| 9 | Credential preflight before a flow that ends in a PR | Runtime, not HELIX | `workflows/modes/runtime-handoff.md` step 5: HELIX does not prescribe source-control commands. The cause was local (#15). |
| 10 | Build must not overwrite the manuscript | Citation tool | Not in HELIX. |
| 11 | Typeset Markdown tables, lists, bold in the PDF writer | Citation tool | Not in HELIX. |
| 12 | Pin script stops on front matter whose key holds a boolean | Real, fixed in #158 | `pin-sources.py` stopped on a `ddx: true` value and on invalid YAML in another tracked file. |
| 13 | `build report --check` exits 1 on layout warnings | Citation tool | Not in HELIX. |
| 14 | Plugin wrapper does not find the project from the caller's directory | Citation tool | Not in HELIX. |
| 15 | Bot-identity helper picked system `python3` on LibreSSL; TLS failed | Local tooling quirk | Outside HELIX; fix it in the helper. |
| 16 | Footnote-like markers on web pages captured as notes | Citation tool | Not in HELIX. |

Points 3, 4, 6–8, 10, 11, 13, 14 and 16 go to the citation tool's maintainers.
Point 9 belongs to the runtime. Point 15 is a local fix.

## Proposals

### A. Route research and option comparisons to a research plan

- **Change.** Add a routing row: "research, report on, or compare options
  for a decision" → `frame`, which writes or updates a research plan
  (`docs/helix/01-frame/research/{study}.md`) before any sourcing, when the
  active profile selects `research-plan` and the plan falls inside the
  active root. Under technology-atlas, which selects decision briefs and not
  research plans, a comparison with evidence in hand goes straight to a
  decision brief. Add an
  optional **Scope Amendments** section to the research-plan template: one
  dated row per later request, each pointing to the finding or brief that
  answers it.
- **Why.** The study's scope arrived in five messages; the plan and briefs
  were backfilled after the report. A reviewer could not check that each
  request had an answer.
- **Evidence.** Suggestion 1; SKILL.md routing table; research-plan template.
- **Check.** Two eval prompts: a new study ("research X and compare
  options") routes to `frame` and writes a research plan first; an atlas
  comparison with evidence already captured writes a decision brief.

### B. Decision briefs show the inputs of derived figures

- **Change.** In the `decision-brief` prompt: a derived figure (cost per
  unit, break-even, totals) is labelled as a calculation and names, in
  words, the sources of its inputs and the formula or script, so a reviewer
  can recompute it; a fast-ageing figure states the date it was observed,
  and a monetary one its currency. This extends step 7 of the prompt (a
  figure appears only if an artifact states it) to figures computed from
  stated ones.
- **Why.** The report's cost model was arithmetic on cited figures, but no
  record linked an output to its inputs.
- **Evidence.** Suggestions 4 and 5; `decision-brief/prompt.md` has no rule
  for derived or dated figures.

### C. A documented research-report path and placement rule

- **Change.** In `workflows/references/routing.md`, describe the path
  without adding a mode: research plan (`frame`) → sources and report in
  the citation tool → decision briefs (`design`) → deliverable (`present`)
  → runtime handoff. State that a report produced by another tool may live
  outside the flow root and HELIX does not write there. A Markdown report in
  the same repository is linked by a path-form `ddx.links` id and pinned
  with `pin-sources.py` (#158, #159); a PDF or a report in another
  repository is cited in the text as an external source, which the pinner
  cannot verify.
- **Why.** No mode fit, so `backfill` was used; the report sat outside the
  root and the governed documents had to link to it ad hoc.
- **Evidence.** Suggestion 2; §Scope Enforcement in `routing.md`.

## Fixed elsewhere

- Suggestion 12 is fixed in #158: `pin-sources.py` names and skips a
  tracked file whose front matter is not valid YAML or whose `ddx` is not a
  mapping.

## Status of the proposals

Each proposal is its own pull request and needs owner approval.

| Proposal | PR | Files | Waits on |
| --- | --- | --- | --- |
| A: route research to a research plan | #164 | `SKILL.md` routing, `routing.md`, research-plan meta, prompt and template, a routing eval | Nothing in #160 or #161; rebase onto #158 for the shared validator and by-hand page |
| B: derived figures name inputs and method | #165 | decision-brief prompt and meta, component-profile template, figure attributes | #160 and #161, which rewrite the decision-brief prompt |
| C: research-to-report path | #166 (implements C) | `routing.md` | #158 and #159, which add path-form ids and content pins |

This note is named without the date that `workflows/modes/design.md:36`
asks of plan files, as is `plan-tempo-documentor-gaps.md`; renaming both is
left for a separate change.
