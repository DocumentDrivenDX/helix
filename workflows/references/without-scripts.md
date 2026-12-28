# Without Scripts

HELIX needs a host that can read, write, and search files. No mode requires running code. The scripts beside the skill are optional tools that make some checks repeatable, and this page says how to do each one by hand.

## Rules

1. **Run a script only through uv:** `uv run --script <skill-dir>/scripts/<name>.py <args>`. Each script declares its own dependencies and ships a lock file. Do not run one with `python` or `python3`, and do not install packages for it.
2. **When uv is missing, or the host cannot run commands, work by hand** from the section below. Do not stop, and do not ask the user to install anything before you continue. You may say that uv would let the script run.
3. **Say what was done which way.** In the handoff, name each script that did not run, what you checked by hand, and what you did not check. A hand check is never reported as a script passing.
4. **A script that fails to start has checked nothing.** Report the error and work by hand.

The scripts' other files (`prose_audit.py`, `figure_attributes.py`, `structured_blocks.py`) are parts of `validate-instance.py` and `assessment-tables.py`, and `style_rules.py` is shared by `validate-instance.py` and `check-deliverable.py`. Their rules are in those sections.

## validate-instance.py

Read the instance, its type's `meta.yml` and `template.md`, and the flow's profile (`profiles/<profile>.yml`; `software-delivery` when the flow names none). Findings are **blocking** or **warning**. As in `modes/validate.md`, a finding is evidence to assess and not an automatic gate.

**Scope and tier.** When `ddx.scope` is set and `validation.by_scope.<scope>` exists, its `required_sections`, `pattern_checks`, and `automated_checks` replace the type's. When the profile's `validation.default` does not include `all` and the publish tier was not asked for, every blocking finding becomes a warning except frontmatter, link, and structured-block findings, which stay blocking. Lifecycle status selects nothing.

**Frontmatter and links.**

- A file without `ddx:`, or with an empty `ddx:`, is acceptable. Any other `ddx:` value must be a mapping with `id`, and `authoring.home` of `repo` or `external-tool`.
- `ddx.links` is a list. Each entry is an id string, or a mapping with `id`. A mapping with the legacy key `target:` and no `id` is read as `id:`, with a warning to rename it.
- Warn on a `kind` outside `informed_by`, `informs`, `addresses`, `evaluates`, `supported_by`, `contradicts`, `answers`, or, when the profile's `edge_kinds` is not empty, outside that list (`informed_by` and `informs` are always allowed). An empty or missing list restricts nothing.
- `authority` is `advisory` or `governing`. `governing` blocks when the profile grants only advisory authority for that scope: `cross_graph` for a link with `graph:`, else `within_graph`. The defaults are advisory across graphs and positional within one.
- An `answers` link names `question:`, a whole number of 1 or more.
- At the publish tier, each link whose kind is in `validation.pin_links.kinds` has `rev: git:<7-40 hex>` or `rev: sha256:<64 hex>`.

**Content.**

- `required_sections`: each id matches an H2. To make the id from a heading, lower-case it, turn each run of other characters into `_`, and trim `_`. For a YAML artifact, each id is a key.
- `pattern_checks`: count the regular expression's matches in the body and compare with `expected` (a number means exactly that many; `>=N`, `>N`, `<=N`, `<N`, and `==N` compare). An entry with `in: ddx.<field>` (a top-level field) searches that front-matter value instead, and is skipped when the file has no `ddx:` block or an empty one. A missing field reads as empty text, so a check that needs a match fails and an `expected: 0` check passes; a malformed `ddx:` block or a missing `ddx.id` is reported by the front-matter rule above either way, and a match in the body never stands in for the field. `pattern: id_format` means the type's `id_format.pattern`, matched against the whole value (a trailing newline does not match), and is used only with `in: ddx.<field>`.
- `placeholder`: outside code fences, `[TODO]`, `TBD`, `<placeholder>`, `[Fill in]`, and `[NEEDS CLARIFICATION` block. A bracketed capitalized phrase that is not a link, such as `[Name]`, is a warning.
- A citation of repository history (a pull request number, a pull request or commit URL, or a commit hash) is a warning.

**`automated_checks` types.** Run only the types the `meta.yml` entries name, each at its entry's `severity` (blocking when it gives none).

