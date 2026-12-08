# Concern: Security (OWASP)

## Category
security

## Areas
all

## Boundary

Owns **hardening posture** (OWASP Top 10) and **audit-logging policy** (authz denial, login failure, privilege escalation). Composable across all areas; no slot.

Family ownership (auth / `authorization-model` / `multi-tenancy` / `security-owasp`, plus admin-console and unity-catalog): [README-auth-family.md](../README-auth-family.md). `authorization-model` owns per-handler Broken Access Control checks, `multi-tenancy` owns tenant predicates, and `o11y-otel` owns instrumentation mechanics (this concern defines redaction/audit policy only).

## Components

- OWASP Top 10 (current edition) + per-stack dependency audit (below)
- Env/secret-manager secrets, HTTPS/TLS, boundary validation (API, parsers, CLI)

## Constraints

- No secrets, credentials, API keys, or tokens in VCS or config files.
- Validate/sanitize external boundary inputs; prevent injection and CSRF.
- Authn/authz per protected endpoint (`authorization-model`); pre-release dep audit; production HTTPS/TLS.
- Parameterized queries / prepared statements only (no SQL interpolation).
- Suppress stack traces, internal paths, and SQL errors in responses; redact secrets in audit logs.

## Per-Stack Dependency Audit Commands

| Stack | Audit command |
|-------|---------------|
| Rust | `cargo deny check advisories` |
| Go | `govulncheck ./...` |
| TypeScript/Bun | `bun audit` |
| Python | `pip-audit` or `uv run pip-audit` |
| Scala | `sbt dependencyCheck` (OWASP plugin) |

## When to use

Projects with network services, auth, or data storage (cross-cutting across all activities). Exclude only offline tools with no network, auth, or untrusted input/storage.

## Artifact Impact

- `TD`: secrets, TLS, boundary validation, dependency audit
- `TEST_PLAN`: endpoint authz, parameterized queries, input validation

## ADR References

No ADR needed to select (`concerns.md` records it); write an ADR only for deviations.
