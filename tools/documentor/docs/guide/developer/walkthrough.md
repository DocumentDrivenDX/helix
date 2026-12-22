<!-- helix:publish audience=developer page=walkthrough kind=explanation voice=onboarding budget=1100 written=agent-opus reviewed=2026-12-22/claude-sonnet-5-5/b82fcb43ea32c3ff -->
<!-- helix:gap artifact:architecture -->
<!-- helix:source src/documentor/cli.py sha256:191faf12a91f2e67 -->
<!-- helix:source src/documentor/check.py sha256:9aa1a4456c60efa4 -->
<!-- helix:source src/documentor/lib.py sha256:d10cd55c7e534065 -->
<!-- helix:source src/documentor/generate.py sha256:cfe95bf4a6673f90 -->
<!-- helix:source src/documentor/visuals.py sha256:cb89d19f6bf978bb -->
<!-- helix:source tests/python/test_visuals.py sha256:ae5255788092fcde -->
<!-- helix:source tests/python/test_architecture_views.py sha256:9074cca30bcfa787 -->
<!-- helix:source src/documentor/report.py sha256:ca259831ba95b789 -->
<!-- helix:source src/documentor/write.py sha256:896be72d7ebd9de9 -->
<!-- helix:source src/documentor/catalog/ci/github-actions.yml sha256:40fbab08748e28bb -->
<!-- helix:source tests/validate-guide.sh sha256:5aeff6db946414a9 -->
<!-- helix:source tests/validate-publish.sh sha256:9ed8978eb414fb4f -->
<!-- helix:source tests/validate-publish-traits.sh sha256:6f8a932174fe2332 -->
<!-- helix:source tests/validate-write.sh sha256:75b9802dd8a914e8 -->
<!-- helix:source tests/python/test_report.py sha256:8952e75926f6350b -->
<!-- helix:source tests/python/test_generators_ops.py sha256:7b51edcbc2916d4e -->
<!-- helix:source justfile sha256:70068f1bcd44b7d9 -->
<!-- helix:source src/documentor/schemas.py sha256:a870fef6b235097e -->
<!-- helix:source src/documentor/site.py sha256:8591447d1bd3d39c -->
<!-- helix:source tests/python/test_schemas.py sha256:fed68ae9a073185b -->
<!-- helix:source tests/python/test_site.py sha256:5f5260a3996fdb55 -->
# Request walkthrough

## Scenario

The critical request is `documentor check --root .`, which the CI template in `src/documentor/catalog/ci/github-actions.yml` runs on every pull request. It fails when the guide falls behind the repository:

```sh
uvx --from "$DOCUMENTOR" documentor check --root .
```

Take one pull request that edits a file a written page cites as a source. The check must fail, name the page as stale, and need no agent or network.

No architecture artifact governs these steps. [Architecture](architecture.md) describes the parts.

## Sequence

The request reads the configuration, plans the pages, gives each a state, checks views and pages, and writes nothing.

```mermaid
sequenceDiagram
  participant CI as CI job
  participant CLI as cli.main / guide_main
  participant Lib as lib.plan
  participant Assess as cli.assess
  participant Check as check.run_check
  participant Views as cli.views
  CI->>CLI: documentor check --root .
  CLI->>Lib: config_of(root), publish.schema == SCHEMA, audiences, plan(config, root)
  Lib-->>CLI: list of PagePlan
  CLI->>Assess: state of each page
  Assess->>Check: parse_page, check_generated or check_sources
  CLI->>Views: views(root, config, write=False)
  CLI->>CLI: report(root, pages, view_state), with gap_lines
  CLI->>Check: run_check([out], root, False)
  Check-->>CLI: Findings (blocking, warnings)
  CLI-->>CI: exit 0 or 1
```

## Steps and evidence

Each step has a test against a fixture repository.

