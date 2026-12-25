<!-- helix:publish audience=developer page=developer-guide kind=how-to voice=onboarding budget=1300 written=agent-opus reviewed=2026-12-25/agent-sonnet-helper/00e2c9409cb196d6 -->
<!-- helix:source pyproject.toml sha256:9137939c435d9a97 -->
<!-- helix:source justfile sha256:70068f1bcd44b7d9 -->
<!-- helix:source ../../.github/workflows/test.yml sha256:25301412a5ca6999 -->
<!-- helix:source ../../scripts/release-version.py sha256:b00b4f8a12f0551d -->
<!-- helix:source ../../.github/workflows/release-ui.yml sha256:83b8be272f7302ca -->
<!-- helix:source ../../.github/workflows/release-genie-bundle.yml sha256:3abf5ba9f6f0fddf -->
<!-- helix:source ../../.github/workflows/release-tag.yml sha256:097ca5ccb292c1f6 -->
<!-- helix:source ../../.github/workflows/release-version-guard.yml sha256:1037eabd32707393 -->
<!-- helix:source ../../CONTRIBUTING.md sha256:d0027006597fad67 -->
<!-- helix:source README.md#development sha256:ec26429513feaa3e -->
<!-- helix:source src/documentor/__init__.py sha256:d7a10b0cbd0713d9 -->
<!-- helix:source src/documentor/cli.py sha256:191faf12a91f2e67 -->
<!-- helix:source src/documentor/report.py sha256:ca259831ba95b789 -->
<!-- helix:source src/documentor/lib.py sha256:d10cd55c7e534065 -->
<!-- helix:source src/documentor/catalog/ci/github-actions.yml sha256:40fbab08748e28bb -->
<!-- helix:source src/documentor/catalog/ux-builder/README.md sha256:6b885638317975c7 -->
<!-- helix:source tests/validate-package.sh sha256:04d10a286b09eec7 -->
<!-- helix:source tests/validate-publish.sh sha256:9ed8978eb414fb4f -->
<!-- helix:source ../../scripts/sync_references.py sha256:47919c8d67e2ceb6 -->
<!-- helix:source src/documentor/schemas.py sha256:a870fef6b235097e -->
<!-- helix:source src/documentor/umf_tables.py sha256:74c7a30752f8ed36 -->
<!-- helix:source tests/python/test_schemas.py sha256:fed68ae9a073185b -->
<!-- helix:source tests/python/test_tempo_gaps.py sha256:270fdda9944cc658 -->
<!-- helix:source src/documentor/catalog/ci/github-pages.yml sha256:5656014516fa3a2d -->
# Developer guide

## Quick start

