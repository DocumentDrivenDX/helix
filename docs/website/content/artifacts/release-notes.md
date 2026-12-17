---
title: "Release Notes — HELIX v0.27.0"
slug: release-notes
weight: 690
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

# Release Notes — HELIX v0.27.0

## Unreleased

- **Service offerings:** a `service-offering` profile for defining a service
  delivered to clients, from market evidence to launch. It selects 15 artifact
  types. Ten are new: `buyer-persona`, `offering-definition`, `scope-catalog`,
  `risk-and-access-model`, `delivery-model`, `service-packages`,
  `pricing-model`, `pilot-plan`, `engagement-template`, and
  `go-to-market-plan`. Plain requests to define, package, price, pilot, or
  launch a service for clients now load the skill.
- **Existing flows:** existing markers need no change. The ten new types also
  join the default `software-delivery` catalog, and `frame` no longer asks a
  `technology-atlas` flow for concerns or principles.
- **Procedure runbooks:** a runbook with `ddx.scope: procedure` covers one
  recurring procedure instead of a deployed system. Other runbooks are
  unchanged.
- **Evaluation fix:** `run-eval.py` counts blocking findings from the instance
  validator. Before, its `validate_instance` check could not fail.

## Release Scope

- Release identifier: `v0.27.0`
- Release date: 2026-12-08
- Previous release: `v0.26.0`
- Scope: Google Antigravity plugin support, one-statement authoring, surface-verified defect handoff and behavioral review findings, progressive-disclosure trim of `SKILL.md` and packaged references, retirement of the duplicate `actions/` layer, and decision-reference compaction of all 57 non-minimal concern definitions.
- Release owner: HELIX maintainer, publishing through the release PR workflow.

## Audience and Channels

| Audience | Impact | Channel |
|----------|--------|---------|
| Google Antigravity users | Native `.antigravity-plugin/plugin.json` manifest, SVG logo, and install guide | HELIX plugin package and marketplace |
| All HELIX runtime users | `SKILL.md` router body is 49.1% smaller and the packaged `references/` bundle is 37.6% smaller | HELIX plugin and skill bundles |
| Spec authors and reviewers | Behaviors are stated once in their owning spec; behavioral review findings require an observed run; defects close on the user's surface | HELIX plugin and skill bundles |
| Microsite authors | Social unfurl cards default on and diagrams bias toward `umf.visual` | HELIX concerns and microsite workflows |

## Highlights

- **Trimmed router and packaged floor (#146):** `skills/helix/SKILL.md` is cut from 24.4 KiB to 12.4 KiB (-49.1%) with a 14,000-byte CI ratchet. The duplicate `workflows/actions/` and `workflows/activities/*/actions/` layers are collapsed into `workflows/modes/` and `workflows/references/`. Packaged skill bundles stop shipping `example*.md`, `README.md`, `input-gates.yml`, `exit-gates.yml`, and `enforcer.md` files (they remain in source checkouts).
- **Compacted concern definitions (#147):** All 57 non-minimal `workflows/concerns/*/concern.md` files are compacted from 487.5 KiB to 212.2 KiB (-56.5% across all 59 concerns) while preserving metadata, boundaries, artifact impacts, and drift signals. Combined with #146, the packaged `references/` bundle drops from 520 files (~2,595 KiB) to 392 files (1,618 KiB, -37.6%).
- **Google Antigravity plugin support (#143):** Adds `.antigravity-plugin/plugin.json`, a bundled HELIX SVG logo (`assets/logo.svg`), release-version checks, and install documentation.
- **One statement per behavior (#142):** Behavior changes revise the owning specification in place and drop duplicate restatements across stories, technical designs, story test plans, and activity enforcers.
- **Observed-run bar for defects and reviews (#144, #145, #146):** Defects route to `runtime-handoff` to reproduce, observe a failing regression test before the edit, and verify on the surface the user hit. Behavioral review findings stay only when an observed run demonstrates the mismatch. Review, converge, and experiment modes add premise checks, fresh subagents by default, benchmark limiters, and decision-backed principle citations.
- **Microsite unfurl cards and `umf.visual` bias (#141):** Updates `hugo-hextra`, `product-microsite-ia`, `visuals.md`, `design-system`, `guide`, `present`, and `voice.yml`.

## Required Actions Summary

- If local scripts or host prompts referenced paths under `workflows/actions/` or `workflows/activities/*/actions/`, point them at the corresponding mode file in `workflows/modes/` or shared reference in `workflows/references/`.

## Changes and Fixes

| Area | What changed | Who is affected |
|------|--------------|-----------------|
| Router and packaging | `SKILL.md` cut 49.1% (14,000 B CI ratchet); `workflows/actions/` and `workflows/activities/*/actions/` removed; examples, activity READMEs, gates, and enforcers excluded from packaged skill bundles | All HELIX runtime users and contributors |
| Concerns | 57 `concern.md` definitions compacted to decision-reference density (-56.5% across all 59 concerns); `practices.md` files unchanged | All HELIX adopters |
| Antigravity plugin | Added `.antigravity-plugin/plugin.json`, `assets/logo.svg`, and install docs | Google Antigravity users |
| Authoring | One statement of each behavior in its owning spec; duplicate restatements removed | Spec and test-plan authors |
| Runtime handoff | Defects route ahead of `evolve`, reproduce on the user's surface, require an observed failing check before edits, and verify on that same surface | Runtime operators and developers |
| Review and experiment | Behavioral findings require an observed run; fresh subagents by default; premise checks; benchmark limiter and sanity checks in `experiment` | Reviewers and experiment runners |
| Microsite and visuals | Social unfurl cards enabled by default and `umf.visual` diagram bias | Microsite and guide authors |

## Breaking Changes and Required Actions

- `workflows/actions/` and `workflows/activities/*/actions/` are removed; their contracts now live in `workflows/modes/` and `workflows/references/`. Any custom tooling or prompts referencing those paths must update to the mode or reference file.
- `example*.md`, `README.md`, `input-gates.yml`, `exit-gates.yml`, and `enforcer.md` under `workflows/activities/` are no longer included in the packaged skill bundle (`skills/helix/references/`). They remain in source checkouts of the repository.

## Migration or Rollback Guidance

Pin `v0.26.0` to return to the previous release.

## Known Issues and Support

- Open a GitHub issue in the HELIX repository for support.

## References

- Deployment checklist: [deployment-checklist.md](/artifacts/deployment-checklist/)
- Pull requests: #141, #142, #143, #144, #145, #146, #147
- Release changes: https://github.com/DocumentDrivenDX/helix/compare/v0.26.0...v0.27.0
- Bundle publication: `.github/workflows/release-genie-bundle.yml`
