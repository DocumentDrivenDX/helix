# Concern: Microsite (Hugo + Hextra)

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
