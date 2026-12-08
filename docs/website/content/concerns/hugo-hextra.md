---
title: "Microsite (Hugo + Hextra)"
slug: hugo-hextra
generated: true
aliases:
  - /reference/glossary/concerns/hugo-hextra
---

**Category:** Documentation & Demos · **Areas:** all

## Description

## Category
microsite

## Areas
all

## Boundary

`hugo-hextra` owns the **site stack and publishing mechanics** (Hugo extended, Hextra module, config, OG cards, `umf.visual` diagrams, Playwright E2E, GitHub Pages CI); **`product-microsite-ia`** owns site structure (sections, navigation, reader paths).

## Components

- **SSG & theme**: Hugo extended (pinned in CI, never PATH) + Hextra (`github.com/imfing/hextra`) as Hugo Module (`website/go.mod`, `go.sum`; no git submodules or copies).
- **Content**: Markdown + YAML frontmatter in `content/` (GitHub-readable without theme); `weight`, `prev`/`next`, `_index.md` per section.
- **Diagrams & OG**: `umf.visual` JSON sources (CONTRACT-083, `DocumentDrivenDX/umf-visual`) via `@ux-builder/visuals` (`workflows/references/visuals.md`) → `static/diagrams`; build-time `1200×630` raster PNG/JPEG card (`<5 MB`) + meta tags in `layouts/_partials/custom/head-end.html`.
- **Deploy & E2E**: GitHub Pages via GitHub Actions; Playwright (`website/e2e/`, `website/package.json`) with snapshots.

## Constraints

- **Config & styling**: `enableGitInfo: true` (CI checkout **MUST** use `fetch-depth: 0`), `goldmark.renderer.unsafe: true`, `enableRobotsTXT: true`, `markup.highlight.noClasses: false`, trailing-slash `baseURL`, `params.description`, `params.ogImageAlt`, `params.editURL` (`website/content`). Use Hextra `hx-` classes (no custom CSS unless Hextra cannot do it), `relref`/`ref` (no hardcoded URLs), and sync microsite in the same pass as governing-artifact changes.
- **Pages, shortcodes & spacing**: Home (`content/_index.md`, `layout: hextra-home`), Getting Started (`content/docs/getting-started.md`), Core Concepts (`content/docs/<topic>/_index.md`), CLI Reference (`content/docs/cli/_index.md`), Demo (`content/docs/demos/_index.md`). Use Hextra shortcodes (`hextra/hero-*`, `hextra/feature-grid`/`feature-card`, `cards`/`card`, `tabs`/`tab`, `icon`); custom `layouts/shortcodes/` only when uncovered (e.g., `asciinema.html`). Spacing: headline `hx-mt-6 hx-mb-6`, subtitle `hx-mb-12`, CTA `hx-mb-12` + `<div class="hx-mt-8"></div>` before feature grid (**never** `hx-mb-6`), `hx-mt-16` before below-fold; top-row cards `hx-aspect-auto md:hx-aspect-[1.1/1] max-md:hx-min-h-[340px]` + `radial-gradient(ellipse at 50% 80%,rgba(72,120,198,0.15),hsla(0,0%,100%,0))`.
- **Social preview (unfurl)**: Hextra omits image OG/Twitter tags — inject via `layouts/_partials/custom/head-end.html` with zero duplicates vs theme tags. Emit **exact-once**: `<title>`, meta `description`, `og:title`, `og:description`, `og:type` (`website` home / `article` other), `og:url`, `og:site_name`, `og:image` (absolute `https://`), `og:image:alt`, `og:image:width` (`1200`), `og:image:height` (`630`), `twitter:card` (`summary_large_image`). Precedence: frontmatter `image`/`imageAlt` (resource or `static/`) → `static/og-default.png` (raster PNG/JPEG, never SVG). Generate `og-default.png` before `hugo` from repo sources (title, tagline, `umf.visual` diagram or `DESIGN.md` tokens) via `resvg --width 1200 --height 630` or `sharp`; record commit-vs-CI policy in TD.
- **Diagrams**: in-repo sources (`docs/helix/visuals/src/`); render `<id>.svg` + `<id>.md` before `hugo` (`node --import tsx scripts/doc-diagrams.mjs <src> <out> [--theme <name>]`, ref `apps/studio/scripts/doc-diagrams.mjs`), failing on text-fit/crossing/contrast findings. Mount via `module.mounts` to `static/diagrams`; embed via `diagram` shortcode (`name`, `alt`, `caption`, text link; ref `website/layouts/shortcodes/diagram.html`). Never hand-draw SVG; how-it-works pages need a diagram or opt-out (`diagrams: none, <reason>`).
- **CI & verification**: CI (main tests + tags + dispatch) installs pinned Hugo extended + Go → `fetch-depth: 0` → renders diagrams + `og-default.png` → `hugo --gc --minify` in `website/` → deploys GitHub Pages → post-deploy `curl -sI` on home `og:image` verifies 200, `image/png` or `image/jpeg`, `<5 MB` (`file`/`identify`: `1200×630`). Pre-merge + Playwright (`website/e2e/`) verify exact-once OG tags, frontmatter `image` override, diagram alt/caption/text-link & opt-outs, hero/cards, doc headings, nav links, snapshots.

