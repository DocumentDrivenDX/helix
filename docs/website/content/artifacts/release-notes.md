---
title: "Release Notes — HELIX v0.29.0"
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

# Release Notes — HELIX v0.29.0

## Release Scope

- Release identifier: `v0.29.0`
- Release date: 2026-12-17
- Previous release: `v0.28.0`
- Scope: service-offering support, usability walkthroughs, and context digest scripts that run without a tracker.
- Release owner: HELIX maintainer, publishing through the release PR workflow.

## Audience and Channels

| Audience | Impact | Channel |
|----------|--------|---------|
| Teams that sell a service to clients | A `service-offering` profile and ten new artifact types cover the service from buyer to launch | HELIX plugin and skill bundles |
| Existing HELIX users | Existing markers need no change; the ten types also join the default `software-delivery` catalog | HELIX plugin and skill bundles |
| UX researchers and reviewers | A walkthrough reference and three usability session templates | HELIX plugin and skill bundles |
| HELIX contributors | Context digest scripts and the evaluation harness change | Source checkout |

## Highlights

- **Define a service offering (#154).** The new `service-offering` profile governs a service you deliver to clients: what it commits to, its scope, access, delivery, packages, price, pilot, and launch. It selects 15 artifact types. Ten are new: `buyer-persona`, `offering-definition`, `scope-catalog`, `risk-and-access-model`, `delivery-model`, `service-packages`, `pricing-model`, `pilot-plan`, `engagement-template`, and `go-to-market-plan`. All of them live together under the flow root. Plain requests to define, package, price, pilot, or launch a service for clients load the skill.
- **Pilot results before sales claims (#154).** The pilot plan records each actual result against its target, the evidence, who made the final decision, and when. Sales claims change only after that. The go-to-market plan compares planned client starts each month with available onboarding slots.
- **Usability walkthroughs (#152).** A reference for walking a running app's journeys, with facilitator, consent, and observation templates.
- **Context digest scripts run without a tracker (#153).** `refresh_context_digests.py` now only reports; its `--apply` option is gone.

## Required Actions Summary

- None for existing flows. To use the new profile, add a flow with `profile: service-offering` to `.helix.yml`.
- If a script calls `refresh_context_digests.py --apply`, remove that option.

## Changes and Fixes

| Area | What changed | Who is affected |
|------|--------------|-----------------|
| Service offerings | New profile, ten artifact types, routing, authority order, and a site page | Teams defining a service |
| Default catalog | The ten new types also join `software-delivery`, under `docs/helix/` | All HELIX adopters |
| `frame` mode | No longer asks a flow for concerns or principles when its profile does not select them, which includes `technology-atlas` | Atlas and offering flows |
| Runbooks | A runbook with `ddx.scope: procedure` covers one recurring procedure instead of a deployed system; other runbooks are unchanged | Runbook authors |
| Usability | Walkthrough reference and three session templates | UX researchers and reviewers |
| Context digests | Scripts ask for `--tracker <path>` when the default tracker file is missing; `--apply` is removed | HELIX contributors |
| Evaluation | `run-eval.py` counts blocking findings from the instance validator; before, its `validate_instance` check could not fail | HELIX contributors |

## Breaking Changes and Required Actions

- `refresh_context_digests.py --apply` is removed. The script is in the source repository and is not part of the plugin package.

## Migration or Rollback Guidance

Pin `v0.28.0` to return to the previous release. That release does not have the `service-offering` profile, so a marker that names it will not resolve there.

## Known Issues and Support

- The instance validator reads one document at a time. It does not check that a package cites a real `SVC` number or that planned client starts match the delivery model. Ask the skill to `align` the flow for those comparisons.
- `present` has no preset slide plan for the ten new types.
- One browser test of the HELIX website, "thesis page describes the document method", fails. It does not affect the plugin.
- Open a GitHub issue in the HELIX repository for support.

## Release v0.28.0

`v0.28.0` was published on 2026-12-11 without an entry in this file.

- **Pi support (#150):** HELIX installs as a Pi package.
- **Restored safeguards (#149):** rules for autonomy, concern loading, experiments, and live environments that #146 had dropped.
- **Architecture visuals:** the architecture type uses `umf.visual` 1.5.0 flow and architecture diagrams.

## References

- Deployment checklist: [deployment-checklist.md](/artifacts/deployment-checklist/)
- Pull requests: #152, #153, #154; for v0.28.0, #149, #150
- Release changes: https://github.com/DocumentDrivenDX/helix/compare/v0.28.0...v0.29.0
- Bundle publication: `.github/workflows/release-genie-bundle.yml`
