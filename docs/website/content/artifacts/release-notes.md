---
title: "Release Notes — HELIX v0.26.0"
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

# Release Notes — HELIX v0.26.0

## Release Scope

- Release identifier: `v0.26.0`
- Release date: 2026-12-03
- Previous release: `v0.25.1`
- Scope: shared editing moves to the docsync plugin, Python is managed with uv and every script is optional, market-readiness gates leave the delivery workflows, and the Python concern recommends ty.
- Release owner: HELIX maintainer, publishing through the release PR workflow.

## Audience and Channels

| Audience | Impact | Channel |
|----------|--------|---------|
| Shared-edit users | Syncing a Markdown file with a doc or Word file is done by the optional docsync plugin, not draftsync | HELIX plugin and skill bundles |
| HELIX adopters | Delivery and release gates no longer ask for market outcomes; every skill script has a by-hand route | HELIX plugin and skill bundles |
| Python projects | The `python-uv` concern checks types with ty instead of pyright | HELIX plugin and skill bundles |
| Reviewers | Review, converge, and verification end with one simplicity question | HELIX plugin and skill bundles |

## Highlights

- Shared edit mode hands syncing to the docsync plugin (DocumentDrivenDX/docsync). HELIX keeps its own rules on top: which side wins, a guard for generated tables, validation after landing, and the changed-file hash list. `tools/draftsync` is removed.
- Python and its dependencies are managed with uv. Using HELIX never requires running code: `workflows/references/without-scripts.md` gives a by-hand route for each skill script.
- Market-readiness gates are removed from the development and release workflows; market outcomes stay out of delivery criteria.
- The `python-uv` concern, `code-shape-ceilings`, and `databricks-apps` now name ty (stable 1.0) as the type checker, with every rule at `error` severity in place of pyright `strict`.
- Review, converge, and the verification completion pass apply one Closing Question, defined in `workflows/modes/review.md`.
- Design reuses UMF schemas and documentor publishes the schema browser. The documentor "How this guide was made" page is removed.

## Required Actions Summary

- If you bind a file with draftsync, move the binding to docsync; the shared-edit mode explains how.
- Python projects that selected `python-uv` should move their type check from `pyright` to `ty check`.

## Changes and Fixes

| Area | What changed | Who is affected |
|------|--------------|-----------------|
| Shared edit | docsync replaces draftsync; `tools/draftsync` removed | Shared-edit users |
| Python | uv manages Python; scripts declare inline dependencies and commit lock files; automatic pip installs removed | Contributors and script users |
| Scripts | Every skill script has a by-hand route; validate reports what it did not run | HELIX users without a runtime |
| Delivery workflows | Market-readiness gates removed | HELIX adopters |
| Concerns | `python-uv` recommends ty; strict mode maps to `[tool.ty.rules] all = "error"` | Python projects |
| Review | One Closing Question closes review, converge, and verification | Reviewers |
| Design | UMF schemas reused in design; schema browser published | Design authors |
| documentor | The "How this guide was made" page is removed; `status` and `site --shots` remain | documentor users |

## Breaking Changes and Required Actions

- `tools/draftsync` and its uv tool are gone. Bindings made with draftsync must move to docsync.
- Projects pinned to pyright through `python-uv` should switch to ty or override the concern locally. ty has no `strict` mode, so `all = "error"` is the closest setting and may flag more than pyright did.

## Migration or Rollback Guidance

Pin `v0.25.1` to return to the previous release.

## Known Issues and Support

- docsync 0.2.0 carries the duplicate-insert fix from the previous release, judging by its code. A live sync was not exercised.
- `tests/test_python_policy.py` is a text and metadata check; it does not show that a by-hand route matches its script.
- Open a GitHub issue in the HELIX repository for support.

## References

- Deployment checklist: [deployment-checklist.md](/artifacts/deployment-checklist/)
- Pull requests: #137, #138, #139
- Release changes: https://github.com/DocumentDrivenDX/helix/compare/v0.25.1...v0.26.0
- Bundle publication: `.github/workflows/release-genie-bundle.yml`
