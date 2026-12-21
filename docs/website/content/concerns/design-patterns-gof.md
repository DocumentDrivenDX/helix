---
title: "Design Patterns (Gang of Four)"
slug: design-patterns-gof
generated: true
aliases:
  - /reference/glossary/concerns/design-patterns-gof
---

**Category:** Architecture · **Areas:** api, data

## Description

## Category
architecture

## Areas
api, data

## Boundary

Owns **intra-process OO micro-design vocabulary** — the 23 GoF patterns and their canonical triggers. Does **not** own domain meaning, macro layering, or cross-system messaging:

- **`domain-driven-design`**: owns domain semantics, ubiquitous language, invariants, and domain roles (Factory, Repository, Domain Event); GoF supplies only the mechanic and never invents concepts absent from the ubiquitous language.
- **Selected `architecture-style` filler**: owns macro layering and the inward dependency rule; GoF operates *within* a layer, never as application architecture.
- **`enterprise-integration-patterns`**: owns inter-process/cross-system messaging (channels, routers, translators); GoF is strictly intra-process.

## Components

Introduce a pattern only when a concrete recurring problem matches its canonical trigger:

- **Creational**: **Factory Method** (subclass picks concrete type); **Abstract Factory** (interchangeable product families); **Builder** (multi-step/optional construction); **Prototype** (clone costly/runtime type); **Singleton** (global exactly-one — use sparingly).
- **Structural**: **Adapter** (interface conversion); **Bridge** (vary abstraction & impl independently); **Composite** (uniform leaf/tree); **Decorator** (dynamic per-object behavior); **Facade** (simplified subsystem entry); **Flyweight** (share intrinsic state at scale); **Proxy** (access/lazy/remote/logging surrogate).
- **Behavioral**: **Chain of Responsibility** (dynamic handler chain); **Command** (queued/logged/undoable request); **Interpreter** (simple stable grammar); **Iterator** (uniform traversal); **Mediator** (centralize intra-process tangle); **Memento** (encapsulated snapshot/undo); **Observer** (one-to-many notification); **State** (state-driven behavior); **Strategy** (interchangeable runtime/config algorithms); **Template Method** (skeleton + subclass steps); **Visitor** (new ops over stable hierarchy).

## Constraints

- **Named problem + intent**: patterns are shared vocabulary, not a target; record the recurring problem and trigger for every pattern introduced — never speculatively.
- **KISS/YAGNI**: prefer a plain function, direct call, `switch`, or literal unless the pattern removes real duplication or absorbs an existing variability point; unbacked indirection is pattern-itis / golden hammer.
- **Layer & scope discipline**: keep business meaning in `domain-driven-design`, layering in `architecture-style`, and cross-system messaging in `enterprise-integration-patterns`.
- **Constrain Singleton**: prefer DI/composition over ambient global state; reserve Singleton for justified exactly-one invariants.

## Drift Signals (anti-patterns to reject in review)

- Pattern without a named recurring problem or recorded intent → speculative; remove or document the force
- Indirection removing neither duplication nor real variability → pattern-itis; collapse to simplest construct
- One familiar pattern forced onto unrelated problems → golden hammer; fit construct to problem
- GoF pattern inventing a concept absent from ubiquitous language → `domain-driven-design`'s lane
- GoF pattern promoted to application layering → `architecture-style` filler's lane
- GoF Mediator/Adapter spanning separate processes/systems → `enterprise-integration-patterns`' lane
- Singleton accessed statically as ambient global state → inject instance; justify true exactly-one invariants
- Claimed pattern not realized ("Strategy" with one branch, "Observer" with one listener) → drop or rename

## When to use

Non-trivial OO modeling with recurring extension points, varying runtime behavior, or collaboration mechanics (rules/strategy engine, pluggable-handler pipeline, event fan-out, adapter/anti-corruption seam, undoable command surface). Non-exclusive (no slot); `areas: api, data`. Compose with tech-stack concern, `domain-driven-design`, and selected `architecture-style` filler.

