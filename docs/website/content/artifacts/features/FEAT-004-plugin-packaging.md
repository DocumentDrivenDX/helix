---
title: "Feature Specification: FEAT-004 - Plugin Packaging"
slug: FEAT-004-plugin-packaging
weight: 40
activity: "Frame"
source: "01-frame/features/FEAT-004-plugin-packaging.md"
generated: true
collection: features
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `01-frame/features/FEAT-004-plugin-packaging.md`):

```yaml
ddx:
  id: FEAT-004
  authoring:
    home: repo
  depends_on:
    - helix.prd
    - FEAT-013
  review:
    self_hash: 47becbfdcc27c6c7cda3ea4c9f2edd049f313c4fa2063325f6dc6816129cdc82
    deps:
      helix.prd: e11b46de6300cc84460245fcfd6739210ce38406a76f90e32d26685938302eb1
    reviewed_at: "2026-06-14T02:49:03Z"
```

# Feature Specification: FEAT-004 - Plugin Packaging

**Feature ID**: FEAT-004
**Status**: Draft
**Priority**: P1
**Owner**: HELIX maintainers

## Overview

HELIX ships as a plugin: the `helix` routing skill, the shared workflow
resources under `workflows/`, and the plugin manifests for each supported
agent runtime. HELIX ships no CLI and no installer script; a runtime discovers
the skill through the plugin manifest, and queue control and execution belong
to that runtime.

## Problem Statement

- **Current situation**: Without a manifest, a runtime has no way to discover
  the skill or to reason about HELIX as one versioned package. Hand-made
  symlinks into a checkout break when the checkout moves, and a new skill stays
  invisible until someone repeats the manual step.
- **Pain points**:
  1. Silent skill discovery failures: a skill exists on disk but is not
     registered.
  2. Absolute paths tie an install to one checkout location.
  3. No version and no manifest, so a runtime cannot treat HELIX as a coherent
     package.
  4. Enterprise and multi-repo deployments have no standard distribution path.
- **Desired outcome**: `claude --plugin-dir ./path-to-helix` (or a plugin
  install) makes the `helix` skill and the shared resources available
  immediately, with no symlinks, no installer, and no absolute paths.

## Design

### Plugin layout

The HELIX repo root is the plugin. The repository's marketplace entry and
`--plugin-dir` load it as it is, and `scripts/build-plugin-package.sh`
assembles a self-contained package from it for hosts that need one:

```
helix/                              # plugin root
├── .claude-plugin/
│   ├── plugin.json                 # Claude Code manifest
│   └── marketplace.json            # marketplace entry for this repository
├── .codex-plugin/
│   └── plugin.json                 # Codex manifest
├── .antigravity-plugin/
│   └── plugin.json                 # Antigravity manifest
├── skills/
│   └── helix/                      # the single public skill
│       ├── SKILL.md
│       ├── scripts/                # optional tools with by-hand routes
│       └── references/             # generated from workflows/, built package only
├── workflows/                      # methodology and catalog source
├── hooks/
│   └── hooks.json                  # auto-loaded; declares no hooks
├── assets/
│   └── logo.svg
└── PACKAGE-SOURCE.json             # provenance, written by the builder
```

`skills/helix/references/` is generated package output. It is not committed on
`main`; the builder materializes it from `workflows/` so that a skill installed
from the built package resolves its references inside its own directory.

### Manifest (`plugin.json`)

The Claude Code manifest names the package and points at the skills directory:

```json
{
  "name": "helix",
  "version": "<release version>",
  "description": "HELIX methodology, artifact catalog, and routing skill for AI-assisted development.",
  "author": { "name": "DocumentDrivenDX", "url": "https://github.com/DocumentDrivenDX" },
  "repository": "https://github.com/DocumentDrivenDX/helix",
  "license": "MIT OR Apache-2.0",
  "skills": "./skills/"
}
```

Key decisions:
- `skills` is `./skills/`; the `helix` skill is discovered from it.
- The Claude Code, Codex, and Antigravity manifests carry the same name and
  version, and the marketplace entry carries the same version.
- `hooks/hooks.json` is auto-loaded, so the manifest must not also declare it.
- There is no `bin/` directory and no `commands/` directory: HELIX ships a
  skill, not a command-line tool.

### Resource resolution

A source or full-repository install (the marketplace entry, which installs
from the git repository, or `--plugin-dir`) resolves shared resources from
`workflows/`; a built package resolves them from the skill's own `references/`
directory (see §Catalog Resolution in the skill). The packaged references must match
`workflows/` exactly.

### Installation modes

