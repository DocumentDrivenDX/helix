# Concern: Product Microsite IA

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