Do **not** select for thin CRUD, glue scripts, configuration, or read-only/marketing content where direct constructs suffice.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- Each pattern introduced: a named recurring problem + recorded intent in the governing design record or ADR (not a source comment)
- TD: the pattern and the variability/duplication it absorbs at the collaboration point

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **when and how** a GoF pattern is applied so the codebase
gains a shared vocabulary without acquiring speculative indirection. They sit
beside `domain-driven-design` (domain semantics), the selected `architecture-style` filler (layering),
and `enterprise-integration-patterns` (cross-system messaging) — they do not
restate those concerns. Their one job is to keep patterns **earned, named, and
simple**.

## Choosing a pattern

- A pattern MUST be introduced only against a **named recurring problem** that
  exists now — duplication to remove, or a real variability/extension point — and
  the **intent MUST be recorded** in the governing design record or ADR (naming
  the catalog row in `concern.md` it satisfies). Do not record intent as
  rationale prose in a source comment or an execution-diary ID; see
  `workflows/principles.md` §Make Intent Explicit.
- The pattern chosen MUST match the recorded trigger (use the intent table): use
  Strategy for interchangeable algorithms, Adapter for an interface mismatch,
  Observer for one-to-many change notification, and so on — not whichever pattern
  is most familiar.
- You SHOULD prefer the **simplest construct** that solves the problem (a plain
  function, a direct call, a `switch`, a value) and escalate to a pattern only
  when a concrete force demands the indirection. KISS/YAGNI win ties.
- You SHOULD NOT introduce a pattern "for future flexibility" before the second
  concrete use exists. Refactor *to* the pattern when the recurrence appears, not
  in anticipation of it.

## Applying a pattern

- A pattern that is introduced MUST **remove duplication or absorb a real
  variability point** — indirection that does neither is a finding, not a feature.
- The implementation SHOULD use the host language's idiomatic form of the pattern
  (e.g. a first-class function or closure for a single-method Strategy; a context
  manager / `with`-block where the language offers one) rather than a verbose
  textbook transliteration. The vocabulary matters; the boilerplate does not.
- A pattern's name SHOULD appear where it aids the reader (type/class/function
  name) so the shared vocabulary is visible — but the name MUST reflect the
  mechanic actually present (no "StrategyFactory" with a single hardcoded
  branch). Source comments follow the short rule and allowlist in
  `workflows/principles.md` §Make Intent Explicit: under 1.0% of SLOC,
  allowlist only, durable anchors only, and reasoned suppressions with proven
  evidence after fixing code or types; keep rationale prose and the banned
  noise forms out of source.

## Staying in your lane

- When the construct carries business meaning, the **domain role** (Factory,
  Repository, Domain Event) MUST be named per `domain-driven-design`; GoF
  vocabulary describes only the implementing mechanic. A GoF pattern MUST NOT
  invent a domain concept the ubiquitous language does not name.
- A GoF pattern MUST stay **within a layer**; it MUST NOT be promoted to the
  application's macro architecture (that is the selected `architecture-style` filler) nor restate the
  dependency rule.
- A collaboration that crosses a **process/system boundary** MUST be treated as
  `enterprise-integration-patterns`, not modeled as an intra-process GoF Mediator
  or Adapter.

## Constraining global state

- **Singleton** SHOULD be avoided as ambient global state. The single instance
  SHOULD be passed via dependency injection / composition rather than reached for
  statically. Where exactly-one is a genuine enforced invariant, the Singleton
  MUST be justified with a recorded reason.

## Quality Gates

- Every pattern present traces to a **named recurring problem with recorded
  intent** — no speculative pattern survives review.
- Every pattern present **removes duplication or absorbs a real variability
  point**; indirection that does neither is removed (collapsed to the simplest
  construct).
- Pattern names match the mechanic actually implemented — no misnamed or
  single-branch "patterns".
- No GoF pattern stands in for domain modeling, macro layering, or cross-system
  messaging (those route to `domain-driven-design`, the selected `architecture-style` filler,
  `enterprise-integration-patterns`).
- No Singleton used as ambient global state; the single instance is injected, or
  a true exactly-one invariant is recorded.