Clone HELIX and enter `tools/documentor`. Use Python 3.11+, [uv](https://docs.astral.sh/uv/), and `just`; Hugo enables the optional site-build tests.

```sh
git clone https://github.com/DocumentDrivenDX/helix
cd helix/tools/documentor
uv sync
uv run just test
```

`uv sync` creates `.venv` with the one runtime dependency (`pyyaml>=6`) and the `dev` group (`pytest>=8`). A passing test script prints an `OK:` line; `validate-architecture-tour.sh` prints `PASS:`. A failure stops the run; most checks print `FAIL:`.

To check the working copy's CLI:

```sh
uv run documentor --version
```

In the HELIX checkout, it prints `documentor <version> (HELIX catalog live /path/to/helix/workflows)`. An installed wheel reads its packaged copy and prints `HELIX catalog packaged <version>`. `--catalog DIR` or the `DOCUMENTOR_CATALOG` variable names another catalog.

To list the optional tools on the machine (hugo, node, Chrome, LibreOffice, the agent CLI):

```sh
uv run documentor doctor
```

To run your working copy against another repository:

```sh
uv run documentor check --root ../some-repo
```

`uvx --from /path/to/documentor` caches its build of a local path. After a change, add `--refresh`, or use `uv run --project /path/to/documentor documentor ...`.

## Repository map

Code is in `src/documentor`, tests in `tests`, and design records in `docs/helix`. [Architecture](architecture.md) explains how the parts fit together.

| Path | What it holds |
|---|---|
| `src/documentor/cli.py` | The `documentor` command and its subcommands; the entry point `documentor.cli:main` |
| `src/documentor/detect.py` | Detects what a repository is (its traits) |
| `src/documentor/generate.py` | Generators for pages whose facts come from a structured source |
| `src/documentor/write.py` | Drives the agent that writes and evaluates written pages (ADR-003) |
| `src/documentor/check.py` | The CI gate: missing, stale, or unreviewed pages |
| `src/documentor/report.py` | The missing artifacts the pages name |
| `src/documentor/site.py` | Assembles the pages into a site |
| `src/documentor/schemas.py` | Publishes referenced schemas and the pinned UMF browser |
| `src/documentor/umf_tables.py` | Reads UMF TableSpec sources for data references |
| `src/documentor/record.py` | Publishes the governed record (the HELIX root) into the site |
| `src/documentor/prose.py` | Prose checks against the voice profile |
| `src/documentor/theme.py` | Resolves the theme a project names |
| `src/documentor/lib.py` | Shared helpers, including which HELIX catalog a run reads |
| `src/documentor/architecture/` | Architecture views, the estate view, the tour, and the field guide |
| `src/documentor/deliverable/` | Deck and brief renderers behind `documentor deck` and `documentor doc` |
| `src/documentor/catalog/traits/` | One YAML file per trait, such as `significant.yml` |
| `src/documentor/catalog/helix/` | The packaged HELIX catalog: `publish/`, `voice.yml`, `deliverables/`, `references/`; do not edit by hand |
| `src/documentor/catalog/ci/github-actions.yml` | The CI template that target repositories copy |
| `src/documentor/catalog/ci/github-pages.yml` | The Pages deployment template, with schema publication and UMF tables |
| `src/documentor/catalog/ux-builder/` | The packaged `plain` theme, copied unchanged from `@ux-builder/tokens` |
| `src/documentor/catalog/site/` | Site layouts and static files |
| `tests/` | `validate-*.sh` end-to-end scripts and `tests/python/` unit tests |
| `docs/helix/` | Product vision, PRD, ADRs, and plans |

A project names a `@ux-builder/tokens` theme in `publish.theme`. documentor uses `plain` when the project names none or the named theme cannot be fetched.

[Command line](cli.md) lists the CLI's commands. [Embedding the library](embedding.md) covers calling the package from Python.

## Running the tests

`uv run just test` runs every suite, and each suite has its own recipe. The end-to-end scripts call `documentor` from `PATH`, so outside `uv run` they fail with `documentor is not on PATH`.

| Recipe | What it exercises |
|---|---|
| `just test-catalog` | The packaged catalog equals HELIX's `workflows/`, and `prose.py` equals the skill's prose audit |
| `just test-guide` | `init`, `build`, `check`, and `review` on a repository with no guide (`tests/validate-guide.sh`) |
| `just test-publish` | Publishing and the site build (`tests/validate-publish.sh`) |
| `just test-traits` | Trait detection and the pages each trait adds (`tests/validate-publish-traits.sh`) |
| `just test-generators` | The generated pages (`tests/validate-publish-generators.sh`) |
| `just test-write` | `write` and `build --write` with a fake agent (`tests/validate-write.sh`) |
| `just test-architecture-views` | Architecture views (`tests/validate-architecture-views.sh`) |
| `just test-architecture-estate` | The estate view (`tests/validate-architecture-estate.sh`) |
| `just test-architecture-tour` | Architecture walkthrough (`tests/validate-architecture-tour.sh`) |
| `just test-python` | Pytest unit tests in `tests/python` |
| `just test-package` | The wheel builds, carries the catalog, and its CLI runs in a clean environment (`tests/validate-package.sh`) |

Run one suite like this; on success the last line starts with `OK:`:

```sh
uv run just test-write
```

`just test-write` needs no agent credentials.

`just test-catalog` runs the sync script in check mode. On success it prints `documentor floor matches workflows/: N files`.

When a change touches `schemas.py` or `umf_tables.py`, run their pytest files before the full suite:

```sh
uv run python -m pytest -q tests/python/test_schemas.py tests/python/test_tempo_gaps.py
uv run just test
```

CI is the `documentor` job in HELIX's `Test` workflow. On pull requests, it runs only when a changed file matches its filter. Manual, weekly, called (release), and tag-push runs always include it; pushes to `main` do not.

The filter covers this package, the catalog sources under `../../workflows/`, `../../skills/helix/scripts/prose_audit.py`, `../../scripts/sync_references.py`, and the `Test` workflow file. Adding the `ci:full` label to a PR does not start the job.

<details>
<summary>The CI job, from HELIX's <code>Test</code> workflow</summary>

```yaml
documentor:
  needs: changes
  if: >-
    needs.changes.outputs.documentor == 'true' && github.event.action != 'labeled' &&
    (github.event_name != 'push' || startsWith(github.ref, 'refs/tags/'))
  defaults:
    run:
      working-directory: tools/documentor
  steps:
    - uses: actions/checkout@v7
    - uses: astral-sh/setup-uv@v7
      with: { python-version: "3.12" }
    - uses: peaceiris/actions-hugo@v3
      with: { hugo-version: "0.160.0", extended: true }
    - run: uv sync
    - run: uv run --with rust-just==1.58.0 just test
    - run: uv run documentor check --root .
```

The `changes` job sets `documentor=true` for every event except `pull_request`. For a PR, it matches the PR's changed files, relative to the HELIX root, against this pattern:

```text
^(tools/documentor/|workflows/publish/|workflows/voice\.yml$|workflows/references/(publishing|writing-pass)\.md$|workflows/deliverables/|skills/helix/scripts/prose_audit\.py$|scripts/sync_references\.py$|\.github/workflows/test\.yml$)
```

</details>

<details>
<summary>The files the wheel must carry, from <code>tests/validate-package.sh</code></summary>

```text
documentor/catalog/helix/voice.yml
documentor/catalog/helix/publish/audiences/developer.yml
documentor/catalog/traits/significant.yml
documentor/catalog/ux-builder/resolved/plain.light.json
documentor/catalog/ci/github-actions.yml
documentor/architecture/js/stage.mjs
documentor/deliverable/render-deck.js
documentor/deliverable/deck-qa.py
documentor/deliverable/lib/script.js
documentor/deliverable/icons/
documentor/deliverable/package.json
```

A new packaged file the CLI needs at run time belongs in this list. `just test-package` also checks that `--catalog` refuses a directory that is no HELIX catalog.

</details>

## Making a change

Edit the module or catalog file, add an assertion to the matching test script, and run that suite, then the full suite. HELIX's [AGENTS.md](../../../../../AGENTS.md) and [CONTRIBUTING.md](../../../../../CONTRIBUTING.md) set the contributor rules.

All Python runs through uv; also run `just test-python-policy` from the HELIX root.

1. Create a branch from `main`:

   ```sh
   git switch -c my-change
   ```

2. Make the change. To change which files a trait detects, edit its YAML under `src/documentor/catalog/traits/`.

3. Add an assertion to the matching script. Scripts exit with an error on a wrong result:

   ```sh
   fail() { echo "FAIL: $*" >&2; exit 1; }
   ```

4. Run the suite, then everything:

   ```sh
   uv run just test-traits
   uv run just test
   ```

5. Try the change on a copy of a real repository. `init` detects what the repository is and proposes its guide. Without a `.helix.yml`, `init` writes one and creates the `docs/helix/` folders, even without `--write`:

   ```sh
   uv run documentor init --root ../some-repo
   ```

   Review the proposed traits and pages.

Three kinds of change follow their own path:

- **A new packaged generator** registers under `[project.entry-points."documentor.generators"]` in `pyproject.toml` as `name = "module:function"`. The function takes `(root, page)` and returns `(body, source_globs)`. A repository's own generator is a command under `generated:` in its `.helix.yml` and needs no entry point.
- **The HELIX catalog** comes from HELIX's `workflows/`. It holds `voice.yml`, the `publish/` and `deliverables/` trees, and four references: `publishing.md`, `writing-pass.md`, `architecture-model.md`, and `umf-schemas.md`. Change these under `workflows/`, then copy them rather than editing `src/documentor/catalog/helix/`:

  ```sh
  uv run just sync-helix
  ```

  The script replaces the whole copy and prints `synced documentor floor -> tools/documentor/src/documentor/catalog/helix: N files`. When the copy and `workflows/` differ, `just test-catalog` lists each `stale:` or `extra:` file and fails. A new file the tool reads from `../../workflows/references/` must be added to the script's `DOCUMENTOR_FILES` list (`../../scripts/sync_references.py`).
- **The prose checks** in `src/documentor/prose.py` must stay byte-identical to `../../skills/helix/scripts/prose_audit.py`. Change both together, or `just test-catalog` fails.

A change to the CLI's behaviour may change the pages in `docs/guide/`. `uv run documentor status` lists every guide page and what it needs next: missing, stale, or unreviewed.

```sh
uv run documentor status
```

When written pages name a HELIX artifact the repository lacks, the report includes `Artifacts that would improve the guide`. Each line names the artifact and the pages written without it, most pages first.

## Releasing

documentor and its packaged catalog ship under HELIX release tags, at the HELIX version.

Obtain a separately authorized release scope from the HELIX release owner before step 2 ([CONTRIBUTING.md](../../../../../CONTRIBUTING.md)).

1. Run the suites and guide check from `tools/documentor`:

   ```sh
   uv run just test
   uv run documentor check --root .
   ```

2. In GitHub's Releases UI, create a new `vX.Y.Z` tag on current `main`, write the release notes, and publish. The UI preparation workflow returns the release to draft and opens a version bump PR. GitHub Actions must have permission to create PRs in the repository.

3. Review and merge that `chore(release): vX.Y.Z` PR. The shared version script updates the four plugin manifests, the Pi package manifest (`package.json`), and the package versions, runtime versions, and lockfiles for documentor. It refreshes current guide source fingerprints; stale fingerprints still require review.

   The tag workflow checks all eight version fields. It corrects an existing draft's tag only when the intervening changes contain version metadata and guide source fingerprints alone. If unrelated changes land meanwhile, it stops for the release owner to resolve the scope.

   It dispatches bundle publication, install smoke tests, and the Pages build. Bundle publication validates versions before any build or upload and publishes the draft with new assets and its original notes.

   It then publishes `plugins/helix` to the organization marketplace; [AGENTS.md](../../../../../AGENTS.md) lists what that needs.

   For local preparation, run from the HELIX root and open a `chore(release): vX.Y.Z` PR:

   ```sh
   uv run --locked python scripts/release-version.py vX.Y.Z --write
   ```

4. Check the release from the tag. The output starts with `documentor X.Y.Z`:

   ```sh
   uvx --from git+https://github.com/DocumentDrivenDX/helix@vX.Y.Z#subdirectory=tools/documentor documentor --version
   ```

The version guard checks the requested tag on manual runs. It returns invalid UI releases to draft without deleting tags. A valid published release is not retagged automatically; corrections normally use a new patch version.

`src/documentor/catalog/ci/github-pages.yml` pins `DOCUMENTOR` to the placeholder `REPLACE_WITH_UMF_RELEASE`. Its verify step fails until `DOCUMENTOR` names a released tag with UMF schema publication; v0.19.1 predates that support.
