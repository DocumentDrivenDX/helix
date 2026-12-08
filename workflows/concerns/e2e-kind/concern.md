# Concern: E2E Testing with Kind Clusters

## Category
testing

## Areas
api, infra

## Boundary

Owns ephemeral Kubernetes-in-Docker (`kind`) clusters for integration/E2E testing against a real multi-service stack. `e2e-kind` owns the ephemeral test cluster; `k8s-kind` owns the dev-workflow cluster. `testing` owns overall test strategy; `e2e-framework` owns browser harnesses.

## Components

- **Cluster runtime & config**: `kind` + `deploy/kind-config.yaml` (`kind.x-k8s.io/v1alpha4`, cluster `<project>-test`, `extraPortMappings` mapping NodePort `containerPort`s like `30000`/`30432` to `hostPort`s for localhost access without port-forwarding).
- **Infrastructure manifests**: K8s YAML or Helm charts for every runtime dependency (DBs, caches, brokers, auth).
- **Test data seeding**: deterministic, idempotent seed mechanism completing in <30s.
- **Test harness**: host-run via NodePorts (most common), in-cluster K8s Job via service DNS, or optional chaos tests (pod kills `kubectl delete pod --grace-period=0`, `NetworkPolicy` partitions, `kubectl rollout restart`, recovery without data loss).
- **Lifecycle script**: self-contained create → `docker build` + `kind load docker-image` → deploy → readiness wait → migrate → seed → test → teardown (supports `KEEP_CLUSTER=1` for debugging).

## Constraints

- **Real containers, zero mocks**: deploy every runtime dependency as a real container with real networking in an ephemeral cluster (created per run, destroyed after), identical locally and in CI.
- **Ordered startup + readiness gates**: deploy in strict order — (1) Namespace, (2) Databases (PostgreSQL/Redis/ClickHouse), (3) Brokers (Redpanda/Kafka), (4) Auth (Keycloak/mock OIDC), (5) Readiness probes/waits (`kubectl wait --for=condition=ready`, `pg_isready`, `/health`), (6) Migrations (K8s Job), (7) Seed data (K8s Job or host), (8) Application last.
- **Deterministic, realistic seeding**: non-empty and non-minimal (exercises pagination, search, filtering, edge cases), deterministic (fixed UUIDs/seeds, `ON CONFLICT DO NOTHING` idempotency), documented (known test user/credentials + data manifest), and <30s. Choose pattern by need: SQL script (`scripts/seed.sql`), app command (`bun run seed` / `cargo run --bin seed` for business logic), K8s Job (`k8s/seed-job.yaml` for in-cluster network), or harness fixtures (`tests/fixtures/*.json`).
- **CI parity & diagnostics**: CI (e.g., `helm/kind-action@v1`) builds and `kind load`s the app image, runs the same setup/test flow, captures pod logs (`kubectl logs --tail=100`) and artifacts on failure, and always deletes the cluster (`if: always()`).

## Drift Signals (anti-patterns to reject in review)

- Mocking DBs, brokers, or auth inside the `e2e-kind` suite instead of deploying them
- Persistent/shared test clusters or manual `kubectl port-forward` instead of ephemeral clusters + NodePort mappings
- Deploying app before readiness waits, migrations, and seeding complete
- Empty, minimal, non-deterministic, non-idempotent, or >30s seed scripts
- CI omitting cluster cleanup or pod-log capture on failure

## When to use

Projects deploying to Kubernetes that need integration/E2E tests matching production topology — multi-service stacks (DB + cache + broker), real identity providers, real-DB migration checks, or chaos/resilience tests requiring pod lifecycle control. Do **not** select for pure libraries, single-binary tools without K8s dependencies, or local dev clusters (`k8s-kind` owns dev workflow).

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TEST_PLAN: E2E against a real ephemeral kind cluster — all dependencies deployed, deterministic seed, self-contained lifecycle
