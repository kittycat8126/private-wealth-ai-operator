# Milestone 1: Local Vertical Slice

- **Status:** Implemented and tested locally on 2026-10-13 (131 automated tests pass: 57 backend, 74 extraction). Not independently reviewed. AC-01 and AC-12 only partly evidenced; see report.
- **Owner:** Chief AI Orchestrator
- **Last updated:** 2026-10-13

## Objective
A local-only, working slice of the narrow MVP (D-008): a user uploads a PDF into a family workspace, the system extracts a fixed field set using a **fake** LLM provider, a human reviews and confirms each value, and every step is permission-checked and audited. Runs on the founder's machine only. No real LLM provider, no internet exposure, no third-party documents.

## In scope
1. Django (LTS) project, Python 3.13, PostgreSQL 17 in Docker on port 5433 (separate from any existing local Postgres), `docker-compose.yml`, `.env.example`, pinned requirements.
2. Tenancy and authorization core (ADR-003, ADR-010, A15 docs): workspace = tenant, memberships with Owner/Member/Viewer plus time-boxed delegate, one policy module issuing a `TenantScope`, PostgreSQL row-level security with a non-owner application role, composite `(workspace_id, id)` foreign keys, workspace `data_class` of synthetic / own_family / third_party (D-010, D-014).
3. Audit events written in the same transaction as the action, insert-only (A15 audit-logging).
4. Upload path: content-based PDF check (not extension or MIME), size and page limits, quarantine then accept, files stored outside git in an ignored directory, hash recorded. Interim text extraction in a subprocess with timeout and memory limit; this is NOT the final network-less sandbox (documented as a limitation).
5. Extraction core (pure Python, A10 docs): masker (Aadhaar, PAN, account/folio numbers become tokens, fail-closed with residual scan), field schema for capital-call notices, validators (schema, quote-on-cited-page, value-from-quote, dates, INR with lakh/crore, bank-detail change detection by hash and last-4), LLM gateway with a refusal gate on data class and a **fake provider**, and a synthetic capital-call PDF generator. No real provider is wired.
6. Review loop: server-rendered pages to log in, pick a workspace, upload, see extracted fields with the source page quote, confirm or edit. Review states Unverified / Flagged / Not read / Confirmed / Edited. No numeric confidence. No bulk confirm for amount, due date or bank-detail fields.
7. Tests and checks: tenant-isolation canary, authorization matrix subset, masking canaries, gateway refusal gate, upload limit and malformed-file tests, audit-in-transaction test, confirm-flow tests, pre-commit hook intact.

## Explicitly out of scope (see `bucket.md` and later milestones)
MFA and passkeys, internet deployment, real LLM provider, hardened network-less sandbox, malware scanner, weekly due-items page, second document type, spreadsheet export, break-glass operator access, per-tenant keys, email of any kind.

## Acceptance criteria
| ID | Criterion | Evidence required |
|----|-----------|-------------------|
| M1-AC-01 | `docker compose up` and one documented command bring up the app and DB locally from a clean checkout | Command output pasted in the report |
| M1-AC-02 | User in workspace A cannot read, list, confirm or upload into workspace B by any route; direct ID guessing returns the same response as a nonexistent ID | Passing tenant-isolation tests including a user who belongs to two workspaces |
| M1-AC-03 | Database-level protection: with the application role, a query with no workspace set returns zero rows from tenant tables; composite foreign keys reject cross-tenant references | Passing DB tests |
| M1-AC-04 | A workspace of data class `third_party` can never reach the gateway; a `synthetic` or `own_family` workspace reaches only the fake provider in M1 | Passing gateway tests |
| M1-AC-05 | Aadhaar, PAN and account-number canaries never appear in the text passed to the provider; masking failure blocks the call | Passing canary tests |
| M1-AC-06 | Every extracted value carries a page and verbatim quote verified against the page text; unverifiable values are Flagged | Passing validator tests |
| M1-AC-07 | A changed beneficiary account last-4 or IFSC versus the prior confirmed notice is flagged by code, not by the model | Passing bank-detail tests |
| M1-AC-08 | Amount, due date and bank-detail fields cannot be bulk-confirmed; a Viewer cannot confirm | Passing authorization and UI-flow tests |
| M1-AC-09 | Every state-changing action writes an audit event in the same transaction; failure of the audit write fails the action | Passing audit tests |
| M1-AC-10 | Uploads that are not real PDFs, exceed limits, or contain active content are rejected | Passing upload tests with malformed and oversize samples |
| M1-AC-11 | No real documents, secrets or PAN/Aadhaar-like values are committed; the hook still blocks probes | Hook probe re-run, `git ls-files` check |
| M1-AC-12 | A manual end-to-end run on a synthetic PDF succeeds in the browser | Notes of the run; no screenshot is claimed unless taken |

## Threat scenarios reviewed for this milestone
THR-001 cross-tenant exposure, THR-008 BOLA/IDOR, THR-004 malicious uploads (partly, interim parser), THR-005 prompt injection (document text treated as data; no tools), THR-017 wrong extraction trusted (confirmation and flags), THR-016 changed bank details, THR-011 secrets in source or logs.

## Known limitations carried by this milestone
Interim parser is not isolated; no MFA; no malware scanning; fake provider only so extraction quality is not measured; accuracy targets from MVP-S2 cannot be evaluated until a real provider is approved and verified (TEST-192).

## Next
Milestone 2 candidates: MFA and passkeys, hardened sandbox, real provider after diligence, first own/family real-document run (QG-S1).
