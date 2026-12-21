---
title: "Release Notes: HELIX v0.31.0"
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

# Release Notes: HELIX v0.31.0

## Release Scope

- Release identifier: `v0.31.0`
- Release date: 2026-12-21
- Previous release: `v0.30.0`
- Scope: one standard for code comments and suppressions, with a small check on the lines a change adds.
- Release owner: HELIX maintainer, publishing through the release PR workflow.

## Audience and Channels

| Audience | Impact | Channel |
|----------|--------|---------|
| Teams that build and review code with HELIX | Build and review hold added comments and lint suppressions to one standard | HELIX plugin and skill bundles |
| Projects with CI | The build gate has a `comment_standard` check that CI can run on a change | HELIX plugin and skill bundles |
| Hosts that cannot run scripts | The same contract is described for a by-hand pass | HELIX plugin and skill bundles |

## Highlights

- One standard for comments and suppressions (#174). Comments stay under 1% of lines. The allowlist covers URL quirks, Rust `SAFETY`, governing-artifact anchors, external API documentation, license and build directives, and suppressions that give a reason.
- `check-comments.py` judges the lines a change adds (#174). It needs only the Python standard library and Git. It exits 0 when clean, 1 with findings and 2 when it cannot resolve the change.

## Required Actions Summary

- Nothing changes for existing lines.
- If you run the build gate, expect the new check on added lines. It needs a base revision: `check-comments.py --base <rev>`, or `--repo-wide` to judge every file.
- In CI, fetch full history and pass the event's base revision. That is the pull request base or the previous push tip. A new branch uses the default branch.
- A public library can allow documentation comments with `--public-api GLOB`.

## Changes and Fixes

### Features

| Area | What changed | PR |
|------|--------------|----|
| Principles and concerns | One comment and suppression standard across the principles and the language and quality concerns | #174 |
| Review mode | The review pass reads added comments and suppressions against the standard | #174 |
| Build gate | `comment_standard` check on the diff, with a by-hand route in the scripts reference | #174 |

### Validators and Tooling

| Area | What changed | PR |
|------|--------------|----|
| `check-comments.py` | New tripwire for comments and suppressions on added lines; reports counts of checked and skipped files | #174 |

## Breaking Changes and Required Actions

- The build gate now includes `comment_standard`. A change that adds a comment outside the allowlist, or a suppression without a reason of at least two words, fails it.

## Migration or Rollback Guidance

Pin `v0.30.0` to return to the previous release. No file formats change.

## Known Issues and Support

`check-comments.py` is a tripwire for honest mistakes on added lines. It is not proof that a change meets the standard and it does not defend against evasion. The review pass is authoritative, and native linters still own suppression and commented-out code enforcement.

- It recognizes a fixed set of comment and suppression forms. Annotations and pragmas such as `@Suppress`, `@SuppressWarnings` and `#pragma warning disable`, and docstrings, are left to review.
- Any added comment that contains a URL passes, including a commented-out line with a URL.
- Lines inside multi-line strings, docstrings, templates or heredocs that look like comments are flagged.
- A suppression wrapped over several lines of a block comment is flagged even with a reason. Put the directive and reason on one line, or confirm it by hand.
- `--public-api` does not exempt Go doc comments. Confirm those by hand.
- With Git clean filters, line numbers refer to the lines Git stores.
- Open a GitHub issue in the HELIX repository for support.

## References

- Deployment checklist: [deployment-checklist.md](/artifacts/deployment-checklist/)
- Pull request: #174
- Release changes: https://github.com/DocumentDrivenDX/helix/compare/v0.30.0...v0.31.0
- Bundle publication: `.github/workflows/release-genie-bundle.yml`
