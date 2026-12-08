---
title: "Authentication & Accounts"
slug: auth
generated: true
aliases:
  - /reference/glossary/concerns/auth
---

**Category:** Quality Attributes · **Areas:** api, data, ui

## Description

## Category
quality-attribute

## Areas
api, data, ui

## Boundary

Owns the **authentication & account product surface** (signup, sign-in, principal-scoped actions) and **session-token semantics** (issuance, rotation, revocation). Composable (no slot); defers backend to `auth-provider` (default `auth-local-sessions`).

Family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`, `admin-console`, `unity-catalog`): [README-auth-family.md](../readme-auth-family/).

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices realize the `auth` concern: a real, usable authentication &
account surface, with authorization and isolation enforced through the
authenticated principal, and the backend behind the `auth-provider` slot. For
the family ownership table (and what `security-owasp`, `authorization-model`,
`multi-tenancy`, and the `auth-provider` slot own instead of `auth`) see
[README-auth-family.md](../readme-auth-family/).

## Design

- Identify the principal model: individual users, and — for multi-tenant
  products — the account/tenant they belong to and the role they hold.
- Define the role model and capabilities per `authorization-model`.
- Decide the `auth-provider` filler (default `auth-local-sessions`); record any
  deferred external IdP (Auth0/OIDC) as a slot swap, not a rewrite.

## Implementation

- **Onboarding**: signup creates the account/tenant **and** its owner principal,
  then establishes a session — a brand-new user can reach the product.
- **Sessions**: login / logout with server-side sessions; protected surfaces
  redirect unauthenticated requests to login.
- **Principal**: resolve it once per request; permission checks
  (`authorization-model`) and tenant scoping (`multi-tenancy`) consume it.
- **Swappable backend**: all calls go through the `auth-provider` interface;
  selecting a different filler (e.g. an external IdP) is config, not a call-site
  change; vendor/IdP names are contained to the filler.

## Verification (composes with the `verification` concern)

- The auth surface is exercised against the **running** system: a real
  signup → login → authorized action → logout, observed (not asserted).
- At least one **authorization-denied** path is exercised (a role/tenant that
  must NOT be able to act is refused server-side).
- When an `admin-console` is present, the primary operator workflow e2e starts
  by **signing in through the UI** (see `admin-console` practices).

## Quality Gates

- A new principal can sign up (provisioning the account/tenant + owner), log in,
  and log out against the running system — observed.
- A protected action is refused for an unauthorized role/tenant, server-side.
- Cross-account/tenant data is unreachable for a principal scoped elsewhere.
- The auth backend is reached only through the `auth-provider` interface; the
  default local filler works; any external IdP is a recorded, swappable
  deferral — never hardcoded across call sites, never a stub passed off as done.
