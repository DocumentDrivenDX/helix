# Concern: Model Gateway (model access)

## Category
infrastructure

## Areas
api, infra

## Boundary

Owns **model aliases, route/access ownership, and deploy-time callability proof** across any gateway or routing layer. Platform-neutral, composable (no slot); pairs with platform realizations (e.g., `databricks-ai-gateway`).

Excludes: permissions (`authorization-model`), billable meters (`usage-metering` — gateway budgets/limits are operational), app timeouts/retries/breakers (`resilience`), traces (`o11y-otel`), exposed tools (`mcp-server` — function tools sent *to* models are verified here), platform identity/credentials (e.g., `databricks-apps`).

## Components

- **Model alias**: product name for a need (`quick`/`balanced`/`deep`, `extract`/`draft`), bound externally — not a model or reasoning effort.
- **Gateway route**: backing model, fallback chain, and limits owned outside product releases.
- **Adapter**: single place calling the gateway on one API route.
- **Deploy gate**: deploy-time check proving every required alias is callable.

## Constraints

- **Name the need, not the model**: code/plug-ins declare aliases so model swaps need no release.
- **One route & access owner**: route creator issues caller keys/grants/scopes; out-of-band grants drift or get overwritten.
- **Real deploy gate**: every required alias is non-empty and called once with production route, credential, and features (tools, streaming, structured output). Failures block deploy, not a user's first prompt (**gotcha**: plain-prompt probes pass while tool calls fail).
- **Prove by calling & evals**: verify model/route capabilities by calling (not docs); alias rebinds pass dependent workflow evals.
- **Attribution & retries**: correlate calls to gateway logs via product-sent ID and attribute usage to a principal; never stack app retries atop gateway fallbacks without a budget.

## Drift Signals (anti-patterns to reject in review)

- Hardcoded model/route in code or plug-in manifest; manual or out-of-band caller grants
- Skipped/unresolved alias passing deploy; plain-prompt probe when production uses tools/streaming/structured output
- Alias rebound without dependent evals; calls unmatchable in gateway logs

## When to use

Products calling models via a gateway/routing layer; pair with platform realization, `o11y-otel`, and `usage-metering`. Exclude products making no model calls.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: alias set, route/access owner, adapter route & features, deploy-gate coverage
- TEST_PLAN: gate calling each alias with active features; evals gating alias rebinds
- deployment-checklist: required aliases present after settings resolve; access verified by real call

## ADR References

No ADR for selection (`concerns.md`); ADR only on deviation. Unverified route/model capability is a probe or `tech-spike`, not an assumption.
