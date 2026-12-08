# Concern: Demo Reels (Asciinema)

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
