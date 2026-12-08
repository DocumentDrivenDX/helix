---
title: "Product Microsite IA"
slug: product-microsite-ia
generated: true
aliases:
  - /reference/glossary/concerns/product-microsite-ia
---

**Category:** Documentation & Demos · **Areas:** site, docs, frontend

## Description

## Category
microsite

## Areas
site, docs, frontend

## Boundary

Owns site IA, reader paths, navigation state, and visual-explanation rules; `hugo-hextra` owns stack mechanics (social cards, diagram rendering).

## Components

- **Audience & paths**: evaluators, first-time/active users, contributors; conversion (answer → proof → action → reference) and trust paths (claims, examples, source artifacts, operational proof)
- **IA & nav**: top-level sections, orienting landings, sidebar hierarchy, page outline, current/sibling context, desktop sidebar + mobile drawer + touch targets

## Constraints

- **Homepage first viewport**: state *what* before *how*; expose product/category, audience, value, and clear next action without clicking away.
- **Four reader modes, separated IA** (names flexible, never flatten into one tree): **Evaluate** (Why/proof/examples), **Start** (Getting Started/install/recipes/platforms), **Decide** (Concepts/flow/artifact types), **Operate** (Reference/commands/concerns/source artifacts).
- **Intent-driven nav**: reflect user intent, not internal layout; section landings orient before linking deeper.
- **Artifact & reference catalogs**: answer "what next?" before "what files exist?" Order by activity, show core first, keep supporting visibly secondary (lighter styling/disclosure/divider) yet discoverable under parent activity in one nav model; avoid opaque global buckets.
- **Two-nav hierarchy**: left nav = site hierarchy + active state exposing key leaves without abstract detours; right nav = current-page headings only, visibly subordinate with no competing decoration. Leaf pages preserve section/parent/sibling context; generated pages use deterministic order, stable active state, and human-readable titles.
- **Metadata & social cards**: every page has title, description, and social card (`hugo-hextra`, Social Preview); Slack share of home shows product name, description, and image.
- **Minimal overrides**: custom layout/CSS only when framework cannot express hierarchy, state, or responsiveness.
- **Verification**: desktop + mobile screenshots (home, sections, deep reference): zero clipping/overlap/cramped controls, valid active left-nav on all generated types, current-page-only right nav, core reachable without expanding supporting-only categories, full mobile parity.

## Graphical Explanation

Show before telling: how-it-works pages lead with a `umf.visual` diagram, then prose.

- Match form to question (`workflows/references/visuals.md`): flow (parts/stages), sequence (ordered actors), state (lifecycles), structure (data/containment), comparison (options), metric (numbers).
- Every diagram needs caption (question + takeaway), descriptive alt text, and text-version link. Render from repo sources, never hand-drawn SVG (`hugo-hextra`, Diagrams). Home shows main flow/structure or includes one in its social card.
- **Opt-out**: `diagrams: none, <reason>` in front matter (changelogs, one-command how-tos). Default, not quota—remove decorative diagrams.

## When to use

Public product, flow, platform, or dev-tool microsites (especially generated references, artifact catalogs, demos, evaluator+user docs). Skip for internal docs, single-file READMEs, or repos without a public microsite.

## Artifact Impact

- none beyond `concerns.md`, which records the selection

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements

- Define the primary reader modes before defining the navigation tree.
- State which top-level pages answer evaluation, onboarding, flow,
  reference, and proof questions.
- Identify the pages that must be reachable without opening an abstract
  grouping page.
- Specify the relationship between global navigation, section sidebar, and
  page-local outline.
- Define which content is core and which content is supporting.
- Define how generated pages inherit title, weight, parent, active state, and
  sibling context.

## Design

### Homepage

- Use one clear product/category headline.
- Put the product's durable value in the first supporting sentence.
- Keep the hero action path focused: one primary action and one secondary
  proof or explanation path.
- Show the product's main flow or structure as a captioned `umf.visual`
  diagram below the hero, or in the social card, rather than describing it
  in feature-card copy alone.
- Make the first viewport expose a hint of the next section so the page does
  not feel like a sealed landing card.

### Section Landing Pages

- Start with the user question the section answers.
- Show the most important child pages as direct links.
- Use grouping only after the reader can see the core choices.
- Do not use generic category labels unless the page explains why they matter.

### Sidebar IA

- A sidebar is a map of where the reader is in the site.
- It must expose current page, parent page, important siblings, and nearby next
  choices.
- It must not be a second table of contents; the right nav already handles
  current-page headings.
- The active page must remain visible on every leaf page.
- Parent sections should remain expanded when a child is active.
- Core leaf pages should be visible by default.
- Supporting leaf pages may sit behind an inline expandable region when there
  are too many to show at once.

### Artifact Catalogs

- Activity order is usually the strongest ordering mechanism because it maps
  to when users need the artifact.
- Core artifacts appear before supporting artifacts inside each activity.
- Supporting artifacts should have lighter visual weight, smaller labels, or a
  divider. They should not be moved into a separate global hierarchy that hides
  them from activity context.
- Artifact pages should show role, activity, upstream/downstream relationships,
  and a concrete example when available.
- Catalog index pages should help the reader choose, not just enumerate.

### Right Navigation

- Right nav is page-local. It lists headings from the current page only.
- It should be visually quiet and should not use decorative gradients,
  oversized controls, or footer treatment that competes with content.
- "Scroll to top" affordances must have normal spacing and must not appear as
  broken nav content.

## Implementation

- Prefer framework-native navigation primitives when they can express the IA.
- Add custom generation only where deterministic page relationships are needed.
- Store navigation role in frontmatter when generation needs it:
  `activity`, `artifactRole`, `weight`, `prev`, `next`, and parent section.
- Keep generated URLs stable across reorganizations unless a redirect is added.
- Generate section index pages and leaf pages from the same source ordering.
- Treat CSS as a presentation layer over an explicit content model, not as the
  source of IA.

## Testing

- Desktop screenshot: homepage, section landing page, core leaf page,
  supporting leaf page.
- Mobile screenshot: same set with nav drawer opened where relevant.
- State assertions: active left-nav item, expanded parent, right-nav headings,
  absence of duplicate current-page nav.
- Link assertions: core pages reachable from landing page and sidebar;
  supporting pages reachable from parent activity.
- Diagram assertions: each embed has alt text, a caption, and a text-version
  link; each how-it-works page opens with a diagram or records an opt-out.
- Preview assertions: the built home page has the social preview tags and the
  card image URL returns 200 at 1200 x 630 (`hugo-hextra`, Verification).
- Visual assertions: no clipped nav labels, no overlapping scroll controls,
  no decorative nav treatment that looks like content.

## Quality Gates

- Site IA has a named reader mode for every top-level section.
- The primary sidebar and page-local outline have distinct jobs.
- Core pages are visible without unrelated drilldown.
- Supporting pages are secondary but discoverable.
- Generated reference pages preserve context and active state.
- Diagrams come from sources in the repository and every omission has a
  recorded reason.
- Shared links unfurl with a title, description, and 1200 x 630 raster image.
- Screenshot review passes on desktop and mobile before release.
