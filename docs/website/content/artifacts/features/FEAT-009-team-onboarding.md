---
title: "Feature Specification: FEAT-009 — Team Onboarding Workflow"
slug: FEAT-009-team-onboarding
weight: 80
activity: "Frame"
source: "01-frame/features/FEAT-009-team-onboarding.md"
generated: true
collection: features
---

> **Example from HELIX's own docs.** This generated page comes from `docs/helix/`. Use it to see the method in practice; start with the [artifact-type catalog](/artifact-types/) for reusable templates. Historical plans and reports may describe retired architecture.

> **Source identity** (from `01-frame/features/FEAT-009-team-onboarding.md`):

```yaml
ddx:
  id: FEAT-009
  authoring:
    home: repo
  depends_on:
    - helix.prd
    - FEAT-007
    - FEAT-008
  review:
    self_hash: 90e65b4d6802dc4d1413d4134b47835dc9cc8376d2a06a93f8e4a60f886181cf
    deps:
      FEAT-007: d7f507487425873506f2953e58566d946b06d2614a523ebeb9e1e0f68ff71231
      FEAT-008: 5f84004f080f8d69c84ce1bb208e26461a53bb6063b471658da0d4934ec39214
      helix.prd: 703d5ebaa378d037fd5ff6cbdf43e015ee014ca6a29b5df0b4c67ba9b117a510
    reviewed_at: "2026-05-15T04:11:24Z"
```

# Feature Specification: FEAT-009 — Team Onboarding Workflow

**Feature ID**: FEAT-009
**Status**: Draft
**Priority**: P1
**Owner**: HELIX maintainers

## Overview

HELIX must be teachable without its creator present. This feature defines
the onboarding experience for new team members: a getting-started guide, a
guided first-project template, and self-documenting work items that explain why
each one exists and what context it draws from.

Transferability is a critical risk identified in the product vision. If HELIX
only works when its creator is present to explain the methodology, it cannot
scale to teams or serve as a consultable product.

## Problem Statement

- **Current situation**: The methodology is documented across Vision, PRD,
  feature specs, workflow actions, and AGENTS.md. A new user must piece
  together the mental model from scattered sources. There is no guided
  onboarding path.
- **Pain points**:
  1. New users don't know where to start or in what order to read docs.
  2. Without guided practice, users misuse HELIX as a prompt library or skip
     the planning artifacts entirely.
  3. The connection between artifacts (vision → specs → work items → code) is not
     obvious without explanation.
  4. Work items don't explain themselves — a new user looking at one doesn't
     understand why it exists or what upstream context governs it.

## Functional Requirements

### FR-1: Getting-Started Guide

A structured guide (in the microsite and as a standalone markdown) that walks
a new user through:

1. Installing HELIX for their runtime (`docs/install/README.md`).
2. Understanding the artifact hierarchy at a conceptual level.
3. Running `/helix frame` to initialize a project.
4. Planning a first change with `/helix check` and making its work items
   execution-ready with `/helix polish`.
5. Handing the plan to the runtime to execute and watching it work.
6. Intervening directly (editing a spec, changing the plan).

### FR-2: Guided First-Project Template

A template project (e.g., a simple CLI tool or web app) pre-populated with:

- A starter Vision and PRD.
- One or two feature specs with acceptance criteria.
- A concerns file with a common tech stack.
- A pre-written plan of work items ready for the runtime to execute.
- Commentary explaining each artifact's purpose and how they connect.

The template must be initializable via `/helix frame`.

### FR-3: Self-Documenting Work Items

When HELIX generates a work item in a plan (via `/helix design` or
`/helix polish`), the item must include a brief explanation of:

- Why this item exists (which upstream artifact or user action created it,
  and the artifact it traces to).
- What context it draws from (which specs, designs, and concerns govern it).
- How it connects to other items (dependencies, parent plan).

This is partially addressed by the context digest (FEAT-006) but should be
human-readable, not just agent-optimized.

### FR-4: Methodology Overview Page

A single-page methodology overview suitable for the microsite that covers:

- The double-helix metaphor.
- The progressive abstraction layers.
- The activities (Discover → Frame → Plan → Build/Iterate → Polish).
- The multi-directional workflow (changes can enter at any layer).
- When to use which command.

## Non-Functional Requirements

### NFR-1: Time to Productivity

A developer familiar with Git and AI coding tools should be able to
initialize a project, plan work items, and hand the plan to a runtime within 30 minutes
of starting the getting-started guide.

### NFR-2: No Creator Dependency

The onboarding materials must be sufficient for a new user to become
productive without live coaching from the HELIX creator.

## Acceptance Criteria

1. Getting-started guide exists in the microsite and covers install through
   handing a first plan to a runtime.
2. Guided first-project template initializable via `/helix frame`.
3. Work items generated by design/polish include human-readable context
   (not just machine context digests).
4. Methodology overview page exists on the microsite.
5. A new developer can follow the getting-started guide and have a working
   HELIX project within 30 minutes (validated by user testing).

## Constraints

- Must work with the existing plugin packaging (FEAT-004).
- Template project must not depend on external APIs or services.

## Out of Scope

- Video tutorials (future work — complement the asciinema demos).
- Structured pairing protocol (defer to documentation for now).
