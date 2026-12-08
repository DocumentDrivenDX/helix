# Concern: Demo Reels (Playwright)

## Category
demo

## Areas
ui, frontend

## Boundary

Owns scripted, reproducible web-UI video demos via Playwright (web counterpart to `demo-asciinema`). Composes with `e2e-playwright` (test infra) and `ux-radix` (interaction patterns).

## Components

- **Specs**: headless Playwright specs in `tests/e2e/` (`00-reel.spec.ts`, `reel` prefix/tag)—valid E2E tests + visual recordings
- **Pipeline & playback**: `.webm` (`test-results/`) → `docs/demos/<name>/recordings/` (+ optional `ffmpeg` `.mp4`/trim/GIF <5MB) → `website/static/demos/`; HTML5 `<video>` or Hugo shortcode (`layouts/shortcodes/demo-video.html`)

## Constraints

- **Scripted & seeded**: never record manual sessions. Run `tests/e2e/00-reel.spec.ts` first (before mutation tests dirty state) against fast local E2E seed data; re-runs must yield equivalent output.
- **Always-on 720p**: `video: { mode: "on", size: { width: 1280, height: 720 } }`, `viewport: { width: 1280, height: 720 }`, `launchOptions: { slowMo: 50 }` (reel config or per-spec `test.use`). No audio, browser chrome, DevTools, or console.
- **Serial story & pacing**: `test.describe.serial` acts (1 test = 1 scene), visual narration (overlay text/page titles), and `page.waitForTimeout` pauses for 1x viewing. Arc (parallel to `demo-asciinema`): **Setup** → **Navigation** → **Search** (filters/palette) → **Editing** (CRUD) → **Verification** (updated state) → **Summary**.
- **Include / Exclude**: include primary journey, real clicks/typing, populated data, transitions, loading/confirmations. Exclude login flows (pre-auth/seeded session), slow API waits, error states (unless topic), browser chrome, fast-flashing tooltips.
- **Post-process & embed**: extract `.webm` → `docs/demos/<name>/recordings/`; optionally `ffmpeg -i reel.webm -c:v libx264 reel.mp4`, trim, or README GIF (`ffmpeg -i reel.webm -vf "fps=10,scale=640:-1" reel.gif`, <5MB). Copy to `website/static/demos/`; embed `<video autoplay loop muted playsinline width="100%">` (`.mp4` + `.webm`) or `{{</* demo-video src="<name>" */>}}`.

## Drift Signals

- Manual recording → scripted Playwright spec; `video: "off"`/`"retain-on-failure"` → `"on"`
- External services without local seed data → seed locally; visible chrome/DevTools → headless 720p
- No `waitForTimeout` pauses → add pacing; screenshot-only multi-step demo → record video

## When to use

Web UI projects demonstrating multi-step flows to users, stakeholders, or evaluators (compose with `e2e-playwright`, `ux-radix`). Skip for CLI tools (`demo-asciinema`), headless APIs/libraries, or static visuals where screenshots suffice.

## Artifact Impact

- none beyond `concerns.md`, which records the selection
