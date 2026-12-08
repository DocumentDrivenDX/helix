# Concern: Databricks Apps (data/AI app runtime)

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
- **`security-owasp` / `auth` / `authorization-model`**: hardening, audit, app RBAC ([README-auth-family.md](../README-auth-family.md)); this supplies platform identity.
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
