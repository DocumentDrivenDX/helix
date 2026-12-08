# Concern: API Style

## Category
architecture

## Areas
api

## Boundary

Owns the **synchronous request/response interface style a service exposes** (REST, typed RPC/server-actions, GraphQL, gRPC, MCP): contract, error shape, versioning, boundary validation, and cacheability. Non-exclusive decision-guide (no slot).

- **vs `mcp-server`**: `api-style` places MCP among styles and names when to pick it; `mcp-server` owns MCP discipline (tool/resource/prompt modeling, description quality, transport + OAuth, agent threats: prompt injection, tool poisoning, confused-deputy, token passthrough, HITL for destructive tools).
- **vs `enterprise-integration-patterns`**: synchronous request/response without a broker vs asynchronous brokered messaging (channels, routers, delivery guarantees, DLQs, webhook ingest).
- **vs `architecture-style` & `domain-driven-design`**: wire contract, errors, and boundary DTOs live here; outer-ring adapter placement lives in `architecture-style`; aggregates and invariants live in DDD.

## Components

| Style | Sweet spot | Contract & errors | Signature hazards |
|---|---|---|---|
| **REST** *(default)* | Public/partner APIs, CRUD, broad reach, HTTP caching | OpenAPI; URI resources + verbs (Level 2+); HTTP statuses; versioned paths/media types | Level-0 `POST /api` tunnel; `200 OK` errors |
| **Typed RPC / server-actions** (tRPC, Next.js) | First-party web client in same repo/monorepo | Inferred/declared procedure types; routers; HTTP statuses; additive procedures | Leaking internal types externally; ad-hoc errors |
| **GraphQL** | Heterogeneous clients needing flexible shapes (BFF) | SDL; single endpoint (queries/mutations/subscriptions); `errors` array; additive + deprecation | N+1 resolvers (DataLoader); no HTTP cache; CRUD overkill |
| **gRPC** | Internal service-to-service: strict contract, binary speed, streaming | `.proto` over HTTP/2 (unary + 3 streaming modes); gRPC statuses; field-number compat | Poor browser reach and HTTP caching at public edge |
| **MCP** | LLM agents / AI clients invoking tools, resources, prompts | JSON-RPC 2.0 (`tools/list`, `resources/list`, `prompts/list`); JSON-Schema tools (descriptions = contract); JSON-RPC `error` + `isError` | Terse descriptions, no HITL, token passthrough (`mcp-server`) |

Cross-style primitives: **Boundary validation** (validate/coerce untrusted wire input before inner services) and **Cacheability** (HTTP semantics for REST vs field/app caching for GraphQL/gRPC).

## Constraints

- **One style per surface**: Pick per surface on signals (hybrids across distinct surfaces — internal gRPC, edge REST/GraphQL, agent MCP — are valid; never two styles on one surface for one client). Select `mcp-server` for MCP.
- **Typed, versioned contract**: Publish OpenAPI/SDL/`.proto`/typed RPC/MCP schemas; evolve non-breakingly (additive + deprecation, protobuf field numbers, versioned paths/media types).
- **Validate & translate at boundary**: Validate/coerce wire inputs before inner services; map aggregates/ORM rows to DTOs so contract and domain evolve independently.
- **Uniform errors & protocol fit**: Use style-native failures (HTTP 4xx/5xx, GraphQL `errors`, gRPC statuses, JSON-RPC `error`/`isError`), never `{ "ok": false }` in `200 OK`. REST requires Richardson Level 2+ (safe/cacheable GET, idempotent PUT/DELETE, outcome statuses); keep gRPC off browser/public edges.

## Drift Signals (anti-patterns to reject in review)

- `POST /api` tunneling RPC while claiming REST → Level 0; use Level 2+ or RPC/GraphQL
- `200 OK` with `{ "error": ... }` on REST/RPC, or inconsistent error shapes → standardize on style's error model
- Aggregate/ORM row serialized directly, or raw payloads passed unvalidated → map & validate at boundary
- Hand-rolled JSON with no schema/contract, or silent breaking changes → publish & version/deprecate
- Unbatched GraphQL resolvers → N+1; batch with DataLoader
- GraphQL/gRPC picked for thin single-client CRUD → KISS/YAGNI; default to REST or same-repo RPC
- gRPC at browser/public edge, or two styles on one surface → keep gRPC internal; one style/surface
- REST/gRPC hand-wrapped as bespoke agent glue, or MCP lacking descriptions/HITL/token isolation → MCP + `mcp-server`

## When to use

Select for every product exposing a synchronous request/response interface. Default to **REST** (public/partner reach, CRUD, HTTP caching) or **typed RPC/server-actions** (first-party same-repo web client); pick **GraphQL** only for heterogeneous clients with real over-/under-fetching costs, **gRPC** for internal binary/streaming, and **MCP** (+ `mcp-server`) for LLM agents. Reject GraphQL/gRPC on thin first-party CRUD (KISS/YAGNI). Composes (`areas: api`) with `architecture-style`, `domain-driven-design`, `enterprise-integration-patterns`, `mcp-server`, `security-owasp`, and tech-stack concerns.

Do **not** select for async-only messaging (`enterprise-integration-patterns`) or libraries/CLIs with no exposed interface.

## Artifact Impact

- TD: API contract artifact (OpenAPI/GraphQL SDL/proto/RPC types), error shape, boundary validation, cacheability; states interface style per surface (REST/GraphQL/gRPC/RPC/MCP) and versioning strategy
- TEST_PLAN: contract conformance + boundary input-validation tests on exposed surface

## ADR References

Selecting this concern needs no ADR; `concerns.md` records it. State each surface's style, consumers, and decisive signal in TD; ADR only for deviations. Material uncertainty (client needs, streaming/transport, versioning) is a `tech-spike` (`workflows/references/concern-resolution.md`).
