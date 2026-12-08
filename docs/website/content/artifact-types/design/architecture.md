---
title: "Architecture"
linkTitle: "Architecture"
slug: architecture
activity: "Design"
artifactRole: "core"
weight: 10
generated: true
---

## Purpose

Architecture is the **highest-authority structural artifact** in the Design
activity. Its unique job is to describe the durable system shape: boundaries,
containers, externally visible integrations, deployment topology, critical data
flows, quality attributes, and structural tradeoffs.

For what belongs at this level versus Solution Design and Technical Design, see
the zoom-stack matrix in `workflows/modes/design.md`.

## Example

<details open>
<summary>Show a worked example of this artifact</summary>

``````markdown
---
ddx:
  id: example.architecture.depositmatch
  authoring:
    home: repo
  depends_on:
    - example.product-vision.depositmatch
    - example.prd.depositmatch
    - example.concerns.depositmatch
    - example.feature-specification.depositmatch.csv-import
---

# Architecture

## Scope

This architecture covers DepositMatch v1: CSV import, match suggestion review,
exception handling, audit evidence, and reconciliation exports for small
bookkeeping firms. It is driven by the PRD goals of reducing weekly
reconciliation time, preserving reviewer trust, and keeping unresolved deposits
owned. Bank feeds, accounting platform sync, payroll, inventory, and tax
workflows are outside the v1 architecture boundary.

## Level 1: System Context

| Element | Type | Purpose | Protocol |
|---------|------|---------|----------|
| Maya, Reconciliation Lead | User | Imports exports, reviews suggestions, resolves exceptions | HTTPS browser |
| Andre, Firm Owner | User | Reviews firm-level reconciliation reports | HTTPS browser |
| DepositMatch | System | Reconciliation workspace and evidence store | HTTPS |
| Bank portal exports | External source | Provides deposit CSV files | Manual CSV export/upload |
| Accounting exports | External source | Provides invoice CSV files | Manual CSV export/upload |

```mermaid
graph TB
    Maya[Maya - Reconciliation Lead] -->|HTTPS| DM[DepositMatch]
    Andre[Andre - Firm Owner] -->|HTTPS| DM
    Bank[Bank portal exports] -->|CSV upload| DM
    Accounting[Accounting exports] -->|CSV upload| DM
```

## Level 2: Container Diagram

| Container | Technology | Responsibilities | Communication |
|-----------|------------|------------------|---------------|
| Web App | React 18, TypeScript 5 | Import workflow, mapping review, match review, exception queue, reports | HTTPS JSON to API |
| API Service | Node 20, Fastify 5, TypeScript 5 | Auth boundary, CSV upload orchestration, validation, matching commands, exception commands, exports | HTTPS JSON; SQL to PostgreSQL; S3 SDK |
| Matching Worker | Node 20, TypeScript 5 | Asynchronous match suggestion generation and confidence scoring | PostgreSQL job table; SQL |
| Database | PostgreSQL 16 on Amazon RDS | Clients, imports, source rows, invoices, deposits, matches, exceptions, audit log | TLS SQL |
| Source File Store | Amazon S3 with SSE-KMS | Encrypted uploaded CSV originals for audit and reprocessing | S3 API from API Service |
| Observability | CloudWatch Logs and Metrics | Application logs, import timing, worker failures, backup alarms | AWS agent/API |

```mermaid
graph TB
    Web[React Web App] -->|HTTPS JSON| API[Fastify API Service]
    API -->|TLS SQL| DB[(PostgreSQL 16)]
    API -->|S3 SDK| S3[(S3 Source File Store)]
    Worker[Matching Worker] -->|TLS SQL| DB
    API -->|job rows| DB
    API -->|logs/metrics| CW[CloudWatch]
    Worker -->|logs/metrics| CW
```

## Level 3: Component Diagram

The API Service needs component detail because CSV import, traceability, and
matching are coupled at the boundary.

| Component | Container | Purpose | Notes |
|-----------|-----------|---------|-------|
| Upload Controller | API Service | Receives bank and invoice CSV uploads for one client import session | Rejects non-CSV files before parsing |
| Mapping Service | API Service | Saves and applies per-client column mappings | Never imports rows with unresolved required mappings |
| CSV Validation Service | API Service | Validates amounts, dates, identifiers, duplicates, and required columns | Produces row-level rejection reasons |
| Import Commit Service | API Service | Atomically records accepted source rows and traceability fields | Transaction boundary for import confirmation |
| Evidence Service | API Service | Supplies source-row evidence to match review, exceptions, and exports | Reads normalized fields and source metadata |