1. **Dispatch.** `main` in `src/documentor/cli.py` takes `--catalog DIR`, the HELIX catalog to read. It sends tool names such as `check-pages` or `visuals` to their modules and everything else, `check` included, to `guide_main`.
2. **Configuration and plan.** `config_of` reads `.helix.yml`, and `guide_main` refuses a `publish.schema` other than `SCHEMA` in `src/documentor/lib.py`. `plan` builds one `PagePlan` per page from the audiences, the traits, and the project's own pages. It applies `delegate`, `existing`, and `skip`.
3. **Page state.** `assess` gives each page one state: delegated, empty, missing, unadopted, stale, unreviewed, or current. It regenerates and compares a generated page. A written page is compared by source digests, then by its `reviewed=` stamp against the body.
4. **Architecture views.** `views` checks the architecture views against the model without rewriting them. With no model, the state is `none`; with `publish.visuals` set and current views, it also calls `visuals.check`.
5. **Visuals.** `visuals.check` compares each `umf.visual` document in the `visuals` directory under `publish.out` with the model's projection. Any missing, changed, undrawn, or orphaned document makes the views `stale`.
6. **Gaps.** `assess` turns gap lines into "written without" notes. `report` prints the states and calls `gap_lines` in `src/documentor/report.py`, which lists missing artifacts, the one behind most pages first.
7. **Page checks.** `run_check` in `src/documentor/check.py` walks every page under the output directory. It checks sources, kinds, links, backticked paths, cited tests, handling patterns, scope, prose, and unmapped watched files.
8. **Verdict.** `guide_main` prints the report and finding counts. It returns 1 on a blocking finding, an unfinished page, or stale views.

`documentor write` in `src/documentor/write.py` acts on these states. A missing or stale page goes to the writer. An unreviewed page goes to the evaluator, or back to the writer when its page checks have findings.

| Step | Test | What it asserts |
|---|---|---|
| Plan | `tests/validate-guide.sh` | `build` lists the missing tutorial; a skipped audience page is not planned |
| Schema | `tests/validate-guide.sh` | A `schema: 2` block is refused with "reads schema 1" |
| Page state | `tests/validate-guide.sh` | An unevaluated page shows `REVIEW`; a changed source shows `STALE` and fails `check` |
| Gaps | `tests/validate-write.sh` | `status` reports a page written without the architecture artifact |
| Gap order | `tests/python/test_report.py` | The artifact behind most pages comes first; no gaps prints no lines |
| Generated pages | `tests/validate-publish-traits.sh` | A new manifest makes the generated page stale and names the regenerate command |
| Source digests | `tests/validate-publish.sh` | An uncited section's change passes; a cited H2 or H3 change blocks |
| Architecture views | `tests/python/test_architecture_views.py` | A view past the element ceiling, or a group escaping its view, is reported |
| Visuals | `tests/python/test_visuals.py` | A missing document is reported; drawn documents pass; a changed view makes one stale |
| Review stamp | `tests/validate-write.sh` | The writer cannot review its own page |
| Evaluation | `tests/validate-write.sh` | The reviewer model evaluates the page the evaluator prompt names |
| Revision | `tests/validate-write.sh` | An unreviewed page with prose findings goes to the writer |
| Revision | `tests/validate-write.sh` | A stale page is revised with the moved sources |
| Page checks | `tests/validate-publish.sh` | Broken links, missing paths, handling patterns, and writes outside scope block |
| Verdict | `tests/validate-guide.sh` | A complete, evaluated guide passes `check` |

Run the end-to-end tests:

```sh
uv run just test-guide
# OK: documentor takes a repository from no guide to a checked, evaluated guide and its site, and catches it going stale
uv run just test-publish
# OK: documentor check-pages stamps, pins staleness to sections, blocks broken links, paths and sources, ...
```

<details>
<summary>The assertions behind the scenario</summary>

`tests/validate-guide.sh`, after the pages are written and reviewed:

```sh
$rg check --root "$p" >"$tmpdir/out" 2>&1 || fail "a complete, evaluated guide should pass: $(cat "$tmpdir/out")"

# A changed source makes the written page stale, and a new plug-in the generated one.
printf '# Vision\n\n## Mission\n\nReview and pay claims.\n' >"$p/docs/helix/01-frame/vision.md"
$rg check --root "$p" >"$tmpdir/out" 2>&1 && fail "a changed source should fail the check"
grep -Eq "STALE +about" "$tmpdir/out" || fail "expected the written page stale: $(cat "$tmpdir/out")"
```

`tests/validate-guide.sh`, the schema refusal:

```sh
$rg status --root "$p" >"$tmpdir/out" 2>&1 && fail "a schema documentor does not read should be refused"
grep -q "reads schema 1" "$tmpdir/out" || fail "expected the schema refusal: $(cat "$tmpdir/out")"
```

`tests/validate-write.sh`, the evaluator model:

```sh
grep -q "^sonnet evaluate docs/guide/developer/index.md$" "$FAKE_LOG" || fail "the evaluator should be the reviewer model"
```

`tests/validate-write.sh`, a prose finding sends the page to the writer:

