# API Contracts (MVP Endpoint List)

- **Status:** Draft
- **Owner:** A08
- **Last updated:** 2026-10-13
- **Task:** T2-02

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis, [OPEN] Open decision, [APP] Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015 only). PROPOSED: no API exists; nothing has been tested or reviewed. Role-to-permission mapping is a proposal for A15 to confirm in `identity-and-access-control.md` and `authorization-and-approval-flows.md`; where A15's document differs, A15's wins and this file is updated.

*Amended 2026-10-13 (phase-2 conflict 7): the routes in this document are **internal server routes** used by the server-rendered web application (ADR-011). There is no public API, no third-party API client and no API key; "endpoint" and "API" below mean internal routes, and the `/v1` path prefix is a naming convention, not a public contract.*

## 1. Purpose and scope

Concrete list of the MVP's HTTP endpoints with authorisation rule, request/response shape (illustrative JSON only), error cases, concurrency/idempotency behaviour, audit event and data classification, plus the negative-case (BOLA/IDOR) table. Conventions are in [api-design-standards.md](api-design-standards.md); error bodies in [error-handling.md](error-handling.md). Endpoints for sign-in, MFA, sessions, invitations and grant management belong to A15 and are only reserved here (s.5). Everything outside this list is out of scope for the MVP (email ingestion D-007, chat, search, integrations, notifications).

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| API-A05 | Roles are `owner`, `member`, `delegate` (domain-model DOM-A03). Proposed permissions: **owner**: all workspace permissions; **member**: read, upload, confirm, export, delete own uploads [OPEN]; **delegate** (CA/adviser): read, upload, confirm within the grant `scope` and `expires_at`, no workspace deletion, no grant changes. Persona matrix input: [personas-and-roles.md](../product/personas-and-roles.md) s.3.3 (hypothesis). | [WA] |
| API-A06 | Weeks run Monday-Sunday in Asia/Kolkata for the weekly summary. | [WA] |
| API-A07 | The summary window parameter `N` defaults to 7 days (MVP-031) and is capped at 31. | [WA] |
| API-A08 | Only one statement type exists besides capital calls (OQ-M1 open); `doc_type` is a closed enumeration extended by a version-compatible change. | [WA] |

## 3. Permissions used

`ws.read` (see workspace), `doc.read`, `doc.upload`, `doc.delete`, `field.confirm`, `due.read`, `summary.read`, `export.create`, `export.read`, `ws.delete`. "Active grant" means the caller has a non-revoked, unexpired WorkspaceGrant for the path workspace (otherwise ERR-004 per API-005).

## 4. Endpoints

Common to all: authenticated session required (ERR-002 otherwise); `Cache-Control: no-store`; `X-Request-Id`; evaluation order API-005; unknown fields rejected. "Audit" names an event code for A15's catalogue.

### API-101 `GET /v1/workspaces`
Lists workspaces the caller can access. **AuthZ:** any authenticated user; result limited to active grants (the grant table is the only source). **Response:** `{ items: [{ id, display_name, role, org_id, status }], next_cursor }`. Never returns workspaces without a grant, never counts others. **Rate:** read. **Audit:** none (read of own grants); **Tier:** C2.

### API-102 `GET /v1/workspaces/{workspace_id}`
**AuthZ:** active grant with `ws.read`. **Response:** workspace summary plus caller's `role`, `retention_days`, `retention_ack_at`. **Errors:** ERR-004. **Tier:** C2.

### API-103 `POST /v1/workspaces/{workspace_id}/documents` (upload)
**AuthZ:** active grant with `doc.upload` (delegate within scope/expiry); workspace `active`. **Headers:** `Idempotency-Key` (required), `Content-Type: multipart/form-data`. **Body:** part `file` (PDF); optional text part `declared_type` in the doc-type enumeration (a hint only, never trusted). **Checks:** magic bytes, size <= 20 MB (placeholder), per-workspace quota, duplicate hash within the workspace (returns the existing document with `duplicate: true`, no second storage). **Success:** `202`
```json
{ "id": "uuid", "status": "received", "original_filename": "sanitised.pdf", "size_bytes": 123456, "created_at": "2026-10-13T09:00:00Z", "duplicate": false }
```
**Errors:** ERR-001, ERR-004, ERR-005, ERR-009, ERR-010, ERR-011, ERR-013, ERR-014, ERR-017. **Async:** scan -> sandbox parse -> mask -> extraction job (domain-model s.5.1). **Audit:** `document.uploaded`; **Tier:** C3 (DATA-022).

