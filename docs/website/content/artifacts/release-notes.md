---
title: "Release Notes: HELIX v0.30.0"
slug: release-notes
weight: 700
activity: "Deploy"
source: "05-deploy/release-notes.md"
generated: true
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `05-deploy/release-notes.md`):

```yaml
ddx:
  id: release-notes
  authoring:
    home: repo
  depends_on:
    - deployment-checklist
  review:
    self_hash: fb47a9c6a156682c88a3f34e22cdb968b09f586f711e82b16ab068d2cb85f553
    deps:
      deployment-checklist: 00556985f9bfc7cabe6c1288473bb2935f3fe4a83fb5fcd53918e95bf29e5d21
    reviewed_at: "2026-10-04T03:52:23Z"
```

# Release Notes: HELIX v0.30.0

## Release Scope

- Release identifier: `v0.30.0`
- Release date: 2026-12-19
- Previous release: `v0.29.0`
- Scope: research plans come first, derived figures show their method, pins survive a rebase, and readable documents get style checks.
- Release owner: HELIX maintainer, publishing through the release PR workflow.

## Audience and Channels

| Audience | Impact | Channel |
|----------|--------|---------|
| Teams that research a question or compare options | The skill writes a research plan first and documents the path from research to a report | HELIX plugin and skill bundles |
| Authors of decision briefs | Briefs keep record ids out of the text, and derived figures name their inputs and method | HELIX plugin and skill bundles |
| Projects that pin sources | Content pins that survive a rebase, and fixes for crashes on unusual front matter | HELIX plugin and skill bundles |
| Projects with `prose.strict: true` | New blocking style findings on types people read | HELIX plugin and skill bundles |
| Architecture model authors | Evidence can cite another repository's code, planned sources are reported as unverified, and deployment views are larger | HELIX plugin and documentor |
| HELIX contributors | Agent instructions no longer use the DDx tracker | Source checkout |

## Highlights

