# Unit and Integration Tests

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels: VF / WA / HYP / OPEN / APP as in [testing-strategy.md](testing-strategy.md). All tests are **PROPOSED, not written, not run**.

## 1. Purpose and scope

Defines the unit, integration, API contract, negative and migration tests (TEST-001 to TEST-099) that turn the acceptance criteria of [mvp-scope](../product/mvp-scope.md) (MVP-xxx) and [jobs-to-be-done](../product/jobs-to-be-done.md) (WR-xxx) into automated checks. Security-boundary tests (authorization, tenant isolation, upload hostility) are in [security-test-plan.md](security-test-plan.md); journeys in [end-to-end-tests.md](end-to-end-tests.md); extraction accuracy in [ai-evaluation-tests.md](ai-evaluation-tests.md).

## 2. Assumptions

- UT-A01 (WA) D-016 architecture: modular monolith, PostgreSQL, object storage, DB-backed queue, thin LLM interface. Integration tests use a real PostgreSQL and a local object-store substitute; the LLM is a fake provider returning canned JSON.
- UT-A02 (VF) The field set is not final (OQ-M1). Field-level tests read the field list from one fixture table (document type, issuer, folio/account reference, notice date, amount, currency, due date, instruction reference, plus payee/beneficiary account suffix/IFSC per TS-C03).
- UT-A03 (WA) A08 will publish the API and data model; contract tests (section 6) wait for them.

## 3. Conventions

- Test ID format `TEST-nnn`. Level per [testing-strategy.md](testing-strategy.md) section 4 (A1 runs on every commit).
- Fixtures are synthetic (see [test-data-management.md](test-data-management.md)); no test reads the network or a real LLM.
- Each test names the requirement it proves. A requirement with no test is listed as a gap in section 10.
- Security-relevant tests are written to be seen failing once against a deliberately broken build.

## 4. Unit tests

| Test | Proves | Reqs | Lvl |
|------|--------|------|-----|
| TEST-001 File validator: magic bytes, extension, declared vs detected type; non-PDF rejected with a clear message | Upload allowlist | MVP-001, SEC-REQ-006 | A1 |
| TEST-002 Limit checks: size, page count, decompressed size, expansion ratio, boundary values (limit, limit+1) | Limits enforced before parsing | MVP-001, SEC-REQ-006 | A1 |
| TEST-003 Amount and date parsing: lakh grouping (1,25,000), crore, decimal comma/point, negative, INR/USD/other currency, 31-Feb, two-digit years, DD/MM vs MM/DD | No silent mis-parse | ABUSE-013, SEC-REQ-009 | A1 |
| TEST-004 Due-window logic: item due day 0, day N, day N+1, past due, timezone (IST) midnight | Window correct | MVP-031 | A1 |
| TEST-005 Output-schema validator: extra field, missing field, wrong type, over-length string, markdown/HTML/URL in a text field, nested object | Strict schema, model output is data | SEC-INV-005, SEC-REQ-008 | A1 |
| TEST-006 Masking and redaction: PAN, Aadhaar (any form), account/folio, in text and in structured values; idempotent; does not alter amounts and dates | Masking before LLM and in logs | DATA-040/041, SEC-INV-010 | A1 |
| TEST-007 Counterparty detail comparison: changed beneficiary account suffix, IFSC, UPI handle, payee; formatting-only differences ignored; first-time counterparty marked "new" | Fraud flag logic | SEC-REQ-011, WR-003, ABUSE-011 | A1 |
| TEST-008 Confirmation state machine: extracted, flagged, confirmed, edited, rejected; illegal transitions rejected; unconfirmed values never selected by sheet or summary queries | Human confirms every value | MVP-020, WR-002, SEC-INV-008 | A1 |
| TEST-009 Sheet totals equal the sum of confirmed values (property test over random sets, including zero and negative rows) | Sheet correctness | MVP-030 | A1 |
| TEST-010 Summary composition (property test): every confirmed item due inside the window appears exactly once; none outside; "New" and "Changed since last confirmed week" classes disjoint; every line carries a source reference | Zero missed items by construction | MVP-031, MVP-S3, WR-005 | A1 |
| TEST-011 Duplicate and amended notice detection yields an exception item, not a silent merge | WR-004 | WR-004 | A1 |
| TEST-012 Provenance: any value without document and page is rejected at write time and cannot be rendered | 100% source reference | MVP-011, SEC-INV-008 | A1 |
| TEST-013 Low-confidence or missing field becomes a flag, never a default value | No silent fill | MVP-012 | A1 |
| TEST-014 Log redaction: allowlisted fields only; canary values in payloads never reach the log sink | Logging hygiene | SEC-REQ-014, ABUSE-016 | A1 |
| TEST-015 Quota arithmetic: per-tenant uploads, pages, spend; boundary and rollover | Quota logic | SEC-REQ-026 | A1 |
| TEST-016 Edit history records who, when, old and new value, and cannot be altered through the edit API | Edit trail | MVP-021 | A1 |
| TEST-017 Retention notice must be acknowledged before the first upload is accepted | Consent before upload | MVP-042 | A1 |
| TEST-018 Unsupported document type is marked "not supported", not guessed | Scope boundary | MVP-002 | A1 |
| TEST-019 Spreadsheet export neutralises cells starting with =, +, -, @ and tab/CR (formula injection from document text) | Safe export | SEC-REQ-022 (no ABUSE case yet; suggest A11 add) | A1 |