```sh
printf '\nOne. Two. Three. Four. Five.\n' >>"$project/docs/guide/developer/developer-guide.md"
: >"$FAKE_LOG"
"$rg" write --root "$project" --agent "$agent" >/dev/null 2>&1 || fail "a page blocked by its checks should be revised"
grep -q "^opus write docs/guide/developer/developer-guide.md$" "$FAKE_LOG" || fail "a page with prose findings should go to the writer"
```

</details>

## Failure paths

Every failure exits 1 with a line naming the page and the next action; usage errors exit 2.

| Condition | Where it is caught | What the reader sees |
|---|---|---|
| `--catalog` without a directory | `main` | `documentor: --catalog needs a directory ...`, exit 2 |
| `publish.schema` differs from `SCHEMA` | `guide_main` | `... this documentor reads schema 1 ...`, exit 2 |
| No audiences in `.helix.yml` | `guide_main` | ``No guide yet: run `documentor init` first.``, exit 2 |
| An unknown trait id | `load_traits`, via `plan` | `documentor: unknown trait(s) ...`, exit 2 |
| A planned page has no file | `assess` | `MISSING`, with "write it (`documentor write`, or HELIX guide mode)" or "run `documentor build`" |
| A cited source changed | `check_sources` | `STALE`, naming the source that changed |
| A cited source was deleted | `check_sources` | Blocking `missing-source` |
| The body changed after review | `assess` | `REVIEW`: "changed after its evaluation; evaluate it again" |
| A generated page differs from regeneration | `check_generated` | Blocking `stale`: "its sources changed" |
| A broken link or backticked path | `check_links` | Blocking `broken-link` or `missing-path` |
| A cited test the file does not define | `check_tests` | Blocking `missing-test` |
| Text matches a `handling` pattern | `check_handling` | Blocking `handling`, also for drawings beside the pages |
| Views drifted from the model | `views` | `architecture views: stale`, with the problems |

`check` reports prose breaches as warnings, because `guide_main` calls `run_check` without strict prose. `documentor check-pages --strict-prose` blocks on them. `documentor write` sends them back to the writer before the evaluator sees the page.

## Where to change what

Each change has one function to edit and one test to extend first.

| To change | Edit | Prove it in |
|---|---|---|
| Which pages a repository gets | `plan` in `src/documentor/lib.py`, or a trait in `src/documentor/catalog/traits/` | `tests/validate-guide.sh` |
| The configuration schema version | `SCHEMA` in `src/documentor/lib.py` | `tests/validate-guide.sh` |
| A page state or its message | `assess` in `src/documentor/cli.py` | `tests/validate-guide.sh` |
| How gaps are grouped in the report | `gaps` and `gap_lines` in `src/documentor/report.py` | `tests/python/test_report.py` |
| A new check on page files | `run_check` and its helpers in `src/documentor/check.py` | `tests/validate-publish.sh` |
| How a generated page is built | A `@generator` function in `src/documentor/generate.py` | `tests/validate-publish-generators.sh` |
| A CI, task, schema, or compose generator | `ci_pipelines`, `tasks`, `database_schema`, or `compose_services` in `src/documentor/generate.py` | `tests/python/test_generators_ops.py` |
| Which pages go to the writer or the evaluator | `run` and `write_page` in `src/documentor/write.py` | `tests/validate-write.sh` |
| What the evaluator is told to read | `reviewer_prompt` in `src/documentor/write.py` | `tests/validate-write.sh` |
| When `check` fails | The end of `guide_main` in `src/documentor/cli.py` | `tests/validate-guide.sh` |
| Where schemas are published for a site target | `schema_output_dirs` in `src/documentor/site.py` | `tests/python/test_schemas.py` |
| How `documentor site --check` detects content drift | `check_site` in `src/documentor/site.py` | `tests/python/test_site.py` |
| The CI job projects copy | `src/documentor/catalog/ci/github-actions.yml` | No test runs it |
| Voice limits and banned phrases | Synced from HELIX with `just sync-helix`, not edited in `src/documentor/catalog/helix/` | `just test-catalog` |

`documentor schemas --check` reports schema freshness outside the guide gate. Static, Hextra, and Hugo builds publish the schemas. A Hugo build without a site makes `schema_output_dirs` stop with "no Hugo site found; set publish.site.site_dir".

`check_site` regenerates into a disposable clone under the repository, never into the working tree. If the hard-link copy fails, it removes the partial clone and makes a full copy.

Run the Python unit tests alone:

```sh
uv run just test-python
```

Run the whole suite before you open a pull request:

```sh
uv run just test
```

The [Developer guide](developer-guide.md) covers setup, and [Command line](cli.md) lists every command.
