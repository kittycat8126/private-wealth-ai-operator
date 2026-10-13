# API Design Standards

- **Status:** Draft
- **Owner:** A08
- **Last updated:** 2026-10-13
- **Task:** T2-02

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis, [OPEN] Open decision, [APP] Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015 only). PROPOSED: no API exists; nothing has been tested or reviewed. Squad 2 has no separate backend/API agent (A06 is not in the D-015 roster), so A08 sets API standards here; a later backend agent or A05's ADR may refine them. Items depending on A05's framework/hosting choice are tagged **[A05-ADR]**.

*Amended 2026-10-13 (phase-2 conflict 7): the routes in this document are **internal server routes** used by the server-rendered web application (ADR-011). There is no public API, no third-party API client and no API key; "endpoint" and "API" below mean internal routes, and the `/v1` path prefix is a naming convention, not a public contract.*

## 1. Purpose and scope

Cross-cutting rules every MVP endpoint follows: URL shape, authentication/authorisation placement, validation, pagination, versioning, idempotency, concurrency, rate limits, async operations, data minimisation in responses. The endpoint list is in [api-contracts.md](api-contracts.md); error behaviour in [error-handling.md](error-handling.md); data rules in [database-design.md](../data/database-design.md). Authentication mechanisms, sessions, MFA, role semantics and step-up are A15's (`identity-and-access-control.md`, `authorization-and-approval-flows.md`) and are referenced, not specified. The API is first-party only (the product's own web app); there is no public or partner API in the MVP (integrations are out of scope, OOS-010/013).

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| API-A01 | One web application (D-016) calls one HTTP JSON API. No third-party API clients. | [WA] |
| API-A02 | Browser clients use cookie sessions with CSRF protection (SEC-REQ-004, SEC-REQ-022); token-based clients are not planned. Final mechanism is A15's. | [WA] **[A05-ADR]** |
| API-A03 | Request volume is tiny (single-digit families, D-004 pilot); limits below are abuse and cost guards, not capacity planning. | [HYP] |
| API-A04 | Numeric limits in this document are starting values to tune after observing pilot synthetic runs. | [WA] |

## 3. Standards