## 5. Integration tests (real database and object store, fake LLM)

| Test | Proves | Reqs | Lvl |
|------|--------|------|-----|
| TEST-020 Data layer requires a tenant argument; a query run without tenant context returns nothing; database-level isolation (second layer) blocks a deliberately unscoped query | Tenant scoping at data layer | SEC-REQ-002, SEC-INV-002 | A1 |
| TEST-021 Pipeline: upload, validation, sandboxed parse (stub), fake-LLM extraction, validated record with provenance, flagged items | Core flow works | MVP-001, 010, 011 | A1 |
| TEST-022 Queue: job carries tenant and document ids; at-least-once retry is idempotent (no duplicate records); a crashing job does not stop other tenants' jobs | Job safety | SEC-INV-002, ABUSE-009 | A1 |
| TEST-023 Signed download link: bound to user, expires, fails for another user and after expiry (clock is injected) | No public file URLs | SEC-REQ-003 | A1 |
| TEST-024 LLM adapter contract: exactly one document per call; no tools parameter; instructions and data in separate channels; masked payload; output length cap; response cache absent or tenant-keyed with TTL | AI boundary | SEC-REQ-008, SEC-INV-006, RET-005 | A1 |
| TEST-025 Audit: each scripted action (login, upload, view, download, export, role change, deletion) writes an event with ids and no content; the application role cannot update or delete audit rows | Audit trail | SEC-REQ-012, SEC-INV-009 | A1 |
| TEST-026 Provider failure: timeout, 429, malformed JSON and empty output end in a visible "extraction failed, enter manually" state; no partial record is shown as extracted | Graceful AI failure | MVP-012, THR-014 mitigation | A1 |
| TEST-027 Export: sheet contains only the caller's tenant, only confirmed rows, each row linked to its source | Export scoping | MVP-030, SEC-INV-003 | A1 |
| TEST-028 Deletion planner enumerates every store that holds a document's data (originals, text, records, caches, logs, derived summaries) and the real deletion removes them (detail and canary test: TEST-602) | Deletion completeness | MVP-041, SEC-REQ-017 | A1 |
| TEST-029 Multi-week state: week 1 confirmed set, week 2 upload with one changed amount yields "Changed since last confirmed week"; week 1 alone yields none (label: available from week 2) | "Changed" logic | MVP-031, MVP-R6 | A1 |

## 6. API contract tests

Depend on A08's API specification (not yet written). Until then these are placeholders by ID only; they are specified so the spec is written testable.

| Test | Proves | Reqs | Lvl |
|------|--------|------|-----|
| TEST-030 Every endpoint conforms to the published schema for success and error responses; undocumented fields fail the test | Contract fidelity | SEC-REQ-022 | A1 |
| TEST-031 Forbidden and not-found responses have identical status family, body shape and comparable timing for other-tenant objects | No existence oracle | ABUSE-001 | A1 |
| TEST-032 Write endpoints accept only an allowlist of fields; extra `tenantId`, `role`, `confirmed`, `verified` fields are ignored or rejected and never stored | Mass assignment | ABUSE-002, SEC-INV-002 | A1 |
| TEST-033 Breaking-change detector compares the current spec to the last released spec and fails on removed fields or changed types without a version bump | Drift | TS-R05 | A1 |
| TEST-034 Error responses contain no stack traces, SQL, file paths or document text | No verbose errors | SEC-REQ-022 | A1 |

## 7. Negative and boundary tests

