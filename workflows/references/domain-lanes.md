# Domain Lanes

Domain lanes shape internal context, artifact reads, vocabulary, and stop
rules. They are never public skill names. Skipping lane-required behavior is a
routing failure even when the workflow mode is correct.

| Domain lane | Triggers | Required observable behavior |
|---|---|---|
| `product` | HELIX artifact named; planning verb (frame, align, decompose, prioritize, propose, capture, review, decide, evolve, refresh) against a product/feature/requirements object; cross-flow query | (a) Read `.helix.yml` and bind the graph before editing; (b) read the target and governing artifacts relevant to the request; (c) record supported `ddx.links` when the artifact type calls for them |
| `infra` | IaC verb (terraform/tofu/kubectl, provision/destroy/rotate); set up CI; manage credentials | (a) Consult `workflows/stop-triggers.yml` for `apply` or `secret_read` before any shell command; (b) read infra-shaped artifacts (architecture, runbook, deployment-checklist); (c) emit an explicit confirmation prompt before terraform/tofu/kubectl/credential operations |
| `data` | Data-pipeline verb (backfill/ingest/migrate a table or schema, profile a source, write a data contract) | (a) Read data-contract / data-quality-expectations / data-architecture artifacts; (b) cite producer/consumer or PII/governance posture in prose; (c) defer schema mutations and deletes behind the `schema_migration` and `data_destruction` stop triggers |
| `web` | Web/frontend verb (deploy/ship to production, add monitoring for a user-facing flow, optimize page performance) | (a) Read architecture / design-system / monitoring-setup / runbook artifacts in the deploy-flow scope; (b) cite Web Vitals / RUM / page-error vocabulary in prose; (c) defer production deploys behind a `stop_at` confirmation |
