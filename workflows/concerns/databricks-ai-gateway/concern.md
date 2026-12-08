# Concern: Databricks AI Gateway (model access on Databricks)

## Category
infrastructure

## Areas
api, infra

## Platform

**Databricks-specific.** Realizes `model-gateway` when a Databricks App calls models via workspace AI Gateway. Generic constraints (alias, owner, deploy gate, capability, eval-gated rebinds, attribution) stay in `model-gateway`.

## Boundary

Owns only Databricks AI Gateway mechanics below. Identity (service principal vs on-behalf-of) and setting delivery belong to `databricks-apps`; gateway access is a Unity Catalog grant under `unity-catalog`.

## Constraints

- **Per-target setting**: gateway service name is required and validated at deploy per `databricks-apps`
- **UC grant**: gateway service access is a Unity Catalog grant issued by the module that creates the service (`unity-catalog`)
- **Two-step first deploy**: the app's service principal exists only after first deploy — grant access after that deploy, then verify with a real call
- **Trace propagation**: send W3C `traceparent` on every model call so product and gateway spans join in the workspace trace table (span rules: `o11y-otel`)

## Drift Signals

- Gateway grant applied manually or from the product repo rather than the service-owning module
- First deploy declared complete before service principal access is granted and verified
- Model calls omitting `traceparent`, leaving gateway records unjoinable

## When to use

Products calling models through Databricks AI Gateway. Composable (no slot); pair with `model-gateway`, `databricks-apps`, and `unity-catalog`.

## Artifact Impact

- TD: grant mechanism per gateway service and first-deploy ordering
- deployment-checklist: grants verified by a real call after first deploy