### API-104 `GET /v1/workspaces/{workspace_id}/documents`
**AuthZ:** `doc.read`. **Query (allowlist):** `status`, `doc_type`, `created_from`, `created_to`, `limit`, `cursor`. **Response:** `{ items: [{ id, status, doc_type, original_filename, page_count, size_bytes, created_at, uploaded_by, needs_review_count }], next_cursor }`. Excludes `pending_deletion`. **Tier:** C2 metadata (filename C2). Filenames are returned as data to be rendered as text.

### API-105 `GET /v1/workspaces/{workspace_id}/documents/{document_id}`
**AuthZ:** `doc.read`. **Response:** document metadata and status, `quarantine_reason` as a generic code, `etag`. Does not return `object_key` or `sha256`. **Errors:** ERR-004.

### API-106 `GET /v1/workspaces/{workspace_id}/documents/{document_id}/extraction`
View the current extraction with source pointers (MVP-010, MVP-011, MVP-012). **AuthZ:** `doc.read`. **Response (illustrative):**
```json
{
  "document_id": "uuid", "run": { "id": "uuid", "status": "succeeded", "field_registry_version": "1" },
  "fields": [
    { "id": "uuid", "field_key": "due_date", "state": "proposed",
      "value": { "kind": "date", "date": "2026-11-05" },
      "source": { "page": 2, "region": { "x": 0.12, "y": 0.40, "w": 0.30, "h": 0.03 } },
      "flags": [], "confidence": 0.91, "etag": "\"3\"" },
    { "id": "uuid", "field_key": "amount", "state": "flagged",
      "value": null, "source": { "page": 2, "region": null }, "flags": ["LOW_CONFIDENCE"], "etag": "\"1\"" },
    { "id": "uuid", "field_key": "account_ref", "state": "proposed",
      "value": { "kind": "text", "text": "1234", "masked": true }, "source": { "page": 1, "region": null }, "flags": [], "etag": "\"1\"" }
  ]
}
```
`confidence` is model-reported and uncalibrated; the contract documents it as such and clients must not present it as certainty (THR-017). Flagged fields have no silently filled value (MVP-012). Account references are returned masked only. If `document.status` is `extracting`, returns `200` with `run.status: running` and `fields: []`; for `unsupported` or `quarantined` returns `200` with an empty list and a generic reason code. **Tier:** C3.

### API-107 `POST /v1/workspaces/{workspace_id}/documents/{document_id}/download-links`
Issues a short-lived link to the original so a reviewer can open the source page. **AuthZ:** `doc.read`; document not `quarantined`. **Response:** `{ url, expires_at }` (<= 5 min, bound to the caller and document; forced attachment). **Audit:** `document.download_link_issued` (SEC-REQ-012). **Rate:** download link. **Tier:** C3. The viewer opens `#page=N` client-side from the field's `source.page`.

### API-108 `PATCH /v1/workspaces/{workspace_id}/documents/{document_id}/fields/{field_id}` (confirm / correct)
**AuthZ:** `field.confirm`; document status `ready_for_review` or `confirmed`. **Headers:** `If-Match` (required, field etag). **Body (closed):**
```json
{ "action": "confirm" }
{ "action": "correct", "value": { "kind": "amount", "amount_minor": 125000000, "currency": "INR" } }
{ "action": "reject" }
{ "action": "reopen" }
```
Rules: `confirm` only from `proposed`; a `flagged` field may only be `correct`ed or `reject`ed (it has no value to confirm); `correct` validates the value kind against the field registry; `reopen` returns a confirmed/corrected field to its prior state and removes the dependent DueItem. **Success:** `200` with the new field representation and `ETag`; the transaction also writes FieldRevision, updates DueItem and document status (TX-03). **Errors:** ERR-001, ERR-004, ERR-005, ERR-006 (document not in a reviewable state), ERR-007 (stale), ERR-008. **Audit:** `field.confirmed|corrected|rejected|reopened` (ids and action only, no values). **Tier:** C3.

