---
ddx:
  id: helix.workflow.principles-resolution
  authoring:
    home: repo
  depends_on:
    - helix.workflow.principles
  review:
    self_hash: fe8bbb3f17f8f153acd66e91c48bfb775972ef271361a1c660d1c83c69f15648
    deps:
      helix.workflow.principles: b6e5a4f79219e6edf708798b7860d1f22d7ef0e895de42acf66a160d3f586b33
    reviewed_at: "2026-05-26T03:19:52Z"
---
# Principles Resolution

This reference defines the shared pattern that all judgment-making HELIX
action prompts follow to load and apply active design principles.

## Resolution Logic

1. Check: does `docs/helix/01-frame/principles.md` exist and have content?
   - Yes → load it as the active principles document.
   - No → load `workflows/principles.md` (HELIX defaults).

The project file takes full precedence — there is no merging or layering.
When the project file exists, the HELIX defaults are ignored completely.

## Injection Preamble

After loading the active principles, include them in your working context:

```markdown
## Active Principles

{contents of the resolved principles document}

Apply these principles when making judgment calls in this task.
When two options are both valid, prefer the one that better aligns
with the principles above. Name the specific decision changed whenever
citing a principle; "no" or "this does not earn its place" is an
acceptable recommendation when true.
```

## Related References

Principles are one of three cross-cutting concerns injected into HELIX
action prompts:

- **Principles** (this document) — values that guide judgment
- **Concerns and Practices** (`workflows/references/concern-resolution.md`) —
  technology selections and conventions
- **Context Digest** (`workflows/references/context-digest.md`) — compact
  summary assembled into work items at triage/polish time

All three are loaded at Activity 0 of judgment-making actions.

## When to Apply

Modes that involve judgment — design choices, prioritization, scope decisions,
quality trade-offs — resolve and inject principles before deciding:

| Mode | Injection Point |
|------|----------------|
| `runtime-handoff` | Execution handoff — alongside quality gates |
| `review` | Review target evaluation — as review criteria |
| `design` | Before drafting — as design guidance |
| `evolve` | Requirement analysis — as scoping guidance |
| `align` | Alignment comparison — as alignment criteria |
| `polish` | Work-item refinement — as refinement guidance |
| `frame` | Framing — to shape requirements priorities |
| `experiment` | Setup — to inform metric selection and experiment design |

**Not injected**: `check` (mechanical queue evaluation), `backfill`
(reconstructs what exists, does not make design choices).

## Selective Injection Guide

For high-frequency mechanical skills, injecting only the most relevant
principles reduces overhead while preserving alignment. Use this guide when
the principles document exceeds 8 items or when per-run token cost accumulates.

Full-doc injection is the **default** and produces explicit, auditable alignment.
Selective injection is appropriate when:
- The skill runs many times per session (e.g., sub-steps in a pipeline)
- The principles document is large (>8 items)
- Explicit principle naming matters less than alignment direction

| Skill type | Most relevant principles |
|------------|--------------------------|
| Design / architecture | Design for Change, Design for Simplicity |
| Build / implementation | Design for Simplicity, Validate Your Work |
| Review | All — full-doc preferred |
| Polish / refinement | Make Intent Explicit, Prefer Reversible Decisions |
| Frame / requirements | Design for Change, Make Intent Explicit |

*Evidence*: See `docs/archive/helix/06-iterate/research-principles-injection-2026-04-05.md`

## Bootstrap in frame mode

When the HELIX skill runs in `frame` mode and no `docs/helix/01-frame/principles.md` exists:

1. Read `workflows/principles.md` (HELIX defaults).
2. Present the defaults to the user and ask:
   - "What does your project value most?"
   - "What trade-offs do you consistently lean toward?"
   - "What past mistakes should these principles help you avoid?"
3. Synthesize user input + defaults into a project principles document.
4. Check for tensions between principles (see Tension Detection below).
5. Write `docs/helix/01-frame/principles.md`.

At `high` autonomy, do not pause for the questions: apply any values the
operator already gave, write the file, record the remaining defaults as
assumptions, and list the unanswered questions in the closeout. Stop only for a
tension that needs a human decision.

The user owns the file from this point forward. Only the HELIX skill in
`frame` mode and direct user editing may write to the principles file.

## Tension Detection

When managing principles, check for conflicts between them:

1. For each pair of principles, evaluate whether they could pull in
   opposite directions for a realistic decision.
2. For each detected tension, check whether the tension resolution section
   already addresses it.
3. Flag unresolved tensions with a concrete example scenario.
4. Accept the user's resolution strategy before completing.

Size ceiling guidance (from `workflows/principles.md`):
- At 8 principles: prompt to review which ones change decisions.
- At 12: suggest consolidating.
- At 15+: strongly recommend pruning.