| Type | Rule |
|---|---|
| `unique_constraint` | Values of `field` do not repeat. Read them from table columns and `**Label**: value` lines; a field ending `_id` also reads `id`. |
| `not_equals` | No value of `field` equals `value`. |
| `module_boundaries` | Skip when there is no `## Module Boundaries`; otherwise exactly one. `**Source Applicability**:` is `source; <reason>` or `source-free; <reason>`. A source project fills `**Integration Owners**`, `**Construction Policy**`, and `**Boundary Check**`, and has a table with at least one row filling Module, Responsibility / Owned Types, Public API, Allowed Dependencies, and Forbidden Dependencies. |
| `ux_coverage` | Skip when there is no `## UX Coverage`; otherwise exactly one. Its table (Pattern, Disposition, AC IDs or reason) lists each of `navigation`, `keyboard-overlays`, `async-actions`, `forms`, `data-states`, `destructive-actions` once. `not-applicable` gives a concrete reason. `covered` gives unique `US-<n>-AC<m>` ids. It does not require a mapping table. |
| `findings_sources` | When `## Findings` exists, the first table under `### Claims` has a Source column, filled for every claim (`-`, `n/a`, and `none` are empty). |
| `scope_amendments` | When `## Scope Amendments` exists, its table has Date and Answered By columns; every row's Date is `YYYY-MM-DD` and its Answered By is filled (`-`, `n/a`, and `none` are empty). |
| `reader_views` | `## Views` has `###` headings `Risk & Compliance`, `Finance`, `IT Operations`, and `Apps Dev`, none empty; one that does not apply says Not applicable or Not researched. A document with no Views section gets a warning only. |
| `limits_table` | A table under `## Limits of the Position` has exactly the columns Condition, Option that wins, Evidence, and at least one row. No table is a warning only. |

**Visuals.** Each fenced `visual` block has `id=<id>` on its opening line (lowercase letters, digits, hyphens; unique, counting Mermaid `%% id:` names). Its body is a YAML mapping with a `source` and no `kind`, or with `kind`, `form`, and `question`. Kinds and forms: flow (network, pipeline, zoned, lanes, architecture); sequence (lifelines, ladder); structure (stack, tree, nested, entities); state (machine, lifecycle); timeline (milestones, roadmap, history); comparison (matrix, quadrant, before-after); metric (stat, bar, line, meter). A pair the type's `visuals:` does not list is a warning.

**Figures.** A `{...}` list naming `basis`, `source`, `accessed`, `inputs`, or `method` blocks unless: no name repeats; `basis` is `published`, `third-party`, `not-published`, or `derived`; a `published` or `third-party` figure gives `source` and a real `YYYY-MM-DD` `accessed` date; and a `derived` figure gives `inputs` and `method`. Ignore code, HTML comments, and link destinations.

**Prose.** Only for a type with `prose.audience: human`, and not for a path matching `prose.exempt` in `.helix.yml`. Take the limits for the type's voice profile from `voice.yml`: words per sentence, sentences per paragraph or list item, words per table cell, and any `prose.budget_words`. Flag each breach and each phrase under `prose.avoid_phrases`, `information_only`, and `pronouns` (a quoted or code mention does not count). Unless the type sets `prose.style: false`, also flag, per sentence or table cell, the `human-facing` style rules `style_rules.py` applies to documents: contrastive reversals ("not X, but Y"), slogans and flattery, bureaucratic euphemism, em dashes, copula avoidance ("serves as", "boasts"), borrowed authority, a list item that opens with a bold label, shouting labels, mannered phrases, narrating the document, invented status words, marketing register, internal taxonomy codes, and record identifiers such as ADR-009, RISK-004, or DB-001 (workstream outcome ids such as WS-1-good are exempt). A cell holding only a dash means none. Do not flag a phrase twice when the phrase list already caught it. Findings are warnings unless the project sets `prose.strict: true`. Count paragraphs, list items, and table cells; skip frontmatter, headings, code fences, comments (a `<!--` inside inline code is text), generated blocks between `<!-- name: ... -->` and `<!-- /name -->`, and lines matching `prose.skip_lines`. Block quotes and collapsed `<details>` are checked but left out of the budget.

**Structured blocks** (`assessment:`, `recommendations:`, `weights:`): check the next section's data rules. They block.

## assessment-tables.py

A document needs this only when its front matter holds an `assessment:`, `recommendations:`, or `weights:` block. The block is the record; the tables are written from it. Change the block, then rewrite the table. Never edit a table to differ from its block. When you write tables by hand, say so in the handoff, so a later script run can confirm them.

