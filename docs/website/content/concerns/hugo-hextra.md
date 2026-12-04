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

## Components

- **Static site generator**: Hugo (extended edition)
- **Theme**: Hextra (`github.com/imfing/hextra`), imported as a Hugo Module
- **Content format**: Markdown with YAML frontmatter
- **Deployment**: GitHub Pages via GitHub Actions
- **E2E testing**: Playwright with screenshot snapshots
- **Boundary**: `hugo-hextra` owns the site stack; `product-microsite-ia` owns site structure (sections, navigation, reader paths).

## Constraints

- Site content lives in the Hugo `content/` tree of the project's site
- Hugo Module system for theme management — not git submodules, not manual copy
- Hextra theme provides layout, navigation, search, and responsive design — do
  not duplicate what the theme already does
- `go.mod` and `go.sum` in `website/` pin the theme version
- No custom CSS unless Hextra genuinely cannot achieve the design goal
- Markdown content must render correctly without the theme (readable on GitHub)
- `enableGitInfo: true` — Hugo uses git metadata for last-modified dates;
  CI must checkout with `fetch-depth: 0`
- `goldmark.renderer.unsafe: true` — allows raw HTML in markdown for shortcodes
- Hugo version pinned in CI workflow — do not rely on ambient `hugo` from PATH
- Every page emits a social preview (see Social Preview below); a site
  without one is incomplete
- Diagrams are rendered from sources kept in the repository with `umf.visual`
  (see Diagrams below), never hand-drawn SVG
- When governing artifacts change (new features, renamed commands, changed
  workflow rules, new artifact types), the corresponding microsite pages must
  be updated in the same pass — not deferred to a separate task

## Content Guidelines

Every microsite must include at minimum:

| Page | Path | Purpose |
|------|------|---------|
| Home | `content/_index.md` | Hero, value prop, feature grid, CTA |
| Getting Started | `content/docs/getting-started.md` | Install, first-run, quickstart |
| Core Concepts | `content/docs/<topic>/_index.md` | One section per major concept |
| CLI Reference | `content/docs/cli/_index.md` | Complete command reference |
| Demo | `content/docs/demos/_index.md` | Embedded terminal recordings |

### Home page pattern

Use `layout: hextra-home` and Hextra shortcodes. **Spacing is critical** —
the hero section must breathe. Use Hextra's `hx-` Tailwind utilities for
vertical rhythm between hero elements:

```markdown
---
title: Project Name
layout: hextra-home
---

{{</* hextra/hero-badge link="https://github.com/org/repo" */>}}
  <span>Open Source</span>
  {{</* icon name="arrow-circle-right" attributes="height=14" */>}}
{{</* /hextra/hero-badge */>}}

<div class="hx-mt-6 hx-mb-6">
{{</* hextra/hero-headline */>}}
  Tagline line one.&nbsp;<br class="sm:hx-block hx-hidden" />Tagline line two.
{{</* /hextra/hero-headline */>}}
</div>

<div class="hx-mb-12">
{{</* hextra/hero-subtitle */>}}
  One-sentence description of the project.
{{</* /hextra/hero-subtitle */>}}
</div>

<div class="hx-mb-12">
{{</* hextra/hero-button text="Get Started" link="docs/getting-started" */>}}
{{</* hextra/hero-button text="Learn More" link="docs/concepts" style="alt" */>}}
</div>

<div class="hx-mt-8"></div>

{{</* hextra/feature-grid */>}}
  {{</* hextra/feature-card title="Feature" subtitle="Description" */>}}
{{</* /hextra/feature-grid */>}}

<div class="hx-mt-16"></div>

## Below-the-fold section
```

#### Landing page spacing rules

| Element | Class | Purpose |
|---------|-------|---------|
| Hero headline wrapper | `hx-mt-6 hx-mb-6` | Breathing room above and below headline |
| Hero subtitle wrapper | `hx-mb-12` | Generous gap before CTA buttons |
| CTA button wrapper | `hx-mb-12` | Prevent buttons from crowding the feature grid |
| Spacer before feature grid | `hx-mt-8` | Visual separation between hero and features |
| Spacer before below-fold section | `hx-mt-16` | Clear break before secondary content |

**Do not** use `hx-mb-6` between CTA buttons and the feature grid — it looks
cramped. Use `hx-mb-12` on the button wrapper plus a `hx-mt-8` spacer div.

#### Feature card pattern

Use `hx-aspect-auto md:hx-aspect-[1.1/1]` and `max-md:hx-min-h-[340px]` on
the top row of feature cards to ensure consistent height. Use radial gradient
backgrounds for visual distinction:

```
style="background: radial-gradient(ellipse at 50% 80%,rgba(72,120,198,0.15),hsla(0,0%,100%,0));"
```

### Documentation page pattern

```markdown
---
title: Page Title
weight: 1
prev: /docs
next: /docs/next-section
---
```

Use `weight` for sidebar ordering, `prev`/`next` for sequential navigation.

### Shortcode preference