| ID | Standard | Satisfies |
|----|----------|-----------|
| API-001 | HTTPS only (TLS >= 1.2); HTTP JSON; resource-oriented URLs under `/v1`. Uploads use `multipart/form-data`; everything else `application/json; charset=utf-8`. | SEC-REQ-015 |
| API-002 | **Tenant in the path.** Every workspace-owned resource lives under `/v1/workspaces/{workspace_id}/...`. No endpoint accepts `workspace_id`, `org_id`, `role`, `owner` or `user_id` of the actor in the body, query or headers as authority. | SEC-INV-002, THR-008 |
| API-003 | Every route declares its authorisation policy (required authentication, workspace grant role, permission, step-up) in a central registry; a route without a declaration fails CI; default is deny. | SEC-REQ-001 |
| API-004 | Identifiers are random UUIDs, validated as UUID syntax before any lookup. Identifiers are never treated as authorisation. | SEC-REQ-003 |
| API-005 | Evaluation order for every request: (1) authenticate; (2) syntactic validation of path identifiers; (3) resolve the workspace grant for this user (no grant, expired, revoked, or workspace `pending_deletion` => ERR-004 not found); (4) load the resource by `(workspace_id, id)` (missing => ERR-004); (5) check role/permission/state for the action (=> ERR-005 forbidden or ERR-006 conflict); (6) validate body/query; (7) execute. Body validation errors are returned only after step 5 so validation messages cannot be used to probe resources. | THR-001, THR-008, [error-handling.md](error-handling.md) |
| API-006 | Request schemas are closed: unknown fields rejected (`additionalProperties: false`), types strict (no coercion), string length and array size bounded, enumerations from allowlists, dates ISO 8601 `YYYY-MM-DD`, timestamps RFC 3339 UTC, Unicode normalised to NFC, control characters rejected. JSON body limit 64 KB (uploads excluded). | SEC-REQ-022 |
| API-007 | Money is `{ "amount_minor": integer, "currency": "INR" }` (ISO 4217, upper case); never a float or a locale-formatted string. Display formatting (lakh/crore) is a client concern. | THR-017, DOM-I10 |
| API-008 | **Pagination:** cursor-based. `limit` default 25, max 100. Response `{ "items": [...], "next_cursor": string|null }`. Cursors are opaque, signed, bound to route + workspace + user + sort + filters, and expire after 15 minutes; a cursor presented on another workspace or route yields ERR-001. No `total` count (avoids a scan and a minor oracle). Stable order `(created_at DESC, id DESC)` unless the route states otherwise. | THR-008 scraping |
| API-009 | Filters and sorts are allowlisted per route; unknown query parameters are rejected (ERR-001). No free-form query language, no raw field selection. | SEC-REQ-022 |
| API-010 | **Versioning:** major version in the path (`/v1`). Within a major version only additive, backwards-compatible changes (new optional response fields, new endpoints, new enum values clients must tolerate). Breaking change => `/v2` side by side; deprecation announced with `Deprecation` and `Sunset` headers and a documented window. Because the only client is first-party, the window can be short but must be written down. Contract file is the source of truth (OpenAPI document, **[A05-ADR]** for tooling). | [WA] |
| API-011 | **Idempotency:** `POST` operations that create or start work (upload, export, deletion, re-run) require `Idempotency-Key` (UUID, 16-64 chars) and replay the first outcome for 24 h; reuse with a different request fingerprint => ERR-014. Missing key => ERR-001. `PATCH` is protected by API-012 and `DELETE` is naturally idempotent. Details: [database-design.md](../data/database-design.md) s.7.2. | |
| API-012 | **Optimistic concurrency:** mutable resources return a strong `ETag` (derived from `row_version`). `PATCH`/`PUT` of such resources require `If-Match`; missing => ERR-008 (428); stale => ERR-007 (412). `DELETE` does not require `If-Match` (deletion intent is not invalidated by a concurrent edit). | [database-design.md](../data/database-design.md) s.7.3 |
| API-013 | **Rate limits** (starting values, API-A04): see table in s.4. Limits are keyed by user and by workspace (not by IP alone, since families share offices and attackers rotate IPs). `429` with `Retry-After`; `RateLimit-Limit/Remaining/Reset` headers. Login/reset/invite limits are A15's. | SEC-REQ-005, SEC-REQ-026, THR-019 |
| API-014 | **Async operations:** work that calls the scanner or LLM returns `202 Accepted` with a status resource (`document.status`, `export.status`, `deletion.status`). The client polls the status resource (poll interval guidance in the contract); no webhooks in MVP (no outbound integrations). | D-016 DB-backed queue |
| API-015 | **Response minimisation:** responses contain only fields the caller's role may see. Account references are returned only masked (`••••1234` form is a client rendering of `account_ref_last4`). No full PAN/Aadhaar field exists in any response (none is stored as data). No internal ids of other tenants, no SQL/stack/framework text, no provider names or request ids in errors. | DATA-040, SEC-REQ-022 |
| API-016 | **Caching:** authenticated responses carry `Cache-Control: no-store`. Download links are not cacheable. No shared/edge caching of workspace data. | SEC-INV-003, DATA-026 |
| API-017 | **File access:** originals are never served from a public URL. `POST .../download-links` returns a link bound to user and document, valid <= 5 minutes (target; SEC-REQ-003), single document, forced `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`, no inline rendering of uploaded files in the app origin. Each issue is audited. | SEC-INV-011, SEC-REQ-003 |
| API-018 | **Upload:** `multipart/form-data` with one file part named `file`; server checks magic bytes (`%PDF-`), size (default max 20 MB), content-type is advisory only; page count and decompression limits are enforced by the sandboxed parser (SEC-REQ-006); the filename is sanitised and stored for display only. Malware scan and sandbox run asynchronously; a clean-looking upload is not trusted until `status` leaves `scanning`. | SEC-REQ-006, THR-004 |
| API-019 | **Mass assignment:** write DTOs list writable fields explicitly. `status`, `row_version`, `workspace_id`, `confirmed_by`, timestamps and flags are never writable by clients. | THR-008 |
| API-020 | **CSRF and CORS:** state-changing requests require the CSRF defence chosen by A15; CORS allows only the first-party origin; no wildcard. | SEC-REQ-022 |
| API-021 | **Request id:** every response has `X-Request-Id`; the same id appears in logs and in the error body. Logs record method, route template, status, latency, user id, workspace id; never bodies, query values containing user data, filenames, or tokens. | SEC-REQ-014 |
| API-022 | **Timeouts and size:** server request timeout 30 s for non-upload routes (upload 120 s); no endpoint holds a request open waiting for an LLM call. | THR-019 |
| API-023 | **Audit:** the policy layer emits audit events (DOM-014) for uploads, document views/downloads, field confirmations/corrections, exports, deletions, grants, and every authorisation denial (SEC-REQ-012). Events carry ids and codes only. Event catalogue owned by A15. | SEC-REQ-012 |
| API-024 | **No model authority:** no endpoint takes model output as authority for tenant, role, recipient or permission. Model-produced text is data: returned only as JSON string fields, never HTML; clients must render as text. | SEC-INV-004/005, SEC-REQ-008 |
| API-025 | **Read-only product posture:** the API contains no endpoint that initiates payment, transfer, trade, filing, signature, outbound message or credential storage (OOS-001..014, MVP-040). A CI check lists routes and fails on any not in [api-contracts.md](api-contracts.md). | SEC-INV-007 |
| API-026 | **Timestamps and ordering:** the server clock is authoritative; clients may not set `created_at`, `confirmed_at` or `due` calculation windows beyond the documented parameters. | |
| API-027 | **Health and admin:** a health endpoint returns no data and no version detail. No operator or admin API over tenant data exists in the MVP (break-glass is out-of-band and audited, SEC-REQ-019). | THR-009 |
| API-028 | **Uniform not-found:** unknown ids, ids in other workspaces, ids in workspaces the caller has no grant to, and resources in `pending_deletion` all return the same ERR-004 body with the same status and comparable latency. | THR-001 |

