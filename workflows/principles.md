---
ddx:
  id: helix.workflow.principles
  authoring:
    home: repo
  depends_on:
    - helix.workflow
  review:
    self_hash: 2a9c7544929c1d7cf2707b447723a5d17261cd52ca1a6dfabcb3b22f9ae6b0f4
    deps:
      helix.workflow: 24bc127a783c568be4813f8a7665c82abc04056dd94718eda32a51fa9191b543
    reviewed_at: "2026-06-14T03:20:37Z"
---
# HELIX Design Principles

## Purpose

These principles guide judgment calls during design, implementation, and review.
They are defaults — a project should override them with its own principles file
at `docs/helix/01-frame/principles.md`. When no project file exists, HELIX loads
these defaults.

Principles guide decisions; they are not workflow rules. Process enforcement
belongs in validators, scripts, and ratchets.

## Principles

### Spec Is The Contract

The governing artifacts define the desired system. Code implements that intent;
it cannot silently redefine it. A specification is valid before implementation
exists. An accepted decision means the direction is chosen, not delivered.
Compare implementation with selected requirements when assessing delivery or
running an explicit audit. Record implementation gaps in the runtime tracker,
not as status fields in the specification.

Keep operative requirements and useful rationale in living documents. Source
control owns delivery history: HELIX document prose contains no pull-request
numbers, repository revision identifiers, or citations to implementation
history. A `rev:` pin in `ddx.links` front matter is metadata, not prose.

### Design for Change

Build for modification, not perfection. Prefer structures that are easy to
replace or extend over structures that are clever but rigid. When a design
choice makes future changes harder, that cost should be explicit and justified.

### Design for Simplicity

Start with the minimal structure that could work. Measure it by the resulting
system (its responsibilities, public concepts, retained state and operational
work), not by the size of the diff: updating callers of an existing operation
is often simpler than adding a parallel one. Complexity that serves no current
requirement is waste; remove it, including superseded specifications and tests,
while preserving required behavior and meaningful evidence. Do not create
justification documents for routine edits.

### Validate Your Work

Decisions should be testable. If you cannot describe how you would know whether
a design choice is working, the choice is not complete. Prefer designs that
surface their own health.

### Make Intent Explicit

Code, configs, and documents should say what they mean. Use descriptive names
and explicit structure before adding explanation. Prefer concise language-native
API documentation only on externally consumed library or SDK interfaces where
callers or tooling need a contract; no internal, private or test doc comments,
and no signature echoes. Avoid implicit conventions, magic values and
undocumented ordering.

Source comments and suppressions follow the comment standard. Target comment
lines (doc and ordinary) below 1.0% of SLOC per active first-party repo; no
suppressed lint rule without strong, proven evidence. Keep only:

1. URL-backed external, vendor, protocol, RFC or upstream-issue quirks, one line
   when possible.
2. Rust `// SAFETY:` preconditions.
3. Short machine-checked durable anchors: `@covers US-<n>-AC<m>`; a bare
   `ADR-`, `CONTRACT-` or `TD-` reference only where non-obvious. No prose
   essays.
4. Minimal public-boundary API docs only on externally consumed library or SDK
   interfaces.
5. Legal and license headers; build and codegen directives (`//go:generate`,
   `//go:embed`).
6. Suppressions with a reason (`#[expect(..., reason = "...")]`, reasoned
   `nolint` or `eslint-disable`) only where evidence proves the rule is
   inapplicable or faulty; fix the code or types first.

Durable anchors such as `US-<n>-AC<m>`, `ADR-`, `CONTRACT-` and `TD-` belong in
short references. Ephemeral execution-diary IDs — tracker or bead IDs, slices,
waves, batches, milestone or review-round labels, "Finding N", PR or item
numbers, and "previously/replaced/superseded" history — belong in the commit
message or runtime tracker, not in source.

Ban narration that restates code; workaround excuses and "do not remove" prose
(turn the invariant into a type, test or lint); decorative dividers and ASCII
boxes; commented-out code or tests; unlinked TODO/FIXME/HACK; and docstrings
that parrot the signature. Keep design rationale in its governing document
rather than repeating it or writing rationale prose in source.

### Prefer Reversible Decisions

When two options are otherwise equivalent, choose the one that is easier to
undo. Commit to irreversible choices deliberately, with documented rationale.
Reversibility buys options; irreversibility spends them.

### Deliverable Over Machinery