**Shared files.** `criteria.yml` (`criteria:` entries with `id`, `label`, and optional `definition`, `concern`, `view`; each of `label`, `definition`, and `concern` is a single line of text; unique ids; no weights) sits in the nearest ancestor directory that has it, searching no higher than the one holding `.helix.yml`. A `views.yml` beside it (`views:` entries with unique `id` and a `label`) makes every `view:` one of those ids. A `keys.yml`, found the same way, maps short lower-case keys to document ids under `keys:`. A key is not itself a document id, appears once, and is not also a linked id. A key may stand for a subject or a `based_on` assessment inside a block, never in `ddx.links`. A document that uses a key records it under a top-level `keys:`, matching `keys.yml`.

**Placement and data rules.** `assessment:` belongs only on a technology assessment; `recommendations:` and `weights:` only on a position paper.

- **Assessment:** `criteria` is a list of ids from `criteria.yml` without repeats. `subjects` is at least two different `{id, label}` entries, each linked in `ddx.links` as `evaluates` or `supported_by` without `graph:`. `ratings` has exactly one entry for every criterion and subject, each with exactly one of `finding` or `gap`, on one line. Optional `comparison.rows` is `criteria` (default) or `subjects`; `comparison.tables` places every criterion in exactly one list. No weights anywhere in it.
- **Recommendations:** a non-empty list. Each has `subject` (linked as above) and `context`, a pair that appears once; `stance` of `recommended`, `conditional` (which needs `conditions`), `watch`, or `avoid`; `rationale`; `based_on`, a non-empty list of `{assessment, criteria}`, each assessment linked as `supported_by` and each criterion in `criteria.yml`; `since` and a later `review_by` as `YYYY-MM-DD`; and `approved_by` with `approved_on`, both or neither. `label`, `context`, and `conditions` are one line. At the publish tier each `based_on` link has a pinned `rev`.
- **Weights:** a non-empty list of `{criterion, weight, reason}`. `weight` is `decisive`, `important`, or `minor`, never a number. `reason` is one line. Each criterion appears once, is in `criteria.yml`, and has a `finding` (not only a gap) in an assessment the paper links as `supported_by`. Search the assessments under the directory holding `criteria.yml`.

**The tables.** Replace only the table; leave the prose around it. Trim each cell and write `|` inside a cell as `\|`. In the line under the header, give each column as many hyphens as its header has characters, plus two.

| Section (first table unless said otherwise) | Columns | Rows |
|---|---|---|
| `## Criteria` | Criterion, Definition, Concern | One per criterion in the block's order: its label, its definition, its concern or `none` |
| `## Comparison`, rows are criteria | Criterion, then each subject's label | One per criterion: its label, then each subject's finding or gap |
| `## Comparison`, rows are subjects | Option, then each criterion's label | One per subject: its label, then each finding or gap |
| `## Recommendations` | Technology, Stance, Context, Conditions, Based on | One per entry: `label` or the subject id; the stance name with `(Approved)` when `approved_by` is set, else `(Proposed)`; context; conditions or empty; the `based_on` assessment ids joined by `, ` |
| `## Decision Criteria` | Criterion, Weight, Why | One per weight: the criterion's label; Decisive, Important, or Minor; the reason |

Stance names are Recommended, Use with conditions, Watch, and Avoid. The Comparison section has one table for each list in `comparison.tables` (one table of all criteria when there is none), and no other tables. With keys, resolve each key to its document id before building the cells.

## pin-sources.py

A pin records which revision of each source a document was issued from. It applies to `ddx.links` mappings whose kind is `informed_by`, `evaluates`, or `supported_by`. A link id that contains `/`, ends in `.md`, or contains `.md#` is the path of a tracked Markdown file: look from the repository root first (a leading `./` is ignored), then relative to the document; if no tracked file is there, report it missing, since a source outside this repository needs `graph:`. Any other id is a `ddx.id`; if two tracked files declare it, report it missing. A link with `graph:`, or a `ddx.id` no tracked file declares, belongs to the runtime; report it as external. When indexing ids (reading CRLF line endings as LF), name each file whose front matter is not valid YAML, has no closing `---` line, or whose `ddx` is not a mapping; its `ddx.id` is not indexed, but a path id can still name it. Write each `rev` under its own link entry only. Fill a blank `rev:` in place; never add a second key. A source cited by `ddx.id` whose front matter no longer reads is found by that id in its pinned content, for either scheme.

