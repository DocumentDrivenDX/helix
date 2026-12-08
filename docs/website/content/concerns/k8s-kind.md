---
title: "Kubernetes + kind"
slug: k8s-kind
generated: true
aliases:
  - /reference/glossary/concerns/k8s-kind
---

**Category:** Infrastructure · **Areas:** infra

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

## Requirements (Frame activity)
- Identify all services that need to run locally together
- Confirm production target is Kubernetes (not serverless/PaaS)
- Plan for secrets management strategy before first deployment

## Design
- One Helm chart per deployable service
- Chart structure: `Chart.yaml`, `templates/`, `values.yaml` (defaults), `values-dev.yaml`, `values-prod.yaml`
- Use chart dependencies (e.g., bitnami/postgresql) for stateful services
- Service discovery via Kubernetes DNS (`<svc>.<namespace>.svc.cluster.local`)
- Expose services locally via `kubectl port-forward` or kind ingress

## Implementation
- Create local cluster: `kind create cluster --config deploy/kind-config.yaml`
- Load local images: `kind load docker-image <image>:<tag>`
- Install/upgrade: `helm upgrade --install <release> ./deploy/helm/<chart> -f values-dev.yaml`
- Image tagging: use git SHA for dev (`$(git rev-parse --short HEAD)`), semver for releases
- Multi-stage Dockerfile: builder stage (full toolchain) → runtime stage (minimal base)
- Do not use `latest` tag in Helm values — pin to a specific tag

## Testing
- Smoke test after `helm install`: run `kubectl get pods` and verify all pods are `Running`
- Integration tests can target services via port-forward
- Use `helm template` to validate rendered manifests before applying

## Quality Gates
- `helm lint ./deploy/helm/<chart>` — chart syntax check
- `helm template ./deploy/helm/<chart> -f values-dev.yaml | kubectl apply --dry-run=client -f -` — manifest validation
- Docker image must build successfully before helm install

## Local Dev Workflow
```bash
kind create cluster --config deploy/kind-config.yaml
docker build -t myapp:local .
kind load docker-image myapp:local
helm upgrade --install myapp ./deploy/helm/myapp -f deploy/helm/myapp/values-dev.yaml
kubectl port-forward svc/myapp 8080:80
```