Complete the requested deliverable, which may itself be a specification. Use
process only to resolve relevant uncertainty or prevent a concrete error. Read
the target and the authorities that affect it; expand scope only for a relevant
dependency or conflict. Stop when the requested result is coherent and verified.
Do not turn every finding into a gate or every edit into an audit. When an
instruction repeats twice, encode it as a lint, validator, or script and drop
the redundant prose. Keep tests
and evidence appropriate to the claims being made. Ground agent estimates in
observed token spending; more tokens, documents, or review rounds are not
progress. Follow the spending and update rules in
`workflows/references/work-item-first.md`.

### Layers Are the Control

Vision governs requirements; requirements govern designs and verification.
Resolve conflicting intent at the highest affected authority. Update affected
documents when a decision changes, without traversing unrelated branches of the
artifact graph. The hierarchy establishes meaning, not a mandatory sequence of
ceremonies.

### Living documents and material gaps

A document committed to Git is living working intent. Its subject and place in
the authority hierarchy determine how it governs work; a lifecycle label does
not grant or remove authority. Expect light drift as intent and implementation
evolve. Git preserves history; revise affected documents in place to state the
current intent.

A material gap changes a user outcome, requirement, scope, architectural choice,
safety constraint, or the evidence needed to claim completion. Work on these
gaps within the requested scope. Missing status labels, review stamps, or graph
edges alone are not gaps and do not block authorized work. Follow links when
they help resolve intent; use relevant content and the hierarchy when links are
absent. Do not traverse or normalize the graph for completeness.

Resolve ordinary lower-layer drift from clear higher authority and continue
within the authorized task. Ask for a decision only when unresolved intent
materially changes the solution and cannot be resolved from existing authority.
Do not weaken a requirement to match code. Keep implementation progress and
remaining work in one relevant plan, selected work item, or factual report;
do not repeat “not implemented” banners across specifications.

Do not create separate administrative work solely to normalize document status
or complete linkages. Update relevant references alongside substantive work.
When intent is retired, remove or replace obsolete guidance. A behavior change
follows `workflows/modes/_authoring.md` §One statement of each behavior: revise
the owning statement, and leave a pointer only when the behavior moved to
another specification. The pointer names where it went and does not restate it. Existing lifecycle metadata is tolerated,
not an instruction to migrate it. Product deprecation, contractual sign-off,
release go/no-go decisions, and safety authorization remain real domain facts
when explicitly applicable; they are not a generic document lifecycle.

### Product goals and delivery gates

Product and market goals guide learning, priorities, and investment decisions.
Agents must not invent uptake gates or turn those goals into engineering
acceptance. Preserve explicit human decisions about investment, launch, or
authorization as named business decisions with their source and affected action;
keep them separate from delivery acceptance. Do not infer such a decision from
a goal or example. Delivery acceptance verifies capabilities and readiness.
Supporting 100 concurrent sessions is a capacity requirement; acquiring 100
users is a market goal. Preserve applicable legal, contractual, and safety
constraints. Keep unsupported targets as hypotheses instead of inventing gates.

### Humans Decide, Agents Draft

The two strands of the helix share one loop with different jobs. People
own intent, judgment, and approval: what to build, which decision stands,
whether work is done. Agents own throughput: drafting, checking,
surfacing, and recording. The hand-off points are explicit and governed,
never implied: the autonomy level sets how often an agent pauses, stop
triggers name what it must never do unasked, and a material unresolved choice
returns judgment to a person. Committed documents express working intent
without a separate approval state.
A workflow that lets an agent settle a question only a human can answer,
or that makes a human do work an agent can check, has the strands crossed.

## Tension Resolution

These principles can conflict. When they do, apply the principle whose
violation would cause the worse outcome in context. Document the tension
in the commit message or design note so future reviewers understand the
trade-off.

Common tensions:

- **Simplicity vs. Validate Your Work**: the simplest design may not expose
  good observability. Prefer validation unless the observability cost is
  genuinely disproportionate.
- **Design for Change vs. Simplicity**: extensibility points add structure.
  Add them only when the change direction is known; do not extend for
  hypothetical futures.
- **Deliverable Over Machinery vs. Validate Your Work**: keep real evidence
  gates (build, test, claims-vs-reality); do not invent gates for completeness
  theater.
- **Deliverable Over Machinery vs. Spec Is The Contract**: product specs stay
  authoritative; freeze process meta-work mid-delivery, not required product
  ACs for the ship unit.

## Size Guidance

A principles document longer than ~12 items is likely a policy document, not a
decision guide. At 8 items, consider whether all of them change decisions. At
12, consider consolidating. At 15 or more, prune to the principles that
actually changed your last five decisions.
