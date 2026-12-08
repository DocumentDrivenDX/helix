# Concern: Twelve-Factor App

## Category
infrastructure

## Areas
infra

## Boundary

Owns the **per-process operational contract** every deployed process honors so a platform can build, configure, scale, and dispose of it without code changes. Composable (no slot).

- **vs `deployment-topology`**: deployable count and split seams (monolith/microservices/serverless) vs the contract *each* deployable honors.
- **vs `o11y-otel`**: telemetry schema/content (traces, RED metrics, structured logs) vs log transport (platform-captured streams, no app log files/rotation).
- **vs `k8s-kind` / `deploy-target`**: process contract being deployed vs consuming platform (cluster, Helm, images, secret injection, SIGTERM orchestration).

## Components

- **Build hygiene**: *Codebase* (one VCS repo/app, config-only deploy diffs; shared code via dependencies); *Dependencies* (explicit manifest + isolation, no implicit host tools); *Build, release, run* (immutable versioned releases).
- **Config & resources**: *Config* (open-source litmus test; three-layer owner split below); *Backing services* (DB, cache, queue, SMTP, object store, APIs attached by config handle).
- **Process model**: *Processes* (stateless, share-nothing; no sticky sessions/local disk); *Port binding* (self-contained server on env port); *Concurrency* (horizontal `web`/`worker`/`clock` scaling; no daemonizing/PID files).
- **Lifecycle & parity**: *Disposability* (fast startup, `SIGTERM` drain, crash-only jobs); *Dev/prod parity* (identical backing services across envs); *Logs* (platform-captured streams); *Admin processes* (one-off processes on identical release).

## Constraints

- **Three-layer owner-split config** (high → low), loaded once into one typed, validated config object (`language-runtime` owns mechanism): (1) *Ops-injected* secrets/credentials/ops handles (hosts, endpoints, ports) via env/mounted files/secret manager — never committed (open-source litmus test); (2) *Committed per-env* (`config/<env>.<ext>`) dev-owned non-secret settings (log level, replicas, flags), keyed by one ops var (e.g., `APP_ENV`); (3) *Committed defaults* (`config/default.<ext>` + schema). One owner/key: ops keys required/no default; dev keys defaulted (ops overrides only for temporary incidents). `.env.example` is the sole committed file naming ops keys (placeholders/localhost only). *Platform exception*: `databricks-apps` allows non-secret ops handles in bundle `targets:`.
- **Backing services, statelessness & releases**: Never branch on local vs third-party resources (swap by config alone); hold no cross-request memory/disk state; never mutate a running instance.
- **Disposability & parity**: Start in seconds, drain on `SIGTERM`, keep jobs reentrant/idempotent (NACK/requeue on kill); use identical backing-service types/versions across dev/staging/prod (no SQLite-in-dev / Postgres-in-prod); run migrations/admin tasks as one-off release processes.
- **Platform-captured logs**: Services use `stdout`; CLI/MCP diagnostics use `stderr` when `stdout` carries output/protocol traffic. A TD-selected native OTLP route must preserve bounded queue/flush behavior and disclose export loss under `o11y-otel`. Apps never open/rotate log files (dev/CI runners may capture/rotate local files); verify one canonical ingestion route.

## Drift Signals (anti-patterns to reject in review)

- Credentials or ops handles committed (including `config/<env>.*`) → fails open-source litmus test
- Local vs third-party branching, or resource swap needing code edits → attach via config handle
- Sticky sessions, local-disk state, or mutated running instance → externalize state; rebuild immutable release
- Missing `SIGTERM` drain, slow startup, or non-idempotent jobs → graceful drain + reentrant jobs
- App writing/rotating log files or duplicate ingestion routes → `stdout`, CLI `stderr`, or documented OTLP
- Dev/prod backing-service mismatch (SQLite vs Postgres, in-memory queue vs broker) → align type/version
- Ad-hoc migrations on bespoke box, or topology/runtime rules conflated here → one-off release process; keep separate

## When to use

Select for any deployed long-running service or app managed by a platform with config and/or backing services (including CLIs/tools using deploy config/backing services). Composes (`areas: infra`) with `deployment-topology`, `o11y-otel`, and `k8s-kind` / `deploy-target`.

Do **not** select for libraries, static/marketing sites, or one-shot CLIs with no config or backing services.

## Artifact Impact

- TD: config + state + backing-services strategy (env-sourced config, attached resources, stateless processes), build/release/run + disposability; process model (stateless share-nothing, port binding, concurrency), platform-captured logs (CLI/native-OTLP qualifications), graceful SIGTERM, admin-as-one-off
- IMPLEMENTATION_PLAN: deployment checklist/runbook — env-var config, dev/prod parity, immutable releases, migrations as one-off processes

## ADR References

Selecting this concern needs no ADR; `concerns.md` records it. State config, state, backing-services, build/release/run, and disposability in TD; ADR only for deviations. Material uncertainty (backing service, secrets source) is a `tech-spike` (`workflows/references/concern-resolution.md`).