## 4. Rate-limit starting values (all [WA], API-A04)

| Class | Routes | Per user | Per workspace | Notes |
|-------|--------|----------|---------------|-------|
| Read | GET lists and details | 300 / min | 600 / min | cheap |
| Write (small) | PATCH field, other PATCH | 60 / min | 120 / min | |
| Upload | POST documents | 10 / hour | 30 / hour and 200 / day | also bounded by total bytes per day [OPEN] and the LLM spend cap (SEC-REQ-026) |
| Re-extraction | POST extraction-runs | 5 / hour | 15 / day | each run spends LLM budget |
| Export | POST exports | 10 / hour | 20 / day | |
| Download link | POST download-links | 60 / hour | 200 / hour | |
| Delete | DELETE document / workspace | 20 / hour | 5 workspace deletions / day | workspace deletion also needs step-up |
| Pagination misuse | any list | > 20 consecutive pages in 5 min raises an alert | | scraping detection (THR-008) |

Quota exhaustion returns ERR-013 (distinct from short-term rate limit ERR-011). Global and per-tenant daily LLM spend caps are enforced in the job layer and surfaced to the user as a document state, not as an HTTP error.

## 5. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| API-D01 | Workspace id in the path, with role from the grant, rather than an `X-Workspace` header or session "current workspace". | [WA] | A CA user spans families (C-06); explicit path makes every request single-tenant and easy to authorise and log, avoiding a stale "current workspace" mix-up. |
| API-D02 | 404 for "no grant" and "not found"; 403 only after membership in the workspace is established. | [WA] | Error model must not leak tenant existence. A user with a grant already knows the workspace exists. |
| API-D03 | Cursor pagination without totals. | [WA] | Keeps queries index-bound and removes a count oracle. |
| API-D04 | Polling not webhooks. | [WA] | No outbound integrations in MVP (D-007, OOS-010/013); fewer trust boundaries. |
| API-D05 | Download via short-lived POST-issued link rather than a streaming GET proxy. | [WA] | Lets the object store serve bytes while authorisation stays in the API; alternative (proxy through app) is acceptable if A05 prefers, with no change to the contract. **[A05-ADR]** |
| API-D06 | Idempotency required for creates that cost money or time. | [WA] | Double-click upload or retry must not double LLM spend. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| API-R01 | Every route has an authorisation declaration and appears in the contract list. | CI: route table equals [api-contracts.md](api-contracts.md); undeclared route fails |
| API-R02 | The negative-case suite (NEG-xxx in [api-contracts.md](api-contracts.md)) passes. | All NEG cases return the specified status and body, with a seeded two-tenant fixture |
| API-R03 | Identical not-found bodies. | Byte-for-byte comparable error bodies (excluding request id) for NEG-001 vs NEG-002 |
| API-R04 | Closed schemas. | Extra-field and wrong-type tests return ERR-001 on every write route |
| API-R05 | Rate limit and quota tests. | Exceeding each limit returns ERR-011/ERR-013 with `Retry-After` |
| API-R06 | No content in logs. | Canary scan after full workflow finds none (DATA-R03) |
| API-R07 | Download-link expiry and user-binding. | Link of user A fails for user B and after expiry (SEC-REQ-003) |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| API-K01 | A handler forgets the workspace-scoped loader and uses a bare `id` lookup. | Data-layer functions require `workspace_id` (DB-002); RLS second layer (DB-003); NEG suite |
| API-K02 | Timing differences reveal existence. | API-028 comparable latency; do the grant lookup first; no early return on resource miss before the same code path |
| API-K03 | Idempotency store holds response data. | Only ids/status stored (DOM-018) |
| API-K04 | Limits too low block a real weekly upload batch of many PDFs. | Tune from pilot observations (API-A04); batch upload endpoint deferred |
| API-K05 | Frontend renders model text as HTML. | API-024; A07 contract note (not linked) |

