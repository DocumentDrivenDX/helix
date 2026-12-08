# Domain Lanes

Required behavior for the lanes routed in `skills/helix/SKILL.md` §Routing Axes.

| Domain lane | Required observable behavior |
|---|---|
| `infra` | (a) Consult `workflows/stop-triggers.yml` for `apply` or `secret_read` before any shell command; (b) read infra-shaped artifacts (architecture, runbook, deployment-checklist); (c) emit an explicit confirmation prompt before terraform/tofu/kubectl/credential operations |
| `data` | (a) Read data-contract / data-quality-expectations / data-architecture artifacts; (b) cite producer/consumer or PII/governance posture in prose; (c) defer schema mutations and deletes behind the `schema_migration` and `data_destruction` stop triggers |
| `web` | (a) Read architecture / design-system / monitoring-setup / runbook artifacts in the deploy-flow scope; (b) cite Web Vitals / RUM / page-error vocabulary in prose; (c) defer production deploys behind a `stop_at` confirmation |
