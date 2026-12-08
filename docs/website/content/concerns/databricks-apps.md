---
title: "Databricks Apps (data/AI app runtime)"
slug: databricks-apps
generated: true
aliases:
  - /reference/glossary/concerns/databricks-apps
---

**Category:** App-Runtime · **Areas:** ui, api, infra

## Description

## Category
app-runtime

## Areas
ui, api, infra

## Slot
deploy-target

## Platform

**Platform-specific (Databricks).** Managed data/AI app hosting (sibling of `databricks-genie`, `docs/install/databricks-genie.md`). Facts as of 2026-10-01; re-verify before depending on them.

## Boundary

Owns managed hosting, `app.yaml`, SP/OBO identity, resource bindings, platform build/deps, deploy/dev, and one-origin conventions (`/api/*`, `/api/health`, static SPA + index fallback; FastAPI/uvicorn ref).

- **`frontend-framework` / `databricks-appkit-ui`**: UI/styling/build; this owns runtime, root build hook, identity.
- **`language-runtime` (`python-uv`) / `api-style`**: `pyproject.toml`/`uv.lock`/tooling & API contract; this owns platform dep resolution & start contract.
- **Generic `deploy-target` / `unity-catalog`**: no parallel hosting; UC owns data grants, this owns app identity grants.
- **`security-owasp` / `auth` / `authorization-model`**: hardening, audit, app RBAC ([README-auth-family.md](../readme-auth-family/)); this supplies platform identity.
- **`o11y-otel` / `mcp-server`**: instrumentation & MCP protocol; this owns telemetry sinks (stdout/stderr, OTLP, UC `otel_*`) and MCP hosting (Streamable HTTP `/mcp`; `mcp-` prefix for AI Playground).

## Components

- **Runtime & limits**: Ubuntu 22.04 unprivileged (no apt/yum); Py 3.11 (pip) or `requires-python` (uv), Node 22, `uv`; billed Running only. `compute_size`: Medium 2vCPU/6GB (default), Large 4/12, XLarge 12/48; horizontal scale 1–5 (GA 2026-09-29; `__Host-databricks-app-router`/`X-Routing-Key`; no preinstalled Python libs). Limits: 100 apps/workspace, 10 MB/file, immutable name & `https://<app>-<workspace-id>.<region>.databricksapps.com`.
- **`app.yaml`, env & build**: `command` (array) + `env` (`value | valueFrom` for attached SQL warehouse, serving, secret, UC volume/table, Genie, job, experiment, Lakebase). Env: `DATABRICKS_*`, `UVICORN_*`, `OTEL_*`, `PG*`; headers: `X-Forwarded-*`, `x-forwarded-access-token`. Root `package.json` runs `pnpm install --frozen-lockfile` (if `pnpm-lock.yaml`) or `npm install` → Python install → `npm run build` → `command`. Deploy via `databricks sync`+`apps deploy`, Git, or bundles (`resources.apps.<key>`); `run-local` omits `x-forwarded-access-token`. Egress: PyPI, npm, `*.databricksapps.com`, `*.amazonaws.com`. AppKit (`@databricks/appkit` Node server) has no HELIX concern (ADR required).

## Constraints

- **Process & one origin**: bind `0.0.0.0:$DATABRICKS_APP_PORT` (`UVICORN_*`); array `command` (no shell; only `$DATABRICKS_APP_PORT` expands); SIGTERM ≤15 s; light startup; cleartext HTTP behind TLS proxy; stdout/stderr (+ UC telemetry GA 2026-09-18 if scaled). Serve `/api/*` + `/api/health`, static SPA + `index.html` fallback, unknown `/api/*` → JSON 404 (ref shape: `nodejs-fastapi-hello-world-app`, Vite `outDir: ../backend/static` — shape only; dated pins, unreachable catch-all).
- **uv only — no `requirements.txt`**: **`requirements.txt` overrides `pyproject.toml`** (forces pip + Py 3.11 + preinstalled libs). Ship `pyproject.toml` + `uv.lock`, zero `requirements.txt`, declare all runtime libs incl. web server. Root `package.json` owns frontend build deps (or installs frontend `package.json` in `build`); sync `pnpm-lock.yaml`.
- **Identity & resources**: **OBO** (`x-forwarded-access-token`, workspace-scoped, UC filters/masks, `user_api_scopes`: `sql`/`files`/`genie`/`postgres`, capped by `allowedAppsUserApiScopes`) for user-session calls; **SP** (`Config()`) only for shared config/bulk work. Minimal scopes, never log/store tokens, audit (`auth`); Lakebase OBO needs `postgres` scope + per-user role. Bind existing resources only; secrets via `valueFrom` only; never switch Lakebase `database` → `postgres`.
- **Bundle targets (`twelve-factor` exception), state & CI**: `databricks.yml` `targets:` holds non-secret ops handles (`${var.*}` → `valueFrom`); `app.yaml` is target-independent; zero creds in `databricks.yml`; one typed config object (`language-runtime`). Durable state in Lakebase/UC tables/volumes (never memory/disk; user-keyed caches). CI (`DATABRICKS_AUTH_TYPE: github-oidc`): `bundle validate` → `deploy` → `run <app_key>` → poll `RUNNING`. Workspace per env; `CAN_USE` vs restricted `CAN_MANAGE`.
- **Open spikes** (`tech-spike`, `workflows/references/concern-resolution.md`): `devDependencies` (`vite` vs docs); proxy limits (timeout/body/SSE/WS/idle); `["uv","run",...]` + `$DATABRICKS_APP_PORT`; `run-local --prepare-environment` (`requirements.txt`/legacy only); OBO scopes (`genie` vs `dashboards.genie`); health probes; H2C vs HTTP/1.1.