Use Hextra built-in shortcodes before creating custom ones:

- `hextra/hero-*` — landing page components
- `hextra/feature-grid` / `hextra/feature-card` — feature showcase
- `cards` / `card` — documentation index grids
- `tabs` / `tab` — tabbed content blocks
- `icon` — inline SVG icons

Only create a custom shortcode in `layouts/shortcodes/` when no Hextra
component covers the need (e.g., `asciinema.html` for terminal recordings).

## Hugo Configuration Pattern

```yaml
baseURL: https://<org>.github.io/<project>/
languageCode: en-us
title: <PROJECT> — <tagline>

module:
  imports:
    - path: github.com/imfing/hextra

enableRobotsTXT: true
enableGitInfo: true

markup:
  goldmark:
    renderer:
      unsafe: true
  highlight:
    noClasses: false

params:
  navbar:
    displayTitle: true
    displayLogo: false
  page:
    width: wide
  footer:
    displayCopyright: true
    displayPoweredBy: false
  editURL:
    enable: true
    base: https://github.com/<org>/<project>/edit/main/website/content
```

## Social Preview (unfurl)

Links to the site shared in Slack, chat, and social feeds show a card built
from the page's meta tags. Hextra does not emit Open Graph or Twitter tags for
an image, so the site adds them. Every page, including the home page, emits
exactly one of each:

| Tag | Value |
|-----|-------|
| `<title>` | Page title, with the site title on the home page |
| `<meta name="description">` | Page `description`, else the site `params.description` |
| `og:title` | Same as `<title>` |
| `og:description` | Same as the meta description |
| `og:type` | `website` for the home page, `article` for other pages |
| `og:url` | The page's absolute permalink |
| `og:site_name` | Site title |
| `og:image` | Absolute URL of the card image |
| `og:image:alt` | Alt text for the card image |
| `og:image:width`, `og:image:height` | `1200`, `630` |
| `twitter:card` | `summary_large_image` |

The card image is a raster. Slack and most unfurlers do not render SVG. It is
a PNG or JPEG of 1200 x 630 pixels and under 5 MB. A page's image is, in order:

1. The page's front matter `image` (a path under `static/` or a page resource),
   with `imageAlt` for its alt text.
2. The site default card, `static/og-default.png`.

### Default card generated at build time

The site generates its default card from sources in the repository; nobody
exports it by hand. The card is 1200 x 630 and shows the product name, its
one-line description, and either a `umf.visual` diagram of the product's main
flow or structure, or, when no diagram fits, the design tokens (color, type)
from `DESIGN.md`. A build step rasterises it:

1. Render the card's SVG from its source (the same `umf.visual` rendering step
   as Diagrams below, or a small template filled from `hugo.yaml` `title` and
   `params.description`).
2. Rasterise to `static/og-default.png` at 1200 x 630 (for example
   `resvg --width 1200 --height 630 card.svg static/og-default.png`, or
   `sharp` in Node). Commit the script, not the output, or commit both and let
   CI check they match; the project chooses one and states it in the TD.
3. Run this step before `hugo` in CI and locally, so the file exists when Hugo
   builds. It uses the same pinned toolchain as the rest of the build.

### Hextra mechanism

Add `layouts/_partials/custom/head-end.html`, the hook Hextra includes at the
end of `<head>`. If the site already has that file (fonts, for example), append
the preview tags to it.

```go-html-template
{{- $title := cond .IsHome site.Title (printf "%s | %s" .Title site.Title) -}}
{{- $desc := .Description | default site.Params.description | default site.Title -}}
{{- $img := .Params.image | default "og-default.png" -}}
{{- $imgURL := "" -}}
{{- with .Resources.GetMatch $img }}{{ $imgURL = .Permalink }}{{ else }}{{ $imgURL = $img | absURL }}{{ end -}}
{{- $alt := .Params.imageAlt | default site.Params.ogImageAlt | default site.Title -}}
<meta name="description" content="{{ $desc }}">
<meta property="og:title" content="{{ $title }}">
<meta property="og:description" content="{{ $desc }}">
<meta property="og:type" content="{{ cond .IsHome "website" "article" }}">
<meta property="og:url" content="{{ .Permalink }}">
<meta property="og:site_name" content="{{ site.Title }}">
<meta property="og:image" content="{{ $imgURL }}">
<meta property="og:image:alt" content="{{ $alt }}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
```

Check the built page for tags the theme already emits. Hextra emits
`<title>` and, on some versions, a description or basic Open Graph tags.
Emit each tag once: remove the duplicate from the partial or override the
theme's partial, rather than shipping two values.

Set `baseURL` to the deployed URL with its trailing slash and set
`params.description` and `params.ogImageAlt` in `hugo.yaml`, or `absURL` and
`.Permalink` produce wrong image links.

## Diagrams

Structure, flow, state, comparison, and metrics are shown as `umf.visual`
diagrams (CONTRACT-083 in DocumentDrivenDX/umf-visual), rendered by
`@ux-builder/visuals`. `workflows/references/visuals.md` says which kind and
form answers which question.