| Mode | Mechanism | Use case |
|------|-----------|----------|
| Plugin (local) | `claude --plugin-dir /path/to/helix` | Development and daily use |
| Plugin (installed) | `claude plugin install helix@helix` | Distribution through a marketplace |
| Plugin (project) | `.claude/settings.json` with plugin reference | Team: checked into adopting repos |

### Skill namespacing

When installed as a plugin, the skill is namespaced as `/helix:helix`. The
unqualified name (`/helix`) continues to work when no other plugin provides a
conflicting skill name.

## Requirements

### Functional Requirements

1. The HELIX repo must contain a `.claude-plugin/plugin.json` manifest that
   declares HELIX as a Claude Code plugin, and matching Codex and Antigravity
   manifests.
2. The `helix` skill must be discoverable through the plugin's `skills/`
   directory without manual symlink installation.
3. Shared resources must be available to the skill from `workflows/` in a
   source or full-repository install, and from the generated
   `skills/helix/references/` directory in a built package.
4. Changing the skill source must take effect in the next runtime session, after
   the package is rebuilt when the host uses a built package, with no installer
   step.
5. The plugin validators must verify plugin layout integrity: manifests exist
   and agree on name and version, `skills` resolves, and the packaged
   references match `workflows/`.
6. The auto-loaded `hooks/hooks.json` must be present, and the manifest must
   not redeclare it.

### Non-Functional Requirements

- **Portability**: The plugin must work regardless of the repo's absolute path.
- **One public skill**: The package exposes `helix` only; modes are routes
  inside it.
- **Testability**: Plugin layout validation must be deterministic and runnable
  in CI.

## User Stories

### US-001: Install HELIX as a plugin [FEAT-004]
**As a** HELIX operator
**I want** to add HELIX to my Claude Code session with `--plugin-dir`
**So that** the skill and shared resources are available immediately

**Acceptance Criteria:**
- [ ] Given a HELIX checkout, when `claude --plugin-dir /path/to/helix` starts,
  then the `helix` skill appears in the skill list.
- [ ] Given the plugin is loaded, when the user invokes `/helix`, then the
  skill executes with access to the shared resources.

### US-002: Ship every runtime from one source [FEAT-004]
**As a** HELIX maintainer
**I want** one build to produce the package for every supported runtime
**So that** the manifests, skill, and references cannot drift apart

**Acceptance Criteria:**
- [ ] Given `scripts/build-plugin-package.sh` runs, then the package contains
  the Claude Code, Codex, and Antigravity manifests, `hooks/hooks.json`, the
  skill, and `PACKAGE-SOURCE.json`.
- [ ] Given the manifests disagree on name or version, when the validator
  runs, then it fails with a clear error.

### US-003: Team distribution via project settings [FEAT-004]
**As a** team lead adopting HELIX for a project
**I want** to declare HELIX as a plugin dependency in `.claude/settings.json`
**So that** all team members get the HELIX skill automatically

**Acceptance Criteria:**
- [ ] Given `.claude/settings.json` references the HELIX plugin, when a team
  member starts Claude Code in the project, then the `helix` skill is
  available.

### US-004: Validate plugin layout [FEAT-004]
**As a** HELIX maintainer
**I want** CI to catch broken plugin layouts before merge
**So that** users never get a plugin that silently fails

**Acceptance Criteria:**
- [ ] Given `tests/validate-skills.sh` runs, when a plugin manifest is missing
  or malformed, then the test fails with a clear error.
- [ ] Given `tests/validate-plugin-package.sh` runs, when the packaged
  references differ from `workflows/`, or `skills/helix/references/` is
  committed on `main`, then it fails with a clear error.

## Edge Cases and Error Handling

- **Plugin loaded without its references**: The skill must fail clearly rather
  than silently producing degraded output.
- **Multiple HELIX versions**: If two plugin directories both provide `helix`,
  the runtime's plugin precedence rules apply. Users should not load two HELIX
  plugins simultaneously.
- **Hooks redeclared**: A manifest that repeats the auto-loaded
  `hooks/hooks.json` makes the plugin refuse to install; the validator rejects
  it.

## Success Metrics

- HELIX is loadable as a Claude Code plugin with zero manual setup beyond
  `--plugin-dir`.
- Plugin layout validation runs in CI and catches broken layouts.

## Constraints and Assumptions

- A built package comes from the repo through `scripts/build-plugin-package.sh`;
  the committed tree holds no generated references.
- The plugin manifest formats follow each runtime's plugin specification.

## Dependencies

- **helix.prd**: PRD packaging requirements
- **FEAT-013**: owns multi-runtime distribution and per-host install
- Claude Code plugin specification (external dependency)

## Out of Scope

- Plugin auto-update mechanism
- Plugin configuration UI
- Enterprise managed-settings distribution

## Open Questions

- What is the right versioning strategy: semver tied to HELIX releases, or an
  independent plugin version?