- Research and comparisons start from a research plan (#164). A request to research a question or compare options goes to `frame`. Where the active profile selects a research plan, `frame` writes one first.
- A new routing reference section describes the path from research plan to sources, briefs and deliverable (#166). It also says how to link a report another tool builds outside the flow root.
- Research plans can record later requests (#164). An optional Scope Amendments table lists each later request with its date and the document that answered it, and a new check requires both.
- Derived figures name their inputs and method (#165). A figure marked `basis=derived` lists the cited figures it uses and the formula or script that computes it, so a reader can recompute it. Prices and other figures that age state their currency or unit and when they were read.
- Content pins survive a rebase (#159). `pin-sources.py pin <doc> --sha256` records a hash of each source's bytes instead of a commit, so a rebase or squash merge leaves the pin valid. `check` and `materialize` find the pinned content in the current file or in its git history.
- Documents people read are checked for style (#161). `validate-instance.py` now applies the human-facing voice's avoid list to every type written for human readers. These are the slide rules from `check-deliverable.py`, narrowed for documents.
- Decision briefs keep record ids out of the text (#160). The brief's id is read from `ddx.id`; titles, options and evidence name documents by title, and ids and pinned revisions stay in `ddx.links`.

## Required Actions Summary

- None for most projects.
- If your project uses strict prose (`prose.strict: true` or `--strict-prose`), the new style findings block. Run the validator on documents people read before you upgrade.
- If a decision brief carries its id in the title or body, move it to `ddx.id`. In `software-delivery` and `service-offering` flows the check blocks at the default tier too.

## Changes and Fixes

### Features

| Area | What changed | PR |
|------|--------------|----|
| Routing | Research, report and compare-options requests go to `frame` and a research plan first; the skill description names this | #164 |
| Research path | New Research and Reports section in the routing reference; reading or citing a file outside every root needs no broadening | #166 |
| Research plan | Optional Scope Amendments table with a date and an answer on every row | #164 |
| Decision brief | Derived figures use `basis=derived` with `inputs=` and `method=`; figures that age carry currency or unit and an access date | #165 |
| Decision brief | Human-facing voice; id read from `ddx.id`; template and example updated; type version 1.1.0 | #160 |
| Pinned sources | `pin --sha256` writes content pins; `check` and `materialize` resolve them through git history | #159 |
| Architecture model | Elements and relations marked `decided` or `unknown` may cite a plan; `documentor check` reports these as unverified | #163 |
| Architecture model | A view with `type = "deployment"` and no plate holds up to 40 elements, at most 15 per tier | #171 |
| Architecture model | `documentor` checks evidence that cites another repository against that repository's local checkout. Each citation keeps its repository on the estate page and in visuals | #172 |

### Fixes

| Area | What changed | PR |
|------|--------------|----|
| Pinned sources | Malformed front matter (invalid YAML, a bad date, a wrong `ddx:` or `ddx.links` shape) no longer crashes `pin-sources.py` | #158 |
| Pinned sources | `pin` edits only the selected link, never overwrites an existing rev, and refuses a flow-style link | #158 |
| Pinned sources | Tracked paths with non-ASCII names resolve | #158 |
| Links | A link with `target:` and no `id` is read as `id`, with a warning | #158 |
| Autonomy | An unknown autonomy value is reported with its file, its value and the level used | #158 |
| `assessment-tables.py` | No longer crashes when `ddx:` is not a mapping | #158 |
| Website | The thesis page again says what HELIX is | #156 |

### Validators and Tooling

| Area | What changed | PR |
|------|--------------|----|
| `validate-instance.py` | New `prose.style` rules on every type written for human readers; warnings by default, blocking under `--strict-prose` or `prose.strict` | #161 |
| `validate-instance.py` | A `pattern_checks` entry can match a front-matter field with `in: ddx.<field>`, and `pattern: id_format` reuses the type's id pattern | #160 |
| `validate-instance.py` | Blocks on a `ddx.links` that is not a list; names invalid front matter and exits 2 | #158 |
| `pin-sources.py` | A path-form link id that names no tracked file is `MISSING`; a `ddx.id` that two files declare is `MISSING` | #158 |
| `pin-sources.py` | Every `rev` must be `git:` with 7 to 40 hex digits or `sha256:` with 64; anything else fails `check` | #159 |
| `pin-sources.py` | Replaces a `git:` rev orphaned by a rebase only when its content is unchanged; otherwise reports `MISSING` | #159 |
| Style rules | Rule lists move into `style_rules.py`, shared by both checkers; one record-identifier pattern covers every catalog prefix | #161 |
| Figure attributes | A list with `inputs` or `method` but no basis is reported | #165 |

### Docs

| Area | What changed | PR |
|------|--------------|----|
| Autonomy decision record | Artifact front matter is part of the autonomy precedence chain, matching the feature, design and skill | #168 |
| Contracts | The two earlier tracker contracts are marked superseded; the runtime contract is the live one | #167 |
| Tracker | Agent instructions and design docs no longer use or describe the DDx tracker as this repository's tracker; the vendored ddx skill is removed | #157, #170 |
| Feedback triage | A triage note for feedback from a research-and-report project | #162 |
| Test fixtures | A neutral graph id in the runtime-choice scenario | #169 |

## Breaking Changes and Required Actions

- Style findings (#161). Types written for human readers, such as release notes, status reports and decision briefs, get new `prose.style` findings. Examples are em dashes, bold-label list items and record identifiers in the text. They block under strict prose and are warnings otherwise.
- Decision brief ids (#160). A decision brief's id must be in `ddx.id`, and an id that appears only in the body no longer satisfies the check. This blocks at the publish tier, and at the default tier in `software-delivery` and `service-offering` flows.
- Link resolution (#158). A link id that contains `/` or ends in `.md` names a tracked Markdown file. If no such file exists the link is `MISSING` and `check` exits 1; before, it was treated as external. Invalid front matter in the document being pinned is now an input error: exit 2, nothing written.
- Pin syntax (#159). A `rev` that is not a valid `git:` or `sha256:` pin now fails `check`.
- Derived figures (#165). A figure list that sets `inputs` or `method` without a `basis` is now reported.
- Routing (#164). A request to research a question or compare options now produces a research plan first, where the active profile selects one. Before, it went straight to a brief or a report.

## Migration or Rollback Guidance

Pin `v0.29.0` to return to the previous release. That release accepts a `sha256:` pin written by `v0.30.0` without verifying it, so `check` does not fail on it. A decision brief whose id is only in `ddx.id` fails that release's publish-tier check.

## Known Issues and Support

- `documentor check-pages` does not yet run the new style rules, so guide pages are not held to them.
- A model that cites another repository's code fails its evidence check wherever that checkout is missing, including CI. Cite a peer only when CI has its checkout.
- ADR, position paper and technology assessment still look for their id anywhere in the body rather than in `ddx.id`.
- Open a GitHub issue in the HELIX repository for support.

## References

- Deployment checklist: [deployment-checklist.md](/artifacts/deployment-checklist/)
- Pull requests: #156 to #172
- Release changes: https://github.com/DocumentDrivenDX/helix/compare/v0.29.0...v0.30.0
- Bundle publication: `.github/workflows/release-genie-bundle.yml`