## Drift Signals (anti-patterns to reject in review)

- Self-hosted infra; heavy request-handler processing; local log files; in-app TLS; ignored SIGTERM
- Hard-coded port, shell `command`, or unexpanded `$VARS`; routes outside `/api/*` or 404 returning `index.html`
- `requirements.txt` beside `pyproject.toml`, or pip-preinstalled deps
- Durable state in memory/disk or assumed affinity; SP where OBO needed; logged tokens; broad `user_api_scopes`
- Secret in `value:`; app creating resources; bypassing Unity Catalog (`unity-catalog`)
- `bundle deploy` without `bundle run` + `RUNNING`; shared dev/prod workspace; OBO tested only via `run-local`

## When to use

Interactive data/AI apps hosted natively on Databricks for Databricks-account users. Fills `deploy-target`; compose with `frontend-framework` (`react-vite`), `python-uv`, `unity-catalog`, `databricks-appkit-ui`, `databricks-declarative-pipelines`. `areas: ui, api, infra`. Skip for apps hosted off Databricks or without a Databricks account/lakehouse.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: process contract, one-origin `/api/*` + SPA, uv deps, `app.yaml` + `valueFrom`, stateless instances, per-path auth (SP vs OBO), durable store (UC vs Lakebase), CI bundle deploy
- IMPLEMENTATION_PLAN: `app.yaml` command/env, bundle resources + `user_api_scopes`, CI `bundle deploy` + `bundle run`, open spikes relied on
- TEST_PLAN: deployed-app OBO denial (negative control), restart survival, SIGTERM exit, `/api/health`

## Local Diagnostic Capture

Local capture rules are `o11y-otel`'s; the prohibition on app-owned log files applies to the deployed app.

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern **hosting, identity, and data wiring** for an interactive
data/AI app on the Databricks managed serverless runtime. They do not govern UI
component patterns (that is the `frontend-framework` filler) or the catalog/grant
model (`unity-catalog`) — see the boundary in `concern.md`.

## Requirements (Frame activity)

- Confirm the product is hosted **natively on Databricks** and its users belong to the Databricks account (SSO).
- Decide the **identity per data path**: on-behalf-of for any call inside a user's session that reads or writes user-scoped data (retrieval, tool calls reaching Databricks APIs), the app service principal only for shared configuration and bulk work with no user principal. This is design-defining; record it.
- Identify the **resources** the app needs (SQL warehouse, serving endpoint, job, secret, Unity Catalog volume or table, Genie space, Lakebase) and which groups own them; the app attaches them, it cannot create them.
- List the on-behalf-of **scopes** each feature needs; the minimal set becomes `user_api_scopes`.
- Name the target workspaces per environment (dev, staging, prod) and who holds `CAN_MANAGE`.
- Flag any requirement that depends on an open spike in `concern.md` (long requests, uploads, SSE/WebSocket, health probing) as a `tech-spike`, not an assumption.

## Design

