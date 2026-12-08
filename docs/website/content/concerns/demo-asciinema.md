---
title: "Demo Reels (Asciinema)"
slug: demo-asciinema
generated: true
aliases:
  - /reference/glossary/concerns/demo-asciinema
---

**Category:** Documentation & Demos · **Areas:** all

## Description

## Category
demo

## Areas
all

## Boundary

Owns **scripted, reproducible terminal demo capture and asset generation**: asciinema v2 `.cast` files, interactive `tmux` driving, Docker capture environments, deterministic replay, and `agg` GIF exports.

- **`hugo-hextra`**: owns microsite layout and shortcodes; projects must supply their own `asciinema` Hugo shortcode (HELIX's `website/layouts` does not ship one).

## Components

| Component | Contract |
|---|---|
| **Recording tool** | `asciinema rec` → asciinema v2 `.cast` (JSON lines) at `100x30`. |
| **Interactive driver** | `tmux` + `tmux send-keys` scripting an interactive agent session (default). |
| **Playback & export** | `asciinema-player` embed (`monokai`, autoplay, `1.5x`) + `agg` GIF for README/social. |
| **Demo bundle** | `docs/demos/<name>/`: `demo.sh`, `Dockerfile`, `README.md`, `recordings/` (source `.cast`/`.gif`); copy `.cast` to `website/static/demos/`. |

## Constraints

- **Scripted & reproducible**: never record manually; re-running `demo.sh` in Docker must reproduce equivalent output.
- **`demo.sh` contract**: `#!/usr/bin/env bash` + `set -euo pipefail`; helpers `narrate()`, `run()`, `show_file()`; auto-detect Docker vs. local; retry network calls; exit non-zero on failure so broken demos never publish recordings.
- **Narrative acts** (readable at `1.5x` without audio): `ACT N: Title` — (1) Setup, (2) Core workflow (real commands, visible output, file previews), (3) Verification, (4) Summary. Exclude long installs/builds (pre-install in image), unrelated config, error recovery (unless it is the topic), and pauses > 3s.
- **Interactive vs. CLI**: **Interactive (`tmux`)** is default (UX, onboarding, features — show prompts + responses, `/helix ...` slash commands, and at least one natural-language prompt); **CLI (direct)** is for automation/CI/scripting docs.

## Recording Mechanics & Gotchas

- **Interactive `tmux`**: `tmux new-session -d -s "$SESSION" -x 100 -y 30`; record via `asciinema rec --cols 100 --rows 30 --command "tmux attach -t $SESSION" "$RECORDING" &`; send prompts with `tmux send-keys -l` / chunked sleeps (human speed; 30–60s framing, 60–120s build or poll completion markers); clean exit via `/exit`, `tmux kill-session`, `wait "$ASCIINEMA_PID" || true`.
- **Dockerfile baseline**: `ubuntu:24.04` + `git curl ca-certificates jq` (+ `tmux`), `pipx install asciinema` (`PATH="/root/.local/bin:$PATH"`), agent CLI (e.g. `@anthropic-ai/claude-code`), `git config --global` (`user.name`, `user.email`, `init.defaultBranch main`), `ENV SHELL=/bin/bash TERM=xterm-256color`, `WORKDIR /workspace`, `COPY demo.sh /usr/local/bin/demo.sh`, `ENTRYPOINT`.
- **Claude Code credential mounts**: `~/.claude.json:/root/.claude.json:ro` and `~/.claude:/root/.claude` **`rw`** (must be read-write — CLI writes session state and fails if `:ro`). Optional mounts: repo `:/helix:ro` (or `/project:ro`), runtime CLI binary (`:ro`), `docs/demos/<name>/recordings:/recordings` (`rw`). Enables autonomous `docker run --rm` reusing host auth.
- **Permissions gotcha**: never rely on a blanket "unrestricted" flag (unreliable across versions). Pre-write `.claude/settings.json` in the demo project: `{"permissions": {"allow": ["Bash(*)", "Read(*)", "Write(*)", "Edit(*)"]}}`.
- **Deterministic replay**: switch live vs. replay via `DEMO_HARNESS` through the runtime's agent invocation mechanism; commit recorded prompt→response pairs to git for zero-token offline replay; re-record when prompts change (prompt-exact); verify replay without installed agent binaries.
- **Workflow & embed**: `docker build` → `docker run --rm` → `asciinema play` review → `agg` GIF → copy `.cast` to `website/static/demos/` → embed via project shortcode `{{</* asciinema src="demo-name" cols="100" rows="30" */>}}`.

## Drift Signals (anti-patterns to reject in review)

- Manual recording instead of scripted Docker capture
- `~/.claude/` mounted `:ro`, or blanket unrestricted flags instead of `.claude/settings.json`
- Long installs/builds, distracting config, or >3s dead pauses in the recording
- Broken demo exiting 0 and publishing partial `.cast` files
- Uncommitted or stale replay recordings after prompt edits

## When to use

Select for **any project demonstrating a CLI workflow, developer tool, or terminal-based process** (clearer than screenshots, more maintainable than screen video because script-regenerable).

**Do not select** for GUI-only apps or static docs with no terminal/CLI workflow.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- none beyond `concerns.md`, which records the selection

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Identify which workflows need demo reels — prioritize the "first 5 minutes" experience
- Define the narrative arc: what story should the viewer walk away understanding?
- Determine target audience: new users evaluating the tool, or existing users learning a feature?
- List prerequisites the demo viewer should already know

## Design
- One demo per major workflow — do not combine unrelated features into one recording
- Demo directory structure: `docs/demos/<name>/` with `demo.sh`, `Dockerfile`, `README.md`
- Script the entire demo in `demo.sh` — no manual recording
- Docker container provides reproducible environment with all dependencies pinned
- Terminal dimensions: 100x30 (fits most embeds without scrolling)
- Narrative structure: Setup → Core Workflow → Verification → Summary

## Implementation
- Write `demo.sh` first, test it locally, then containerize
- Use helper functions (`narrate`, `run`, `show_file`) for consistent pacing and visibility
- `narrate()` prints section headers with visual separators (e.g., `━━━` lines)
- `run()` echoes the command before executing it, with a short sleep after
- `show_file()` displays file contents with a header, truncated to readable length
- Add `sleep 2` between major sections for viewing comfort at 1.5x playback
- Support both Docker and local execution — auto-detect via mount points
- Include retry logic for API calls (`MAX_RETRIES=3` with backoff)
- Validate expected outputs with `require_file()` and `assert_output()` helpers
- Exit non-zero on any failure — a broken demo must not produce a recording

## Recording
- Build Docker image: `docker build -t <project>-demo docs/demos/<name>/`
- Run with credential mounts — the user's Claude CLI auth is mounted into
  the container so agent calls work without interactive login:
  ```bash
  docker run --rm \
    -v ~/.claude.json:/root/.claude.json:ro \
    -v ~/.claude:/root/.claude \
    -v $(pwd):/helix:ro \
    -v $(pwd)/../ddx/ddx:/usr/local/bin/ddx:ro \
    -v $(pwd)/docs/demos/<name>/recordings:/recordings \
    <project>-demo
  ```
- This is fully autonomous — an agent can build and run the container
  without human interaction as long as `~/.claude/` and `~/.claude.json` exist
- Review: `asciinema play recordings/<file>.cast` — watch at 1x to check pacing
- Export GIF: use `agg` with default settings for README/social embedding
- Copy `.cast` to `website/static/demos/` for microsite embedding
- Commit both the source recordings and the microsite copy

## Testing
- Run `demo.sh` in CI (without recording) to catch script breakage
- If the demo depends on external services, provide a mock or skip in CI
- After tool changes that affect the demo workflow, re-record and compare
- Playwright screenshot tests on the microsite demo page catch embed breakage

## Quality Gates
- `demo.sh` exits 0 when run in its Docker container
- `.cast` file exists and is valid JSON lines (asciinema v2 format)
- `.gif` file exists and is under 5MB (reasonable for README embedding)
- Demo page loads in microsite with working asciinema player

## Maintenance
- Re-record after major CLI or workflow changes
- Keep demo scripts pinned to specific tool versions in the Dockerfile
- When the demo drifts from the actual tool behavior, treat it as a bug
- Demo scripts are executable documentation — they must stay correct
