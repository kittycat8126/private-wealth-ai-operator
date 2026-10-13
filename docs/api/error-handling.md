# API Error Handling

- **Status:** Draft
- **Owner:** A08
- **Last updated:** 2026-10-13
- **Task:** T2-02

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis, [OPEN] Open decision, [APP] Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015 only). PROPOSED: nothing implemented, tested or reviewed.

*Amended 2026-10-13 (phase-2 conflict 7): the routes in this document are **internal server routes** used by the server-rendered web application (ADR-011). There is no public API, no third-party API client and no API key; "endpoint" and "API" below mean internal routes, and the `/v1` path prefix is a naming convention, not a public contract.*

## 1. Purpose and scope

The error model for the MVP API: one response shape, a stable catalogue of error codes (ERR-xxx), rules that stop errors from leaking tenant existence or content, and how asynchronous failures (scan, extraction, provider outage) surface. Endpoint behaviour: [api-contracts.md](api-contracts.md). Standards: [api-design-standards.md](api-design-standards.md). Server-side logging of errors must also respect [database-design.md](../data/database-design.md) DB-035 and SEC-REQ-014.

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| ERR-A01 | The only client is the first-party web app, which maps `code` to user-facing text; the server never sends display text meant for end users beyond a short generic `title`. | [WA] |
| ERR-A02 | RFC 9457 `application/problem+json` is used as the envelope. | [WA] |
| ERR-A03 | Provider and parser failures are expected and normal; they never block the user from entering values manually (DATA-047). | [WA] |

## 3. Response shape

```json
{
  "type": "urn:problem:not_found",
  "title": "Not found",
  "status": 404,
  "code": "ERR-004",
  "request_id": "7d5c...",
  "errors": [ { "pointer": "/fields/0/value/amount_minor", "code": "out_of_range" } ]
}
```

`errors` appears only for ERR-001 and carries a JSON pointer into the request plus a closed reason code (`required`, `type`, `format`, `too_long`, `too_large`, `not_allowed`, `unknown_field`, `out_of_range`). It never echoes the submitted value, never names a resource id, and never includes a message built from user input. `detail` is omitted in the MVP. `Retry-After` accompanies ERR-011, ERR-013 and ERR-016.

## 4. Error catalogue

| ID | HTTP | Meaning | Client action | Leak rule |
|----|------|---------|---------------|-----------|
| ERR-001 | 400 | Request invalid: malformed identifier, unknown or missing field, bad type, bad cursor, missing `Idempotency-Key`, name-confirmation mismatch | Fix request | Returned only after authorisation passes for body/query validation (API-005); malformed path ids may return it earlier because they reveal nothing |
| ERR-002 | 401 | Not authenticated or session expired | Sign in | No hint whether an account exists |
| ERR-003 | 403 | Step-up authentication required for this action (workspace deletion, export if A15 requires) | Re-authenticate then retry | Only for callers already authorised for the workspace |
| ERR-004 | 404 | Not found: unknown id, id in another workspace, **no grant for the workspace**, grant expired/revoked, resource out of the grant's scope, resource or workspace in `pending_deletion`, expired export/link | None | Single indistinguishable body for all of these causes (API-028) |
| ERR-005 | 403 | Authenticated, has a valid grant, but role or permission does not allow this action | Ask an owner | Never returned to a caller without a grant (they get ERR-004) |
| ERR-006 | 409 | Resource state does not allow the action (for example confirm on a document still `extracting`, re-run on `confirmed`, upload to a `suspended` workspace) | Refresh and retry later | Reveals only state of a resource the caller can already see |
| ERR-007 | 412 | `If-Match` does not match current version | Reload resource, re-apply decision | Body contains no current values |
| ERR-008 | 428 | `If-Match` required | Send the ETag | |
| ERR-009 | 415 | Unsupported media type (wrong `Content-Type`) | Fix client | |
| ERR-010 | 413 | Payload too large (file or JSON) | Reduce size | Does not state exact internal limits beyond published ones |
| ERR-011 | 429 | Rate limit exceeded | Wait `Retry-After` | |
| ERR-012 | 422 | Document type not supported (MVP-002) | Show "not supported" | Used when an action targets an unsupported document that the caller can see |
| ERR-013 | 429 | Quota exceeded (uploads/day, LLM budget, exports) | Wait or contact support | Generic; does not reveal other tenants' usage |
| ERR-014 | 422 | `Idempotency-Key` reused with a different request | Use a new key | |
| ERR-015 | 500 | Unexpected server error | Retry later; quote `request_id` | No stack, SQL, hostname, framework or dependency text |
| ERR-016 | 503 | Service unavailable or dependency down (database, object store) | Retry later | LLM provider outage is **not** an HTTP error for reads (see s.6) |
| ERR-017 | 422 | Upload rejected at the door: not a PDF by magic bytes, zero-length, encrypted without allowed handling, malformed container | Choose another file | Generic; no parser internals. Deeper scan results arrive later as document status `quarantined`/`unsupported` |

Codes are append-only; a code's meaning does not change within `/v1` (API-010).

## 5. Non-leakage rules

