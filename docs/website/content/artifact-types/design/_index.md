---
title: "Design"
linkTitle: "Design"
weight: 30
generated: true
---

Decide how to build it. Capture trade-offs, contracts, and architecture decisions.

## Core Artifacts

{{< cards >}}
  {{< card link="architecture/" title="Architecture" subtitle="Captures the C4 views the team needs to build and review the system — System Context, Container, Component (where helpful), Deployment, and Data Flow — plus th…" >}}
  {{< card link="adr/" title="Architecture Decision Record" subtitle="An ADR documents a significant architectural decision: the context that drove it, the alternatives considered, the chosen approach, and the consequences. Each…" >}}
  {{< card link="contract/" title="Contract" subtitle="Normative interface and schema contract that another team can implement against directly, including API, CLI, protocol, event, and data contracts. Contracts ow…" >}}
  {{< card link="solution-design/" title="Solution Design" subtitle="Feature-level solution design that explains the chosen approach for a feature or cross-component capability. It maps requirements to a concrete system shape, e…" >}}
  {{< card link="technical-design/" title="Technical Design" subtitle="Story-specific technical design that details HOW to implement a single user story within the context of the broader solution architecture. This enables vertica…" >}}
{{< /cards >}}

## Supporting Artifacts

{{< cards >}}
  {{< card link="data-design/" title="Data Design" subtitle="Design-level data architecture covering entities, stores, access patterns, constraints, and migration strategy." >}}
  {{< card link="proof-of-concept/" title="Proof of Concept" subtitle="Minimal working implementation that validates a risky technical concept end-to-end before production design or build commitment." >}}
  {{< card link="security-architecture/" title="Security Architecture" subtitle="Design-level security architecture that maps trust boundaries, controls, and security decisions to implementation and testing." >}}
  {{< card link="tech-spike/" title="Technical Spike" subtitle="Time-boxed investigation that answers one technical question with evidence before implementation. Two scopes, set in frontmatter as `ddx.scope`. The default is…" >}}
  {{< card link="data-architecture/" title="Data Architecture" subtitle="Captures the data pipeline architecture, medallion topology, streaming vs batch semantics, processing frameworks, governance model, and quality contracts. The…" >}}
  {{< card link="decision-brief/" title="Decision Brief" subtitle="A contextual recommendation made before a formal decision. It states the decision and the context it is made in (the requirements, constraints, and concerns th…" >}}
  {{< card link="delivery-model/" title="Delivery Model" subtitle="How a service is staffed and run: roles and coverage, the client lifecycle from onboarding to exit, how work flows, the capacity each client uses, and which to…" >}}
  {{< card link="design-system/" title="Design System" subtitle="The per-project interface-system instance: the concrete UX/design-system decisions this app commits to. It captures the navigation model and active-state conve…" >}}
  {{< card link="pricing-model/" title="Pricing Model" subtitle="How a service is priced and why: the unit, the cost to serve, the price of each package, worked scenarios, and the limits a seller may not cross. It is interna…" >}}
  {{< card link="service-packages/" title="Service Packages" subtitle="How a service is sold: the packages, the service items each includes, and the service levels each commits to, with how they are measured and what happens when…" >}}
  {{< card link="solution-overview/" title="Solution Overview" subtitle="Explain the overall solution to a new developer before they read detailed designs." >}}
  {{< card link="user-flow/" title="User Flow" subtitle="How people move between the views of one feature: the views (screens, modals, panels, voice or chat turns), the actions that connect them, the decision points,…" >}}
  {{< card link="wireframe/" title="Wireframe" subtitle="The annotated wireframe for one view of a user flow: its modality (screen, voice or chat), a layout per size class with each element annotated, the states the…" >}}
{{< /cards >}}
