# Concern: Authentication & Accounts

## Category
quality-attribute

## Areas
api, data, ui

## Boundary

Owns the **authentication & account product surface** (signup, sign-in, principal-scoped actions) and **session-token semantics** (issuance, rotation, revocation). Composable (no slot); defers backend to `auth-provider` (default `auth-local-sessions`).

Family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`, `admin-console`, `unity-catalog`): [README-auth-family.md](../README-auth-family.md).

## Components

- **Onboarding**: signup bootstrapping account/tenant and first owner in one flow (not pre-seeded-only).
- **Session lifecycle**: login, logout, and server-side sessions (issuance, rotation, revocation).
- **Principal anchor**: authenticated principal keyed on by `authorization-model` (permissions) and `multi-tenancy` (tenant scope).
- **Swappable backend**: `auth-provider` interface isolating IdP choice from call sites.

## Constraints

- **Real surface, not a stub**: signup, login, logout, and sessions work end-to-end against the running system so new users (not only seeded accounts) can onboard; a seam-only interface fails.
- **Principal-keyed authz & isolation**: `auth` supplies the principal; server-side permissions belong to `authorization-model`, tenant scope to `multi-tenancy`.
- **Swappable backend; no hardcoded IdPs**: use `auth-provider` (`auth-local-sessions` local default). External IdPs (Auth0/OIDC, Clerk, …) are config-swapped slot fillers with zero call-site edits; record deferred integrations rather than faking "done".

## Drift Signals (anti-patterns to reject in review)

- Account/multi-tenant app missing signup, login, or sessions (silently single-tenant/open)
- UI-only role checks (hidden buttons) while server accepts the action; ad hoc per-query tenant scoping
- Seam-only `AuthProvider` lacking working signup/login; specific IdP (e.g., Auth0) leaked across call sites

## When to use

Account-based / multi-tenant products (users, accounts, tenants, orgs, sessions, roles, principal-scoped data/actions); auto-selected at high autonomy (`workflows/references/concern-resolution.md`). Compose with `auth-provider` and `security-owasp`. Exclude anonymous public sites, libraries, single-user local CLIs, or machine-only internal APIs unless user/tenant principals are explicit.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- FEAT: signup/login/logout + session lifecycle as a real product surface
- TD: server-side RBAC and principal-scoped isolation behind `auth-provider`; states filler (local sessions now, external IdP later) and role model
- DATA_DESIGN: principals/accounts (tenant) and session storage

## ADR References

No ADR for selection or filling `auth-provider` (`concerns.md`); ADR only on constraint deviation.
