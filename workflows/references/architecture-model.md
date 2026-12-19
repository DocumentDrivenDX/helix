# The architecture model

A project's architecture views are generated from one model file, `docs/helix/02-design/architecture-model.toml`. Elements and relations cite file evidence or a plan reference. The views in `architecture.md`, standalone diagrams, and the guide's generated pages are renderings of the model; nothing is drawn by hand. `documentor views` renders Markdown/SVG views, `@documentdrivendx/umf-visual/presentation` renders `umf.visual` 1.5.0 `flow/architecture` JSON emitted from the model into deterministic zero-browser SVG (`renderArchitectureSvg`) and self-contained interactive HTML (`renderArchitectureHtml`), and `documentor check` fails when a view is stale, when a cited file no longer contains its string, or when the configuration declares an external system the model does not claim. The `design` mode keeps the model beside the architecture document. The diagram standard the views follow is `workflows/references/diagram-design.md`.

## The file

```toml
[system]
id = "atlas"                        # the model's own system; one element has this id and kind "system"
repo = "example-org/atlas"          # where the code the model cites lives
facts = "scripts/architecture_facts.py"   # optional: its declared_facts(root) lists declared systems
regenerate = "just architecture"    # optional: the command the generated text tells a reader to run

[theme]                             # optional: the project's colors over its `publish.theme` (a ux-builder theme), or `name = "<theme>"`; a neutral palette otherwise
accent = "#D12800"                  # the outline on the project's own code
accent_name = "red"                 # the legend's word for it
ground = "#F0EEE6"                  # the fill of everything outside the project
ground_name = "beige"

[[element]]
id = "gateway"
name = "Unity AI Gateway"
detail = "model calls as the user"  # optional, drawn under the name
kind = "external"                   # person | system | container | store | external
status = "built"                    # built | placeholder (a stand-in) | decided (not built) | unknown
facts = ["hosted-mcp:genie-ask"]    # optional: declared systems the project's facts script finds
evidence = [{ path = "config/tools.toml", contains = 'name = "genie-ask"' }]

[[element]]
id = "ledger"
name = "Ledger"
kind = "container"
status = "built"
system = "ledger"                   # optional: this element is another repository's system (see The estate)
evidence = [{ path = "pyproject.toml", contains = "ledger>=" }]

[[relation]]
from = "backend"
to = "gateway"
label = "model calls as the user"
status = "built"
step = 2                            # optional: its place in the view's numbered reading order
note = "The gateway signs the call with the person's identity."
evidence = [{ path = "atlas/model_gateway.py", contains = "class ModelGateway" }]

[[view]]
id = "context"
title = "atlas in its workspace"
takeaway = "One sentence a reader keeps."
direction = "LR"
elements = ["analyst", "proxy", "atlas", "gateway"]
document = "architecture.md"        # the file that holds the view's markers (default)
question = "Who uses atlas, and what does it call?"   # optional: the one question it answers (umf.visual); else its form's
form = "network"                    # optional, flowcharts: `pipeline` when the view is a sequence of stages
```

