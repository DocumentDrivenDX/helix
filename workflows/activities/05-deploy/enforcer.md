# Deploy Activity Enforcer

Deploy the authorized release. Apply the Quality Gates in
`workflows/activities/05-deploy/README.md` and use the deploy artifact catalog.

## Deploy Artifacts

Deploy artifacts are project-specific, but HELIX treats four deploy outputs as
the live contract under `docs/helix/05-deploy/`:

- `deployment-checklist` for rollout readiness and technical go/no-go checks
- `monitoring-setup` for dashboards, alerts, and health checks
- `runbook` for rollback, recovery, and operator response procedures
- `release-notes` for shipped changes, operator actions, and known caveats

Keep these artifacts aligned with the canonical deploy-activity outputs rather
than collapsing them back into a smaller, as-needed set.