- Design one origin: the backend serves every route under `/api/*`, `/api/health`, and the SPA build from a static directory with an `index.html` fallback.
- Design the backend as stateless across 1 to 5 instances: sessions, uploads, and job state in Lakebase or Unity Catalog; caches per instance and keyed per user.
- Design the **durable-state store** as Unity Catalog tables/volumes or **Lakebase** (managed Postgres), never the app's local disk or memory.
- Design data access to flow **through Unity Catalog** (SQL warehouse, governed tables, volumes) under the chosen identity's grants; route heavy work to SQL warehouses, Jobs, or Model Serving.
- Declare per-environment non-secret values in the committed `databricks.yml`: `targets.<t>.workspace.host`, and warehouse/catalog/schema as target `variables` that feed resource bindings (read via `valueFrom`); literal `value:` only for non-resource, non-secret handles such as catalog/schema names. This is the documented exception to `twelve-factor`'s no-committed-ops-handles rule. Secrets stay `valueFrom`.
- Design `app.yaml`: an array `command` and an `env` list whose resource and secret values all come from `valueFrom`.
- Design the deploy as a bundle (`resources.apps.<key>` with `resources`, `user_api_scopes`, `compute_size`, `permissions`) run from CI.
- Choose a compute size from the measured load, not by default; Medium is the platform default.

## Implementation

- Ship `pyproject.toml` + `uv.lock` and no `requirements.txt` in the app directory; declare every runtime library, including the web server (toolchain rules are `python-uv`'s).
- Start the server with an array `command` that binds `0.0.0.0:$DATABRICKS_APP_PORT` (e.g. `["uvicorn", "backend.main:app"]`, which the `UVICORN_*` shims bind correctly); no literal port.
- Put a root `package.json` whose install covers the frontend's build dependencies and whose `build` script writes the SPA into the backend's static directory; keep `pnpm-lock.yaml` in sync when using pnpm.
- Read the on-behalf-of token from `x-forwarded-access-token` per request and pass it to the SQL connector or SDK client; never log, print, or persist it.
- Use the SDK `Config()` (which reads `DATABRICKS_CLIENT_ID` / `DATABRICKS_CLIENT_SECRET`) for service-principal calls.
- Write a structured audit record for each action taken on behalf of a user (who, what, which resource), without the token (policy per `auth`).
- Return errors through a global handler with no stack traces to clients.
- Handle SIGTERM: stop accepting work and exit within 15 s; keep startup light; defer slow work.
- Log to stdout/stderr only; enable telemetry to Unity Catalog for any app scaled past one instance.
- Persist durable state to Unity Catalog tables/volumes or Lakebase; mint a fresh Lakebase credential for each new pooled connection.
- In CI, authenticate with workload identity (GitHub OIDC is the documented path) and run `bundle validate`, `bundle deploy`, `bundle run <app_key>`, then poll for `RUNNING`.

## Testing / Verification

- Verify the app **runs on the Databricks serverless runtime** (deployed app URL reachable, `/api/health` answers), not a self-hosted stand-in, observed rather than assumed.
- Verify the on-behalf-of path on the **deployed** app: a user **without** the Unity Catalog grant is **denied** (negative control) and a granted user succeeds; `run-local` does not inject the token, so it cannot prove this.
- Verify durable state **survives a restart and a redeploy** (it is in Unity Catalog or Lakebase, not memory).
- Verify deep links: a non-API path returns the SPA, and an unknown `/api/*` path returns a JSON 404.
- Verify the CI deploy ran `bundle run` and the app reached `RUNNING` on the new code.
- Use `databricks apps run-local` for header-driven paths only; it injects the forwarded identity headers and runs the command locally.

## Quality Gates

- The app is **hosted on the Databricks Apps managed serverless runtime** (no parallel self-hosted infra); the deployed URL and `/api/health` respond.
- No `requirements.txt` in the app directory; `uv.lock` is committed and current.
- `app.yaml` uses array syntax, no literal port, and no secret in `value:`.
- **Data access flows through Unity Catalog** under a deliberate identity; for per-user governance, a user without the grant is **denied** on the deployed app (negative control).
- No token appears in logs, and `user_api_scopes` lists only scopes a feature uses.
- Durable state lives in **Unity Catalog tables/volumes or Lakebase** and survives a restart.
- The app **binds to existing** resources with **least-privilege** permissions; it creates no resources and embeds no credentials.
- CI deploys run `bundle run` after `bundle deploy` and wait for `RUNNING`.
- No source file exceeds 10 MB.
- Code shape is gated by `code-shape-ceilings` (complexity, function, and file-size ceilings; editing-time and pre-commit hooks), which this concern does not restate.

## Local Agent Diagnostics

Compose with `o11y-otel` for local capture, schema, correlation, and
deduplication. Unique here: the deployed app keeps the platform stdout/stderr or
managed telemetry route and does not rotate local log files.