- Sources live in the repository (JSON `umf.visual` documents, or the
  governed source a visual block names), for example `docs/helix/visuals/src/`.
- A script renders every source to `<id>.svg` and a text version `<id>.md`,
  checks each (text fits its box, crossings within budget, contrast) and
  fails the build on findings. The reference is `apps/studio/scripts/doc-diagrams.mjs`
  in DocumentDrivenDX/ux-builder-studio:
  `node --import tsx scripts/doc-diagrams.mjs <source dir> <out dir> [--theme <name>]`.
  Render in the project's theme.
- The renders are mounted into the site as static files (a Hugo `module.mounts`
  entry from the render directory to `static/diagrams`), so there is one copy.
- A `diagram` shortcode embeds one: image, alt text, a caption, and a link
  to the text version. The reference shortcode is
  `website/layouts/shortcodes/diagram.html` in ux-builder-studio.

```markdown
{{</* diagram name="sign-in"
  alt="Sequence of the sign-in steps between the person, the app, and the identity provider."
  caption="How does sign-in reach the app? The person never hands a token to the studio." */>}}
```

This is a default with an opt-out. A page with no structure to show (a
changelog, a short how-to with one command) goes without. Write the reason in
the page's front matter or the TD (`diagrams: none, <reason>`). Do not draw by
hand what a source already holds, and do not use hand-drawn SVG.

## Verification

Run these on the built site (`hugo --gc --minify`) before merging:

- `public/index.html` has one each of `<title>`, meta description,
  `og:title`, `og:description`, `og:type`, `og:url`, `og:site_name`,
  `og:image`, `og:image:alt`, `og:image:width`, `og:image:height`, and
  `twitter:card` set to `summary_large_image`.
- `og:image` is an absolute `https://` URL. After deploy, `curl -sI` on it
  returns 200 with `content-type: image/png` or `image/jpeg` and a
  `content-length` under 5 MB. `file` or `identify` on the built asset reports
  1200 x 630.
- A page with front matter `image` emits that image and a page without it
  emits the default.
- Each diagram embed has alt text, a caption, and a working text-version link,
  and each page that explains how something works opens with a diagram or
  records an opt-out reason.
- The diagram render script exits 0.

A Playwright test can cover the tag checks against the built `public/` tree;
the image checks run in the deploy workflow after publish.

## E2E Testing Pattern

Playwright tests live at `website/e2e/` with `website/package.json`:

```json
{
  "name": "<project>-website-tests",
  "private": true,
  "type": "module",
  "scripts": {
    "test:e2e": "playwright test",
    "test:screenshots": "playwright test --update-snapshots"
  },
  "devDependencies": {
    "@playwright/test": "^1.59.1"
  }
}
```

Tests should verify:
- Homepage loads with hero content and feature cards
- Each documentation page loads and has expected headings
- Navigation links work
- Screenshot snapshots for visual regression

## CI/CD Pattern

GitHub Actions workflow for GitHub Pages deployment:

1. Trigger: successful test workflow on main + version tags + manual dispatch
2. Install Hugo (extended, pinned version) and Go
3. Checkout with `fetch-depth: 0` (required for `enableGitInfo`)
4. Render diagrams and the default social card (see Diagrams and Social
   Preview). This runs before Hugo and fails the build on findings.
5. Build: `hugo --gc --minify` in `website/` directory
6. Deploy to GitHub Pages
7. After deploy, request the `og:image` URL of the home page and fail the job
   unless it returns 200 with an image content type and under 5 MB

## Drift Signals (anti-patterns to reject in review)

- CLI command added or changed without updating CLI Reference page → update the docs
- New artifact type in `workflows/activities/` without a glossary entry → add it
- Feature spec created or evolved without updating the microsite → update it
- Install process changed without updating Getting Started → fix it
- Demo reel recorded but not copied to `website/static/demos/` → publish it
- `hx-mb-6` between CTA buttons and feature grid on landing page → use `hx-mb-12` + `hx-mt-8` spacer
- Custom CSS when Hextra utility classes would suffice → use `hx-` classes
- Missing `_index.md` in a content section → add it for proper sidebar nav
- Page without `og:image`, a relative `og:image`, an SVG card, or duplicate
  Open Graph tags → fix `head-end.html`, regenerate the card
- Hand-drawn SVG, or a diagram without a source in the repository, alt text,
  caption, or text version → render it from a source
- Page that explains how something works with no diagram and no recorded
  reason → add one or record the opt-out
- Hardcoded URLs instead of Hugo `relref` or `ref` → use Hugo link functions

## When to use

Any project that needs a public-facing documentation site. The Hugo + Hextra
pattern provides search, responsive design, dark mode, and navigation with
minimal configuration.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: website/ layout, pinned theme/Hugo versions, Hugo config (enableGitInfo, unsafe HTML); states the Hugo Modules and GitHub Pages deploy choices, how the default social card is generated, and where diagram sources and the render script live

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