## 8. Dependencies and cross-references

[api-contracts.md](api-contracts.md), [error-handling.md](error-handling.md), [domain-model.md](../data/domain-model.md), [database-design.md](../data/database-design.md), [data-lifecycle.md](../data/data-lifecycle.md), [integration-inventory.md](../integrations/integration-inventory.md), [security-principles.md](../security/security-principles.md), [threat-model.md](../security/threat-model.md). Depends on A05 (framework, hosting, gateway rate-limit capability), A15 (authn/z, CSRF, step-up, audit catalogue), A10 (extraction pipeline contract and status vocabulary).

## 9. Open questions

OQ-A1 Direct-to-object-store upload versus through the API (API-018 chooses through-API for MVP; A05 may prefer presigned upload with identical scanning gates). OQ-A2 Maximum file size and page count (20 MB and 50 pages are placeholders, SEC-REQ-006, A10). OQ-A3 Whether rate limiting lives in the app or the platform gateway **[A05-ADR]**. OQ-A4 Daily upload bytes cap. OQ-A5 Polling interval and whether server-sent events are worth it (probably not).

## 10. Verification method

Contract test suite generated from the contract file; NEG suite; authorisation matrix test (every route x role x own/other workspace); fuzzing of ids and bodies (THR-008 tests); rate-limit tests; log canary scan. None exists or has run.