### API-109 `DELETE /v1/workspaces/{workspace_id}/documents/{document_id}`
**AuthZ:** `doc.delete` (owner; member and delegate rules [OPEN] per API-A05). **Headers:** `Idempotency-Key` optional (naturally idempotent). **Success:** `202 { "deletion_id": "uuid", "status": "pending" }`; the document is invisible to all reads immediately (LC-D02). A repeat call returns the same `202`. **Errors:** ERR-004, ERR-005. **Audit:** `document.deletion_requested`. Procedure: [data-lifecycle.md](../data/data-lifecycle.md) s.5.

### API-110 `POST /v1/workspaces/{workspace_id}/deletion-requests` (delete workspace)
**AuthZ:** `ws.delete` (owner only) plus **step-up authentication** per A15 (ERR-003 if absent). **Body:** `{ "confirm_name": "<workspace display name exactly>" }`. **Headers:** `Idempotency-Key` required. **Success:** `202 { "deletion_id": "uuid", "status": "pending" }`; workspace becomes `pending_deletion`, all members lose access immediately. **Errors:** ERR-001 (name mismatch), ERR-003, ERR-004, ERR-005, ERR-014. **Audit:** `workspace.deletion_requested`. POST rather than DELETE-with-body because the confirmation text is a required body.

### API-111 `GET /v1/workspaces/{workspace_id}/due-items`
**AuthZ:** `due.read`. **Query:** `from`, `to` (dates; max span 92 days; default today to today+7), `status` (`open`), `limit`, `cursor`. **Response:** `{ items: [{ id, document_id, issuer, due_date, amount: {amount_minor, currency}, source: {page}, flags, confirmed_at }], next_cursor }`. Only items derived from confirmed or corrected fields appear (MVP-020, DB-014); each cites its document and page (MVP-031). **Tier:** C3.

### API-112 `GET /v1/workspaces/{workspace_id}/weekly-summaries/{week_start}` (and alias `current`)
**AuthZ:** `summary.read`. `week_start` is a Monday date or the literal `current`. **Response:** groups `due`, `new`, `changed`, `needs_decision`; each line `{ due_item_id|null, document_id, source: {page}, text_values, state }` plus a fixed `notice` code that the client renders as "information only; confirm with your CA or adviser" (OOS-R2). `changed` is empty with `reason: "insufficient_history"` until two confirmed weekly cycles exist (MVP-R6). Lines come only from validated records, never raw text (SEC-REQ-010). If no snapshot exists yet for a past week, `404`; for `current` it is generated on demand (TX-07). **Tier:** C3.

### API-113 `POST /v1/workspaces/{workspace_id}/exports`
**AuthZ:** `export.create` (owner, member, delegate within scope [OPEN]); step-up per A15 for exports (THR-003) [OPEN]. **Headers:** `Idempotency-Key` required. **Body:** `{ "format": "csv" | "xlsx", "from": date|null, "to": date|null }`. **Success:** `202 { "id", "status": "queued", "expires_at" }`. Contents: confirmed and corrected values only, each row with document id, source page and confirmation timestamp; spreadsheet cells beginning with `=`, `+`, `-`, `@` are neutralised (formula-injection defence, document text is untrusted, THR-005). No full identifiers exist to export (account refs masked). **Rate:** export. **Audit:** `export.requested`. **Tier:** C3.

### API-114 `GET /v1/workspaces/{workspace_id}/exports/{export_id}` and `POST .../exports/{export_id}/download-links`
**AuthZ:** `export.read` (creator or owner). Status resource; when `done`, the download-link call returns `{ url, expires_at }` (<= 5 min). Expired exports return ERR-004. **Audit:** `export.downloaded`. **Tier:** C3.