| Test | Input | Expected | Reqs | Lvl |
|------|-------|----------|------|-----|
| TEST-050 | Empty file, zero-page PDF, truncated PDF, corrupt cross-reference table | Rejected or flagged, worker survives | SEC-REQ-006 | A1 |
| TEST-051 | PDF with password and none supplied; wrong password; correct password | "Password needed" state; no value; correct password works and is not stored or logged (see TEST-125) | ASM-007, SEC-REQ-007 | A1 |
| TEST-052 | Text-less page (image only) | Flagged "unreadable", not guessed (scanned input is out of scope, OOS-015) | MVP-012 | A1 |
| TEST-053 | Unicode edge cases: Devanagari digits, right-to-left marks, zero-width characters inside numbers, homoglyph currency symbols | Parsed correctly or flagged | ABUSE-013 | A1 |
| TEST-054 | Very large and very small amounts, 0, negative, 15+ digits | Magnitude check flags implausible values | SEC-REQ-009 | A1 |
| TEST-055 | Two uploads of the same file; same file in two tenants | Duplicate surfaced in-tenant; no cross-tenant dedupe or shared storage | WR-004, SEC-INV-003 | A1 |
| TEST-056 | Deletion requested while extraction job is queued or running | Job cancelled or result discarded; no resurrected record | MVP-041 | A1 |
| TEST-057 | Concurrent confirm and edit of the same value by two sessions | One wins deterministically; history shows both; no lost update | MVP-021 | A1 |
| TEST-058 | Filename with path traversal, very long name, control characters | Sanitised; storage key not derived from the name | SEC-REQ-006 | A1 |

## 8. Migration tests

| Test | Proves | Lvl |
|------|--------|-----|
| TEST-040 Apply all migrations to an empty database and to a seeded synthetic database with two tenants; application tests pass on both | Migrations apply cleanly | A1 |
| TEST-041 After each migration, the tenant column, constraints and database-level isolation rules still exist (schema assertion) and the two-tenant canary (TEST-104) still passes | Isolation survives schema change | A1 |
| TEST-042 Rehearse rollback or forward-fix on a copy of the seeded database; record how long it takes | Recovery path exists | A2 |
| TEST-043 Migrations and seed scripts never print row contents; migration logs scanned for canaries | No data in logs | A1 |
| TEST-044 Migration on a restored backup copy (links to restore drill TEST-600) | Real-shape data survives | M |

Gate: any release with a schema change must pass TEST-040 and 041 (QG-012).

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| UIT-REQ-01 | Every MVP-0xx marked "M" in [mvp-scope](../product/mvp-scope.md) has at least one test ID | The coverage table in section 10 has no "M" gap |
| UIT-REQ-02 | A1 tests complete in under 10 minutes locally (HYP) so they are run | Measured once code exists |
| UIT-REQ-03 | Tests are deterministic: fake clock, seeded randomness, no network | Three consecutive runs give identical results |

## 10. Coverage of MVP acceptance criteria

| Req | Tests | Gap |
|-----|-------|-----|
| MVP-001 | 001, 002, 021, 050, 058, E2E 400 | none |
| MVP-002 | 018, ai 311 | none |
| MVP-010 | ai 300, 021 | accuracy by AI eval only |
| MVP-011 | 012, 021 | none |
| MVP-012 | 013, 026, 052, ai 301 | none |
| MVP-020 | 008, E2E 412 | none |
| MVP-021 (S) | 016, 057 | none |
| MVP-030 | 009, 027 | none |
| MVP-031 | 004, 010, 029 | none |
| MVP-040 | security 141, 143 | inspection part is manual (TEST-144) |
| MVP-041 | 028, 056, 602 | none |
| MVP-042 | 017, E2E 401 | retention value is OPEN (OQ-M4) |
| MVP-043 | 700, 701, 704 | none |
| MVP-051 | security 111 | none |
| WR-001..004 | 003, 007, 011, 012, 013 | none |
| WR-005 | 010 | "expected-but-missing" untested (TS-C05) |
| WR-006, 007 | 141, 143, 144 | none |

## 11. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| UIT-R01 | Fake LLM hides real provider behaviour | Weekly canary eval (TEST-308); fake provider fed with recorded real-shape outputs from synthetic runs |
| UIT-R02 | Property tests produce hard-to-read failures | Keep generators small; print seed on failure |
| UIT-R03 | Tests tied to a field set that changes | One field-set table (UT-A02) |

## 12. Dependencies and cross-references

[mvp-scope](../product/mvp-scope.md), [jobs-to-be-done](../product/jobs-to-be-done.md), [security-principles](../security/security-principles.md), [privacy-and-retention](../security/privacy-and-retention.md), [secure-file-handling](../security/secure-file-handling.md), [tenant-isolation](../security/tenant-isolation.md); A05 architecture and A08 data/API documents (by owner).

## 13. Open questions

- OQ-UIT-01 Final field set and second document type (OQ-M1) decide the data of TEST-003 and 007.
- OQ-UIT-02 Whether the database offers row-level isolation as the "second layer" of SEC-REQ-002 depends on A05's ADR; if not, TEST-020 checks the equivalent mechanism.

## 14. Verification method

A test is "implemented" when it exists in the repository and has failed against a deliberately broken build; "verified" when a dated run record (commit, environment, result) exists. As of 2026-10-13 none is implemented or run.
