# Agent Instructions

This is the HELIX repository — the canonical source for the HELIX methodology,
artifact-type catalog, and the single public `helix` routing skill. HELIX is
content plus one skill; execution belongs to a runtime (DDx, Claude Code,
Codex CLI, Databricks Genie).

The governing artifacts of HELIX-the-project live under `docs/helix/`.
Methodology specifications and shared templates live under `workflows/`. Both
are authoritative; the artifact-type catalog (`workflows/activities/*/artifacts/`)
is the canonical shape, and `docs/helix/` is HELIX applied to itself.

This repository keeps no issue tracker. Report bugs and requests in a message
or a pull request; work an approved plan directly. HELIX content never names
`ddx` commands (see `lefthook.yml` `check-workflow-paths`).

## Python and scripts

Two rules, checked by `tests/test_python_policy.py`:

- **Python is always managed with uv.** Repository code runs in the root
  `pyproject.toml` environment (`uv run --locked python ...`). A script that
  ships to users declares its dependencies inline and commits its lock file
  (`uv lock --script <file>`); run it with `uv run --script`. `tools/documentor/`
  is its own uv project. No pip; the one exception is the Databricks notebook
  kernel, which uv does not manage.
- **Using HELIX never requires running code.** Each script beside the skill is an
  optional tool with a by-hand route in
  `workflows/references/without-scripts.md`. A change to a script's rules changes
  that page too.

## Comment and Suppression Contract

Comments only earn their place for: URL-backed external, vendor, protocol or
upstream quirks; Rust `// SAFETY:` preconditions; `@covers US-n-ACm` and bare
`ADR-`/`CONTRACT-`/`TD-` anchors where non-obvious; minimal public API docs on
externally consumed library interfaces; license headers; and build or codegen
directives. Every suppression (`noqa`, `nolint`, `#[allow(...)]`, and friends)
carries a reason; never add a blanket `#[allow]`. No history narration, tracker
or bead IDs, review findings, divider lines, commented-out code, or TODOs
without a link. The full standard lives in `workflows/principles.md`
§Make Intent Explicit; `just check-comments` enforces it against the merge base
for every changed file, and CI runs it on each pull request.

## Quick Reference

Validation and build:

```bash
just test                     # All lanes: deploy artifacts, skills, plugin package, catalog resolution, Genie bundle, install consistency, surface leakage, microsite doctrine, context digests, actions, instance validation, deliverable gate, headline sync
just test-deck-render         # Render the catalog deck example and run deck-qa.py from tools/documentor/src/documentor/deliverable/ (needs node with pptxgenjs, which `documentor deck render` caches; LibreOffice, pdftoppm)
bash tests/validate-skills.sh
bash tests/validate-context-digests.sh
bash tests/validate-demos.sh

uv run --locked python scripts/generate_graph.py      # Regenerate workflows/graph.yml from meta.yml
uv run --script scripts/generate-reference.py  # Regenerate /artifact-types/, /concerns/, /reference/workflow-modes/
uv run --project tools/documentor documentor record --root .   # Publish docs/helix/ into /artifacts/
uv run --locked python scripts/publish-resources.py   # Publish docs/resources/ into /research/
bash website/scripts/serve-local.sh    # Serve the microsite at http://eitri:1315/helix/
```

The local microsite review server must use the `/helix` base path. Do not
restart it at the domain root; paths such as
`http://eitri:1315/artifact-types/...` are invalid for local review.

