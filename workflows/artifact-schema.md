# HELIX Artifact Schema

HELIX defines a portable artifact catalog and a portable artifact instance
shape. The schema is intentionally substrate-neutral: a human team, DDx,
Claude Code, Databricks Genie, or another runtime can read the same catalog and
artifact frontmatter without becoming the authority for the schema.

HELIX adopts the `ddx:` frontmatter namespace as the shared instance schema
because DDx is the current reference consumer and already ships the loader that
uses this shape. The namespace name is historical. It is not a statement that
HELIX artifacts require DDx.

## Scope

This specification covers four layers:

1. Artifact-type metadata in `meta.yml` files.
2. Instance metadata in Markdown frontmatter under the `ddx:` key.
3. Naming, directory, ID, and activity progression conventions.
4. Known consumers and the parts of the schema they read.

The schema is open. Consumers must ignore fields they do not understand unless a
field is required by this document. Artifact types may define domain-specific
extension sections when the common schema is not expressive enough.

## Artifact-type metadata: `meta.yml`

Each artifact type in the catalog may include a `meta.yml` file next to its
`template.md` and `prompt.md` files. The metadata describes the artifact type,
not a specific project artifact instance.

Canonical location:

```text
workflows/activities/<activity-number>-<activity-name>/artifacts/<artifact-type>/meta.yml
```

Example path:

```text
workflows/activities/02-design/artifacts/adr/meta.yml
```

### Required fields

| Field | Type | Meaning |
| --- | --- | --- |
| `artifact.name` | string | Human-readable artifact type name, such as `Product Vision` or `ADR`. |
| `artifact.id` | string | Stable artifact-type identifier. Use kebab-case unless the type has a widely used acronym convention. |
| `artifact.type` | string | Broad artifact class, such as `document`, `registry`, `checklist`, `plan`, `report`, or `implementation`. |
| `artifact.activity` | string | HELIX activity that owns this type. Use the activity slug, such as `discover`, `frame`, `design`, `test`, `build`, `deploy`, or `iterate`. |
| `description` | string | Practical description of what the artifact is for and when a team should create it. |
| `output.location` | string | Conventional location for instances of this type in a HELIX project. |
| `output.format` | string | Expected output format. Markdown is the default catalog format. |

### Recommended fields

