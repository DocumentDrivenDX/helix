---
title: "Decision Brief"
linkTitle: "Decision Brief"
slug: decision-brief
activity: "Design"
artifactRole: "supporting"
weight: 90
generated: true
---

## Purpose

Answers: **Given this context, which option do we recommend, why, on what
conditions, and what would change the answer?** It sits before an ADR. It is
the argument; the ADR is the record of what was decided.

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: DB-001
  type: decision-brief
  authoring:
    home: repo
  links:
    # A draft: `pin-sources.py pin` adds each `rev:` before the publish tier.
    - id: example.prd.document-search
      kind: informed_by
    - id: component-profile-postgresql-reusable
      kind: evaluates
---

# Which database should the document-search service use?

## Context

A small team is building a document-search service that stores documents
and their metadata and serves interactive queries from a web application. The
team already runs a relational database for its other services, and wants a
second kind of store only if the benefit is clear.

The question is which database engine the service uses. Where it is hosted is
a separate decision.

| Bound | Source | Effect on the choice |
|-------|--------|----------------------|
| Transactions must be atomic across a document and its metadata | PRD, Data Integrity | Excludes options without multi-row transactions |
| Metadata varies by document type | PRD, Search | Favors options with a native semi-structured type |
| Team operates one relational engine today | Current state | Adds cost to a second engine |

## Decision

Choose the database engine for the document-search service. The service
owner decides.

## Options

- Extending the existing relational engine means using the engine already in
  production for the service's tables. Evidence: none yet; its technology
  brief is not written.
- PostgreSQL is a separate relational engine with a native binary JSON type.
  Evidence: PostgreSQL technology brief.
- The status quo plus a search index keeps the current engine and adds a
  separate search service for metadata queries. Evidence: none yet.

## Evaluation

| Criterion | Existing engine | PostgreSQL | Existing engine plus search index |
|-----------|-----------------|------------|-----------------------------------|
| Atomic multi-row transactions | Unknown (not researched) | Documented transactions and constraints | Unknown (not researched) |
| Semi-structured metadata | Unknown (not researched) | `jsonb` with indexing and containment operators | Unknown (not researched) |
| Added operating cost | None | A second engine to run | A second service to run |

The only option with cited evidence here is PostgreSQL; the other two need
their own briefs before the comparison is complete.

## Recommendation

**Recommendation**: Do not decide yet. PostgreSQL meets the transaction and
metadata bounds on the public record. The existing engine has not been
researched, and it carries no added operating cost. Write the existing
engine's technology brief, then re-evaluate.

What would change it: a brief showing the existing engine lacks a native
semi-structured type or multi-row transactions would make PostgreSQL the
recommendation.

## Risks and Unknowns

| Risk or unknown | Bears on | Route |
|-----------------|----------|-------|
| Existing engine not researched | All criteria | Write its technology brief |
| Search-index option has no evidence | All criteria | Write a brief if it stays in scope |

## Evidence

