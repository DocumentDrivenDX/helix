---
ddx:
  id: DB-[number]
  type: decision-brief
  authoring:
    home: repo
  links:
    # `pin-sources.py pin` fills `rev:` (git:<commit> or sha256:<hex>) before publishing.
    # - id: <technology brief or component profile id>
    #   kind: evaluates
    #   rev: git:<commit>
    # - id: <concern id>
    #   kind: addresses
    # - id: <source id>
    #   kind: supported_by
    #   rev: git:<commit>
---

# [Decision as a question]

## Context

The situation the decision is made in, and what bounds it. Name the
requirements, approved decisions, and concerns that apply by what they say,
and the constraints that are fixed; link each in `ddx.links`. Say what is out
of scope, including any decision that can vary independently of this one.

| Bound | Source | Effect on the choice |
|-------|--------|----------------------|
| [Requirement, decision, concern, or constraint] | [Document it comes from, by title] | [How it narrows the options] |

## Decision

The one decision to be made, as a sentence a reviewer can answer yes or no
to or choose among options for, and who decides.

## Options

Every option, including the status quo. One item each: what it is and the
briefs or profiles it rests on.

- [Option A] is [what it is]. Evidence: [brief or profile, by title].
- [Option B] is [what it is]. Evidence: [brief or profile, by title].

## Evaluation

All options against the same criteria, drawn from Context. Each cell cites
evidence or says Unknown.

| Criterion | [Option A] | [Option B] |
|-----------|------------|------------|
| [Criterion from Context] | [Finding, source] | [Finding, source] |

[Two to four sentences on what separates the options for this context.]

## Recommendation

**Recommendation**: [Option] for [this context], on these conditions: [the
conditions]. [One to three sentences on why it fits this context better than
the strongest alternative.]

What would change it: [the evidence or change in context that would reverse
the recommendation].

## Risks and Unknowns

| Risk or unknown | Bears on | Route |
|-----------------|----------|-------|
| [Risk or open question] | [Criterion or option] | [Spike, owner decision, or accepted] |

## Evidence

The appendix: one row per evidence entry in `ddx.links` (`evaluates` and
`supported_by`), in the same order, by title. The id and pinned revision stay
in the link.

| Reference | Kind | Used for |
|-----------|------|----------|
| [Technology brief, profile, source] | [kind] | [criterion or option] |