| ID | Rule | Satisfies |
|----|------|-----------|
| ERR-R01 | Existence of a workspace, document, field, user, or grant is never revealed to a caller who lacks a grant to the workspace: all such cases are ERR-004 with the same status, body, headers and similar latency (do the grant lookup first and run the same code path on miss). | THR-001, THR-008, ABUSE-001 |
| ERR-R02 | ERR-005 is used only when the caller already has a grant to the workspace. | API-D02 |
| ERR-R03 | Error bodies and logs never contain: submitted values, document text, filenames, field values, tokens, passwords, PDF passwords, SQL, stack traces, internal ids of other tenants, provider names, provider request ids, model identifiers. | SEC-INV-010, SEC-REQ-014, DATA-029 |
| ERR-R04 | Validation errors identify the offending location and a reason code only; no echo of input. | SEC-REQ-022 |
| ERR-R05 | Login and reset errors are A15's; they must also avoid account enumeration. | THR-003 |
| ERR-R06 | HTTP status for hidden resources is 404, not 410, even after deletion, so deletion state does not become an oracle. | LC-D02 |
| ERR-R07 | Internal errors are logged server-side with `request_id`, route template, error class code and ids only (user id, workspace id, resource id); no payloads. Provider errors are mapped to internal `error_code` values stored on `ai_run`/`extraction_run`. | DB-035, SEC-REQ-014 |
| ERR-R08 | Authorisation denials (ERR-004 for an authenticated user hitting another tenant's id, ERR-005, ERR-003 failures) emit an audit event with ids and codes; a spike alerts (THR-008 detection). | SEC-REQ-012 |

## 6. Asynchronous and dependency failures

| Situation | Behaviour | Where it surfaces |
|-----------|-----------|-------------------|
| Scanner or sandbox rejects the file | Document `quarantined` (generic reason code); retained 7 days (RET-002) | `document.status`, API-105 |
| Unsupported document type | Document `unsupported`; never guessed (MVP-002) | `document.status` |
| Masking fails or text cannot be classified | No provider call; document `extraction_failed` with reason `masking_failed`; manual entry path (DATA-047) | `document.status`, API-106 empty `fields` with `run.status: failed` |
| LLM provider timeout, error, or refusal | Retry with backoff (bounded attempts); then `extraction_failed` with reason `provider_unavailable`; kill switch can disable calls (SEC-REQ-025) | `document.status`; no HTTP error on reads |
| Model output fails schema validation | Output discarded, retried once at most, then `extraction_failed` reason `invalid_output`; never partially trusted | `document.status` |
| Deterministic check fails (date implausible, totals mismatch) | Field `flagged` with the flag code | API-106 |
| Purge step fails | Job retries; document stays hidden (`pending_deletion`); alert after N attempts | API-115 status `pending`/`failed` with generic wording |
| Database or object store unavailable | ERR-016 on affected requests | HTTP |
| Spend cap reached | Document waits in `queued` with reason `budget_paused`; owner sees a notice | document status + ERR-013 for new uploads |

Reason codes are a closed list shared with A10. A user can always proceed by entering values manually and confirming them.

## 7. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| ERR-D01 | One 404 for every "you may not know" case. | [WA] | Strongest simple defence against enumeration (ABUSE-001). Cost: harder debugging; mitigated by server-side audit with the true reason. |
| ERR-D02 | Provider outage degrades to manual entry rather than failing requests. | [WA] | THR-014 fallback, DATA-047, trust positioning. |
| ERR-D03 | No free-text `detail` in the MVP. | [WA] | Removes a class of accidental leaks; codes are enough for a first-party client. |
| ERR-D04 | 412/428 for concurrency, 409 for state conflicts. | [WA] | Distinguishes "your copy is stale" from "this action is not allowed in this state". |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ERR-R09 | Single envelope on every error path including framework-level (404 route, 405, 413, body parse failures). | Test hits unknown route, bad JSON, wrong method; all return the envelope with `request_id` |
| ERR-R10 | NEG-001 vs NEG-002 vs no-grant and pending-deletion cases produce equal bodies and statuses. | Diff test excluding `request_id`; latency distributions compared for gross differences |
| ERR-R11 | No content or secrets in error bodies or logs. | Canary scan after fuzzing and failure injection finds none (DATA-R03) |
| ERR-R12 | Failure injection for each row in s.6. | Each produces the stated status/state and a manual-entry path |
| ERR-R13 | Debug mode off in non-local environments. | Config inspection |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ERR-K01 | Timing side channel on 404 paths. | Same code path for miss and no-grant; measure; accept residual (not a perfect defence) |
| ERR-K02 | Framework default error pages leak versions. | Override all handlers; ERR-R09 test |
| ERR-K03 | Excess 404s hamper support. | `request_id` plus audit event with true reason code; support asks for id only |
| ERR-K04 | Users misread `extraction_failed` as a product failure. | Squad 3 UX copy; manual entry always offered |

## 10. Dependencies and cross-references

[api-contracts.md](api-contracts.md), [api-design-standards.md](api-design-standards.md), [database-design.md](../data/database-design.md), [data-lifecycle.md](../data/data-lifecycle.md), [integration-inventory.md](../integrations/integration-inventory.md), [threat-model.md](../security/threat-model.md), [abuse-cases.md](../security/abuse-cases.md), [security-principles.md](../security/security-principles.md). Depends on A10 (failure reason codes, retry policy), A15 (login errors, step-up, audit), A05 (framework error hooks).

## 11. Open questions

OQ-E1 Should the client see a distinct "workspace suspended" message (ERR-006) or ERR-004 for delegates? A15/A14. OQ-E2 Is latency equalisation worth more than the grant-first ordering? Decide after measurement. OQ-E3 Retry counts and backoff for providers (A10).

## 12. Verification method

Failure-injection tests, equal-body diff tests, framework-handler tests, log canary scans. None run.
