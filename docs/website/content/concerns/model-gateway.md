---
title: "Model Gateway (model access)"
slug: model-gateway
generated: true
aliases:
  - /reference/glossary/concerns/model-gateway
---

**Category:** Infrastructure · **Areas:** api, infra

## Description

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

How a product calls models through a gateway without discovering its gaps in
production. Boundaries and composition: see `concern.md`.

## Requirements (Frame activity)

- Name the jobs the product needs models for, and which workflows depend on
  which. Each becomes an alias.
- State who may choose or change an alias (the user, a router, an operator).

## Design

- Define the alias set and the owner of the alias-to-route binding. Keep the
  binding out of product code.
- List the features each alias must support (tools, streaming, structured
  output) and the single route the adapter speaks.
- Design the deploy gate: one call per alias, with the features and credential
  in use.
- Decide how a model call is matched to the gateway's request log.

## Implementation

- Resolve aliases to routes from per-environment settings; fail the deploy when
  a required one is missing or empty.
- Surface the gateway's status in the failure a user or operator sees.
- Keep retry ownership in one layer.

## Testing

- The deploy gate runs in the deploy and fails it.
- Evals for each workflow run on any alias rebind.
- Identity-dependent paths are verified on a deployed system, not locally.

## Deploy

- Confirm the route owner applied routes and access before the app that depends
  on them.
- Verify by a real call, not by a merged change.