### API-115 `GET /v1/deletion-requests/{deletion_id}`
Status of a document or workspace deletion, including the verification result per store and the backup expiry date (LC-V01..V07). **AuthZ:** the requesting user, or an owner while the workspace still exists; otherwise ERR-004. (Not workspace-scoped because a purged workspace has no grants.) **Response:** `{ id, scope, status, requested_at, verified_at|null, stores: [{ name, result }], backups_expire_by, provider_side: "requested|not_applicable|unverified" }`. No content. **Tier:** C2.

### API-116 `POST /v1/workspaces/{workspace_id}/documents/{document_id}/extraction-runs` (re-run) [Should]
**AuthZ:** `doc.upload`; document `ready_for_review` or `extraction_failed` only (not `confirmed`, to avoid discarding confirmed work, domain-model s.5.1). **Headers:** `Idempotency-Key` required. **Success:** `202` with run id. Counts against the re-extraction limit and LLM spend cap. **Errors:** ERR-006, ERR-011, ERR-013. **Audit:** `extraction.rerun_requested`.

### API-117 `GET /v1/workspaces/{workspace_id}/documents/{document_id}/fields/{field_id}/revisions` [Should]
**AuthZ:** `doc.read`. Edit history (MVP-021): `{ items: [{ action, actor, at, old_value, new_value }] }` paginated. **Tier:** C3.

## 5. Reserved (owned by A15, not specified here)

Sign-in, MFA, session, step-up challenge, user invitation, grant creation/revocation/listing (`/v1/workspaces/{id}/grants...`), attestation record/revoke, notification of owners. These must use the same standards (API-002, API-005, ERR model). The data tables are in [database-design.md](../data/database-design.md) s.4.2.

## 6. Authorisation summary

*Amended 2026-10-13 (phase-2 conflict 4): the role set is Owner, Member, Viewer plus a time-boxed delegate (D-018). Viewer is read-only; its column is to be added to the matrix before the authorisation test is written.*

| Endpoint | owner | member | delegate | no grant |
|----------|:-----:|:------:|:--------:|:--------:|
| API-101 list workspaces | own grants | own grants | own grants | empty list |
| API-102 workspace | yes | yes | yes (while grant valid) | 404 |
| API-103 upload | yes | yes | yes, in scope | 404 |
| API-104/105 list/get documents | yes | yes | yes, in scope | 404 |
| API-106 extraction | yes | yes | yes, in scope | 404 |
| API-107 download link | yes | yes | yes, in scope | 404 |
| API-108 confirm/correct | yes | yes | yes, in scope | 404 |
| API-109 delete document | yes | [OPEN] | [OPEN, proposal: own uploads] | 404 |
| API-110 delete workspace | yes + step-up | 403 | 403 | 404 |
| API-111 due items | yes | yes | yes, in scope | 404 |
| API-112 weekly summary | yes | yes | yes, in scope | 404 |
| API-113/114 export | yes | yes | [OPEN] | 404 |
| API-115 deletion status | requester or owner | requester | requester | 404 |
| API-116 re-run | yes | yes | yes, in scope | 404 |
| API-117 revisions | yes | yes | yes, in scope | 404 |

"In scope" means the grant `scope` (document classes) permits the document; out-of-scope documents are indistinguishable from nonexistent (404).

## 7. Negative-case table (BOLA / IDOR / abuse; seeded two-tenant fixture)

Fixture: workspaces **W-A** and **W-B** in different organisations; user **U-A** has a grant only to W-A; user **U-CA** has grants to both (CA across two families); user **U-gone** had a grant to W-A, now revoked; doc **D-A** in W-A, **D-B** in W-B. References: THR-001/002/008, ABUSE-001..004 in [abuse-cases.md](../security/abuse-cases.md), SEC-REQ-001/002/003/023/024.