```mermaid
graph TB
    Upload[Upload Controller] --> Mapping[Mapping Service]
    Mapping --> Validate[CSV Validation Service]
    Validate --> Commit[Import Commit Service]
    Commit --> Evidence[Evidence Service]
    Commit --> DB[(PostgreSQL)]
    Evidence --> DB
```

## Module Boundaries

**Source Applicability**: source; DepositMatch includes handwritten application code.

| Module | Responsibility / Owned Types | Public API | Allowed Dependencies | Forbidden Dependencies |
|--------|------------------------------|------------|----------------------|------------------------|
| api/domain | Owns matching invariants and core value types | Match decision and validation functions | Pure standard-library utilities | Services, Fastify, SQL, S3 SDK |
| api/application | Import and review orchestration; application-owned requests | Import and review operations; Contracts define shared surfaces | domain and application-owned ports | Fastify, concrete SQL/S3 adapters |
| api/adapters | HTTP, SQL and S3 integration; maps rows, vendor errors and transport DTOs | Implement application ports | domain, application, Fastify, SQL driver, S3 SDK | Other adapters' private implementation |
| api/bootstrap | Construct and connect concrete implementations | start | application and adapters | Domain business rules |

**Integration Owners**: PostgreSQL -> api/adapters/sql; S3 -> api/adapters/storage; Fastify -> api/adapters/http. Each translates representations and errors before calling application APIs.
**Construction Policy**: api/bootstrap is the composition root and supplies concrete adapters to application-owned ports.
**Boundary Check**: npm run check:boundaries (project-local import rules; invoked by pre-commit and CI).

Import cycles are forbidden. Domain state changes use validation functions;
mutable internals are private. Review checks public-type leakage and invariant
protection; the import gate alone cannot prove these semantics. The checker must
pass an allowed application-to-domain import and reject a domain-to-S3 import.

## Deployment

| Component | Infrastructure | Instances | Scaling | Backup / Recovery |
|-----------|----------------|-----------|---------|-------------------|
| Web App | S3 static hosting behind CloudFront, us-east-1 | 1 distribution | CDN-managed | Versioned S3 bucket; redeploy from CI |
| API Service | ECS Fargate service behind Application Load Balancer, us-east-1 | 2 tasks minimum | CPU > 60% for 5 minutes or p95 import latency > 3 seconds | Rolling deploy; previous task definition retained |
| Matching Worker | ECS Fargate service, us-east-1 | 1 task minimum | Job backlog > 100 for 5 minutes | Restart failed task; jobs remain in PostgreSQL |
| Database | Amazon RDS PostgreSQL 16, Multi-AZ | 1 primary, 1 standby | Vertical scaling by planned maintenance | PITR enabled; 15-minute RPO; 4-hour RTO |
| Source File Store | S3 bucket with SSE-KMS and versioning | Regional service | S3-managed | Versioning and lifecycle retention |

```mermaid
graph TB
    User[Browser] --> CF[CloudFront]
    CF --> S3Web[S3 Web App]
    User --> ALB[Application Load Balancer]
    ALB --> API1[ECS API Task A]
    ALB --> API2[ECS API Task B]
    Worker[ECS Matching Worker] --> RDS[(RDS PostgreSQL 16 Multi-AZ)]
    API1 --> RDS
    API2 --> RDS
    API1 --> FileS3[(S3 Source Files)]
    API2 --> FileS3
```

## Data Flow

```mermaid
sequenceDiagram
    participant Maya
    participant Web as React Web App
    participant API as Fastify API
    participant S3 as S3 Source File Store
    participant DB as PostgreSQL
    participant Worker as Matching Worker

    Maya->>Web: Upload bank and invoice CSVs
    Web->>API: POST import session files
    API->>S3: Store encrypted originals
    API->>API: Validate mapping and rows
    API->>DB: Commit accepted rows and rejection reasons
    API-->>Web: Import summary
    Maya->>Web: Confirm import summary
    Web->>API: Confirm import
    API->>DB: Mark import confirmed and enqueue matching job
    Worker->>DB: Read accepted rows and create suggestions
    Web->>API: Load match review queue
    API->>DB: Read suggestions with source-row evidence
    API-->>Web: Suggestions and evidence
```

