# Concern: E2E Visual Testing (Playwright)

## Category
testing

## Areas
ui, site

## Slot
e2e-framework

## Boundary

Owns **real-browser E2E functional and visual-regression testing** via `@playwright/test`: per-page checks, user workflows, visual baselines, videos, and traces. Fills the `e2e-framework` slot.

- **`demo-playwright`**: owns scripted walkthrough reels (viewport, pacing, narrative, post-processing); compose alongside this concern rather than overloading E2E tests for demos.

## Components

- **Runner & browsers**: pinned `@playwright/test` in `package.json`; Chromium default (optional Firefox/WebKit).
- **Config baseline**: `testDir: './e2e'`, `timeout: 30000`, `use: { baseURL: 'http://127.0.0.1:<port>', headless: true, video: 'on', trace: 'retain-on-failure', screenshot: 'on' }`, reporters `['list']` + `['html', { open: 'never' }]`, `webServer` (`reuseExistingServer: true`, `timeout: 15000`).
- **Artifacts**: `toHaveScreenshot('name.png', { fullPage: true })` (baselines committed & PR-reviewed); `test-results/` and `playwright-report/` gitignored locally and uploaded in CI.
- **Test data**: deterministic seeded data across all UI states — static sites (Hugo) use content covering all page types, shortcodes, nav, and edge cases (empty sections, long titles, deep nesting); web apps run a deterministic seed script/fixture before tests.

## Constraints

- **Real browsers only**: no jsdom/happy-dom; identical results locally and in CI.
- **Full surface coverage**: every navigable page has a load + key-content check (`getByRole`/semantic locators); every user-facing workflow runs end-to-end.
- **Never test empty state**: seed deterministic realistic data (empty, populated, error, edge cases).
- **Visible step-level output**: wrap meaningful actions in `test.step()` for structured logs; record failure screenshots/traces, full-page baselines, and full-test videos.

## Drift Signals (anti-patterns to reject in review)

- Simulated DOM (`jsdom`/`happy-dom`) instead of real browsers
- Testing against an empty app/datastore instead of deterministic seeded data
- Pages/workflows missing E2E coverage or actions missing `test.step()`
- Baselines uncommitted, or `test-results/` / `playwright-report/` committed to git
- Overloading E2E suite for demo reels instead of `demo-playwright`

## When to use

Projects with an interactive web UI or HTML needing visual consistency (Hugo/Hextra docs sites, web apps, admin dashboards). Do **not** select for pure APIs, CLIs, or headless libraries without browser-rendered UI.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TEST_PLAN: per-page + per-workflow E2E in real browsers, seeded data across UI states, committed screenshot baselines