| Field | Type | Meaning |
| --- | --- | --- |
| `artifact.level` | string | Granularity tier the artifact targets, such as `project`, `feature`, `story`, or `interface`. Use when the type can exist at multiple levels of the artifact hierarchy. |
| `artifact.optional` | boolean | Whether the artifact type is conditional rather than generally expected in its activity. Omit or set `false` for normal activity artifacts. |
| `voice` | string or mapping | Voice profile for generated and reviewed instances of this artifact type. Omit to inherit `artifact-signal` from `workflows/voice.yml`; use a string for a direct profile reference or a mapping when the type needs a primary profile plus bounded overrides. |
| `prose` | mapping | For a type people read as delivered text (a type whose `voice` is `human-facing`; every other type omits it): `audience: human` turns on the prose audit (`workflows/voice.yml` limits and phrase lists, measured by `validate-instance.py`), `budget_words` caps the instance's prose units, `skip_lines` lists regular expressions for lines the audit ignores (matched after HTML comments are removed). The audit also applies the `human-facing` avoid list (the document rules in `skills/helix/scripts/style_rules.py`, which `check-deliverable.py` also applies); `style: false` turns that part off for a type another gate checks. |
| `output.naming` | string | Naming pattern for an instance, such as `prd.md`, `FEAT-{number}-{title}.md`, or `ADR-{number}-{title}.md`. |
| `output.examples` | list | Example filenames demonstrating the naming pattern. |
| `output.companions` | list | Files the mode keeps beside each instance, as `{path, format, description}`; `format` names the reference that defines the file. |
| `visuals` | list | The visuals this type usually draws, each `{kind, form, question, source}` on one line: a umf.visual kind and form, the reader's question, and the governed source it is drawn from. Authoring draws each only when it earns its place (`workflows/references/visuals.md`); `validate-instance.py` warns on a visual the type does not list. |
| `id_format` | mapping | Identifier shape for instances of this type. See [Instance ID format](#instance-id-format-id_format) below. |
| `reuse_policy` | string | Human-readable rule explaining whether instances are write-once, updated in place, superseded, or replaced. |
| `dependencies.requires` | list | Inputs needed before this artifact can be authored responsibly. These are planning dependencies, not necessarily runtime blockers. |
| `dependencies.enables` | list | Artifacts, decisions, or activity work this artifact unlocks. |
| `dependencies.relates_to` | list | Peer or adjacent artifacts that should be considered together. |
| `validation.required_sections` | list | Content sections an instance should contain. Legacy document-status, document-approval-status, document-approvals, document-review-history, document-change-history, and trace-links sections are administrative and must not be required. Domain state and requirement-to-test mappings remain substantive. |
| `validation.required_fields` | list | Structured fields or table columns an instance must contain. `validate-instance.py` blocks when a field is not a table column header, a `**Label**:` line, or a front matter key (slugified; `*_id` also matches `id`). A markdown type that declares neither `required_sections` nor `required_fields` fails validation. |
| `validation.quality_checks` | list | Human or automated checks that determine whether the artifact is useful enough to depend on. |
| `validation.pattern_checks` | list | Regex checks a consumer can run mechanically against instance content. |
| `validation.automated_checks` | list | Rule-based checks beyond regex, such as uniqueness constraints. A `unique_constraint` or `not_equals` check whose field is absent is a warning, and blocking at `--tier publish`. |
| `variables` | list | Template variables expected when generating an instance. |
| `prompts.generation` | string | Prompt file used to generate the artifact, usually `prompt.md`. |
| `prompts.review` | string | Inline or referenced review guidance. |
| `prompts.update` | string | Inline or referenced update guidance. |
| `template.file` | string | Template filename relative to the artifact-type directory. Usually `template.md`. |
| `template.sections` | list or mapping | Named sections the template contains, optionally with section-specific guidance. |
| `example.file` | string | Single canonical example filename relative to the artifact-type directory. Example files ship in source checkouts only; packaged catalogs omit them, so a missing file there is expected. |
| `examples` | list | Example files for the artifact type, source checkouts only as above. Examples are illustrative, not governing unless explicitly marked. |
| `workflow.creation_order` | number or string | Relative order inside an activity. Lower values generally come earlier. |
| `workflow.review_cycles` | number or string | Suggested review depth for material decisions; not a document-readiness gate. |
| `workflow.approval_required` | boolean | Legacy metadata, tolerated for compatibility; consumers must not infer a document approval gate from it. Explicit domain authorization belongs with the actual decision or operation. |
| `workflow.approvers` | list | Legacy role hints; not a prerequisite for using committed working intent. |
| `workflow.update_triggers` | list | Events that should cause the artifact to be revisited. |
| `relationships` | mapping | Traceability relationships such as `informed_by` and `informs` that are useful but do not fit `dependencies`. |
| `references` | list | External references, books, papers, or grounding resources for the artifact type. Each entry typically has `title`, `file`, and `relationship`. |
| `tags` | list | Search and classification labels for the artifact type. |
| `version` | string | Schema or template version for the artifact type metadata. |
| `last_updated` | string | Last meaningful update date for the artifact type metadata. Use ISO `YYYY-MM-DD` when possible. |

### Instance ID format (`id_format`)

Numbered artifact types declare an `id_format` mapping describing how
instance IDs are shaped:

| Field | Type | Meaning |
| --- | --- | --- |
| `prefix` | string | Uppercase identifier prefix, such as `ADR`, `FEAT`, `TP`. |
| `pattern` | string | Regular expression an instance ID must match, such as `ADR-[0-9]{3}`. A `pattern_checks` entry with `pattern: id_format` and `in: ddx.id` enforces it. |
| `example` | string | A concrete valid ID, such as `ADR-001`. |
| `description` | string | Human-readable rule covering numbering, reuse, and supersession. |

Singleton artifact types (one instance per project) may omit `id_format`
because their `ddx.id` is fixed (for example `helix.product-vision`).

### Voice profile (`voice`)

HELIX artifact types may declare the voice profile that authoring,
validation, refresh, and optional prose-review tools should apply. The
canonical profile registry lives at:

```text
workflows/voice.yml
```

If `voice` is omitted from a `meta.yml`, consumers must apply the registry's
`default_profile`, currently `artifact-signal`. This default is intentional:
HELIX artifacts are durable signal shared by humans and LLMs, not public
marketing copy and not runtime execution state.

Use a direct string when the whole artifact type uses one profile:

```yaml
voice: artifact-signal
```

Use a mapping when the artifact type has a primary profile and bounded
section-level overrides:

```yaml
voice:
  profile: artifact-signal
  overrides:
    press_release: public-site
    generated_context: machine-facts
```

Consumers must ignore unknown mapping keys and preserve them when rewriting
metadata. They must treat unknown profile references as validation failures
because an unknown profile changes authoring behavior.

The standard profiles are:

| Profile | Conciseness | Intended use |
| --- | ---: | --- |
| `machine-facts` | 1/10 | Extracted facts, context digests, generated indexes, and other machine-facing state. |
| `artifact-signal` | 2/10 | HELIX artifacts, templates, prompts, metadata, alignment reports, and validation reports. |
| `onboarding` | 3/10 | Guide pages for developers, operators, and data consumers new to a repository (the `guide` mode). |
| `public-site` | 3/10 | Microsite pages, public demos, generated public introductions, and catalog summaries for novice readers. |
| `human-facing` | 5/10 | Types that set `prose.audience: human` (deliverables, decision briefs, release notes, status reports) for decision-makers, clients, and readers with no engineering vocabulary. |

Sloptimizer and other prose tools may consume these profiles when installed,
but HELIX does not require them. The profile is methodology data; optional
tools are enforcement or rewrite engines.

### Dependency entries

Entries under `dependencies.requires` and `dependencies.enables` use a small
open shape:

| Field | Type | Meaning |
| --- | --- | --- |
| `input` | string | Name of an input required by this artifact. Used in `requires`. |
| `output` | string | Name of an output this artifact enables. Used in `enables`. |
| `type` | string | Kind of dependency, such as `artifact`, `external`, `decision`, `validation`, or `insight`. |
| `activity` | string | Activity slug or activity directory name when the dependency crosses activities. |
| `path` | string | Artifact-type id, conventional instance path fragment, or other project-relative locator. |
| `required` | boolean | Whether the dependency is required for normal use. |
| `relationship` | string | Human-readable explanation of why the dependency matters. |
| `note` | string | Additional implementation guidance. |

Consumers should treat missing `required` as `false` unless the dependency is
listed in a required context by a specific artifact type.

### Validation entries

`validation.quality_checks` entries should use this shape:

| Field | Type | Meaning |
| --- | --- | --- |
| `check` | string | Stable check identifier in snake_case. |
| `description` | string | Human-readable rule. |
| `severity` | string | `blocking`, `warning`, or `informational`. |

`validation.pattern_checks` entries are regex-based:

| Field | Type | Meaning |
| --- | --- | --- |
| `pattern` | string | Regular expression to search for, or `id_format` for the type's `id_format.pattern` matched against the whole value; `id_format` needs `in: ddx.<field>`. |
| `in` | string | Optional; `body` (default) or a top-level `ddx` field such as `ddx.id`. A `ddx.<field>` check is skipped when the instance has no `ddx:` block or an empty one; a missing field reads as empty. Any other value, including a nested field, is a catalog error. |
| `expected` | string or number | `0` (the pattern must not match) or `>=N` (at least N matches). |
| `message` | string | Failure message. |
| `severity` | string | Optional; `blocking` (default), `warning`, or `informational`. |

`validation.automated_checks` entries are rule-based when regex is not enough:

| Field | Type | Meaning |
| --- | --- | --- |
| `check` | string | Stable check identifier in snake_case. |
| `type` | string | Rule type: `unique_constraint` or `not_equals`. |
| `field` | string | Field the rule applies to (a table column or a `**Label**:` line). |
| `value` | string | `not_equals` only: the disallowed placeholder or value. |
| `severity` | string | Optional; `blocking` (default), `warning`, or `informational`. |
| `message` | string | Optional failure message. |

Regex checks belong under `pattern_checks`, never under `automated_checks`.

### Extension sections

Artifact types may add domain-specific top-level sections. Existing examples
include sections such as `registry_rules`, `risk_management`,
`feasibility_dimensions`, `decision_framework`, `spike_types`,
`success_criteria`, `quality_indicators`, `monitoring`, and `reporting`.

Extension sections are allowed when they document reusable semantics for that
artifact type. They should not redefine the common fields above. Consumers that
do not understand an extension section must preserve it when rewriting metadata
and ignore it when deciding schema validity.

## Instance frontmatter: the `ddx:` block

Optional `ddx.schemas` lists versioned, repository-local schema references used
by an artifact. Its field contract, authority rules, and publication behavior
are defined in `references/umf-schemas.md`. Unknown keys remain preserved as
specified below; absence does not invalidate historical prose artifacts.

Markdown artifact instances may include YAML frontmatter. HELIX reserves the
`ddx:` key for portable artifact identity and graph metadata.

Minimal instance frontmatter:

```yaml
---
ddx:
  id: PRD
---
```

Instance with graph metadata:

```yaml
---
ddx:
  id: TD-014
  type: technical-design
  activity: design
  depends_on:
    - US-009
    - ADR-003
---
```

### Living-document semantics

Apply `principles.md` §Living documents and material gaps. For this schema:
lifecycle labels and review stamps do not establish readiness, and the graph
records useful relationships, not a completion checklist.

### Required fields

| Field | Type | Meaning |
| --- | --- | --- |
| `ddx.id` | string | Stable artifact instance ID used for traceability and dependency references. |
| `ddx.authoring.home` | string | Where the artifact is authored: `repo` or `external-tool`. See [Authoring home](#authoring-home). |

Both are required in every instance that carries a `ddx:` block. An artifact
with no frontmatter at all remains a valid prose artifact under
[Compatibility rules](#compatibility-rules); it is simply not graph-addressable.

### Recommended fields

| Field | Type | Meaning |
| --- | --- | --- |
| `ddx.type` | string | Artifact-type id from `artifact.id`, such as `prd`, `adr`, or `technical-design`. Recommended when `id` alone does not identify the type. |
| `ddx.activity` | string | Activity slug that owns this instance. Recommended for generated or moved artifacts. |
| `ddx.depends_on` | list of strings | Relevant upstream artifact IDs to consult when their content can affect the work; not an approval dependency. |
| `ddx.links` | list | Typed references to other artifacts: a bare id string (an upstream reference) or a mapping `{id, kind, authority?, rev?, graph?}`. See [`ddx.links`](#ddxlinks-typed-references). |
| `ddx.scope` | string | Variant of an artifact type whose meta declares `validation.by_scope`, such as `contextual` or `reusable` for `component-profile`. |
| `ddx.supersedes` | list of strings | Prior artifact IDs replaced by this artifact. |
| `ddx.superseded_by` | string | Artifact ID that replaces this artifact. |
| `ddx.owner` | string | Person, role, or team responsible for maintaining the artifact. |
| `ddx.updated` | string | Last meaningful update date in ISO `YYYY-MM-DD` format. |
| `ddx.tags` | list of strings | Instance-level labels for search and routing. |

### Legacy lifecycle metadata

`ddx.status` is optional compatibility metadata. Consumers preserve existing
values but must not require, normalize, or use them to gate work. New templates
omit it. `ddx.review` and its hashes may inform a relevant content comparison;
a missing or stale stamp alone does not establish a material gap. Supersession
fields provide navigation where a document was deliberately replaced, not a
requirement to create a document retirement workflow.

### Authoring home

Every instance that carries a `ddx:` block declares where it is authored.

```yaml
ddx:
  id: TD-022
  authoring:
    home: repo
```

| `home` | Meaning |
| --- | --- |
| `repo` | The Markdown file is the document. It is authored, reviewed, and edited in place. |
| `external-tool` | The document is authored in an external collaboration tool. The Markdown file carries the artifact's identity and, once content has landed, a copy of it. |

`home` is fixed when the artifact is created and does not change over its life.
The test for `external-tool` is a demonstrated need for heavy human
manipulation of format or content — the kind of work a collaboration tool does
well and a Markdown file does badly. A document that meets that test meets it
from the outset, and a document that later copies its content into the
repository does not thereby become repo-authored. Changing `home` is a
deliberate migration, not a state transition.

Prefer `repo` when the classification is unclear. A document wrongly marked
`repo` costs one awkward migration if it turns out to need a tool; a document
wrongly marked `external-tool` routes every future edit through a checkout
cycle it never needed.

When `home: repo`, no other `authoring` field is permitted except `export`,
which for a repo-authored artifact lists rendered-output paths (for example a
deliverable's `.pptx` and `.pdf`) rather than a checkout copy.

#### External-tool fields

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `authoring.state` | string | yes | `checked-out` or `checked-in`. |
| `authoring.tool` | string | yes | Short identifier for the tool, such as `google-slides`, `miro`, or `figma`. |
| `authoring.origin` | string | yes | URL of the document in the external tool. Permanent: it remains the write surface after content lands. |
| `authoring.export` | string | after first check-in | Repository-relative path to the committed original file exported from the tool. A path, not a URL. |
| `authoring.connector` | string | no | Identifier of the host connector (for example `google-docs`, `notion`, `jira`) through which a runtime may read the live document at `authoring.origin`. A read surface only; writes still happen in the tool. |
| `authoring.export_sha256` | string | no | SHA-256 of the file at `authoring.export`, recorded by the check-in that wrote the body. Lowercase hex, 64 characters, no `sha256:` prefix. Only meaningful alongside `export`. |

| `state` | Meaning |
| --- | --- |
| `checked-out` | The document is being authored in the external tool. Before its first check-in the body carries identity and description only; on a later checkout the previously checked-in content stays in place as the last known copy. Not dependable either way. |
| `checked-in` | The body matches the external document as of the check-in. It is the read surface for every consumer; `origin` remains the write surface. |

`state` is terminal in neither direction. A `checked-in` document returns to
`checked-out` for its next revision and reuses the same `origin` and `export`.
Checking a document out again never deletes content the repository already
has — the body, `export`, and `export_sha256` from the previous check-in
remain until the next one replaces them.

`export_sha256` is what makes the `checked-in` row checkable. That row claims
the body matches the external document; the digest pins the claim to a
specific file, so a consumer that recomputes the digest of `export` and gets a
different value knows the export moved without a check-in and the body beneath
it is stale. Without the digest the claim is only an assertion, and a stale
body is indistinguishable from a current one.

The field is optional and its absence is not a defect. Artifacts checked in
before it existed carry none, and a check-in that records no digest is still a
check-in — a consumer treats a missing digest as unknown, not as mismatched.
What the digest does not cover is `origin`: nothing in the repository can
prove the body still matches the external document, because the tool is free
to move on the moment a check-in finishes. It covers the link the repository
owns, between the body and the export it was taken from.

Operational state does not belong in `authoring`. Who holds a checked-out
document, when they took it, and when they expect to return it are tracker or
pull-request concerns, under the same exclusion that applies to queue claims
and assignees.

Example, checked out before any check-in — no content has landed, so there is
no `export` and nothing to digest:

```yaml
ddx:
  id: SD-004
  type: solution-design
  authoring:
    home: external-tool
    state: checked-out
    tool: google-slides
    origin: https://docs.google.com/presentation/d/1AbC.../edit
```

Example, checked in:

```yaml
ddx:
  id: SD-004
  type: solution-design
  authoring:
    home: external-tool
    state: checked-in
    tool: google-slides
    origin: https://docs.google.com/presentation/d/1AbC.../edit
    export: docs/helix/02-design/solution-designs/assets/SD-004-prebill-review.pptx
    export_sha256: 7f87529ecaf9bf3fc08b9c050489470234f33d4bd202ff2edfcae08df3885ead
```

Example, checked out again for a revision — `export` and `export_sha256` still
describe the previous check-in, which is the last copy the repository holds:

```yaml
ddx:
  id: SD-004
  type: solution-design
  authoring:
    home: external-tool
    state: checked-out
    tool: google-slides
    origin: https://docs.google.com/presentation/d/1AbC.../edit
    export: docs/helix/02-design/solution-designs/assets/SD-004-prebill-review.pptx
    export_sha256: 7f87529ecaf9bf3fc08b9c050489470234f33d4bd202ff2edfcae08df3885ead
```

#### Dependability of a checked-out artifact

A checked-out artifact may have only a stub or a previous committed copy.
Do not claim that copy reflects the live source. Read `authoring.origin` through
an available connector when its current content matters; otherwise identify the
specific missing decision or evidence. Block only the affected action or claim
when that content is necessary. Unaffected work continues. Checkout state is
source freshness information, not a downstream approval gate.

Edges pointing at a checked-out artifact take the default edge `status:
present`. The file exists; `status: planned` is for targets that have not been
authored at all.

### Optional extension fields

Consumers may define additional fields under `ddx:` when they are portable and
safe to ignore. `ddx.authoring` is a defined field rather than an extension
precisely because it is not safe to ignore: a consumer that skips
`state: checked-out` will edit a document whose authority lies elsewhere. Current catalog examples include `parking_lot: true`, which
marks a deferred-work artifact as a parking lot. Runtime-specific operational
state should not be stored in artifact frontmatter unless another runtime can
ignore it without changing artifact meaning.

Do not put queue claims, assignees, process IDs, local branch names, or
runtime-only execution state in `ddx:`. Those belong to the runtime's tracker or
workspace state.

## `ddx.links`: typed references

`ddx.links` carries references that are not blocking dependencies. Each entry
is an id string (read as `informed_by`) or a mapping:

| Key | Meaning |
| --- | --- |
| `id` | Target `ddx.id`, or the path of a tracked Markdown file (from the repository root first, then relative to this document; an id containing `/`, ending in `.md`, or containing `.md#` is read as a path, so a source outside this repository needs `graph:`). Required. A legacy `target:` key in a mapping without `id` is read as `id:`, with a warning to rename it. |
| `kind` | `informed_by`, `informs`, `addresses`, `evaluates`, `supported_by`, `contradicts`, or `answers`. Read from this document to the target. |
| `question` | `answers` only, and required there: the number of the open question in the target's Open Questions table that this document answers. |
| `authority` | `advisory` or `governing`. Absent means advisory for a reference that leaves its flow or graph. |
| `rev` | Pinned revision read: `git:<commit>` or `sha256:<hex>`. Types that declare `validation.pin_links` require it at the publish tier (`validate-instance.py --tier publish`). |
| `graph` | Name of another graph holding the target. HELIX records it; the runtime resolves it. |

Authority is granted by the consuming graph's profile, never by the target.
A `governing` link under a profile whose `authority` for that scope is
`advisory` is a blocking validation finding. `contradicts` is informational:
alignment surfaces it and it never fails validation. Within one flow, positional
authority is unchanged. See ADR-017 and ADR-018.

## `depends_on` graph semantics

`ddx.depends_on` defines a directed artifact graph. An edge from artifact `A` to
artifact `B` means `A` depends on `B`:

```text
A --depends_on--> B
```

Consumers should interpret this graph as follows:

| Rule | Semantics |
| --- | --- |
| Identity | Each dependency value references another artifact's `ddx.id`, not a file path. |
| Direction | Dependencies point upstream toward the artifact being relied on. |
| Blocking | Block only the affected action or claim when missing upstream content leaves a material requirement, decision, safety constraint, or completion claim unresolved. A graph edge alone cannot establish a blocker. |
| Traceability | A dependency also creates traceability even when no automation blocks on it. |
| Activity order | Dependencies usually point to the same or earlier HELIX activity. Later-activity dependencies are allowed only for explicit feedback loops, reviews, reports, or supersession. |
| DAG preference | The graph should be acyclic for normal activity progression. Cycles indicate either an iterative review loop that should be modeled explicitly or an artifact split that needs refinement. |
| Missing IDs | Resolve relevant intent from content and the authority hierarchy. Report a missing target only when its unavailable content materially affects the task; do not block on an absent ID or edge alone. |
| External inputs | External systems, services, people, and research inputs should appear in artifact content or `meta.yml` dependencies, not in `ddx.depends_on`, unless they have their own HELIX artifact instance ID. |

## ID naming conventions

Artifact IDs should be stable, short enough to cite, and specific enough to
avoid collisions within a project.

| Pattern | Use |
| --- | --- |
| `helix.<slug>` | Project-level singleton artifacts where a namespace avoids collisions, such as `helix.prd` or `helix.architecture`. |
| `<TYPE>-XXX` | Numbered artifacts with many instances, such as `FEAT-001`, `US-014`, `ADR-003`, `SD-002`, `TD-009`, `STP-004`, or `RISK-001`. |
| `<slug>` | Generic singleton artifacts where the project context is clear, such as `contract` or `metrics-dashboard`. |
| `<TYPE>-<slug>` | Named instances where numbers are not useful, such as `SPIKE-cache-policy` or `METRIC-build-time`. |

Rules:

1. Do not reuse an ID after an artifact has been published, superseded, or
   retired.
2. Prefer uppercase prefixes for established document families: `FEAT`, `US`,
   `ADR`, `SD`, `TD`, `TP`, `POC`, `RISK`, and `SPIKE`.
3. Use zero-padded numbers when the family is sequential.
4. Use lowercase kebab-case for artifact-type IDs and file slugs.
5. Keep `ddx.id` stable even if the file is moved or renamed.
6. Use `ddx.supersedes` and `ddx.superseded_by` rather than changing historical
   IDs to force alignment.

## Directory layout conventions

The installed catalog path varies by runtime; see `docs/install/` for
runtime-specific paths. For DDx-managed runtimes the catalog lives under
`workflows/`; other runtimes use their own conventions.
Project instances conventionally live under `docs/helix/`.

Catalog layout (example — DDx runtime):

```text
<runtime-catalog-root>/activities/
  00-discover/artifacts/<artifact-type>/
    meta.yml
    prompt.md
    template.md
    example.md
  01-frame/artifacts/<artifact-type>/
  02-design/artifacts/<artifact-type>/
  03-test/artifacts/<artifact-type>/
  04-build/artifacts/<artifact-type>/
  05-deploy/artifacts/<artifact-type>/
  06-iterate/artifacts/<artifact-type>/
```

Instance layout:

```text
docs/helix/
  00-discover/
  01-frame/
  02-design/
  03-test/
  04-build/
  05-deploy/
  06-iterate/
```

Conventions:

1. Activity directory numbers define reading order and publication order.
2. Activity slugs define semantic ownership.
3. Singleton artifacts usually live directly in the activity directory.
4. Multi-instance artifact families may live in plural subdirectories, such as
   `features/`, `adrs/`, `solution-designs/`, or `technical-designs/`.
5. Generated projections, such as a website or reference export, must preserve
   enough source path and ID information for readers to trace back to the
   canonical artifact.
6. Runtime state directories, such as tracker files or worker logs, are not part
   of the artifact schema.

## Activity progression conventions

HELIX activities form a directional artifact progression:

| Activity | Purpose | Typical artifact dependency direction |
| --- | --- | --- |
| `00-discover` | Establish opportunity, vision, business context, and constraints. | Root inputs. |
| `01-frame` | Convert opportunity into product scope, requirements, features, stories, risks, and policy. | Depends on discover artifacts. |
| `02-design` | Decide architecture, solution shape, contracts, and implementation approach. | Depends on frame artifacts. |
| `03-test` | Define verification strategy and concrete test expectations. | Depends on frame and design artifacts. |
| `04-build` | Plan and execute implementation slices. | Depends on test, design, and frame artifacts. |
| `05-deploy` | Prepare release, operations, rollout, and support. | Depends on build and design artifacts. |
| `06-iterate` | Measure outcomes and feed changes back into discovery, framing, design, or build. | May depend on any prior activity and may create follow-up work. |

Progression is not a waterfall rule. Feedback is expected. When a later activity
changes an earlier assumption, update the earlier artifact in place (supersede
only where the type's `reuse_policy` calls for it) and let the dependency graph
show the source of truth.

## Consumer responsibilities

Consumers should be conservative readers and careful writers:

1. Read required common fields.
2. Preserve unknown fields.
3. Treat missing required common fields as schema errors.
4. Do not emit housekeeping findings for absent recommended metadata. Report
   only missing content that materially affects the scoped action or claim.
5. Resolve `ddx.depends_on` by artifact ID first, then by configured project
   indexes or source path hints.
6. Never make runtime-specific behavior the only way to interpret an artifact.

## Consumer table

| Consumer | Role | Reads | Writes | Authority boundary |
| --- | --- | --- | --- | --- |
| Manual operation | Human or agent reads catalog files and maintains artifacts directly. | `meta.yml`, `template.md`, `prompt.md`, `ddx.id`, `ddx.depends_on`, source paths. | Artifact content and optional frontmatter. | Can use the schema without DDx. Human judgment decides workflow state. |
| DDx reference consumer | Current reference runtime for tracking, artifact loading, and queue execution in HELIX development. | Artifact-type metadata, `ddx:` frontmatter, IDs, dependencies, labels, and project paths. | Tracker state, generated artifacts, and runtime-specific records outside the artifact schema. | DDx validates and consumes the schema but does not own it. HELIX owns this specification. |
| Hugo microsite projection | Documentation projection for readers. | Catalog metadata, examples, instance paths, titles, descriptions, and activity layout. | Generated website content. | Must present projected docs as a view of canonical artifacts, not as the source of truth. |
| Claude Code plugin / skill packaging | Runtime integration for invoking HELIX skills and shared resources. | Prompts, templates, workflow docs, and portable artifact schema. | Skill/package metadata and generated artifacts when directed by the user. | Should not require DDx-specific tracker state to understand artifacts. |
| Future runtime integrations | Databricks Genie, other agent runtimes, CI jobs, or custom tools. | Required common fields, `ddx:` frontmatter, dependency graph, activity layout. | Runtime-specific state in their own stores; artifacts only through the open schema. | Must treat DDx as a reference implementation, not as the schema authority. |

## Compatibility rules

1. Adding optional or recommended fields is backwards-compatible.
2. Adding a required field is a breaking schema change: instances written
   against the prior version are non-conformant until they are retrofitted.
   Ship the retrofit with the schema change.
3. Removing required fields is a breaking schema change.
4. Renaming `ddx:` is a breaking schema change and should not be done lightly.
5. New consumers should support at least `ddx.id` and `ddx.depends_on` before
   claiming HELIX artifact compatibility.
6. Existing artifacts that lack frontmatter may still be valid prose artifacts,
   but they are not fully graph-addressable until they have a `ddx.id`.
7. The artifact catalog may be richer than a given consumer. Partial consumers
   should declare which fields they read.