## Quality Attributes

| Attribute | Target | Strategy | Verification |
|-----------|--------|----------|--------------|
| Import performance | Validate and summarize 10,000 total rows in under 5 seconds | Stream parse uploads, validate before commit, keep import commit transactional | Import benchmark in CI with representative CSV fixtures |
| Evidence traceability | 100% of accepted rows used in suggestions expose source file, row number, identifier, amount, and date | Preserve source metadata at import commit and read it through Evidence Service | Story tests for match review evidence and reconciliation export |
| Security | No raw financial row values in analytics or application logs | Structured logging allowlist; encrypted S3 and RDS storage; role-scoped audit access | Log scan tests, infrastructure review, access-control tests |
| Availability | 99.5% monthly availability for pilot firms | Two API tasks, RDS Multi-AZ, static web CDN, worker jobs persisted in DB | CloudWatch uptime and error-rate alarms |
| Disaster Recovery | 15-minute RPO and 4-hour RTO | RDS point-in-time recovery, S3 versioning, retained task definitions | Quarterly restore drill before paid launch |

## Decisions and Tradeoffs

| Decision | Status | Rationale | Follow-up |
|----------|--------|-----------|-----------|
| Use PostgreSQL 16 as the system of record | Accepted inline | Import traceability, matching evidence, exceptions, and audit logs need transactional consistency more than separate specialized stores. | Create ADR before production if another store is introduced. |
| Store uploaded CSV originals in encrypted S3 | Accepted inline | Preserving originals supports audit and reprocessing without bloating PostgreSQL. | Define retention period with firm owners and legal reviewer. |
| Use PostgreSQL-backed worker jobs for v1 | Accepted inline | Pilot volume does not justify a separate queue yet; keeping jobs in PostgreSQL reduces operational surface. | Revisit if matching backlog exceeds 100 jobs for 5 minutes repeatedly. |
| Keep bank feeds and accounting APIs outside v1 | Accepted by PRD non-goals | CSV import is enough to validate reviewer trust and weekly reconciliation speed. | Revisit when product priorities or integration requirements change. |
``````

</details>

## Reference

