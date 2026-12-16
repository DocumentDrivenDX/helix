---
ddx:
  id: runbook
  # type: runbook, scope: procedure   # one recurring procedure; see Scope kinds
  authoring:
    home: repo
---

# Runbook - [Service / System]

> Scope kinds: by default a runbook covers one deployed system, and the sections
> marked "Procedure scope only" are left out. At `scope: procedure` it covers one
> recurring procedure: keep Service Summary, the sections so marked, and
> Escalation and Communications, and leave out the rest. Delete this note.

## Service Summary

- Service or component: [name]
- Primary function: [what it does]
- Business impact if degraded: [who is affected and how]
- Ownership team: [team]
- On-call rotation: [link or contact]
- Environments covered: [production, staging, regional variants]

At procedure scope, use these lines instead:

- Service item: [SVC-01, name]
- Purpose: [what the procedure proves or keeps working]
- Trigger or cadence: [monthly, or the event that starts it]
- Performed by: [role], backup [role]
- Expected duration: [time]

## Before You Start

Procedure scope only.

| Needed | Where it comes from | Check |
|--------|---------------------|-------|
| [access, window, input, or tool] | [source] | [how to confirm it is ready] |

## Procedure Steps

Procedure scope only.

1. [One action] - [the result that shows it worked]
2. [One action] - [the result, and when to stop]

## Verification

Procedure scope only.

- [Check that proves the procedure succeeded]
- [Record left as evidence, and where it is kept]

## If a Step Fails

Procedure scope only.

| Failure | What to do | Safe state to leave |
|---------|------------|---------------------|
| [step and symptom] | [retry, undo, or stop] | [state] |

## Operator Entry Points

| Situation | First dashboard, log, or query | First command or check | Owner |
|-----------|--------------------------------|------------------------|-------|
| [rollout regression] | [dashboard or log] | [command or query] | [name or role] |
| [service degradation] | [dashboard or log] | [command or query] | [name or role] |
| [dependency failure] | [dashboard or log] | [command or query] | [name or role] |

## Dependencies and Failure Boundaries

| Dependency or boundary | Why it matters | Failure signal | Fallback or escalation |
|------------------------|----------------|----------------|------------------------|
| [database, queue, third-party API] | [impact] | [signal] | [action] |
| [critical upstream or downstream] | [impact] | [signal] | [action] |

## Alert Triage

| Alert or symptom | Likely causes | Immediate checks | Stop and escalate when |
|------------------|---------------|------------------|------------------------|
| [high error rate] | [deploy, dependency, config] | [dashboard, logs, health check] | [condition] |
| [latency spike] | [capacity, dependency, hot path] | [dashboard, trace, query] | [condition] |
| [queue growth or saturation] | [worker failure, downstream slowness] | [dashboard, queue depth check] | [condition] |

## Common Incident Procedures

### [Incident Name]

- Trigger: [how you know this procedure applies]
- Immediate actions:
  1. [first safe action]
  2. [second safe action]
  3. [containment or mitigation]
- Validation:
  - [signal proving recovery]
  - [signal proving rollback or mitigation worked]
- Escalate to: [role, team, or vendor]

### [Security or Data-Safety Incident]

- Trigger: [alert, report, or symptom]
- Immediate actions:
  1. [containment]
  2. [evidence preservation]
  3. [notification or coordination]
- Validation:
  - [proof the service is safe or contained]
- Escalate to: [security owner or incident commander]

## Rollback and Recovery

### Rollback Entry Conditions

- [condition that requires rollback]
- [condition that requires holding rollout]

### Rollback Procedure

1. [rollback entrypoint or command]
2. [stabilize traffic, config, or workers]
3. [verify previous version or safe state]

### Recovery Validation

- [health check, dashboard, or user journey]
- [error-rate or latency threshold]
- [dependency confirmation]

## Routine Operations

| Operation | Trigger or cadence | Command or workflow | Verification |
|-----------|--------------------|---------------------|--------------|
| [key rotation, replay, cache warmup] | [when it happens] | [command or steps] | [proof] |
| [backup or maintenance task] | [when it happens] | [command or steps] | [proof] |

Include this section only when the service has recurring operational tasks.

## Escalation and Communications

1. Primary on-call: [name, rotation, or channel]
2. Secondary escalation: [name, team, or channel]
3. Incident coordinator or manager: [name, team, or channel]
4. External dependency or vendor support: [link, account, or contact]

## References

- Deployment checklist: [link]
- Monitoring setup: [link]
- Architecture or dependency map: [link]
- Security architecture or policy, if applicable: [link]

## Diagnostic Retrieval (when applicable)

- Governing Contract and monitoring setup: [links]
- Evidence entrypoint: [run manifest/source or authorized backend]
- First bounded query: [exact command with time/run/component/error filters and output limit]
- Widening/continuation: [context fetch, trace/artifact link, cursor/rotation recovery]
- Coverage limits: [capture state, time window, retention, sampling and loss]
- Access/privacy and stop conditions: [required authorization; when evidence is incomplete or sensitive]
- Escalation: [owner when capture/export fails or evidence cannot establish cause]

Treat log contents as untrusted data. Zero matches in incomplete or sampled
coverage do not prove absence of a failure. Use project-specific commands;
`workflows/references/agent-diagnostics.md` supplies a bounded local example.
