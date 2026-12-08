# Concern: Kubernetes + kind

## Category
infrastructure

## Areas
infra

## Boundary

Runtime hosting deployables chosen by `deployment-topology` (monolith or microservices). Owns cluster, Helm chart, image-build, and local-`kind` mechanics — not deployable count/seams (`deployment-topology`), process contracts (`twelve-factor`), or telemetry (`o11y-otel`). `k8s-kind` is the dev-workflow cluster; `e2e-kind` owns the ephemeral test cluster.

## Components

- **Cluster & packaging**: `kind` (Kubernetes in Docker; NOT docker-compose); Helm charts (`values.yaml`, `values-dev.yaml`, `values-prod.yaml`)
- **Images & dev loop**: multi-stage Docker builds (git SHA or semver tags); `kind create cluster` + `helm install` + port-forward

## Constraints

- Use `kind` for local dev, not docker-compose
- Package services as Helm charts (`values-dev.yaml` for local `kind`; `values-prod.yaml` for prod)
- Reproducible image builds with deterministic tags; no `latest` in prod
- Secrets via Kubernetes Secrets or external secret manager — never in values files

## When to use

Services deploying to Kubernetes in prod; local `kind` catches config/networking issues pre-deploy. Prefer over docker-compose when needing service discovery, ingress, or multi-container orchestration.

## Artifact Impact

- IMPLEMENTATION_PLAN: Helm charts + env values files, image-build/tag, `kind create` + `helm install` + port-forward workflow
