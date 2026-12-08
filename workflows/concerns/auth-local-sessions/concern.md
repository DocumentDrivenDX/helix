# Concern: Local Sessions (auth-provider)

## Category
tech-stack

## Areas
api, data

## Slot
auth-provider

## Boundary

Default `auth-provider` slot filler: self-contained auth backend needing no external IdP, supplying the mechanism behind `auth`. External IdPs (Auth0/OIDC, Clerk, …) fill the same slot and swap in without changing call sites. Family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`): [README-auth-family.md](../README-auth-family.md).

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
