# Concern: Testing

## Category
quality-attribute

## Areas
all

## Boundary

Universal, composable (no slot). Owns multi-layer test strategy, data generation, and AC traceability; compose with stack concerns (`typescript-bun`, `rust-cargo`, etc.), `verification`, `formal-methods`, and `code-shape-ceilings`.

## Components

- **Philosophy & traceability**: find bugs vs. governing intent (not prove code works); map every AC to behavior-named tests
- **Strategy & boundaries**: multi-layer coverage, stubs > mocks, seeded fakers > fixtures; property, fuzz, chaos, perf ratchets (`workflows/ratchets.md`)

## Constraints

- **Always pass; no hidden regressions**: never commit failing tests (leave uncommitted, report blocker). Never `.skip`/`@Ignore`/`@Disabled` or delete tests to hide regressions. Fix flaky non-determinism (races, time, shared state); never retry-loop.
- **Governing intent & behavior**: on failure, code or test may be wrong; never keep obsolete mechanisms for tests. Revise internal-coupled tests, retire redundant ones while coverage holds, and remove tests for authorized retired behavior (updating mapped Story Test Plan rows). Test behavior over internals; judge assertions by bug-finding power (count/failure history alone proves nothing).
- **AC traceability**: ≥1 test per story/feature AC (untested ACs → alignment gap register). Name tests as behavior specs (`"creates an invoice when all line items are valid"`, not `"test_create_invoice_3"`).
- **Stubs & real deps > mocks**: prefer stubs over call-order mocks. Use real DBs (testcontainers/Docker Compose), local HTTP servers, temp dirs. Mock only true boundaries (3rd-party APIs, payments, email, external auth); never mock the unit under test.
- **Seeded fakers & factories > fixtures**: generate data with fakers (`@faker-js/faker`, `fake`, `proptest`, `quickcheck`) instead of static JSON fixtures to catch hardcoded IDs, ordering, length, locale bugs. Seed deterministically per test and print seed on failure; use factories (`createTestInvoice({ status: "draft" })`) over raw constructors.
- **Layers (no duplication)**: **Unit** (pure/value/schema/rules, no I/O); **Integration** (service + real DB/router/queue); **E2E** (critical journeys only); **Contract** (producer/consumer API schema).
- **Boundary & ratchets**: **Property-based** (`proptest`, `fast-check`, `hypothesis`, `quickcheck`) for invariants; **Fuzz** parsers/validators/serializers; **Chaos** (partitions, disk full, OOM, slowness, clock skew) in integration/E2E; **Perf ratchets** commit floors (latency, throughput, memory, bundle, duration) to VCS (`workflows/ratchets.md`).

## Drift Signals

- `test.skip`/`.skip()`/`@Ignore`/`@Disabled` without linked issue → remove or fix
- DB mocks in integration → real DB; call-order mocks → stubs + behavior assertions
- Static JSON fixtures → faker factories; `test1`/`it works` names → behavior specs
- Tautologies (`expect(true).toBe(true)`), commented-out tests, flake retries, or untested features → fix/block

## When to use

Every project with executable code (compose with stack concerns). Skip only for pure prose/doc repos with no executable code or scripts.

## Artifact Impact

Apply in existing artifacts or acceptance record (no new doc required):
- TEST_PLAN: AC-class to primary-layer allocation, framework choice with cost, data strategy

## ADR References