A `rev` is `git:<commit>` (7 to 40 hex) or `sha256:<64 hex>`; anything else fails. Never type a hash or commit id you did not read from a tool.

- **Pin:** find the source file, then add `rev:` under the link. Leave an existing `rev` alone, unless it is a `git:` rev whose commit is not in the current branch's history (`git merge-base --is-ancestor <commit> HEAD` fails, as after a rebase or squash), and only when that commit's content of the file matches the content you would pin now; otherwise report it and let a reviewer re-pin. `check` notes such a pin, since a fresh clone may not have its commit. Check `git --literal-pathspecs status -- <file>`: uncommitted changes are in a hash pin but not a commit pin, so say so.
  - **Commit pin** (`pin`): run `git --literal-pathspecs log -1 --format=%H -- <file>` and write `rev: git:<that commit>`. A file with no commit must be committed first.
  - **Content pin** (`pin <doc> --sha256`, or a host without git commands): write `rev: sha256:<hex>` of the file's bytes as checked out. Line-ending conversion changes those bytes, so once the file changes, its pinned version is found again only if the checked-out bytes are what Git stores (no conversion); otherwise re-pin. It names no commit, so use it on a branch that will be rebased or squash-merged. If the host can do neither, leave the link unpinned, report that the document cannot be issued as pinned from this host, and name what is needed (git).
- **Check:** find the pinned content. For `git:`, `git cat-file blob <commit>:<file>`. For `sha256:`, the current file if its hash matches, else the first version in `git --literal-pathspecs log --format=%H -- <file>` whose blob hash matches. No content found is missing. If two links pin different content for one file, materialize the first and report the second. Content that differs from the current file is drift; the document keeps its pinned content.
- **Materialize:** write each pinned content found by Check into the target directory under the source's path.

## check-comments.py

`uv run --locked --script <skill-dir>/scripts/check-comments.py --base <base-rev>` is a tripwire for honest mistakes on added lines, not a proof or a defense against evasion. The review pass in `workflows/modes/review.md` is the authority; native linters own suppression and commented-code enforcement where they exist.

By hand, read the lines added since `git merge-base <base-rev> HEAD`, including staged, unstaged and untracked work. An added comment line passes only if it is a URL reference, `SAFETY:` (Rust, with its continuation lines), `@covers US-<n>-AC<m>`, a bare `ADR-`/`CONTRACT-`/`TD-` reference, a license header, a build or codegen directive or shebang, a suppression carrying a reason or its closer, or an API doc comment on an externally consumed interface. Fail every other comment and every added suppression without a reason. Generated files are out of scope.

Skip a generated file if a leading comment starts with `@generated` or contains the standard `Code generated … DO NOT EDIT` notice at the start of its comment text. Only consider comment-only lines before the first line containing code. Code after a closing block comment ends the header on that line.

Also skip paths listed in the repository-root `.comment-gate-generated` file. For a diff check, read that file from the merge base so a change to the list cannot exempt files in the same diff. For a repository-wide audit, read the working-tree copy. Use UTF-8, with an optional byte order mark, and put one literal repository-relative path per line. Trim surrounding whitespace and ignore blank lines and lines starting with `#`. An entry ending in `/` covers that directory and its descendants. All other entries match one exact path, including any glob characters. For example, `src/*.py` matches only a file literally named `*.py` in `src`. A missing list gives no exemptions. Stop and report an error if the list cannot be read or decoded, or if it is a symlink or another non-regular file.

The script exits 1 for disallowed comments or suppressions. It exits 2 if it cannot resolve the base or diff, cannot read the generated-path list, or runs in CI with a base that contains HEAD. `--repo-wide` audits every line of each in-scope file. The script needs Git and `uv` and reports how many files it did not check.

It checks recognized forms only:

- Comment markers in common source files, and suppression comments for the linters it knows, with Rust `allow`/`expect`. Annotations and pragmas such as `@Suppress`, `@SuppressWarnings` and `#pragma warning disable`, and docstrings as documentation, are left to review and native linters.
- `--public-api GLOB` allows `///`, `//!` and `/**` doc comments in matching files; ordinary comments there still fail. The glob is matched with `fnmatch` against the repository-relative path, so `sdk/*` includes every depth. Go has no distinct doc-comment syntax, so review its public docs by hand.
- It reads one line of a comment suppression at a time. Put a block suppression and its reason on one line; a wrapped block suppression is flagged even with a reason, so confirm it by hand and record it as for string content below.
- An added comment that contains a URL passes, including a commented-out line with a URL in it; the review pass decides whether it is a real reference.
- It does not parse multi-line strings: a line inside a docstring, raw string, template or here-document that looks like a comment is flagged. Reword the literal so that line does not start with a comment marker (for example, join separate quoted lines). If the content must be verbatim, confirm by hand that it is string data, record the flagged `path:line` in the review, and complete the check by this by-hand route.