| Reference | Kind | Used for |
|-----------|------|----------|
| PostgreSQL technology brief | Technology brief | Transactions, semi-structured metadata |
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Design</strong></a> — Decide how to build it. Capture trade-offs, contracts, and architecture decisions.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/02-design/DB-{number}-{decision-name}.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/design/adr/">ADR</a><br><a href="../../../artifact-types/design/solution-design/">Solution Design</a><br><a href="../../../artifact-types/iterate/deliverable/">Deliverable</a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Decision Brief Generation Prompt&#10;&#10;Frame one decision in one context, compare the options against that context&#10;on cited evidence, and recommend, so a reviewer can check the argument before&#10;the decision is made. The brief is advisory.&#10;&#10;## Storage Location&#10;&#10;Store at: `docs/helix/02-design/DB-{number}-{decision-name}.md`,&#10;or the path the flow&#x27;s graph profile sets for this type (`locations:`).&#10;&#10;## Purpose&#10;&#10;Answers: **Given this context, which option do we recommend, why, on what&#10;conditions, and what would change the answer?** It sits before an ADR. It is&#10;the argument; the ADR is the record of what was decided.&#10;&#10;## Role Boundary&#10;&#10;A [[component-profile]] (reusable or contextual) records what is known about&#10;one component; the brief uses it as evidence and does not restate it. An ADR&#10;records a decision once taken; a brief recommends before one is. The brief&#10;never overrides requirements, approved decisions, or concerns: it names them&#10;as bounds in Context and reasons within them. If the recommendation&#10;conflicts with an approved decision, say so as a risk and route it to the&#10;owner; do not argue the decision away inside the brief.&#10;&#10;## Method&#10;&#10;1. **Frame the decision.** One decision, one context, one decider. If two&#10;   choices can vary independently (what to build on, where to run it), write&#10;   two briefs or two clearly separate sections.&#10;2. **Collect the bounds.** From the project&#x27;s requirements, approved ADRs, and&#10;   [[concerns]], list what narrows the choice. Name each by what it says and&#10;   link it in `ddx.links`.&#10;3. **List the options,** including the status quo and any option a reviewer&#10;   will ask &quot;why not?&quot; about.&#10;4. **Gather evidence.** Name technology briefs and component profiles by&#10;   title and link each in `ddx.links`. Evidence from outside the project is&#10;   advisory; it informs the evaluation and does not set a requirement.&#10;5. **Evaluate every option on the same criteria,** drawn from the bounds. A&#10;   cell with no evidence says Unknown. A price or other figure that ages&#10;   states its currency or unit and carries `{basis=... accessed=...&#10;   source=...}`. A figure computed from others (a cost per unit, a&#10;   break-even, a total) carries `{basis=derived inputs=&quot;...&quot; method=&quot;...&quot;}`&#10;   naming in words (not record ids) the cited figures it uses, and the&#10;   formula or script, so a reviewer can recompute it.&#10;6. **Recommend.** One option for this context, its conditions, why it beats&#10;   the strongest alternative, and what would change it.&#10;7. **Record risks and unknowns** with a route. An owner, date, or figure&#10;   appears only if a project artifact states it.&#10;8. **Pin the evidence** before publishing: every `informed_by`, `evaluates`, or&#10;   `supported_by` entry in `ddx.links` carries the revision it was read at.&#10;&#10;## Writing for the person deciding&#10;&#10;The reader is the person deciding, often outside the team, who will check the&#10;argument. The brief uses the `human-facing` voice (`workflows/voice.yml`), so&#10;record ids and revisions stay out of the text. For a brief that means: the&#10;title is the decision as a question with no id prefix, the brief&#x27;s own id is&#10;`ddx.id`, and each cited document&#x27;s id and pinned revision is its `ddx.links`&#10;entry. Plain words, claims in the sentence, citations after. State&#10;the recommendation first in Recommendation, not in a closing paragraph, and&#10;say what would change it. Do not inflate a conditional recommendation into a&#10;certainty.&#10;&#10;## Inputs&#10;&#10;- Requirements, approved ADRs, concerns, and principles that bound the choice&#10;- Technology briefs and component profiles for each option&#10;- The current state, for the status quo option</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: DB-[number]&#10;  type: decision-brief&#10;  authoring:&#10;    home: repo&#10;  links:&#10;    # `pin-sources.py pin` fills `rev:` (git:&lt;commit&gt; or sha256:&lt;hex&gt;) before publishing.&#10;    # - id: &lt;technology brief or component profile id&gt;&#10;    #   kind: evaluates&#10;    #   rev: git:&lt;commit&gt;&#10;    # - id: &lt;concern id&gt;&#10;    #   kind: addresses&#10;    # - id: &lt;source id&gt;&#10;    #   kind: supported_by&#10;    #   rev: git:&lt;commit&gt;&#10;---&#10;&#10;# [Decision as a question]&#10;&#10;## Context&#10;&#10;The situation the decision is made in, and what bounds it. Name the&#10;requirements, approved decisions, and concerns that apply by what they say,&#10;and the constraints that are fixed; link each in `ddx.links`. Say what is out&#10;of scope, including any decision that can vary independently of this one.&#10;&#10;| Bound | Source | Effect on the choice |&#10;|-------|--------|----------------------|&#10;| [Requirement, decision, concern, or constraint] | [Document it comes from, by title] | [How it narrows the options] |&#10;&#10;## Decision&#10;&#10;The one decision to be made, as a sentence a reviewer can answer yes or no&#10;to or choose among options for, and who decides.&#10;&#10;## Options&#10;&#10;Every option, including the status quo. One item each: what it is and the&#10;briefs or profiles it rests on.&#10;&#10;- [Option A] is [what it is]. Evidence: [brief or profile, by title].&#10;- [Option B] is [what it is]. Evidence: [brief or profile, by title].&#10;&#10;## Evaluation&#10;&#10;All options against the same criteria, drawn from Context. Each cell cites&#10;evidence or says Unknown.&#10;&#10;| Criterion | [Option A] | [Option B] |&#10;|-----------|------------|------------|&#10;| [Criterion from Context] | [Finding, source] | [Finding, source] |&#10;&#10;[Two to four sentences on what separates the options for this context.]&#10;&#10;## Recommendation&#10;&#10;**Recommendation**: [Option] for [this context], on these conditions: [the&#10;conditions]. [One to three sentences on why it fits this context better than&#10;the strongest alternative.]&#10;&#10;What would change it: [the evidence or change in context that would reverse&#10;the recommendation].&#10;&#10;## Risks and Unknowns&#10;&#10;| Risk or unknown | Bears on | Route |&#10;|-----------------|----------|-------|&#10;| [Risk or open question] | [Criterion or option] | [Spike, owner decision, or accepted] |&#10;&#10;## Evidence&#10;&#10;The appendix: one row per evidence entry in `ddx.links` (`evaluates` and&#10;`supported_by`), in the same order, by title. The id and pinned revision stay&#10;in the link.&#10;&#10;| Reference | Kind | Used for |&#10;|-----------|------|----------|&#10;| [Technology brief, profile, source] | [kind] | [criterion or option] |</code></pre></details></td></tr>
</tbody>
</table>
