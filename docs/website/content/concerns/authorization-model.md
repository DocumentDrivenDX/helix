---
title: "Authorization Model"
slug: authorization-model
generated: true
aliases:
  - /reference/glossary/concerns/authorization-model
---

**Category:** Security & Compliance · **Areas:** api

## Description

## Category
security

Categorized as **security** (not architecture): failure is **Broken Access Control** (OWASP #1) — every privileged action and data return must be authorized deny-by-default.

## Areas
api

## Boundary

Owns the **permission model and server-side deny-by-default enforcement** on every state-changing and data-returning handler, proven by negative tests. Composable (no slot).

See [README-auth-family.md](../readme-auth-family/) for family ownership (`auth`, `authorization-model`, `multi-tenancy`, `security-owasp`, `admin-console`, `unity-catalog`) and ordering invariants (**tenant predicate precedes permission; authn precedes authz; hardening ≠ model**). `security-owasp` names Broken Access Control; this concern owns the model preventing it.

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

## Practices by activity

Agents working in any of these activities inherit the practices below through runtime work context, such as a DDx bead context digest.

These practices govern the **permission model and its enforcement** — *what* an
authenticated principal may do, and the discipline that every privileged handler
asks and refuses by default. For the family ownership table (auth /
authorization-model / multi-tenancy / security-owasp) see
[README-auth-family.md](../readme-auth-family/). Their one job is to make the
**missing / mis-placed authorization check** unreachable and
**reviewer-checkable**. Each MUST/SHOULD below is written so a reviewer can
confirm or refute it against the diff and the running system.

## Choose and state the model (Frame / Design)

- State the **permission model** in the TD before building: RBAC, ABAC, ReBAC,
  or a named combination. Apply the selection criteria explicitly:
  - **RBAC** — a **stable, enumerable role set** (owner / admin / member /
    viewer). Model roles → permissions; use **role hierarchies** for inheritance
    and **separation of duties** where two roles must not be held at once.
  - **ABAC** — decisions depend on **subject / resource / action / environment
    attributes or request context** ("approve under $10k", "owner-only after
    lock"). Model as policy rules over attributes.
  - **ReBAC** — permission follows a **relationship / sharing / ownership graph**
    (Drive-style sharing, nested groups, folder inheritance). Model as
    relationship tuples (`object#relation@subject`) traversed to a decision.
- State the **PDP/PEP placement** in the same TD section: a **central decision point**
  (shared `authorize()` / policy module) and a **thin enforcement point** at each
  handler, in-process or externalized to a policy-as-code engine (OPA/Rego, AWS
  Cedar / Amazon Verified Permissions, OpenFGA). The PEP MUST carry no policy
  logic of its own.
- Capture, per capability, **which permission/role/relationship** each
  state-changing and data-returning operation requires — this is a feature-spec
  output, not an implementation afterthought.

## Deny-by-default (Implementation)

- Authorization **MUST** be deny-by-default: the absence of an explicit grant is
  a **denial**. A handler reachable without passing a permission decision is a
  defect, not an implicitly-public endpoint.
- A newly added state-changing or data-returning handler is **closed until a
  check is added** — not open until someone remembers to close it. Prefer a
  framework default (middleware/guard that denies unless a route opts into a
  declared permission) over per-handler discipline.

## Every privileged handler authorizes — server-side, centrally (Implementation)

- Every handler that **mutates state** or **returns data MUST** authorize the
  principal against the model, **on the server**, before acting. **There MUST be
  no privileged path that performs an action or returns data without a permission
  decision.**
- Authorization **MUST** be enforced at a **central decision point** (a shared
  `authorize(principal, action, resource)` / policy module / engine), not
  re-implemented ad hoc per handler — so the rules live in one auditable place
  and no handler can quietly diverge. Repeated hand-rolled `if role == "admin"`
  scattered across handlers is a drift signal.
- UI affordance (hiding a button, omitting a link) is **NOT** authorization; the
  server **MUST** refuse the action regardless of what the UI exposed.
- The tenant predicate (`multi-tenancy`) **MUST** hold **before** the permission
  check is meaningful: authorization is intra-tenant and presumes the record is
  already in the caller's tenant. A permission check on a wrong-tenant record is
  still a cross-tenant leak; compose the two, never substitute one for the other.

## Least privilege (Implementation)

- Roles/policies **MUST** grant the **minimum** permissions needed for the
  function. Default roles **SHOULD** be narrow; broad or superuser grants
  **MUST** be deliberate, few, and recorded.
- Proliferating roles to encode per-record or contextual rules (**role
  explosion**) is the signal RBAC is the wrong model for that rule class —
  **SHOULD** move it to ABAC/ReBAC rather than minting another role.

## Authorization is tested (Verification)

- A **negative guard test MUST exist**: a principal **without** the required
  permission, calling a state-changing or data-returning handler, **receives
  403/404 — never the action's effect or the protected data**. This is the guard
  branch the `verification` evidence gate requires for the authorization
  acceptance criterion; the permitted principal succeeding (happy-path-green) is
  necessary but **not** done.
- The test **MUST** drive the **real enforcement path** (the actual handler /
  decision point), not a unit stub that hard-codes "allowed" — otherwise it
  proves nothing about the check that ships.
- For each capability with a permission requirement, **both** the permitted
  (succeeds) and the denied (refused) cases **SHOULD** be exercised, so the
  guard branch is shown to exist and not be vacuously open.

## Quality Gates

- Permission **model stated in the TD** (RBAC / ABAC / ReBAC or a named
  combination) with its selection-criteria justification and **PDP/PEP
  placement** — not defaulted implicitly.
- **Deny-by-default**: verifiable in review that no state-changing or
  data-returning handler is reachable without passing a permission decision; a
  handler with no check is a defect, not a public endpoint.
- **Every privileged handler authorizes** server-side at a **central decision
  point**; no path acts or returns data without a permission decision, and UI
  hiding never stands in for a server check.
- **Tenant predicate precedes permission**: the `multi-tenancy` scope holds
  before the authorization check; neither substitutes for the other.
- **Least privilege**: default roles are narrow; broad/superuser grants are
  deliberate and recorded; rules are not encoded as role explosion.
- A **negative authorization guard test** exists and ran green against the real
  enforcement path: an unauthorized principal calling a state-changing /
  data-returning handler is refused (403/404), not served the effect or the
  data.