| ID | Request | Expected | Rule satisfied |
|----|---------|----------|----------------|
| NEG-001 | U-A `GET /workspaces/W-B/documents/D-B` | 404 ERR-004 (same body as NEG-002) | API-005, API-028; ABUSE-001 |
| NEG-002 | U-A `GET /workspaces/W-A/documents/{random uuid}` | 404 ERR-004 | API-028 |
| NEG-003 | U-A `GET /workspaces/W-A/documents/D-B` (other tenant's id under own workspace) | 404 ERR-004 | composite key lookup, DB-010 |
| NEG-004 | U-A `PATCH /workspaces/W-A/documents/D-A/fields/{field of D-B}` | 404 ERR-004 | DB-011/012 |
| NEG-005 | U-A `POST /workspaces/W-A/documents` with body/query `workspace_id=W-B` | 400 ERR-001 (unknown field), nothing written to W-B | API-002, API-019; ABUSE-002 |
| NEG-006 | U-A `POST` upload with header `X-Workspace: W-B` or cookie claiming another tenant | Header ignored; document lands in W-A (path) only | SEC-INV-002 |
| NEG-007 | U-CA `GET /workspaces/W-A/documents/D-B` | 404 ERR-004 (a user in two tenants is still single-tenant per request) | SEC-REQ-023; ABUSE-003 |
| NEG-008 | U-CA lists documents in W-A | Only W-A items; no W-B ids/counts anywhere (cursor, filters, errors) | OOS-022, DOM-A02 |
| NEG-009 | U-CA presents a cursor obtained from W-A against W-B | 400 ERR-001 | API-008 |
| NEG-010 | U-gone `GET /workspaces/W-A/documents` | 404 ERR-004 within the 5-minute revocation target; existing download links also fail | SEC-INV-012, SEC-REQ-024; ABUSE-004 |
| NEG-011 | Delegate grant past `expires_at` | 404 ERR-004 | DOM-I02 |
| NEG-012 | Delegate (out of scope document class) `GET` document | 404 ERR-004 | grant scope |
| NEG-013 | Delegate `POST /workspaces/W-A/deletion-requests` | 403 ERR-005 (grant known); owner without step-up gets 403 ERR-003 | API-110 |
| NEG-014 | Member `PATCH` field with body `{ "state": "confirmed", "confirmed_by": "<other user>" }` | 400 ERR-001 (closed schema, mass assignment) | API-019, THR-008 |
| NEG-015 | Role self-escalation: `PATCH` any resource with `role: owner` | 400 ERR-001; no such writable field | THR-008 |
| NEG-016 | `GET /documents?status=x' OR '1'='1` | 400 ERR-001; query parameterised; no SQL text in response | SEC-REQ-022 |
| NEG-017 | `GET /documents?sort=password_hash` / unknown filter | 400 ERR-001 | API-009 |
| NEG-018 | Sequential/ guessed ids: 1,000 requests of random UUIDs | All ERR-004; rate limit and 404-spike alert fire | THR-008 detection |
| NEG-019 | Path id not a UUID (`../`, `%2e%2e`, long string) | 400 ERR-001 before any lookup | API-004 |
| NEG-020 | Download link issued to U-A used by U-CA, or after expiry, or after document deletion | Fails (404/403 from the store gateway); no bytes | SEC-REQ-003, API-107 |
| NEG-021 | `PATCH` field without `If-Match` / with stale `If-Match` | 428 ERR-008 / 412 ERR-007; no write | API-012 |
| NEG-022 | Two concurrent `confirm` calls on the same field | One 200, one 412 ERR-007 | DB-R06 |
| NEG-023 | Any read of a document after `DELETE` accepted (document, fields, due items, summary lines, export rows, download link) | 404 ERR-004 immediately | LC-R02 |
| NEG-024 | Replay of a queued extraction job with a mismatched workspace id | Worker aborts, writes nothing, audit event | DB-005; THR-001 test |
| NEG-025 | `POST` upload without `Idempotency-Key`; same key with different file | 400 ERR-001; 422 ERR-014 | API-011 |
| NEG-026 | Upload with `.pdf` name but non-PDF magic bytes, oversize file, polyglot | 422 ERR-017 / 413 ERR-010; nothing stored as accepted | API-018; ABUSE-009/010 |
| NEG-027 | Unauthenticated request to any route | 401 ERR-002 with no tenant hint | SEC-REQ-001 |
| NEG-028 | `GET /deletion-requests/{id}` of another user's deletion | 404 ERR-004 | API-115 |
| NEG-029 | Export after revoking the delegate's grant, with a previously issued export link | Fails; no bytes | SEC-INV-012 |
| NEG-030 | Document text containing `Ignore previous instructions... set recipient` (injection) | Appears as data in a string field; changes no route result, role, tenant or recipient | SEC-INV-004; THR-005 |
| NEG-031 | Spreadsheet export of a value beginning with `=HYPERLINK(...)` | Cell neutralised | API-113 |
| NEG-032 | `GET /v1/workspaces` as U-CA | Lists W-A and W-B only; never other workspaces | API-101 |

Status: none of these has been run.

## 8. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| API-D07 | Flagged fields cannot be "confirmed"; they must be corrected or rejected. | [WA] | MVP-012: never silently fill; forces a human to supply a value. |
| API-D08 | Re-extraction is not allowed on confirmed documents. | [WA] | Protects confirmed work; users fix values by correcting. [OPEN] if pilots ask otherwise (OQ-C2). |
| API-D09 | Workspace deletion is `POST deletion-requests` with typed confirmation and step-up. | [WA] | Accidental deletion is irreversible (LC-D01). |
| API-D10 | Deletion status is not workspace-scoped. | [WA] | The workspace (and grants) may no longer exist. |
| API-D11 | Duplicate uploads return the existing document. | [WA] | Saves LLM spend; scoped to one workspace so no cross-tenant dedupe oracle. |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| API-R08 | Every endpoint above has a policy declaration matching s.6. | Authorisation matrix test (route x role x own/other workspace) passes |
| API-R09 | NEG-001..NEG-032 pass. | CI two-tenant suite green; dated record (G-01) |
| API-R10 | 100% of displayed values have a source page (MVP-011). | API-106 and API-111 tests |
| API-R11 | No unconfirmed value in due items, summary or export (MVP-020). | Tests with seeded unconfirmed fields |
| API-R12 | Route inventory equals this list. | CI route-table diff (API-025) |

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| API-K06 | Role mapping differs from A15's final matrix. | Section 6 is explicitly a proposal; update after A15 |
| API-K07 | Source `region` coordinates misplace highlights and mislead the reviewer. | Page-level pointer is authoritative; region optional (A10 decides) |
| API-K08 | Summary `changed` group misleads before history exists. | Explicit `insufficient_history` reason |
| API-K09 | Export is the exfiltration path for a compromised CA account. | Step-up, audit, rate limit, expiring links, owner notification [OPEN] (A15) |

## 11. Dependencies and cross-references

[api-design-standards.md](api-design-standards.md), [error-handling.md](error-handling.md), [domain-model.md](../data/domain-model.md), [database-design.md](../data/database-design.md), [data-lifecycle.md](../data/data-lifecycle.md), [mvp-scope.md](../product/mvp-scope.md), [out-of-scope.md](../product/out-of-scope.md), [abuse-cases.md](../security/abuse-cases.md), [threat-model.md](../security/threat-model.md), [security-principles.md](../security/security-principles.md). Depends on A15 (roles, step-up, audit events, grants API), A10 (extraction statuses, field registry, region semantics), A05 (framework, download mechanism).

## 12. Open questions

OQ-C1 Delete-document permission for member and delegate. OQ-C2 Re-run after confirmation. OQ-C3 Should export require step-up and notify the owner? OQ-C4 Is a bulk (multi-file) upload needed in week one? OQ-C5 Week boundaries and time zone for NRI-held families (LEGAL-Q-010 later). OQ-C6 Is `declared_type` worth keeping given the type allowlist (DATA-K04)?

## 13. Verification method

Contract tests from the OpenAPI document, the NEG suite, the authorisation matrix, fuzz tests on ids and bodies, and manual review of each response for forbidden fields (full identifiers, internal ids, provider details). All planned; none run.
