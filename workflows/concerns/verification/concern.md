# Concern: Verification

## Category
quality-attribute

## Areas
all

## Boundary

The **evidence gate**, not a second test strategy.
- **`testing`**: test strategy/discipline (layers, stubs over mocks, fakers over fixtures, always-pass/trace-to-AC).
- **`e2e-framework`** (slot, default `e2e-playwright`): E2E tooling (runner, config, video/trace, run-core-flow gate).
- **`verification`**: requires observed evidence for the scoped outcome at `testing`'s chosen layer — changed runtime boundaries need real-path proof; internal changes may be satisfied by existing unit/regression tests. Adds no extra layer or tool mandate.

## Components

- **Adversarial re-review** against ACs and integration risks (never confirmatory "LGTM").
- **Runtime-boundary exercise** for changed flows/integrations (unchanged boundaries need no new campaign).
- **Requirement-linked results**: existing AC/test mappings link to observed run reports (supplemental notes for proof gaps only).
- **Verify-don't-trust**: never assert an unobserved result.

## Constraints

- **Observed evidence before done**: record `practices.md` evidence (command + exit status, target URL/env, tested revision, affected flows and material failure branches) linked from existing reports/acceptance records. Citing a test ≠ observing it pass. Catches locally-correct/globally-wrong defects without forcing every layer per AC or new matrices for mechanical changes.
- **Downstream consumer proof**: changes affecting a named consumer in another repo require observed evidence that the consumer pulled the change and ran the integration — local gate-green is insufficient.
- **Verify, don't trust** (extends `testing`'s always-pass and the **measure reference**'s M4 rule to completion claims): every "complete", "200 OK", "tests pass", or coverage claim requires a watched run. Treat self-reported/autonomous "done" as a hypothesis (passes can die mid-run).
- **Adversarial re-review**: hunt unhandled errors, untouched seams, and skirted ACs against governing ACs and integration risks — not author intent.
- **Recorded exceptions only**: internal refinements covered by unit/regression checks need no exception. For an infeasible boundary exercise, record reason + substitute proof in the existing acceptance record:
  - *Library / docs-only / non-buildable*: existing-layer evidence (tests green with command + exit status, or docs build/link-check); no full-stack E2E.
  - *Infeasible full-stack E2E* (unemulatable external service/hardware): specific reason + strongest observable proof (boundary-stub integration, recorded manual run); unrecorded "E2E is hard" is rejected.
  - Exceptions relax *which* evidence is required, never verify-don't-trust.

## Drift Signals (anti-patterns to reject in review)

- Changed runtime boundary verified by unit tests only; integration passing only in isolation
- Status code, flow outcome, or metric reported with no observed run
- Confirmatory self-review checking author intent instead of ACs + integration risks
- "E2E infeasible" with no recorded reason
- Agent/network surface (MCP server, OAuth/SSO login, remote endpoint) declared done on unit tests without a real client completing handshake/login against the real address (connection, token exchange, certs, localhost-vs-real-host)
- Affected downstream integration declared done on local gate-green without consumer pull + run

## When to use

Every **buildable** product regardless of stack/domain; auto-selected at high autonomy (`workflows/references/concern-resolution.md`). Composes with `testing` and `e2e-framework`. Libraries, docs-only repos, and unemulatable dependencies apply recorded exceptions instead of full-stack E2E.

## Artifact Impact

Apply in existing artifacts/acceptance records (no new process doc):
- STORY_TEST_PLAN: AC/test mapping links to observed run results; Notes/Executable Proof link supplemental notes for proof gaps only (other requirement types use existing acceptance records)
- TEST_PLAN: layer allocation only
- IMPLEMENTATION_PLAN: scoped validation commands, run-result references, reviewed exceptions (no shared evidence file or duplicate mapping)

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation.
