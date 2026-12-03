<!-- helix:publish audience=developer page=index kind=explanation voice=onboarding budget=800 written=agent-opus reviewed=2026-12-02/agent-sonnet/20e85b66a6e570c5 -->
<!-- helix:gap artifact:architecture -->
<!-- helix:source docs/helix/00-discover/product-vision.md sha256:53b51880ca06cad7 -->
<!-- helix:source docs/helix/02-design/adr/ADR-001-a-repository-guide-is-detected-generated-written-evaluated-and-checked.md#decision sha256:d3fd98aa3f21622b -->
<!-- helix:source src/documentor/lib.py sha256:5db149c5af59118b -->
<!-- helix:source src/documentor/cli.py sha256:d35633003485cfea -->
<!-- helix:source src/documentor/write.py sha256:208f5a662b7501e4 -->
<!-- helix:source src/documentor/detect.py sha256:376f1dd87ec38e48 -->
<!-- helix:source src/documentor/report.py sha256:00e2b834655b497b -->
<!-- helix:source src/documentor/theme.py sha256:17adf6a5c35f2e4d -->
<!-- helix:source src/documentor/schemas.py sha256:6db23e6c01b889bc -->
<!-- helix:source src/documentor/umf_tables.py sha256:56c75007b5b2d2de -->
<!-- helix:source src/documentor/visuals.py sha256:1d4bb1fa77dff99e -->
<!-- helix:source src/documentor/record.py sha256:ab468e2c1eef452a -->
<!-- helix:source src/documentor/concourse.py sha256:e4f9103bf730d2eb -->
<!-- helix:source src/documentor/deliverable/__init__.py sha256:ad9354803e0dd670 -->
<!-- helix:source src/documentor/architecture/model.py sha256:1dd45080b698edb2 -->
<!-- helix:source src/documentor/architecture/tour.py sha256:80f840c2fe35c2c1 -->
<!-- helix:source src/documentor/catalog/ux-builder/README.md sha256:6b885638317975c7 -->
# Overview

## What it is

documentor turns a repository into a checked guide for developers, operators, users, and data consumers. It implements HELIX guide mode: audiences, page kinds, writing standards, provenance, and a CI gate.

The `work` field of `PagePlan` in `src/documentor/lib.py` gives each page one of four kinds of work:

| Work | Who makes the page |
|---|---|
| generated | A generator writes it from a structured source |
| written | An agent writes it, and a second model evaluates it |
| existing | A hand-written page the project had, adopted with a header |
| delegated | A tool the repository already has publishes it |

Architecture views are not pages; they come from a project's architecture model.

The `publish:` block of `.helix.yml` sets a guide's traits, audiences, output directory, theme, and the project's own pages.

## The parts

A change belongs in the part of `src/documentor/` that owns its concern.

| Part | What it owns |
|---|---|
| `src/documentor/cli.py` | The `documentor` command: tool dispatch and `init`, `status`, `build`, `write`, `check`, `review`, `adopt`, `prompt` |
| `src/documentor/lib.py` | The catalog location, page header, configuration, tracked files, and page plan |
| `src/documentor/detect.py` | Scores traits against the repository's files and proposes a `publish:` block |
| `src/documentor/generate.py` | Named generators that write reference pages from structured sources |
| `src/documentor/write.py` | Runs a headless agent to write a page, then checks and evaluates it |
| `src/documentor/check.py` | Checks provenance, links, paths, handling, and prose; stamps source digests |
| `src/documentor/prose.py` | Measures prose against the voice profile and word budget |
| `src/documentor/site.py` | Emits pages into an existing mkdocs or Hugo site, or writes a new one |
| `src/documentor/concourse.py` | Installs an explicitly selected Concourse distribution into a Hugo microsite |
| `src/documentor/report.py` | Missing HELIX artifacts and site screenshots |
| `src/documentor/js/` | `shots.mjs`, the script that renders the site screenshots |
| `src/documentor/theme.py` | The project's ux-builder theme for the site, views, presentations, and decks |
| `src/documentor/schemas.py` | Publishes versioned design schemas and the UMF browser |
| `src/documentor/umf_tables.py` | Reads UMF TableSpec tables for generated data references |
| `src/documentor/visuals.py` | Draws model views as `umf.visual` documents via `@ux-builder/visuals` |
| `src/documentor/record.py` | Publishes the project's HELIX root into the site as read-only pages |
| `src/documentor/deliverable/` | Renders HELIX present-mode scripts to `.pptx`, HTML, and PDF; reports the host's toolchain |
| `src/documentor/architecture/` | Reads a project's architecture model and draws its views, deployment drawing, presentations, and estate view |

