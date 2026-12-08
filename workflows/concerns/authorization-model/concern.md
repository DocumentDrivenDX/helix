# Concern: Authorization Model

## Category
security

Categorized as **security** (not architecture): failure is **Broken Access Control** (OWASP #1) — every privileged action and data return must be authorized deny-by-default.

## Areas
api

## Boundary

Owns the **permission model and server-side deny-by-default enforcement** on every state-changing and data-returning handler, proven by negative tests. Composable (no slot).

See [README-auth-family.md](../README-auth-family.md) for family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`, `admin-console`, `unity-catalog`) and ordering invariants (**tenant predicate precedes permission; authn precedes authz; hardening ≠ model**). `security-owasp` names Broken Access Control; this concern owns the model preventing it.

## Components

| Model | Basis / Standard | Best fit | Auditability & gotcha |
|---|---|---|---|
| **RBAC** | Roles → permissions (NIST INCITS 359; hierarchies, SoD) | Stable, enumerable roles (owner/admin/member/viewer) | Easiest audit; "role explosion" on per-record/context rules |
| **ABAC** | Subject/resource/action/env attributes + policy (NIST SP 800-162) | Context-rich, fine-grained rules (e.g., <$10k in business hours) | Expressive; "who can do X?" needs policy evaluation |
| **ReBAC** | Tuple graph `object#relation@subject` (Google Zanzibar) | Sharing ("shared with me"), folder inheritance, nested groups | Graph audit; needs tuple store + staleness model (*zookie*) |

Models are **combinable** (e.g., RBAC + tenant attribute, ReBAC + role-like relations); TD states primary model and augmentations.

- **PDP & PEP** (NIST SP 800-162 / XACML): centralized **PDP** (shared `authorize()`, policy module, or external engine like OPA/Rego, AWS Cedar, OpenFGA); thin server-side **PEP** at every mutating/data-returning handler (UI hiding ≠ authz).
- **Deny-by-default, least privilege & PAP audit**: absence of grant denies (new handlers start closed); narrow default roles, rare recorded superuser grants; centralized admin answering "who can do X?" and "why permitted?".

## Constraints

- **Explicit model & PDP/PEP**: justify RBAC/ABAC/ReBAC (or combo) and in-process vs externalized PDP in the TD against selection criteria.
- **Central server-side deny-by-default**: every mutating/data-returning handler calls the central PDP server-side (no ad hoc per-handler rules; missing check = defect); `multi-tenancy` tenant predicate precedes authz.
- **Least privilege**: minimum permissions per role; narrow defaults, deliberate recorded broad grants.
- **Negative guard test**: unauthorized principal gets **403/404** (never effect or data); happy-path-green alone fails `verification`.

## Drift Signals (anti-patterns to reject in review)

- Mutating/data-returning handler lacks authz check → Broken Access Control; add deny-by-default check
- Authz only hides UI (no server-side check) → enforce server-side
- Permission rules re-implemented ad hoc per handler → centralize in shared PDP (`authorize()` / policy module / engine)
- Handler open by default until closed → invert to deny-by-default
- Permission check substituting for tenant predicate (or vice versa) → `multi-tenancy` precedes authz; compose both
- Role explosion encoding per-record/context rules in RBAC → move rule class to ABAC/ReBAC
- Broad/superuser grants assigned by default → enforce least privilege
- Model defaulted implicitly without TD rationale for RBAC/ABAC/ReBAC and PDP/PEP → record decision
- No negative guard test proving unauthorized refusal → add 403/404 test

## When to use

Products with **roles or permissions beyond mere login** — differentiated capabilities (owner vs member, admin vs viewer), resource sharing graphs, or context/attribute-gated actions. `areas: api`. Compose with `auth`, `multi-tenancy` (precedes authz), and `security-owasp`.

Do **not** select for single-role/single-user tools (every authenticated user does everything), anonymous public sites, or libraries with no principal — mere login belongs to `auth`.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: central decision point, deny-by-default check on every state-changing/data-returning handler, least privilege; states the permission model (RBAC/ABAC/ReBAC or combination) and PDP/PEP placement (central vs externalized policy engine)
- TEST_PLAN: negative guard — unauthorized principal gets 403/404, not the effect or the data

## ADR References

No ADR for selection (`concerns.md` records it); write an ADR only on constraint deviation. Model and PDP/PEP placement are TD choices justified by selection criteria, auditability ("who can do X?"), and for ReBAC the read-staleness/*zookie* model.