**A first model is drafted, not drawn.** `documentor model draft` (and `documentor init`, when the project has no model) proposes one from what the repository already declares: the services a compose file runs and what each depends on, the apps, jobs, pipelines, and dashboards a Databricks bundle deploys (following its `include:` files, and drawing a bundle's many jobs as one part), the database its Alembic migrations build, a web frontend its package manifest names and the API it calls, and the API or command line its Python project installs. Each element and relation cites the file and line that show it, so the draft passes the check as written; `--write` writes it (never over an existing model). Then a person or the agent names things better, adds what no file declares (the people, the outside systems, the steps), and removes what a reader does not need.

Rules:

- **File evidence names a file and a string it must contain.** Cite the narrowest string that names the thing (a class, a setting name, a dependency line). The check verifies each cited file and allows whitespace to reflow. Both `built` and `placeholder` require file evidence. Evidence without `repo` uses the current project root.
- **A plan reference documents a `decided` or `unknown` element or relation.** Use `source = { kind = "plan", ref = "Search rollout, step 2" }` with a non-empty reference. These statuses require file evidence or a plan reference. `documentor views --check` and `documentor check` report each plan reference as unverified without failing the check. Any file evidence on the same claim still has to pass.
- **Owner decides the color.** An element can belong to the current project (use the `[system]` id for the accent outline), a `person`, `platform`, or a repository alias declared in `[repos]`. Peer repositories use the same styling as `platform`. Systems and containers default to the current project. Stores and externals default to `platform`. A data project whose tables are its product sets `owner` on its own stores.
- **Status is drawn.** `built` is solid; a `placeholder` (a stand-in such as static entitlements) and a `decided` element take the project's lifecycle colors; `unknown` is dashed.
- **A view holds at most 15 elements.** Omitting `type` selects `flowchart`, even when the elements have tiers and zones. For a larger architecture view, declare `type = "deployment"` in its `[[view]]` and give every element a positive `tier` and a `zone`. Without a hand-drawn `plate`, this view can hold up to **40 elements**, the ceiling for `umf.visual` 1.5.0 `flow/architecture`, with at most 15 on any one tier (a tier is one row of boxes). A hand-drawn plate keeps the 15-element limit. In a `flow/architecture` visual, use `node.parts[]` for internal sub-components and `presentation = "implicit"` for cross-cutting foundation bindings. Split a denser view. A relation is drawn in every view that holds both ends.
- **Only the text between markers is generated.** A view sits between `<!-- architecture-view: <id> -->` and `<!-- /architecture-view -->` in its document. The project's generator writes it; the project's check fails when it is stale.
- **Declared systems are claimed.** When `[system] facts` names a script, its `declared_facts(root)` returns short keys for what the configuration declares (an MCP server, an app resource, a private package: whatever the project's configuration can name). Each key must appear in an element's `facts`, and each claim must still be declared, so a system added to the configuration without a place in the views fails the check. The script is the project's own; HELIX defines only the contract.
- **No host, credential, or identifier belongs in the model.** Names of workspace objects are fine; connection strings and tokens are not.

## Evidence from another checkout

Declare peer checkout paths in `[repos]`. A relative checkout path starts at the current project root. A citation's `path` starts inside the selected checkout. If `repo` names the model's own `[system]` id, the citation uses the active project root even when `[repos]` records a different location for that alias, so one `[repos]` table can list every repository in the estate, its own included. Cite a peer's code only when the claim cannot wait for the peer's own model: the check then needs that checkout, in CI as well.

```toml
[repos]
billing = "../billing"

[[element]]
id = "ledger"
name = "Billing ledger"
kind = "store"
status = "built"
owner = "billing"
evidence = [{ repo = "billing", path = "schema/ledger.sql", contains = "CREATE TABLE ledger" }]
```

Relations use the same citation syntax. Every cited file must be present and contain its string. When a checkout is unavailable, the checks report its evidence as unverifiable and fail. Place the checkout at its declared path before checking. The `system` field continues to name another model's system for estate composition.

## View types

A flowchart answers "where does this piece sit?" only as well as its layout allows, and it answers "what does it do?" and "how do the pieces work together?" badly at any size. A view's `type` picks the form that suits its one question. Every type is generated between the same markers and checked by the same `--check`.

| `type` | Answers | Draws from | Renders as |
|---|---|---|---|
| `flowchart` (default) | what connects to what, at one level | elements, relations, `step` | Mermaid flowchart |
| `stack` | where each piece sits, read top to bottom; no arrows | each element's `layer` | Markdown table |
| `cast` | what each piece does, one line each | each element's `job` | Markdown table |
| `deployment` | where everything runs and what travels between | each element's `tier` (1 at the top) and `zone`; each relation's `label` and `why` | SVG beside the document, `architecture-views/<id>.svg`, or `umf.visual` 1.5.0 `flow/architecture` via `renderArchitectureSvg` |
| `journey` | how the pieces work together, one request at a time | a `[[journey]]` and its steps | Mermaid sequence, or named `flows[]` in `renderArchitectureHtml` |
| `dag` | how data moves from source to consumer, stage by stage | relations marked `data = true` | Mermaid flowchart, left to right, unlabeled |
| `field-guide` | a developer's first map: interactive explorer or responsibility-lane plate with walkthrough and evidence | zones, elements (`provider`, `parts`, disclosure fields), relations (`kind`, `bidirectional`, `presentation`, `status`, `emphasis`), `[[pillar]]` invariants, and `[[journey]]` flows | self-contained HTML at the view's `document` (`renderArchitectureHtml` `standalone`/`inline` for `flow/architecture`, or `documentor views` lane plate) |

```toml
[[element]]
id = "gateway"
# ...
layer = "Databricks platform"       # stack
job = "Carries every model call, as the person, metered."   # cast
tier = 4                            # deployment: the row, counted from the top
zone = "Unity AI Gateway"           # deployment: the box that hosts it

[[relation]]
from = "atlas"
to = "gateway"
label = "model calls as the user"
why = "one governed, metered path"  # deployment: shown beside the label

[[zone]]                            # optional: a zone's caption
name = "Data"
caption = "Provisioned by the infrastructure repository"

[[view]]
id = "deployment"
type = "deployment"                 # up to 40 elements when no plate is declared
elements = ["gateway"]

[[journey]]
id = "nda-review"
title = "An analyst reviews a contract"
takeaway = "Every step runs as the person."

[[journey.step]]
from = "analyst"
to = "proxy"
label = "opens the app, and SSO signs them in"

[[view]]
id = "nda-review"
type = "journey"
journey = "nda-review"
elements = []
```

**The field guide is the diagram standard's "architecture field guide" (HELIX's `workflows/references/diagram-design.md`), generated.** Its composition is the standard's: a takeaway headline, a plate with responsibility lanes and a named ownership region, numbered reading order, a legend, the walkthrough, and the sources and limits. Here every part is the model's: the lanes are the view's groups in order; a lane whose elements the system owns is shaded; the numbered steps are the relations with a `step`, in order, each note led by the relation's `why`; the call marked `throughout` gets its pill; the omissions are the elements the view leaves out, by layer, and the elements not yet built; the links are the other documents the model draws. Boxes stack in their lane on one shared axis; a line into the next lane takes its own corridor when it climbs or drops, the outermost target on the innermost corridor so none cross; a line that skips a lane runs over the top and one that returns runs under the bottom. Keep the view to five to seven elements, as the standard says, and put internals in another view. Every numbered step must be on the plate, or `--check` says which is off it.

**Architecture views and data views stay apart.** A relation is either a call (a job reads a volume, the app calls the gateway) or data flowing between stages (bronze feeds silver). Mark the second kind `data = true`. A `dag` view draws only data relations, and checks they form a DAG. A `deployment` view leaves them out, so it answers where things run and what they call, not what feeds what. For a data pipeline, the lineage DAG reads the way the platform's own job graph does: each stage one column after what feeds it. In a deployment view, put what people open in the tier just below them, or every "opens" line crosses the drawing.

A journey's step must walk a relation the model holds, in either direction, or stay on one element (an internal step). So a journey inherits its relations' evidence: remove a relation and every journey that walks it fails the check, and a journey cannot claim a call the code does not make. A step against a relation's direction is drawn as a reply.

The deployment layout is arithmetic, not a layout engine: a tier's zones share the width by how many boxes they hold, and the lines are routed rather than placed. A line between adjacent tiers takes its own lane in the gap between them, lanes ordered so their runs cross as few lines as swaps allow, and each box's exits ordered by where each line goes. A line that skips a tier takes a lane in the gap it leaves by and one in the gap it enters by, joined down the left corridor. Two neighbors on one tier too close for a label loop through the gap below them (above, on the bottom tier). Labels sit where the fewest lines pass behind them, and zone headers slide clear of the lines entering their zone.

## `umf.visual` 1.5.0 `flow/architecture` bridge

`architecture-model.toml` stays the evidence-checked source of truth while emitting validated `umf.visual` 1.5.0 `flow/architecture` JSON documents (`workflows/references/visuals.md`, CONTRACT-083/089). Each emitted visual binds back to the model via:

```json
"source": { "path": "docs/helix/02-design/architecture-model.toml", "view": "deployment" }
```

Project model records onto `flow/architecture` fields as follows:

| Model field (`architecture-model.toml`) | `umf.visual` 1.5.0 (`flow/architecture`) | Purpose |
|---|---|---|
| `[[pillar]]` (`id`, `label`, `value`, `detail`, `scope`) | root `invariants[]` | System invariants rendered as header pills in interactive HTML (kept off static SVG) |
| `[[zone]]` (`id`, `name`, `tier`, `role`, `caption`, optional `order`) | `groups[]` (`tier: 1..N`, `role: "zone" \| "boundary" \| "foundation"`, `detail`, `layout: {kind: "flow", order}`) | Horizontal tier bands; `foundation` spans full width as a cross-cutting bar |
| `[[element]]` (`provider`, `parts` / `subcomponents` / `columns`) | `nodes[]` (`provider`, `role`, `status`, `parts[]` with `id`, `label`, `detail`, `items`, `status`, `emphasis`) | Open symbolic provider palette (`postgres`, `s3`, `kafka`, `rust`, `aws`, `gcp`, `azure`, `databricks`, `umf`, `custom`, `external`, `user`, falling back to `node.role`); sub-components stay inside edge-bearing boxes without multiplying wires |
| `[[element]]` disclosure (`description`, `badge`, `authority`, `failure`, `crates`/`specs`, `evidence`, `drilldown`) | `summary`, `statusLabel`, `attributes[]`, `artifacts[]`, `evidence[]`, `drilldown` | Progressive disclosure surfaced in the HTML inspector and drilldown tabs, never cluttering the static SVG |
| `[[relation]]` (`kind`, `bidirectional`, `presentation`, `status`, `emphasis`, `why`) | `edges[]` (`kind: "action" \| "data" \| "control" \| "return" \| "forbidden"`, `bidirectional`, `presentation: "wire" \| "implicit"`, `status`, `emphasis`) | Typed connectors; `forbidden` draws red dashed non-links; non-`built` statuses draw dashed; `implicit` binds cross-cutting foundations without resting hairball wires |
| `[[journey]]` (`id`, `title`, `short_summary`, `goal`, `takeaway`, `steps`) | root `flows[]` (`id`, `title`, `summary`, `goal`, `invariant`, `steps[]` with `focus[]`) | Named interactive multi-step walkthroughs inheriting relation evidence |

Render the emitted JSON deterministically with zero browser dependency via `@documentdrivendx/umf-visual/presentation` (or `scripts/render-architecture.ts` in `DocumentDrivenDX/umf-visual`):

```bash
# Static standalone SVG (default 1500px; straight verticals, orthogonal lanes, line hops, zero-overlap pills)
bun scripts/render-architecture.ts docs/helix/02-design/diagrams/architecture.visual.json docs/helix/02-design/diagrams/architecture.svg

# Self-contained zero-dependency interactive HTML: standalone explorer (invariant pills, side inspector, flow stepper)
bun scripts/render-architecture.ts --html --mode standalone docs/helix/02-design/diagrams/architecture-interactive.html docs/helix/02-design/diagrams/architecture.visual.json

# Compact multi-view embeddable HTML widget (view tabs, planned-links toggle, bottom detail strip, cross-view drilldown)
bun scripts/render-architecture.ts --html --mode inline --compact docs/helix/02-design/diagrams/architecture-widget.html docs/helix/02-design/diagrams/overview.visual.json docs/helix/02-design/diagrams/detail.visual.json
```

`renderArchitectureSvg` accepts `{width?, compact?, showTitle?, staticColors?, transparentBackground?, edgeLabels?, showLegend?}` (`staticColors: false` emits CSS custom properties for light/dark theming; `edgeLabels: "on-focus"` hides resting pills until focus). `renderArchitectureHtml` accepts `{mode?: "standalone" | "inline", width?, compact?, edgeLabels?, showTitle?, title?}` and needs no Chromium, external fonts, or runtime CDN. Regenerate JSON, SVG, and HTML together from `architecture-model.toml` and verify zero drift in CI.

## Presentations

A deployment view can also be drawn for a room: measured boxes, routed connectors, a theme, and a walkthrough that highlights one step at a time. This is the diagram review's example 6, but generated from the model.

```bash
documentor tour --root . --view deployment --journey nda-review --theme synaptiq --out out/ --render   # writes out/present.html
```

Rendering needs Node and a Chrome or Chromium (`CHROMIUM_PATH`, else an installed one); Eraser (`@eraserlabs/diagrams`) installs into the documentor cache on first use, and `documentor doctor` reports all three. A deployment view marked `present = true` (walked by its `journey`, when it names one) is rendered by every `documentor site` build into a Presentations section of a site documentor scaffolds, beside the model's field guide pages; on a host that cannot render, the build says so and leaves the presentation out.

| Comes from | Becomes |
|---|---|
| each zone and tier | an Eraser group, with its boxes inside it |
| each element | a box, outlined in the accent for the system's own code and dashed when not built |
| the deployment router's routes and label spots | each connector's ports, waypoints, and label position |
| the journey's steps, and each relation's `why` | the walkthrough's highlighted step and caption; without a journey, the view's relations in order |
| `--theme`, a ux-builder theme, or the project's `publish.theme` | the colors and font, under the model's own `[theme]` |

The presentation plays on one screen, never scrolled (`js/stage.mjs`). The overview frames the whole diagram; each step's camera glides to that step's boxes and line and zooms in as far as they allow, above the caption. A jump to a shot off screen pulls back to frame both, then flies in. Play advances on its own; drag pans, the wheel zooms, and `#step-N` in the address opens a step.

Eraser grows a box to fit its text, so the render runs twice: the first pass measures, and the second snaps each line's ends onto the measured edges. The presentation is output, like the SVG: never edited, regenerated when the model changes. The Python step needs only PyYAML; the render needs Node, `@eraserlabs/diagrams`, and a Chromium, so `check` never depends on it.

## The estate

Systems in different repositories describe each other from their own side. A model marks an element that is another repository's system with `system = "<id>"`, where the id is that repository's `[system].id`. An estate config lists the systems and where their models are:

```toml
title = "The program estate"
takeaway = "What is built, what calls what, and which repository to open."
host = "github.example.com"           # for --fetch; omit for github.com

[[system]]
id = "atlas"
repo = "example-org/atlas-harness"
path = "../atlas-harness"          # a local checkout; with --fetch the model is read from the repository instead

[[system]]
id = "ledger"
repo = "example-org/ledger"
```

`documentor estate check --config estate.toml` composes the models and fails when a connection is **one-sided**: A's model has a relation to an element marked `system = "B"`, and B's model has no relation in the same direction to an element marked `system = "A"`. Each repository keeps its own model checked against its own code, and against a peer's checkout only where a citation names it with `repo`; the estate checks that the repositories agree about each other. A model that names a system the estate does not include is a warning: the list of those is the estate's backlog.

`documentor estate render --config estate.toml --out <page>` writes the landscape: one node per system with its repository, one edge per agreed connection (dashed when either side is not `built`), a table of the models with the commit each was read at, and each connection as both sides state it. The page lives where the estate is governed (for the client, the engagement hub's architecture workstream) and is regenerated when any model moves; its first line names every model and commit it was built from.

`documentor estate write --config estate.toml --out <page>` writes the explained estate on top of it: the agent writes, from a digest of every model, where things sit, what each system does, a reason for every connection between systems, the journeys that cross them, and the open questions (every finding, every part not built, every connection without a reason); a second model checks the page against the same digest and sends it back once with its notes. The page keeps the generated landscape and tables as its evidence, names its writer and evaluator, and refuses an estate with blocking findings. `--dry-run` prints the writer's brief.