The `architecture/` code reads `<helix root>/02-design/architecture-model.toml` unless given `--model` (`default_model` in `src/documentor/architecture/model.py`). documentor has no such file, so its own guide has no views.

Decks use `publish.theme` unless given `--theme`. Only `documentor tour --render` uses Eraser: `src/documentor/architecture/tour.py` drives the render, and the deliverable package pins and installs Eraser.

The catalog is package data: traits in `src/documentor/catalog/traits/`, site layouts in `src/documentor/catalog/site/`, and the default `plain` theme in `src/documentor/catalog/ux-builder/themes/`. `src/documentor/catalog/ci/github-actions.yml` is the CI template.

`src/documentor/catalog/helix/` copies the audiences, voice rules, and writing pass from HELIX's `workflows/` for installs. Inside the HELIX checkout, documentor reads `workflows/` directly; `--catalog` names another copy. documentor ships with HELIX at one version, so `helix_version` in `src/documentor/lib.py` labels the packaged copy with `__version__`.

```sh
uv run documentor --version
```

An install prints `documentor <version> (HELIX catalog packaged <version>)`. Inside the HELIX checkout, or with `--catalog`, it prints `HELIX catalog live <path>`.

Applicable site builds publish declared schemas and discovered UMF tables through a pinned browser. Operational data pages use Data Design.

A new kind of repository needs a trait; a new structured reference needs a generator in `src/documentor/generate.py`.

## One request

`documentor check`, the CI gate, touches most of the parts and needs no agent or network.

```sh
uv run documentor check
```

It prints the page list, the views' state, the missing HELIX artifacts, and a line such as `checks: 0 blocking, 3 warnings`. It exits 0 when everything is current.

1. `main` in `src/documentor/cli.py` hands `check`, which is not a tool, to `guide_main`.
2. `guide_main` reads `.helix.yml` through `config_of` and exits 2 when `publish.schema` differs from documentor's. It calls `plan` in `src/documentor/lib.py` for one entry per page.
3. `assess` gives each page a state: current, missing, stale, unreviewed, unadopted, delegated, or empty. It regenerates generated pages in memory and checks written pages' source digests.
4. `views` checks the architecture views against the model, when the project has one.
5. `report` prints the page list and the views' state; `gap_lines` in `src/documentor/report.py` adds the missing artifacts.
6. `check.run_check` runs every page check over the output directory: links, backticked paths, handling patterns, and prose.
7. The command exits 1 on any blocking finding, unfinished page, or stale view.

`documentor build` follows the same path but writes instead of comparing, then calls `site.build`. With `--write`, it first calls `write.run`, which sends missing or stale written pages to the agent. Unreviewed pages with blocking or prose findings go back to the agent; other unreviewed pages go to the evaluator. `documentor prompt` prints the writer's brief for one page, and `--reviewer` prints the evaluator's.

<details>
<summary>Where each step lives</summary>

- Dispatch and the shared flow: `main`, `guide_main`, `assess`, `views`, `report`, and `regenerate` in `src/documentor/cli.py`.
- The agent loop: `run`, `write_page`, `findings_for`, and `evaluate` in `src/documentor/write.py`.
- The detect, generate, write, evaluate, and check steps: ADR-001, under `docs/helix/02-design/adr/`.
- The steps come from the code, because documentor has no architecture artifact or model.

</details>

## Where to go next

- [Architecture](architecture.md) for how the parts depend on each other.
- [Request walkthrough](walkthrough.md) to trace `build` and `write`.
- [Developer guide](developer-guide.md) to set up, run the tests, and make a first change.
- [Command line](cli.md) for every command.
- [Embedding the library](embedding.md) to call documentor from Python.
- [What it is and is not](../user/about.md) for the product's scope.