<table class="helix-reference-table">
<tbody>
<tr><th>Activity</th><td><a href="../../../reference/glossary/activities/"><strong>Design</strong></a> — Decide how to build it. Capture trade-offs, contracts, and architecture decisions.</td></tr>
<tr><th>Default location</th><td><code>docs/helix/02-design/architecture.md</code></td></tr>
<tr><th>Requires</th><td><em>None</em></td></tr>
<tr><th>Enables</th><td><em>None</em></td></tr>
<tr><th>Informs</th><td><a href="../../../artifact-types/design/solution-overview/">Solution Overview</a><br><a href="../../../artifact-types/design/solution-design/">Solution Design</a><br><a href="../../../artifact-types/design/technical-design/">Technical Design</a><br><a href="../../../artifact-types/design/adr/">ADR</a><br><a href="../../../artifact-types/design/contract/">Contract</a><br><a href="../../../artifact-types/design/data-design/">Data Design</a><br><a href="../../../artifact-types/design/security-architecture/">Security Architecture</a></td></tr>
<tr><th>Referenced by</th><td><a href="../../../artifact-types/design/solution-design/">Solution Design</a><br><a href="../../../artifact-types/design/technical-design/">Technical Design</a><br><a href="../../../artifact-types/deploy/deployment-checklist/">Deployment Checklist</a><br><a href="../../../artifact-types/deploy/runbook/">Runbook</a><br><a href="../../../artifact-types/deploy/monitoring-setup/">Monitoring Setup</a></td></tr>
<tr><th>HELIX documents</th><td><a href="https://github.com/DocumentDrivenDX/helix/blob/main/docs/helix/02-design/architecture.md"><code>docs/helix/02-design/architecture.md</code></a></td></tr>
<tr><th>Generation prompt</th><td><details><summary>Show the full generation prompt</summary><pre><code># Architecture Documentation Generation Prompt&#10;&#10;Document the architecture views that the team actually needs to build, review,&#10;operate, and evolve the system.&#10;&#10;## Purpose&#10;&#10;Architecture is the **highest-authority structural artifact** in the Design&#10;activity. Its unique job is to describe the durable system shape: boundaries,&#10;containers, externally visible integrations, deployment topology, critical data&#10;flows, quality attributes, and structural tradeoffs.&#10;&#10;For what belongs at this level versus Solution Design and Technical Design, see&#10;the zoom-stack matrix in `workflows/modes/design.md`.&#10;&#10;## Reference Anchors&#10;&#10;Use these local resource summaries as grounding:&#10;&#10;- `docs/resources/c4-model.md` grounds context, container, component, and&#10;  deployment views as audience-specific structural diagrams.&#10;- `docs/resources/sei-quality-attribute-scenarios.md` grounds measurable&#10;  quality attributes and tradeoff reasoning.&#10;- `docs/resources/microsoft-azure-well-architected-framework.md` grounds&#10;  cross-cutting reliability, security, operations, performance, and cost&#10;  tradeoffs.&#10;&#10;## Focus&#10;- Include only the C4 views that add information; omit empty or duplicate views.&#10;- Keep boundaries, deployment shape, data flow, and quality attributes visible.&#10;- Annotate major tradeoffs or constraints directly on the relevant view or summary.&#10;- Remove generic architecture commentary.&#10;&#10;## Boundary Test&#10;&#10;See the zoom-stack matrix in `workflows/modes/design.md` for&#10;which decisions belong at the system, feature, and story levels.&#10;&#10;## Completion Criteria&#10;- The views are understandable at a glance.&#10;- Key boundaries and tradeoffs are visible.&#10;- The document stays implementation-relevant.&#10;- Containers name real technologies, not generic roles.&#10;- Quality attributes have measurable targets and verification methods.&#10;- Deployment names actual infrastructure shape, scaling, and backup approach.&#10;- Major decisions link to ADRs or include an inline decision note.&#10;&#10;## Module Boundary Evidence&#10;&#10;For handwritten source, include Module Boundaries using the evidence format in&#10;`workflows/concerns/modularity-and-encapsulation/practices.md`. Name actual&#10;modules, responsibilities and owned types, minimal public APIs, permitted and&#10;forbidden imports, integration owners/translation locations, construction policy,&#10;and a concrete project-local boundary-check command. Classify domain types,&#10;service orchestration, and integration representations separately. Apply the&#10;selected architecture style without imposing inversion on classic-layered.&#10;Source-free projects record applicability and reason; a tiny source project may&#10;use one row. Legacy artifacts remain structurally valid without this section,&#10;but current source feature readiness requires explicit adoption. Validate populated&#10;fields; review semantics and confirm the check command exists before handoff.&#10;&#10;## Explain a critical flow&#10;&#10;When a new developer cannot follow the main flow from structural views alone,&#10;include or link one end-to-end architecture walkthrough. Name its reader question,&#10;current/proposed state, and diagram legend. Trace a concrete user action through&#10;entrypoint, components, state changes, external interactions, failure handling,&#10;and proving tests; link source locations and describe each check&#x27;s limits.&#10;For content systems, show content reads/writes and runtime actors without&#10;inventing services. Distinguish an illustrative contract trace from an observed&#10;runtime session. Name update triggers; avoid duplicating structural authority.&#10;&#10;## Architecture Model and Visuals (`umf.visual` 1.5.0)&#10;&#10;Maintain `docs/helix/02-design/architecture-model.toml` (`workflows/references/architecture-model.md`)&#10;as the evidence-checked single source of truth so architecture diagrams never drift from code.&#10;For tiered system architecture diagrams, emit validated `umf.visual` 1.5.0 `flow/architecture`&#10;JSON (`workflows/references/visuals.md`, up to 40 nodes before splitting) with&#10;`source: { path: &quot;docs/helix/02-design/architecture-model.toml&quot;, view: &quot;&lt;id&gt;&quot; }`:&#10;&#10;- Model horizontal tiers with `groups[]` (`tier: 1..N`, `role: &quot;zone&quot; | &quot;boundary&quot; | &quot;foundation&quot;`&#10;  for full-width cross-cutting foundation bars, optional `layout: { kind: &quot;flow&quot;, order: [...] }`).&#10;- Name real suppliers via open symbolic `node.provider` (`postgres`, `s3`, `kafka`, `rust`, `aws`,&#10;  `gcp`, `azure`, `databricks`, `umf`, `custom`, `external`, `user`; falls back to `node.role`&#10;  when omitted) and pack internal sub-modules inside edge-bearing boxes with `node.parts[]`&#10;  instead of multiplying nodes and wires.&#10;- Classify edges with `kind` (`action`, `data`, `control`, `return`, `forbidden`),&#10;  `bidirectional: true`, `presentation: &quot;implicit&quot;` for cross-cutting foundation bindings without&#10;  hairball wires, `emphasis: &quot;focus&quot; | &quot;muted&quot;`, and `status` (`built`, `placeholder`, `decided`,&#10;  `unknown` — non-`built` renders dashed on both nodes and edges).&#10;- Keep progressive-disclosure detail off the static SVG canvas (`summary`, `statusLabel`,&#10;  `attributes[]`, `artifacts[]`, `evidence[]`, `node.drilldown`, root `invariants[]`, and named&#10;  `flows[]`) so interactive viewers surface authority, failure behavior, and walkthroughs on demand.&#10;- Render deterministically with zero browser dependency via `@documentdrivendx/umf-visual/presentation`&#10;  (`renderArchitectureSvg` for static standalone SVG; `renderArchitectureHtml` in `standalone` mode&#10;  for a full explorer with invariant pills, side inspector, and flow stepper, or `inline` mode for&#10;  a compact multi-view widget with tabs, planned-links toggle, bottom detail strip, and cross-view&#10;  `drilldown`).&#10;&#10;## Presentation visual quality&#10;&#10;For conference or flagship visuals, apply `workflows/references/diagram-design.md`.&#10;Start with the audience, one question, one takeaway, and semantic entities/edges.&#10;Generate from `architecture-model.toml` via `umf.visual` 1.5.0 `flow/architecture`&#10;(`renderArchitectureSvg` / `renderArchitectureHtml`) first; keep a maintainable&#10;semantic view and create a hand-edited vector view only when custom composition&#10;is needed. Use a named boundary, deliberate hierarchy, readable labels, and&#10;consistent color/connector roles. Retain source paths in adjacent prose. Render&#10;and inspect at full and preview sizes; correct collisions before delivery. Record&#10;export provenance, semantic parity, deliberate omissions, review evidence, and&#10;limits. Do not equate a successful export with readability or an unperformed&#10;audience trial. This is an optional delivery profile, not a new requirement for&#10;every reference diagram.&#10;&#10;For a developer-facing HTML architecture field guide, prefer&#10;`renderArchitectureHtml` (`mode: &quot;standalone&quot;` for a full explorer or&#10;`mode: &quot;inline&quot;` for a compact multi-view widget) from `flow/architecture` JSON&#10;emitted by `architecture-model.toml`; use the hand-authored `architecture-plate.html`&#10;scaffold in `diagram-design.md` only when no model or renderer is available. Pair&#10;the map with named walkthroughs, sources, and limits; separate dense internals&#10;from the overview; review connector routing, mobile overflow, offline use, and&#10;print output.</code></pre></details></td></tr>
<tr><th>Template</th><td><details><summary>Show the template structure</summary><pre><code>---&#10;ddx:&#10;  id: architecture&#10;  authoring:&#10;    home: repo&#10;---&#10;&#10;# Architecture&#10;&#10;## Scope&#10;&#10;[What system this architecture covers, what is deliberately outside the&#10;architecture boundary, and which PRD/features/user journeys drive the design.]&#10;&#10;## Level 1: System Context&#10;&#10;| Element | Type | Purpose | Protocol |&#10;|---------|------|---------|----------|&#10;| [User/System] | User/External | [Interaction] | [HTTP/API/etc] |&#10;&#10;```mermaid&#10;graph TB&#10;    %% Add users, system, and external dependencies&#10;```&#10;&#10;## Level 2: Container Diagram&#10;&#10;| Container | Technology | Responsibilities | Communication |&#10;|-----------|------------|------------------|---------------|&#10;| [Name] | [Stack] | [What it does] | [Protocol/Format] |&#10;&#10;```mermaid&#10;graph TB&#10;    %% Add containers: Web, API, DB, Queue, Worker, external systems&#10;```&#10;&#10;## Level 3: Component Diagram&#10;&#10;Include only when a container needs internal structure to support downstream&#10;design and review. Omit this section when container responsibilities are enough.&#10;&#10;| Component | Container | Purpose | Notes |&#10;|-----------|-----------|---------|-------|&#10;| [Name] | [Container] | [Responsibility] | [Key decisions] |&#10;&#10;```mermaid&#10;graph TB&#10;    %% Optional: add components inside the container that needs detail&#10;```&#10;&#10;## Module Boundaries&#10;&#10;**Source Applicability**: [source or source-free; reason]&#10;&#10;For source projects, complete every cell. A single module is sufficient for a&#10;small program; do not add layers solely to fill the table. Source-free projects&#10;may omit the table and fields below after recording the reason above.&#10;&#10;| Module | Responsibility / Owned Types | Public API | Allowed Dependencies | Forbidden Dependencies |&#10;|--------|------------------------------|------------|----------------------|------------------------|&#10;| [Package/file] | [Responsibility and owned types] | [Exported names or Contract reference] | [Permitted imports] | [Forbidden imports] |&#10;&#10;**Integration Owners**: [External system -&gt; owning module and translation location, or None; reason]&#10;**Construction Policy**: [Owner/location for wiring or deliberate local construction]&#10;**Boundary Check**: [Concrete project-local command shared by local checks, pre-commit and CI]&#10;&#10;## Deployment&#10;&#10;| Component | Infrastructure | Instances | Scaling | Backup / Recovery |&#10;|-----------|----------------|-----------|---------|-------------------|&#10;| [Name] | [Cloud/service/runtime] | [Count] | [Trigger or limit] | [Backup/failover path] |&#10;&#10;&lt;!-- Prefer a visual block sourced from docs/helix/02-design/architecture-model.toml (umf.visual 1.5.0 flow/architecture, rendered via renderArchitectureSvg / renderArchitectureHtml) or a Mermaid block with `%% id:` when no model exists. --&gt;&#10;&#10;```visual id=system-architecture&#10;source: architecture-model.toml#deployment&#10;kind: flow&#10;form: architecture&#10;question: How do the system&#x27;s tiers, boundaries, invariants, and flows fit together?&#10;```&#10;&#10;```mermaid&#10;%% id: deployment-topology&#10;graph TB&#10;    %% Fallback when no architecture-model.toml / umf.visual renderer is configured&#10;```&#10;&#10;## Data Flow&#10;&#10;```mermaid&#10;sequenceDiagram&#10;    %% Add sequence for the most important user journey or operational flow&#10;```&#10;&#10;## Quality Attributes&#10;&#10;| Attribute | Target | Strategy | Verification |&#10;|-----------|--------|----------|--------------|&#10;| Availability | [Target] | [How architecture supports it] | [How checked] |&#10;| Performance | [Target] | [How architecture supports it] | [How checked] |&#10;| Security | [Target] | [Controls/boundaries] | [How checked] |&#10;| Disaster Recovery | RTO: [target] / RPO: [target] | [Backup/failover strategy] | [How checked] |&#10;&#10;## Decisions and Tradeoffs&#10;&#10;| Decision | Status | Rationale | Follow-up |&#10;|----------|--------|-----------|-----------|&#10;| [ADR-NNN or inline decision] | [Accepted/Proposed] | [Why this shape wins] | [ADR, spike, or none] |&#10;&#10;## Architecture Walkthrough (when useful)&#10;&#10;[Explain one critical end-to-end scenario here, or link an adjacent walkthrough.&#10;State the question, audience, and current/proposed state. Include an annotated&#10;sequence with labeled interactions and a legend. Trace the user action through&#10;entrypoint, components, data/state changes, integrations, failure handling, and&#10;proving tests. For each step name source paths or contracts and what a reader&#10;can verify. State verification limits and update triggers. Keep system decisions&#10;in Architecture and feature behavior in Solution Design.]&#10;&#10;### Presentation view (optional)&#10;&#10;[When requested, generate static SVG (`renderArchitectureSvg`) and interactive&#10;HTML (`renderArchitectureHtml`, `standalone` explorer or `inline` multi-view&#10;widget) from `umf.visual` 1.5.0 `flow/architecture` JSON emitted by&#10;`docs/helix/02-design/architecture-model.toml` (`workflows/references/architecture-model.md`,&#10;`workflows/references/visuals.md`), and apply `workflows/references/diagram-design.md`.&#10;Link the model, `.visual.json` source, SVG, and interactive HTML; record audience,&#10;takeaway, deliberate omissions, rebuild command, and full-size/preview review&#10;evidence. Keep implementation paths in adjacent prose and preserve architectural&#10;meaning.]</code></pre></details></td></tr>
</tbody>
</table>
