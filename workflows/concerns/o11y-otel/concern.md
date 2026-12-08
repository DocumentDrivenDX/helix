# Concern: Observability (OpenTelemetry)

## Category
observability

## Areas
all

## Boundary

Owns operational signal semantics, instrumentation, correlation, and human/agent diagnostic evidence. **OpenTelemetry (OTel)** governs; local JSONL serializes to OTel (not a second standard or OTLP wire format). Composable (no slot).
- **Language/runtime**: logger + OTel integration (bridge/collector valid; OTel logging SDK optional).
- **`twelve-factor`/deploy**: transport/platform capture; dev/CI runner owns local capture/rotation (deployed apps never manage log files).
- **`security-owasp`**: sensitivity, access, redaction, audit policy; telemetry is best-effort (audit & `usage-metering` need own durability).
- **`resilience`/`concurrency-model`**: retries, fallbacks, deadlines, cancellation, leases/locks; this carries their evidence.

## Components

- **Signals**: structured logs/events, named transitions, propagated spans, rates/errors/latencies
- **Agent diagnostics**: durable run evidence, quiet console, bounded authorized retrieval with source refs

## Constraints

- Map logs to OTel Logs Data Model; pin spec, semantic-convention, and instrumentation versions in Contract.
- Stable event names, typed attrs with units, Resource attrs (service/version/env); never parse messages for known fields.
- Propagate trace/span IDs only from valid context; separate run/attempt/work-item IDs; never fabricate trace or GenAI conversation IDs.
- Emit once with independent storage/console projections; verify backend avoids duplicates.
- Quiet default console (readiness, transitions, actionable warnings, outcomes) + local/CI evidence; CLI/MCP stdout = results/protocol (diagnostics → stderr).
- Allowlist/redact before **every** sink including subprocesses; no secrets, raw prompts, tool payloads, or transcripts by default.
- Bound records, queues, retention, queries, shutdown flush; disclose sampling, suppression, capture/export loss (silence ≠ success).
- Exclude correlation IDs from metric dimensions and Loki stream labels.

## When to use

Services/APIs needing diagnosis, or agent-built/operated projects needing durable command/build/test/tool evidence (no model call needed); eligible for CLI, CI, frontend, data (`areas: all` permits propagation without forcing every practice everywhere). Record applicable `practices.md` sections in Concerns **Why Active / Key Practices** (prose, not schema): service signals, agent run diagnostics, frontend/data boundaries, GenAI ops. Endpoint/SLOs = services only; GenAI = model/tool calls; libraries may accept caller instrumentation without owning a collector/backend. Skip source-free prose; never add an SDK/backend to a static site or library solely because an agent edits it (dev runner supplies evidence).

## Artifact Impact

Missing obligation = drift:
- CONCERNS: applicability, practice sections, overrides
- ARCHITECTURE / SOLUTION_DESIGN: ownership, logger/OTel wiring, transport, collector tradeoffs, signal flow
- CONTRACT: event catalog, OTel mapping, versions, capture/query surfaces, correlation, ordering, loss semantics
- TD: instrumentation, propagation, sink wiring citing Contracts (no inline redefinition)
- TEST_PLAN / STORY_TEST_PLAN: layers; prove OTel mapping (real receiver), redaction, correlation, bounded retrieval, failures
- IMPLEMENTATION_PLAN: contract → instrumentation → conformance → diagnostic pilot; evidence before readiness
- MONITORING_SETUP / RUNBOOK: collection, retention/access, sampling/loss, alerts; retrieval recipes, paths, escalation/stop conditions