## Drift Signals (anti-patterns to reject in review)

- CLI, artifact type, feature spec, or install changed without updating microsite/glossary; demo not in `website/static/demos/`
- `hx-mb-6` between CTA buttons and feature grid (`hx-mb-12` + `hx-mt-8`); custom CSS where `hx-` suffices; missing `_index.md`; hardcoded URLs instead of `relref`/`ref`
- Missing/relative/SVG `og:image`, or duplicate OG tags
- Hand-drawn SVG; diagram missing source/alt/caption/text version; how-it-works page lacking diagram and opt-out

## When to use

Public-facing documentation sites (search, responsive layout, dark mode, navigation with minimal config). Do **not** select for internal or API-only projects without a public documentation site.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: website/ layout, pinned theme/Hugo versions, Hugo config (enableGitInfo, unsafe HTML); Hugo Modules and GitHub Pages deploy choices, default social card generation, diagram sources and render script location

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Define the site's target audience and what content they need
- List the documentation sections required (at minimum: getting started, concepts, CLI reference)
- Determine whether demo recordings are needed (see `demo-asciinema` concern)
- Decide on deployment target (default: GitHub Pages at `<org>.github.io/<project>`)

## Design
- Site lives in `website/` subdirectory — not the repo root
- Use Hugo Module system for Hextra theme (`go.mod` + `go.sum`)
- Navigation structure defined in `hugo.yaml` `menu.main` section
- Content hierarchy mirrors sidebar navigation — `_index.md` files create sections
- Prefer Hextra shortcodes over custom HTML for maintainability
- Static assets (images, recordings, downloads) go in `website/static/`
- Custom shortcodes only when Hextra has no equivalent

## Implementation
- Initialize with `hugo new site website` then add `go.mod` with Hextra import
- Pin Hextra version in `go.mod` — update deliberately, not automatically
- Pin Hugo version in CI — use the same version locally and in GitHub Actions
- Every content page needs YAML frontmatter with at minimum `title` and `weight`
- Section index pages (`_index.md`) use `cards` shortcode to link child pages
- Home page uses `layout: hextra-home` with hero and feature-grid shortcodes
- Menu items use `pageRef` for internal links, `url` for external (GitHub icon)
- Set `params.editURL.base` to enable "Edit this page" links
- Add `layouts/_partials/custom/head-end.html` with the social preview tags and
  generate `static/og-default.png` at build time (concern.md, Social Preview)
- Set `description` in each page's front matter; add `image` and `imageAlt`
  when a page deserves its own card
- Draw structure, flow, state, and comparison as `umf.visual` diagrams from
  sources in the repository and embed them with a `diagram` shortcode
  (concern.md, Diagrams)
