---
title: "Twelve-Factor App"
slug: twelve-factor
generated: true
aliases:
  - /reference/glossary/concerns/twelve-factor
---

**Category:** Infrastructure · **Areas:** infra

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices make the **per-process operational contract** checkable in
review. They govern **how each deployed process is configured, holds state,
binds, scales, shuts down, and logs** — not how many deployables there are
(`deployment-topology`), not the structure of the telemetry it emits
(`o11y-otel`), and not the runtime that hosts it (`k8s-kind` / the
`deploy-target` filler). Each item is reviewer-checkable: a reviewer can point
at the codebase, the release artifact, or the runbook and confirm or reject it.

## Config and secrets in the environment

- Config that **varies between deploys** (credentials, resource handles,
  hostnames, third-party API keys) and is ops-owned MUST come from an
  injected, non-committed source (env vars, mounted secret files, or a secret
  manager), not from code or committed files. Prefer file or secret-manager
  delivery for secrets, since env vars leak via child processes, crash dumps,
  and `/proc`. Reviewer check: **grep the repo for credential/connection-string
  literals and for ops-owned handles in committed config files** — there MUST
  be none. Committed per-environment files are allowed for dev-owned,
  non-secret values only.
- The **open-source litmus test** MUST hold: the codebase could be made public
  right now without leaking any credential.
- Per-deploy ops-owned config MUST be independently injectable keys (env vars,
  mounted files, or a secret manager) — not a checked-in bundle of credentials
  or hostnames that grows combinatorially.
- Config MUST be layered by owner, high to low precedence: **ops-injected**
  (handles, credentials, secrets) over a **committed per-environment file**
  (dev-owned, non-secret, `config/<env>.<ext>`) over **committed defaults**
  (schema defaults plus `config/default.<ext>`). Each key has ONE owner; the
  schema marks ops keys required with no default. Reviewer check: no ops-owned
  key has a committed value, and no dev-owned default is duplicated in an
  ops-injected source.
- The process MUST read config **through one typed, validated config object**
  built at startup (failing fast on missing or invalid values), not by scattered
  direct env reads. The mechanism is per language — see the selected
  `language-runtime` concern (`python-uv`, `typescript-bun`, `rust-cargo`,
  `go-std`, `scala-sbt`).

## Backing services as attached resources

- Every networked dependency (database, cache, queue, SMTP, object store,
  external API) MUST be addressed only through a **config-supplied handle**.
- Code MUST NOT **branch on whether a resource is local or third-party**.
  Reviewer check: swapping a backing service (local DB → managed DB, local SMTP
  → email API) is a **config change with zero code change**.

## Build, release, run separation

- The artifact that runs MUST be an **immutable, uniquely-versioned release** =
  a build + that deploy's config. It MUST NOT be mutated at run time; any change
  is a **new release** with a new version.
- There MUST be **no editing of code or config on a running instance**.
- Dependencies MUST be **explicitly declared in a manifest and isolated**; the
  app MUST NOT rely on system-wide packages leaking in from the host.

## Stateless, share-nothing processes

- A process MUST hold **no sticky local state needed across requests** — no
  in-memory session store assumed to survive, no local-disk state relied on
  between requests, no assumption a follow-up request reaches the same process.
- Persistent and session state MUST live in a **stateful backing service**.
- The app MUST scale **horizontally across share-nothing processes** and MAY
  use distinct process types (web, worker, clock); it MUST NOT daemonize or
  manage PID files itself.

## Port binding

- The app MUST be **self-contained and export its service by binding to a
  port** it controls (ship its own server), with the port supplied by the
  environment — not by being injected into a host webserver container.

## Disposability: fast startup + graceful shutdown

- A process MUST reach ready in **a few seconds** (no multi-minute startup on
  the request path of scaling/deploy).
- A process MUST **handle SIGTERM gracefully**: stop accepting new work, drain
  in-flight work, then exit. Reviewer check: there is explicit SIGTERM/shutdown
  handling, not a hard kill mid-request.
