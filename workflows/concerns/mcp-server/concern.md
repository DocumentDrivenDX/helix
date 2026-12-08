# Concern: MCP Server

## Category
architecture

## Areas
api

## Boundary

Owns the **agent-facing MCP interface** (JSON-RPC 2.0): primitives, tool schema + description contract, transport + OAuth 2.1, and agent-exposure security.

- **`api-style`**: interface-style choice and human/service styles (REST/GraphQL/gRPC/RPC); places MCP among them. This owns MCP discipline once chosen (composes with REST/gRPC).
- **`enterprise-integration-patterns`**: async brokered messaging (channels, routers, delivery guarantees, DLQ). MCP `tools/call` is synchronous; a tool enqueueing onto a channel is the seam.
- **`security-owasp`**: baseline OWASP Top 10; this adds MCP agent threats (poisoning, rug-pulls, OAuth proxy confused-deputy, token passthrough, broad scopes).
- **`auth` / `auth-local-sessions`**: human login; this owns OAuth 2.1 resource-server auth for MCP HTTP (RFC 9728, RFC 8707).

## Components

| Component | Contract |
|---|---|
| **Tools** | Model-invoked actions (`tools/list`, `tools/call`); single op, JSON-Schema input, precise description; primary security surface |
| **Resources** | App-controlled read-only URI context (`resources/list`, `resources/templates/list`, `resources/read`), MIME-typed |
| **Prompts** | User-invoked parameterized templates (`prompts/list`, `prompts/get`); never auto-triggered |
| **Transport** | `stdio` (local subprocess, env creds; preferred) or `Streamable HTTP` (POST/GET + optional SSE; replaces HTTP+SSE) |
| **OAuth 2.1 (HTTP)** | Resource server: RFC 9728 metadata, RFC 8707 audience binding, PKCE, exact redirect-URI, short-lived tokens |
| **Handshake & Errors** | Stateful `initialize` capability negotiation; JSON-RPC `error` (protocol) vs tool `isError` (execution) |

## Constraints

- **Control-surface mapping**: model-invoked effects → tool; app-supplied read-only context → resource; user-invoked template → prompt. Single-op JSON-Schema tools only — no free-form `command` god-tool.
- **Descriptions as contract**: state what each tool does, when to use it, and what it does NOT do; never embed steering instructions; treat consumed third-party metadata as untrusted.
- **HITL for destructive/high-impact tools**: irreversible effects (delete, send, pay, deploy, external mutation) **MUST NOT** auto-execute — require explicit user consent and surface execution (approval dialog / activity log).
- **Boundary validation & least privilege**: validate/coerce tool args against JSON Schema before inner layers; minimal per-tool scopes (no `*`/`full-access`), progressive elevation.
- **Poisoning & rug-pull defense**: pin/verify aggregated/proxied MCP tool metadata unless trusted; detect definition changes and require re-consent.
- **OAuth 2.1 audience binding; no token passthrough**: HTTP servers **MUST** verify RFC 8707 audience, PKCE, exact redirect-URI; never accept wrong-audience tokens or forward client tokens upstream (use a separate upstream token). Proxies with static client ID + dynamic registration **MUST** enforce per-client consent (confused-deputy).
- **Transport & session binding**: local HTTP servers **SHOULD** bind `localhost` (not `0.0.0.0`) and check `Origin` (DNS-rebinding). Sessions are not auth — authorize every request; use random user-bound IDs (`<user_id>:<session_id>`).

## Drift Signals (anti-patterns to reject in review)

- Vague/missing tool description, or free-form `command` god-tool
- Destructive tool auto-executing without user confirmation
- Side effect modeled as resource, or passive data forced through a tool
- Unvalidated model-supplied args; wildcard (`*`/`full-access`) or bundled tool scopes
- Token passthrough or skipped RFC 8707 audience validation
- OAuth proxy (static client ID + dynamic reg) lacking per-client consent
- Local HTTP bound to `0.0.0.0`, missing `Origin` check, or session ID treated as auth
- Blindly trusting third-party tool metadata or silent tool mutation

## When to use

Product exposes tools, data, or prompts to LLM agents/AI clients over MCP; pair with `api-style`. Non-exclusive (no slot), `areas: api`; composes with REST/GraphQL/gRPC (`api-style`), `security-owasp`, `enterprise-integration-patterns`, `auth`/`auth-local-sessions`, and stack concern (MCP SDK).

Do **not** select for products with no agent-facing surface (`api-style` alone) or single-process libraries/CLIs exposing nothing to external LLM clients.

## Artifact Impact

Selecting this concern requires these artifacts to change (a selected concern absent from them is drift):
- TD: primitives exposed, transport (stdio/HTTP) + OAuth 2.1 audience binding, HITL policy + least-privilege scopes, JSON-Schema inputs + descriptions, boundary validation, agent-exposure controls
- FEAT: capabilities exposed as tools vs resources vs prompts
- TEST_PLAN: destructive-tool HITL gate, token-audience validation, input validation on agent args

## ADR References

No ADR to select (`concerns.md` records it); ADR only on deviation. Material surface uncertainty (autonomous safety, auth/transport, proxy trust) → `tech-spike` (`workflows/references/concern-resolution.md`).