- Keep content readable as plain markdown — someone reading on GitHub should
  understand the docs even without Hextra rendering

## Content Authoring
- Write for the getting-started reader first — assume no prior knowledge of the project
- Getting Started page must get a user from zero to working in under 5 minutes
- CLI Reference must document every command with examples
- Use `tabs` shortcode for platform-specific instructions (macOS/Linux/Docker)
- Use `cards` shortcode for index pages that link to child content
- Embed terminal recordings with `asciinema` shortcode (see `demo-asciinema` concern)
- Include version badge on homepage hero using `hextra/hero-badge`
- Feature cards should each describe one capability with a concrete benefit

## Artifact-to-Docs Sync

The microsite must reflect the current state of the project's governing
artifacts. When artifacts are created, renamed, removed, or materially
changed, the corresponding microsite pages must be updated as part of the
same evolution or build pass.

### What triggers a docs update

Any change to a HELIX artifact that is surfaced on the microsite:
- New or renamed CLI commands → update CLI Reference
- New, renamed, or removed features → update glossary/artifacts page
- Changed activities, authority hierarchy, or workflow rules → update workflow page
- New or changed artifact types → update glossary/artifacts with description
  from `workflows/activities/*/artifacts/<name>/meta.yml` (description field)
  and `workflows/activities/*/artifacts/<name>/prompt.md` (Purpose section)
- New or changed concerns → update glossary/concerns page
- Changed install process → update Getting Started
- New demo reels → update Demos page and copy cast/video files to
  `website/static/demos/`

### Glossary generation from artifact metadata

Each HELIX artifact type has structured metadata at
`workflows/activities/<NN>-<activity>/artifacts/<name>/`:

| File | What it provides |
|------|-----------------|
| `meta.yml` | Name, description, dependencies, validation rules, relationships |
| `prompt.md` | Purpose section — 2-3 paragraphs explaining what the artifact is, why it matters, and how it fits the authority hierarchy |
| `template.md` | The structure to fill in |
| `example.md` | A concrete example |

The artifacts catalog page
must include a substantive description for each artifact — not just a one-line
purpose. Pull the description from `meta.yml` and the Purpose section of
`prompt.md`. The reader should understand what each artifact is, when to
create one, and how it relates to artifacts above and below it in the
authority hierarchy.

### When evolve or frame changes artifacts

When the HELIX skill runs `evolve` or `frame` mode and creates or modifies a
governing artifact that is documented on the microsite, the agent must also
update the corresponding microsite page. This is not a separate task — it is
part of completing the evolution. The concern makes this a requirement, not a
suggestion.

Specifically:
- If a new artifact type is added to `workflows/activities/`, add it to the
  glossary artifacts page with its description from `meta.yml`/`prompt.md`
- If an artifact's purpose or scope changes, update the glossary entry
- If a skill mode is added or its behavior changes, update the relevant
  reference page
- If installation steps change, update Getting Started

## Testing
- Playwright e2e tests in `website/e2e/` verify page loads and navigation
- Screenshot snapshot tests catch visual regressions after theme updates
- Test every section landing page and the homepage
- Run `hugo --gc --minify` locally before pushing to catch build errors
- After Hextra version bumps, run screenshot update and review diffs

## Quality Gates
- `hugo --gc --minify` builds without errors or warnings
- `playwright test` passes (if e2e tests exist)
- No broken internal links (Hugo reports these as build warnings)
- Content files have valid YAML frontmatter
- The Verification list in `concern.md` passes: preview tags, card image
  size and status, diagram embeds, render script

## Deployment
- GitHub Actions deploys on successful test + push to main
- Hugo build uses `--gc --minify` with `HUGO_ENVIRONMENT=production`
- Checkout must use `fetch-depth: 0` for git-based last-modified dates
- Cache Hugo modules in CI for faster builds
- Enable concurrent deployment protection to prevent race conditions
