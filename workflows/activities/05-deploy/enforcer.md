# Deploy Activity Enforcer

Deploy the authorized release. Use the deploy activity catalog under `workflows/activities/05-deploy/`. Do not invent a smaller deploy contract than the four outputs below.

## Deploy Artifacts

Deploy artifacts are project-specific, but HELIX treats four deploy outputs as
the live contract under `docs/helix/05-deploy/`:

- `deployment-checklist` for rollout readiness and technical go/no-go checks
- `monitoring-setup` for dashboards, alerts, and health checks
- `runbook` for rollback, recovery, and operator response procedures
- `release-notes` for shipped changes, operator actions, and known caveats

Keep these artifacts aligned with the canonical deploy-activity outputs rather
than collapsing them back into a smaller, as-needed set.