## check-deliverable.py

Run these over a deck, brief, or one-pager script. Read `deliverables/slide-patterns.yml`, `deliverables/theme.yml`, and the chosen flow in `deliverables/flows/<flow>.yml`. Items are blocking unless marked as warnings.

- **Structure:** `## Brief`, `## Story`, `## Content`, `## Sources`, `## Assumptions and gaps`, and `## Render` exist. Units are `### <n>. <title>` under Content, each with `**Pattern**`, `**Body**`, `**Visual**`, `**Notes**`, and `**Sources**` lines. Patterns come from `slide-patterns.yml`. Sources has `S<n>` rows; each unit cites at least one, and only existing ones.
- **Placeholders:** none of the markers listed under `validate-instance.py`. A bracketed capitalized phrase is a warning.
- **Titles:** unless the flow's `heading_style` is `label`, the document title and every unit title outside `appendix-sources` makes a claim: at least three words, and not a label such as Overview, Background, Results, Summary, or Next steps. A title has no "N of M" count. A brief or one-pager writes titles in sentence case. At most 10 words (aim for 8).
- **Title and shape writing:** apply the headline pass and shape pass in `modes/present.md` and the human-facing voice profile to titles, bullets, and visual cells: no contrastive reversal, colon list, imperative chain, listicle count, stacked negation, forced triplet, flattery, slogan, universal claim, mannered or marketing phrase, invented status, internal code, catalog count, hedge, em dash, or narration of the document. This is judgement. The script also matches fixed phrase lists that are not repeated here, so report that those lists were not matched.
- **Visuals:** specific, at least six words, saying what is shown, its series, and its source. In a `kind:` spec no field value contains a period followed by a space. Any owner, date, or likelihood and impact grade in a spec appears in Sources or in Assumptions and gaps.
- **Vocabulary:** no HELIX ids or terms (artifact ids, work item, acceptance criteria, artifact graph, ddx, activity names used as stages) in a title, body, notes, or visual cell (a spec's list items, cells, captions and node labels). A path in the Sources table is provenance and may name an id. Warn on project jargon the audience would need defined.
- **Numbers:** every figure of two or more characters in a body or visual spec appears in the Sources table. Layout fields in a spec do not count.
- **Limits (warnings):** the pattern's bullet, word, and title limits. For a brief or one-pager, multiply word limits by 2.5 and bullet counts by 1.5. Warn on more consecutive units of one pattern than the density limit (double it for documents), a one-pager over `max_words_one_pager` (450), two shapes on a slide that say the same thing, neighboring titles with no content word in common, and a deck with more than 12 content slides.
- **Deck order:** `title` first. End with `ask-next-steps` then `appendix-sources`; when the flow does not require the ask, end with `appendix-sources`.
- **Coverage:** Brief has `**Breadth**: survey` or `deep-dive`. Story has a `**Concept coverage**` table marking each group `covered` or `omitted`, with a reason of three words or more for an omission. A survey covers at least five groups. Every Must cover item is covered; no unit mentions a Must omit item.
- **Render:** lists at least one rendered target path. Warn when it does not record that each page was rendered and inspected, naming what the host lacks, or when `ddx.authoring.export` is not one path.

## corpus-inventory.py

It lists candidates before anyone decides what to say. By hand, for the declared scope:

1. Make one row per Markdown file: authority rank, type, title, heading claims, and size. Rank by activity directory, `00-discover` as 1 through `06-iterate` as 7. A README or principles file ranks with frame (2), and anything else ranks last (9).
2. **Structure:** from `graph.yml`, the activity gates, and the concerns index, list the authority chain, how changes propagate between layers, the gates and floors, and what runs unasked. These are concept groups even when no document names them.
3. **Roles and hand-offs:** note who approves, confirms, reviews, decides, stops, infers, or records, and for whom.
4. **Authority floor:** every heading and table row of the top-ranked documents is a candidate, however rarely it recurs.
5. **Recurrence:** group the other terms that appear in two or more documents.

A hand inventory of a large scope may not read every file. Say which files you read and which you did not.
