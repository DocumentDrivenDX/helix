---
title: "Local Sessions (auth-provider)"
slug: auth-local-sessions
generated: true
aliases:
  - /reference/glossary/concerns/auth-local-sessions
---

**Category:** Tech Stack · **Areas:** api, data

## Description

## Category
tech-stack

## Areas
api, data

## Slot
auth-provider

## Boundary

Default `auth-provider` slot filler: self-contained auth backend needing no external IdP, supplying the mechanism behind `auth`. External IdPs (Auth0/OIDC, Clerk, …) fill the same slot and swap in without changing call sites. Family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`): [README-auth-family.md](../readme-auth-family/).

## Components

- **Credential store**: principals with salted, work-factored password hashes (PBKDF2/bcrypt/argon2) in the project datastore
- **Sessions**: server-side sessions keyed by an `HttpOnly` cookie
- **Provider interface**: single auth interface (`signup`, `authenticate`, `resolve-principal`, `logout`) for swappability

## Constraints

- Hash passwords with per-credential salt and work factor; never store or log plaintext
- Set `HttpOnly` (and `Secure` in production) on session cookies; validate sessions server-side on every protected request
- Call only the provider interface, never local-session internals, so IdP swap stays a filler change
- Runnable default; does not preclude a production external IdP swap (slot swap / deferred-live)

## Drift Signals

- Plaintext, unsalted, or non-work-factored passwords
- Non-`HttpOnly` session tokens or skipped server-side validation
- App code reaching into local-session internals instead of the provider interface

## When to use

Products selecting `auth` without an operator-chosen external IdP. Shipped default; override per project (`concerns.local.yml: auth-provider: <other-filler>`) for an external IdP.

## Artifact Impact

- TD: hashed-credential store, `HttpOnly` server-side sessions, single provider interface
- DATA_DESIGN: principals with hashed passwords + server-side session store

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices realize the default `auth-provider` filler — a working local
auth backend behind the provider interface the `auth` concern requires. They
cover the *mechanism*; for the family ownership table (auth /
authorization-model / multi-tenancy / security-owasp) see
[README-auth-family.md](../readme-auth-family/).

## Design

- **Provider interface**: expose one auth/identity interface (`signup`,
  `authenticate`, `resolve_principal`, `logout`) that the app calls; keep
  local-session internals behind it.
- **Swap path**: document how an external IdP filler (Auth0/OIDC) replaces this
  one — same interface, config-selected, no call-site change.

## Build

- **Passwords**: hash with a salted, work-factored algorithm (PBKDF2/bcrypt/
  argon2); never store or log plaintext; verify in constant time.
- **Sessions**: issue a server-side session on login, referenced by an HttpOnly
  cookie (Secure in production); validate on each protected request; clear on
  logout.
- **Principal resolution**: `resolve_principal` returns the authenticated
  principal (+ account/tenant + role) for the request, or unauthenticated.

## Test

- Passwords are hashed (salted + work-factored); no plaintext anywhere.
- Session cookie is HttpOnly; sessions validated server-side; logout clears them.
- All app auth calls go through the provider interface (no direct internals).
- A working login/logout against the running system is observed (composes with
  `auth` + `verification`).