The release workflow (`.github/workflows/release-genie-bundle.yml`) publishes
each release tag twice: as GitHub release assets, and as `plugins/helix` in the
organization marketplace,
[DocumentDrivenDX/plugins](https://github.com/DocumentDrivenDX/plugins). The
marketplace push uses the `documentdrivendx-publisher` GitHub App, through the
`PLUGINS_APP_CLIENT_ID` variable and the `PLUGINS_APP_PRIVATE_KEY` secret. The
marketplace file there must list `helix` at `./plugins/helix`. Publishing refuses
to change the content of a version already published or to replace it with an
older one. This
repository's own marketplace (`helix@helix`) stays in service; the organization
marketplace is the one to standardize on.

To see what a release would publish, run the recipe against your own checkout of
that repository. It commits and pushes nothing.

```bash
just publish-plugin ../plugins
```

Deploy to a Databricks workspace (Genie) as a skill bundle uploaded via the
Databricks SDK (no Databricks CLI required). Full runbook:
[docs/install/databricks-genie.md](docs/install/databricks-genie.md).

```bash
just genie-build                       # assemble dist/genie-bundle/helix/
export DATABRICKS_HOST=https://<workspace>   # or set DATABRICKS_PROFILE
export DATABRICKS_TOKEN=<token>
just genie-install                     # upload to /Workspace/.assistant/skills/helix
just genie-verify                      # offline static checks
```

## HELIX Workflow Notes

When working on HELIX itself in this repo:

- top-level overview: `workflows/README.md`
- methodology reference: `workflows/REFERENCE.md`
- mode contracts: `workflows/modes/<mode>.md` (the skill routes, then loads
  the mode file; `_authoring.md` and `_report.md` are shared)
- marker: `.helix.yml` at the repo root declares the `helix` flow with root
  `docs/helix/`; the skill reads it before any edit
- alignment and backfill are cross-activity mode contracts:
  - `workflows/modes/align.md`
  - `workflows/modes/backfill.md`
- quality ratchets are documented in `workflows/ratchets.md`. Ratchet
  enforcement scripts and floor fixtures belong in adopting projects, not in
  this repo. This repo defines the pattern and the integration points.

Two layers:

- the portable `helix` skill packaged from `skills/helix/`
- the methodology contract under `workflows/`, read by runtimes and by the
  skill through §Catalog Resolution

## HELIX Skills

The installed HELIX agent skill is:

- `helix` — routes natural HELIX requests to the correct folded workflow mode

Rule: do not add separate public `helix-*` skills. Add or refine a route inside
`skills/helix/SKILL.md` instead.
Published `SKILL.md` files must declare `name` and `description`; add
`argument-hint` when the skill accepts a trailing positional argument such as
a scope, selector, or goal.

The skill body must stay runtime-neutral: no tracker vocabulary, no
host invocation commands, no test-bench machinery. `tests/validate-skills.sh`
enforces this (PRD R-4).

## Installation

HELIX ships no CLI. It is artifact templates plus the routing skill; queue
control, execution, and operator dispatch belong to the runtime.

### Primary installation (plugin mode)

```bash
claude --plugin-dir /path/to/helix
```

Plugin mode discovers the skill automatically and resolves shared resources
via `${CLAUDE_PLUGIN_ROOT}`. No manual installer step is needed.

Key plugin files:
- Plugin manifest: `.claude-plugin/plugin.json`
- Skills directory: `skills/` (auto-discovered by plugin loader)
- Shared resources: `workflows/`

### Other runtimes

The install guide is `docs/install/README.md`, with a section per host (DDx,
Claude Code, Codex, Copilot, Databricks Genie, Grok). For working on HELIX
itself, the project-local `.agents/skills` and `.claude/skills` entries are
symlinks to `skills/`, so edits are live immediately.

## Demo Recording

Demos live in `docs/demos/helix-*/` and produce asciinema `.cast` files for
the microsite. Each demo supports two modes:

| Mode | Env Vars | Description |
|------|----------|-------------|
| **Record** | `DEMO_RECORD=1 DEMO_HARNESS=claude` | Runs with real Claude, saves agent responses + project fixtures |
| **Replay** | `DEMO_HARNESS=virtual` | Replays recorded responses via DDX virtual agent — no API keys |

```bash
# Record golden responses (requires Claude API key)
cd /tmp && mkdir demo && cd demo
DEMO_RECORD=1 HELIX_DEMO_RECORDING=1 bash /path/to/helix/docs/demos/helix-quickstart/demo.sh

# Replay without API keys
cd /tmp && mkdir replay && cd replay
DEMO_HARNESS=virtual HELIX_DEMO_RECORDING=1 bash /path/to/helix/docs/demos/helix-quickstart/demo.sh
```

Each demo stores:
- `agent-dictionary/*.json` — recorded prompt→response pairs (DDX virtual agent format)
- `fixtures/` — project files the agent would create, applied during virtual replay

After recording, zero the `delay_ms` fields so replay is instant. Use python
(NOT `ddx jq` — it corrupts multi-byte UTF-8):

```python
import json, glob
for f in glob.glob('docs/demos/helix-*/agent-dictionary/*.json'):
    with open(f, 'r') as fh: data = json.load(fh)
    data['delay_ms'] = 0
    with open(f, 'w') as fh: json.dump(data, fh, indent=2, ensure_ascii=False)
```

The GitHub Actions pages workflow (`pages.yml`) records all 4 demos using the
virtual agent and builds the Hugo site — no API keys or Docker needed in CI.

## Testing Requirements for HELIX Changes

If you change the routing skill, an action prompt, or catalog metadata, run
the skills validation (`bash tests/validate-skills.sh`). It checks packaging,
frontmatter limits, catalog/graph/table drift, references resolution, and
the runtime-neutrality gate.

If you change the context-digest rules, run `just test-context-digests`.

If you change demo session records, the renderer, or demo assertions, also
run the demo validator (`bash tests/validate-demos.sh`; CI runs it in
`.github/workflows/test.yml`):

- `docs/demos/*/session.jsonl` and `docs/demos/*/assertions.yml`
- `scripts/demos/render_session.py`, `validate_session.py`,
  `check_assertions.py`, `capture_session.py`
- `tests/test_check_assertions_parser.py`

Required checks:

```bash
just test
git diff --check
```

The skills checks are intentionally deterministic:

- they assert HELIX ships no CLI wrapper (the runtime owns execution)
- they validate skill packaging, metadata, and `workflows/` reference resolution
- they avoid live Codex or Claude calls

## Non-Interactive Shell Commands

**ALWAYS use non-interactive flags** with file operations to avoid hanging on confirmation prompts.

Shell commands like `cp`, `mv`, and `rm` may be aliased to include `-i` (interactive) mode on some systems, causing the agent to hang indefinitely waiting for y/n input.

**Use these forms instead:**
```bash
# Force overwrite without prompting
cp -f source dest           # NOT: cp source dest
mv -f source dest           # NOT: mv source dest
rm -f file                  # NOT: rm file

# For recursive operations
rm -rf directory            # NOT: rm -r directory
cp -rf source dest          # NOT: cp -r source dest
```

**Other commands that may prompt:**
- `scp` - use `-o BatchMode=yes` for non-interactive
- `ssh` - use `-o BatchMode=yes` to fail instead of prompting
- `apt-get` - use `-y` flag
- `brew` - use `HOMEBREW_NO_AUTO_UPDATE=1` env var

**`ddx jq` UTF-8 warning:** `ddx jq` corrupts multi-byte UTF-8 characters
(e.g., em-dash `—`) when rewriting JSON files. Use python for JSON
manipulation of files that may contain non-ASCII text.

## Destructive Command Guard

NEVER run these commands without explicit user request:

| Blocked | Safe Alternative |
|---------|-----------------|
| `git reset --hard` | `git stash` |
| `git push --force` | `git push --force-with-lease` |
| `git clean -f` | `git clean -i` or explicit file removal |
| `git checkout .` / `git restore .` | Specify files explicitly |
| `rm -rf /` or broad recursive deletes | Targeted removal with confirmation |

Pre-commit hooks must remain enabled. Do not use `--no-verify`.

## Plan-First Development

For new features or major work:

1. `/helix design [scope]` — create the design document
2. Author an implementation-ready plan with scope, ordered steps, acceptance
   evidence, verification gates, and completion conditions.
3. After explicit implementation authorization, execute the plan through
   verified completion.

## Session Completion

When ending a work session: record remaining steps and evidence in a compact
continuation record (a message or the pull request description), run quality
gates if content changed, commit, and push.
