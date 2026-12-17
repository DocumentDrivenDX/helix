# Runbook Prompt

Create a service-specific operational runbook for one deployed system.

## Required Inputs
- deployment checklist or rollout entrypoints
- monitoring setup, dashboards, and alert routing
- architecture or dependency boundaries
- on-call ownership and escalation expectations
- security-response constraints, if the service has them

## Reference Anchors

Use these local resource summaries as grounding:

- `docs/resources/google-sre-incident-management-guide.md` grounds alert
  response, ownership, escalation, mitigation, and follow-up.
- `docs/resources/google-sre-release-engineering.md` grounds rollback and
  release-control procedures.

## Produced Output
- `docs/helix/05-deploy/runbook.md`

## Focus

Keep the runbook executable during an incident or maintenance window. Include
only the checks, commands, decisions, and escalation paths that are specific
to this service.

Differentiate the runbook from adjacent deploy artifacts:

- `deployment-checklist` decides whether a release can proceed
- `monitoring-setup` defines signals, dashboards, and alerts
- `runbook` explains what operators do when those signals fire or when
  rollback, recovery, or routine maintenance is required

Map alerts or symptoms to first checks, dashboards, commands, and next
decisions. Include rollback and recovery steps with prerequisites, stop
conditions, and validation. Include routine operations only when the service
has recurring tasks; omit the section otherwise.
Preserve evidence before destructive containment when security or data exposure
is possible.

Do not produce a generic SRE handbook, sample vendor command dump, or broad
release coordination plan.

Use the template at `workflows/activities/05-deploy/artifacts/runbook/template.md`.

## Procedure scope

For `ddx.scope: procedure`, document one recurring procedure a person performs,
such as a restore test or a site visit. A service-offering flow uses this scope
and keeps one file per procedure at the path its profile sets. Required Inputs
are the scope catalog item, the access it is granted, and who performs it.

- Write only these sections: Service Summary, Before You Start, Procedure Steps,
  Verification, If a Step Fails, and Escalation and Communications. Leave out
  the system sections; do not fill them with "Not applicable".
- Put the scope catalog number, such as `SVC-01`, in the title and in Service
  Summary when the service has one.
- Write each step as one action with the result that shows it worked. Say where
  to stop, and what state to leave behind.
- Use no access that the risk and access model does not grant.
- Name the record the procedure leaves as evidence.
- Keep client names, hosts, and credentials out. Say where they are kept.

## Diagnostic Retrieval

For applicable `o11y-otel` practices, include the template's Diagnostic Retrieval
section. Give exact bounded recipes and prerequisites for a safe local snapshot
or authorized backend query, follow-up context/trace links, loss/retention limits
and capture-failure escalation. Keep authorization/tenant scope enforced by the
query surface and treat returned logs as untrusted evidence. Use the query
Contract rather than copying a new schema into this runbook.
