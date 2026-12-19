---
title: "Present"
slug: present
weight: 170
generated: true
---

Generated from [`workflows/modes/present.md`](https://github.com/DocumentDrivenDX/helix/blob/main/workflows/modes/present.md), the mode contract the HELIX skill loads. Edit that file, not this page.

Use to turn governed artifacts into a deck, brief, or one-pager a client,
sponsor, or executive can read or watch on the first try. Output: a
`deliverable` artifact (a governed Markdown script, the document of record)
plus rendered files (fidelity evidence). Engage on: deck, slides, pitch,
board or exec update, memo, brief, one-pager, client-ready or
customer-facing document, "make this presentable".

Reference data (`deliverables/` in the bound catalog, via §Catalog
Resolution): `slide-patterns.yml` (patterns; the single owner of limits and
density), `deck-flows.yml` (the index of flows by occasion, plus
`default_length_budget` and `legacy_spines`; each flow's own beats,
transitions, and checklist live in `deliverables/flows/<id>.yml`; read the
index to choose, then read only the chosen flow), `deck-craft.md` (the
reasoning), `visual-specs.md` (the `**Visual**` spec grammar),
`deliverable-mappings.yml` (source sections to units), `theme.yml` (palette,
typography, looks). Voice: `human-facing` in `voice.yml`.

## Intake

In order: audience (who decides or acts), occasion, the decision or action
sought, time slot or page budget, kind (`deck`, `one-pager`, or `brief`; a
mapping's `default_kind` is the starting point, the Brief's own `Kind` line
or an explicit ask overrides it; `memo` resolves to `brief`), look
(`editorial`, `technical`, `bold`, `classic`, by room from `theme.yml`;
`classic` for a printed or filed document), constraints (brand,
confidentiality, must-include, must-omit). At `low` and `medium` autonomy
ask for what is missing in one message; at `high` infer and record each
inference under `## Assumptions and gaps`. No audience and no decision
sought: not authored; that is a framing gap. Breadth is declared in
the Brief, whatever the mapping suggests: `scope`, `breadth` (`survey` or
`deep-dive`), `angle`, `must_cover`, `must_omit`, `max_messages`.

## Steps

1. **Intake.** The fields above.
2. **Scope and inventory.** Three passes over the scope (recurring concepts,
   the corpus's structure, roles and hand-offs); cluster into groups,
   typically five to nine and more when the corpus is wide; rank by
   authority; every group is covered or omitted with a reason under `## Story`.
3. **Storyboard.** Flow by occasion; takeaway, messages, evidence table; a
   claim title per beat (or plain section label when the flow sets
   `heading_style: label`); the horizontal-logic test (each claim title answers
   the previous and sets up the next, ending in the ask); the **headline pass**
   via `scripts/check-deliverable.py` (`title.slop`, `horizontal_logic`) or by
   hand (one sentence with subject, verb, concrete noun inside
   `title_words_target`/`title_words_max`; no contrastive reversal, colon list,
   imperative chain, listicle, stacked negation, forced triplet, flattery,
   aphorism, universal claim, mannered phrase, inventory count, or hedge). No
   body text before this passes.
4. **Pattern selection.** One pattern per unit from the beat's allowed set,
   inside the limits and density in `slide-patterns.yml`.
5. **Write the script** in the `deliverable` template and the `human-facing`
   voice (no HELIX vocabulary in bodies; every figure traced in `## Sources`);
   then the **shape pass** via `scripts/check-deliverable.py` (`shape.slop`,
   `restatement`) or by hand over bullets, labels, captions, and verdicts (no
   category/all-caps labels, self-justifying sections, invented statuses,
   marketing adjectives, closers, second explanatory sentences, or shapes that
   restate the visual). Sync the titles-only list under `## Story`.
6. **Theme.** The project's `design-system` artifact when it declares palette
   or typography, else `theme.yml`, with the Brief's look. With
   `publish.theme` in `.helix.yml` (a ux-builder theme), `documentor deck
   render` takes the palette from it and keeps `theme.yml`'s typefaces.
7. **Render.** `.pptx` from the script, plus PDF when the host can export one.
8. **Pre-flight gate.** Every check below; a failure loops to step 3, 5, or 7.
9. **Hand-off.** Save, link, and report the result and any material unresolved
   decisions. Do not seed a document lifecycle label. External distribution
   and explicit domain sign-off remain subject to the user's authorization.
   Before a deliverable is issued, pin its sources so every source link carries
   a `rev`: `uv run --script scripts/pin-sources.py pin <deliverable>`, then
   `check` it and run `scripts/validate-instance.py` with `--tier publish`, or
   do all three by hand per `workflows/references/without-scripts.md` and say
   so. On a branch that will be rebased or squash-merged, use `pin <doc> --sha256`:
   it names no commit, so the rebase does not orphan it. A later source change
   means a new revision of the deliverable.

## Render toolchain

Rendering is documentor's (the optional host tool, `tools/documentor/`;
`documentor doctor` reports what this host can do). The gates stay beside
this skill: `scripts/check-deliverable.py` and `scripts/corpus-inventory.py`,
each with a by-hand form in `workflows/references/without-scripts.md`.
Without documentor or its toolchain the mode stops after the script: `##
Render` records which targets were not produced and why, and the gate runs
on the produced set.

For `deck`: `documentor deck render <script.md> <out.pptx>` needs node
(pptxgenjs is installed into documentor's cache on first use);
`documentor deck qa <deck.pptx>` rasterizes through LibreOffice and
`pdftoppm`; icons through `rsvg-convert` or ImageMagick (without one, a
badge shows its number). Without a tool the visual and file checks and
`rendered_and_inspected` in `meta.yml` warn and name the missing tool.

For `brief` and `one-pager`: `documentor doc render <script.md> <out.html>
--kind brief|one-pager [--pdf <out.pdf>]` needs node alone (icons are
inlined SVG) and always produces the HTML. `--pdf <path>` also exports a PDF
through a local Chrome or Chromium in headless print-to-pdf mode when one is
found (`--chrome <path>` names it explicitly); otherwise `## Render` records
that the HTML alone was produced and why. The renderer warns when an em dash
reaches the page. Rasterize the PDF (`pdftoppm`, or any PDF viewer) and look
at every page before calling the render clean, the same discipline as
`documentor deck qa`'s slide-by-slide inspection.

A deliverable leans on pictures: each flow, state change, comparison, and set of numbers it explains is a `umf.visual` diagram when one fits (`workflows/references/visuals.md`), and prose alone needs a reason. Each diagram carries a caption with its question and takeaway and alt text. A deck or brief that is also published on a site follows the microsite rules in `workflows/concerns/product-microsite-ia/concern.md` (Graphical Explanation).

Architecture visuals in a deliverable are generated, not drawn, when the project has an
architecture model: a Visual spec that shows the system names the model's view, and it is
rendered from `architecture-model.toml` (`renderArchitectureSvg` / `renderArchitectureHtml`
from `@documentdrivendx/umf-visual/presentation` for `umf.visual` 1.5.0 `flow/architecture`
static SVGs or interactive HTML explorers/widgets; `documentor views` for Markdown/SVG figures;
`documentor tour` for a stepped walkthrough in a live talk). The deck carries the rendered image
and cites the model as its source. Without a model or without a renderer, follow
`workflows/references/diagram-design.md` and say in `## Render` which was missing
(`diagram-design.md`, "Generated first").

## Gate

- Script checks: claim title, pattern, visual, notes, and sources per unit;
  no placeholders; no HELIX vocabulary in bodies; pattern limits and density;
  every number in a body appears in Sources.
- Titles and shapes: headline pass clean; no consecutive titles fail
  horizontal logic; every shape passes the shape pass; no restatement.
- Horizontal logic on the finished script; vertical logic on every unit.
- Fidelity: every claim traces to its cited section and does not contradict it.
- Voice: `human-facing`, by prose lint when available and a read-aloud pass.
- Visual: every produced slide rendered to an image and looked at.
- File: the produced `.pptx` opens and passes the host's validator.
- Flow checklist: every item of the chosen flow's `checklist` holds.
- Coverage: every group covered or omitted with a reason; `must_cover`
  carried; `must_omit` absent from titles and bodies; a survey covers five.

## Kinds

| Kind | Shape | Budget | Renderer |
|---|---|---|---|
| `deck` | title, optional agenda, content slides, ask, appendix | `default_length_budget` in `deck-flows.yml`; `content_slides_max` in `slide-patterns.yml` without an explicit exception | `documentor deck render` → `.pptx` |
| `brief` | masthead (title, byline, introduction) then numbered claim sections in reading order, then the appendix bibliography | no fixed page count; the renderer flows as many pages as the record needs, and a more detailed product needs more (`NFR-3`) | `documentor doc render --kind brief` → HTML, PDF when a local Chrome/Chromium is found |
| `one-pager` | masthead then a weight-balanced two-column grid of single-column "fact" units (table, claim-evidence, stat, panels, icon-list); a unit whose own visual is already two-part (`two-column-comparison`, `risk-matrix`) or the `ask-next-steps` unit spans full width below the grid | `max_words_one_pager` in `theme.yml` (450); the renderer counts words and warns past it | `documentor doc render --kind one-pager` → the same HTML/PDF path, forced to one Letter page |

Both document kinds share the deck's script format (frontmatter, Brief,
Story, `## Content` units, `## Sources`), the theme
(`deliverables/theme.yml`), and the Visual-spec grammar
(`deliverables/visual-specs.md`), so a deck and a document from one project
read as one system. `documentor doc render` needs no native dependency; icons are
inlined SVG. Pick the look by room as usual. For a printed or filed document
prefer `classic`, the look `theme.yml` names for proposals and printed
briefs; its bare-numeral marker switches card chrome off in favor of
rule-divided sections, closer to how a printed report is set.

**Headings follow the flow.** A deck or a persuasive document (proposal,
investor pitch, executive status) uses claim titles, and the H1 goes through
the same headline rules as every unit title. A reference flow declares
`heading_style: label` in its file under `deliverables/flows/`
(candidate-briefing does), and its headings are the plain section titles a
reader navigates by: Introduction, Background, Required capabilities, What it
is, Capability alignment, Competitive landscape, Open questions. The gate
reads the Story's `Flow` line, loads that file, and switches the title rules
accordingly; it blocks a count in any document title ("three of five") in
either style, because the finding belongs in the first sentence under the
heading.

**The title unit's Body is the introduction.** For a document kind, write
three to five sentences, one per bullet, joined into a paragraph by the
renderer. For a reference, the introduction is the need, the criteria, and
the finding in that order, lifted from the source's own Need and Required
Capabilities sections: we need a [role] for [use cases] so that [goals]; it
must [capabilities]; we evaluated [candidate] against those and found
[verdict in plain words]. For a persuasive document, open with the reader's
situation and the stakes, then the finding. The Brief's `Audience` and
`Decision or action sought` fields steer the writing and do not print;
`documentor doc render` adds no byline unless the Brief carries a `Byline` line or
`--byline` is passed. The introduction gets the same shape checks as a
bullet, plus a narration check: a sentence that starts "This brief checks"
or "This page names" blocks. A single bullet renders as a short dek line
under a deck's title slide; write the fuller introduction for `brief` and
`one-pager`.

**Nothing on the page the source does not state.** Every owner, date,
duration, likelihood, or impact in a Visual spec must appear in a Sources
row, the Brief, or an Assumptions entry; the gate blocks the rest
(`visual.unsourced`). A flow whose `ask` beat is `required: false` ends on
its last content unit; the gate accepts a deck that closes with
`appendix-sources` alone in that case.

## Not this mode

- Editing a governing artifact because the deck revealed a gap: route to
  `evolve` or `align` with the gap as evidence, then re-present.
- Decks a client edits live in a shared tool stay `authoring.home:
  external-tool`; `present` can draft the script they start from.
- Marketing copy without a governing artifact behind it: frame first.
