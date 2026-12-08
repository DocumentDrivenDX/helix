---
ddx:
  id: architecture
  authoring:
    home: repo
---

# Architecture

## Scope

[What system this architecture covers, what is deliberately outside the
architecture boundary, and which PRD/features/user journeys drive the design.]

## Level 1: System Context

| Element | Type | Purpose | Protocol |
|---------|------|---------|----------|
| [User/System] | User/External | [Interaction] | [HTTP/API/etc] |

```mermaid
graph TB
    %% Add users, system, and external dependencies
```

## Level 2: Container Diagram

| Container | Technology | Responsibilities | Communication |
|-----------|------------|------------------|---------------|
| [Name] | [Stack] | [What it does] | [Protocol/Format] |

```mermaid
graph TB
    %% Add containers: Web, API, DB, Queue, Worker, external systems
```

## Level 3: Component Diagram

Include only when a container needs internal structure to support downstream
design and review. Omit this section when container responsibilities are enough.

| Component | Container | Purpose | Notes |
|-----------|-----------|---------|-------|
| [Name] | [Container] | [Responsibility] | [Key decisions] |

```mermaid
graph TB
    %% Optional: add components inside the container that needs detail
```

## Module Boundaries

**Source Applicability**: [source or source-free; reason]

For source projects, complete every cell. A single module is sufficient for a
small program; do not add layers solely to fill the table. Source-free projects
may omit the table and fields below after recording the reason above.

| Module | Responsibility / Owned Types | Public API | Allowed Dependencies | Forbidden Dependencies |
|--------|------------------------------|------------|----------------------|------------------------|
| [Package/file] | [Responsibility and owned types] | [Exported names or Contract reference] | [Permitted imports] | [Forbidden imports] |

**Integration Owners**: [External system -> owning module and translation location, or None; reason]
**Construction Policy**: [Owner/location for wiring or deliberate local construction]
**Boundary Check**: [Concrete project-local command shared by local checks, pre-commit and CI]

## Deployment

| Component | Infrastructure | Instances | Scaling | Backup / Recovery |
|-----------|----------------|-----------|---------|-------------------|
| [Name] | [Cloud/service/runtime] | [Count] | [Trigger or limit] | [Backup/failover path] |

<!-- Prefer a visual block sourced from docs/helix/02-design/architecture-model.toml (umf.visual 1.5.0 flow/architecture, rendered via renderArchitectureSvg / renderArchitectureHtml) or a Mermaid block with `%% id:` when no model exists. -->

```visual id=system-architecture
source: architecture-model.toml#deployment
kind: flow
form: architecture
question: How do the system's tiers, boundaries, invariants, and flows fit together?
```

```mermaid
%% id: deployment-topology
graph TB
    %% Fallback when no architecture-model.toml / umf.visual renderer is configured
```

## Data Flow

```mermaid
sequenceDiagram
    %% Add sequence for the most important user journey or operational flow
```

## Quality Attributes

| Attribute | Target | Strategy | Verification |
|-----------|--------|----------|--------------|
| Availability | [Target] | [How architecture supports it] | [How checked] |
| Performance | [Target] | [How architecture supports it] | [How checked] |
| Security | [Target] | [Controls/boundaries] | [How checked] |
| Disaster Recovery | RTO: [target] / RPO: [target] | [Backup/failover strategy] | [How checked] |

## Decisions and Tradeoffs

| Decision | Status | Rationale | Follow-up |
|----------|--------|-----------|-----------|
| [ADR-NNN or inline decision] | [Accepted/Proposed] | [Why this shape wins] | [ADR, spike, or none] |

## Architecture Walkthrough (when useful)

[Explain one critical end-to-end scenario here, or link an adjacent walkthrough.
State the question, audience, and current/proposed state. Include an annotated
sequence with labeled interactions and a legend. Trace the user action through
entrypoint, components, data/state changes, integrations, failure handling, and
proving tests. For each step name source paths or contracts and what a reader
can verify. State verification limits and update triggers. Keep system decisions
in Architecture and feature behavior in Solution Design.]

### Presentation view (optional)

[When requested, generate static SVG (`renderArchitectureSvg`) and interactive
HTML (`renderArchitectureHtml`, `standalone` explorer or `inline` multi-view
widget) from `umf.visual` 1.5.0 `flow/architecture` JSON emitted by
`docs/helix/02-design/architecture-model.toml` (`workflows/references/architecture-model.md`,
`workflows/references/visuals.md`), and apply `workflows/references/diagram-design.md`.
Link the model, `.visual.json` source, SVG, and interactive HTML; record audience,
takeaway, deliberate omissions, rebuild command, and full-size/preview review
evidence. Keep implementation paths in adjacent prose and preserve architectural
meaning.]