- Worker jobs MUST be **reentrant / idempotent** and **returned to the queue**
  (NACK / auto-requeue) on interruption, so a **sudden death** (crash, kill)
  leaves no corruption or lost work.

## Logs as event streams

- Deployed services stream to **stdout by default** and MUST NOT manage their
  own log files/rotation. CLI/MCP diagnostics use stderr when stdout carries
  results/protocol. A supported platform-native OTLP route requires a recorded
  design decision in the TD and bounded queue/flush/loss policy under `o11y-otel`.
- The environment owns routing/retention. A local/CI runner may capture safe
  streams into files and own rotation; this does not authorize file loggers in
  deployed applications. Verify one canonical ingestion route without duplicate
  records. Record structure/content remain `o11y-otel`'s practices.

## Dev/prod parity

- Dev, staging, and prod MUST use the **same type and version of each backing
  service**. A lightweight local substitute that differs from production (e.g.
  SQLite locally vs Postgres in prod, an in-memory queue vs the real broker) is
  a parity gap and MUST be rejected.

## Admin processes as one-off processes

- Migrations, one-off scripts, and consoles MUST run as **one-off processes
  against an identical release** — same codebase, config, and dependency
  isolation as the long-running processes — not as ad-hoc commands on a
  hand-configured box.

## Stay in your lane (boundary with sibling concerns)

See `concern.md` for the canonical Boundary (vs `deployment-topology`,
`o11y-otel`, `k8s-kind` / the `deploy-target` filler). These practices are
the per-process operational contract — defer to the neighbor named there for
the deployable count and seams, the log/metric/trace schema, and the cluster
/ Helm / image-build mechanics.

## Artifact impact (what selecting this changes)

- **Deployment checklist / runbook** — records the **config/secret surface**
  (every config key the process reads), the **SIGTERM/graceful-shutdown
  behavior** and drain timeout, and **how logs are collected** through the selected platform route, including
  CLI/native-OTLP qualifications and any local/CI runner capture.
- **Technical design** — records the **process model** (process types and how
  each scales horizontally), the **config surface** (the full set of config keys, with owner and source),
  and the **state strategy** (what lives in backing services vs nothing in the
  process). It also states the **config + state + backing-services strategy**
  (config and secrets from the environment, services as attached resources
  addressed by config handles) and the immutable build/release/run and
  disposability (SIGTERM, reentrant-jobs) contract.

## Quality Gates

- **No secret/config literal in the codebase** — all per-deploy config and every
  credential come from ops-injected sources or dev-owned committed files by
  owner; the open-source litmus test holds; no committed file holds a credential
  or ops-owned handle.
- **Backing services swappable by config alone** — every networked dependency is
  an attached resource addressed by a config handle; no code branches on
  local-vs-third-party; a swap is a config change with zero code change.
- **Process holds no sticky local state needed across requests** — persistent
  and session state live in a backing service; no in-memory session store, no
  sticky sessions, no local-disk state assumed across requests; scaling is
  horizontal across share-nothing processes.
- **Releases are immutable and build/release/run is separated** — the running
  artifact is a versioned build + config that is never mutated at run time; no
  editing on a live instance; dependencies are declared and isolated.
- **Fast startup + graceful SIGTERM shutdown + crash-safe jobs** — process ready
  in seconds, SIGTERM drains in-flight work then exits, and worker jobs are
  reentrant/idempotent and requeued on interruption.
- **Logs use platform capture, not files the deployed app rotates** — default
  service stdout, protocol-safe CLI/MCP stderr or an approved supported native
  OTLP route. The environment (including a local/CI runner) owns capture/rotation;
  receiver evidence verifies bounded behavior and no duplicate ingestion.
- **Dev/prod parity on backing services** — dev, staging, and prod use the same
  type and version of each backing service; no lightweight local substitute that
  diverges from production.
- **Admin tasks run as one-off processes on an identical release** — migrations
  and scripts run in the same release as the app, not as ad-hoc commands on a
  bespoke box.
- **No lane bleed** — the contract is not conflated with the deployable count
  (`deployment-topology`), the telemetry structure (`o11y-otel`), or the runtime
  (`k8s-kind` / the `deploy-target` filler).
