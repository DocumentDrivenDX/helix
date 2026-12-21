# Concern: Design Patterns (Gang of Four)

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
