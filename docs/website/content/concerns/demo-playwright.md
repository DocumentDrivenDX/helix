---
title: "Demo Reels (Playwright)"
slug: demo-playwright
generated: true
aliases:
  - /reference/glossary/concerns/demo-playwright
---

**Category:** Documentation & Demos · **Areas:** ui, frontend

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Identify which user journeys need demo reels — prioritize the "first
  impression" experience (dashboard → search → create → verify)
- Define the narrative arc: what should the viewer understand after watching?
- Determine target audience: evaluators seeing the product for the first
  time, or users learning a specific workflow?
- Ensure seed data exists that makes the demo look realistic (real names,
  realistic numbers, populated lists)

## Design
- One reel per major workflow or product area — do not combine unrelated
  features into one recording
- Reel spec lives alongside E2E tests: `tests/e2e/00-reel.spec.ts`
- Numbered `00-` prefix so it runs first, before mutation-heavy tests
- Sequential scenes within `test.describe.serial` blocks — each scene
  builds on the previous state
- Narrative structure: Landing → Navigate → Search → Edit → Verify → Summary
- Viewport: 1280x720 (720p) — consistent across all recordings
- Pacing: 500-1000ms pause between major actions via `page.waitForTimeout`

## Implementation

### Reel spec structure

```typescript
import { test } from "@playwright/test";

test.use({
  video: { mode: "on", size: { width: 1280, height: 720 } },
  viewport: { width: 1280, height: 720 },
});

test.describe.serial("Product Demo Reel", () => {
  test("Act 1: Dashboard overview", async ({ page }) => {
    await page.goto("/");
    await page.waitForTimeout(1000);  // let viewer absorb the layout
    // assert key elements visible
  });

  test("Act 2: Navigate to module", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "Finance" }).click();
    await page.waitForTimeout(500);
  });

  test("Act 3: Search for entity", async ({ page }) => {
    await page.goto("/finance");
    await page.keyboard.press("Meta+k");  // command palette
    await page.waitForTimeout(300);
    await page.fill('[role="combobox"]', "Orbital");
    await page.waitForTimeout(500);
    // select result, navigate
  });

  test("Act 4: Edit entity", async ({ page }) => {
    // create or update via form
    await page.waitForTimeout(500);
  });

  test("Act 5: Verify result", async ({ page }) => {
    // show updated list, success toast, changed data
    await page.waitForTimeout(1000);
  });
});
```

### Seed data requirements

- Reel specs run against the same seeded database as E2E tests
- Seed data must look realistic: real company names, plausible addresses,
  varied statuses, enough rows to fill tables without looking empty
- Deterministic seeds (fixed UUIDs, `ON CONFLICT DO NOTHING`) so reels
  are reproducible
- Include multiple entity states (draft, pending, approved, completed) to
  show workflow progression

### Pacing guidelines

| Action | Pause after |
|--------|------------|
| Page navigation | 1000ms |
| Modal/dialog open | 500ms |
| Form field fill | 300ms per field |
| Button click (submit) | 500ms |
| Search result appear | 500ms |
| Success confirmation | 1000ms |
| Section transition | 1500ms |

### Visual narration

Since there is no audio, the UI itself must tell the story:

- Use page titles and breadcrumbs to show location
- Ensure visible feedback for every action (toasts, status changes, count
  updates)
- Fill forms with readable demo data (not "test123" — use "Orbital Dynamics
  Corp", "Q4 2026 Revenue Accrual")
- If the app has a command palette, show it — it demonstrates power-user
  capability

## Recording

1. **Ensure seed data**: `bun run seed` or `bun run demo` to populate the database
2. **Run the reel spec with video**:
   ```bash
   bunx playwright test tests/e2e/00-reel.spec.ts
   ```
3. **Extract video**: Playwright writes `.webm` to `test-results/`
4. **Convert** (optional):
   ```bash
   ffmpeg -i test-results/.../video.webm -c:v libx264 -crf 23 reel.mp4
   ```
5. **Copy to microsite**: `cp reel.mp4 website/static/demos/`
6. **Embed**: Use `demo-video` shortcode or `<video>` tag
7. **Commit**: Both the source recordings and microsite copy

Steps 1-3 are fully autonomous — an agent or CI job can run them without
human interaction as long as the app and database are running.

## Testing

- Reel specs are valid E2E tests — they assert correctness, not just
  visual appearance
- Run reel specs in CI without video (`video: "off"`) as a smoke test
- Run with video locally or in a scheduled CI job to regenerate recordings
- After UI changes that affect the demo flow, re-record and review

## Quality Gates

- Reel spec passes (exit 0) — broken demos must not produce recordings
- Video file exists and is playable
- Video is under 30MB for web embedding (compress further with ffmpeg if
  needed)
- All scenes in the reel exercise real functionality against seeded data
- Demo page in microsite loads and plays the video

## Maintenance

- Re-record after major UI changes, navigation restructuring, or data
  model changes
- Keep seed data aligned with the reel script — if the reel searches for
  "Orbital Dynamics", the seed must contain that entity
- When the reel drifts from the actual app behavior, treat it as a bug —
  either the reel or the app needs fixing
- Reel specs are executable documentation — they must stay correct
