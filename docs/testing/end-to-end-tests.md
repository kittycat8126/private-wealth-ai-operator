# End-to-End Tests

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). All tests **PROPOSED, not written, not run**.

## 1. Purpose and scope

User-journey tests (TEST-400 to TEST-499) through the real web application, real database and object store, and the fake LLM provider, in E-STG (or E-DEV for the first journey). They prove the workflow of [mvp-scope](../product/mvp-scope.md) section 3 (upload, extract, confirm, sheet, weekly page) and the journeys in [jobs-to-be-done](../product/jobs-to-be-done.md). They are few on purpose: boundaries are covered by faster tests ([unit-and-integration-tests.md](unit-and-integration-tests.md), [security-test-plan.md](security-test-plan.md)). UX judgement (comprehension of confidence and approval states) belongs to A19, not here.

## 2. Assumptions

- E2E-A01 (WA) Web application with browser UI; authentication includes MFA (SEC-REQ-004). The test environment offers a test-only MFA seed, never enabled in E-OWN or E-PROD.
- E2E-A02 (WA) Extraction in E2E uses the fake provider with canned outputs keyed by fixture manifest, so the journey is deterministic; real-provider behaviour is covered by [ai-evaluation-tests.md](ai-evaluation-tests.md).
- E2E-A03 (APP D-007) No email step exists; the weekly summary is an in-app or downloadable page (MVP-050).
- E2E-A04 (WA) Real own/family documents are used in E-OWN only as a manual smoke journey (TEST-415), never in automated E2E.

## 3. Journey tests

| Test | Journey | Key assertions | Reqs | Lvl |
|------|---------|----------------|------|-----|
| TEST-400 | Happy path: sign in with MFA, upload a synthetic capital call, wait for extraction, confirm every value, open the sheet and the weekly page | Values match the fixture manifest; each shows document and page; sheet total equals confirmed sum; weekly page lists the item with source link | MVP-001, 010, 011, 020, 030, 031 | A2 |
| TEST-401 | First upload blocked until the retention text is shown and acknowledged | Upload control disabled before acknowledgement; acknowledgement recorded | MVP-042 | A2 |
| TEST-402 | Upload an unsupported document type and an unreadable PDF | "Not supported" and "unreadable" states; no extracted values; nothing in sheet | MVP-002, 012 | A2 |
| TEST-403 | Low-confidence field: fixture yields a flagged field; user enters the value by hand | Flag visible; value is entered, confirmed and recorded as manual | MVP-012, 020 | A2 |
| TEST-404 | Edit an extracted value; view edit history | History shows who, when, old and new | MVP-021 | A2 |
| TEST-405 | Week 1 confirm, week 2 upload with a changed amount and a new notice | Week 2 page shows "Changed" and "New" with sources; week 1 page shows no "Changed" | MVP-031, MVP-R6 | A2 |
| TEST-406 | Delete a document from the UI; then search the sheet, the weekly page and downloads | Document, extracted values and sheet rows are gone | MVP-041 | A2 |
| TEST-407 | CA user with grants to two synthetic families: switch family, upload, export | Views never mix families; export contains one family; family B canary never appears in A | SEC-REQ-023, ABUSE-003 | A2 |
| TEST-408 | Notice with changed beneficiary account arrives after a normal one | Prominent "bank details differ, verify through a known contact" flag; no pay or copy-to-payment affordance | WR-003, SEC-REQ-011, ABUSE-011 | A2 |
| TEST-409 | Password-protected PDF: prompt for password, then extraction | Works; password absent from database, logs and provider request (see TEST-125) | ASM-007, SEC-REQ-007 | A2 |
| TEST-410 | Duplicate upload and an amended notice | Exception item for human decision; nothing silently merged | WR-004 | A2 |
| TEST-411 | Login requires MFA; idle timeout ends the session; removing a user ends their session | Behaviour visible in UI within the target time | SEC-REQ-004, 024 | A2 |
| TEST-412 | Leave values unconfirmed and open the sheet and weekly page | Unconfirmed values absent from the sheet; weekly page shows them only as labelled "unconfirmed" or "needs your decision", never as facts | MVP-020, WR-002 | A2 |
| TEST-413 | Provider outage: fake provider times out | User sees "extraction failed, enter manually"; no partial values; kill switch (TEST-190) shows the same state | SEC-REQ-025, THR-014 | A2 |
| TEST-414 | Download the sheet and open it in a mainstream spreadsheet application | Opens without warnings; formulas not executed; amounts are numbers | MVP-030, TEST-019 | M |
| TEST-415 | Own/family smoke journey in E-OWN with consented documents: upload one, confirm, delete, run purge verification | Follows [test-data-management.md](test-data-management.md) section 6; no screenshots of real values stored | D-014 | M |

Journeys run in this order of value if time is short: 400, 412, 406, 408, 407, 405.

## 4. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| E2E-REQ-01 | The happy path (TEST-400) passes on every release candidate | Dated A2 run record |
| E2E-REQ-02 | Every MVP-0xx "M" requirement with a user-visible effect appears in at least one journey | Section 3 coverage |
| E2E-REQ-03 | E2E tests create their own tenant and data and clean up; they do not depend on test order | Run in random order twice |
| E2E-REQ-04 | A failed E2E test blocks release (QG-005) unless a waiver is recorded | quality-gates |

## 5. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| E2E-D01 | At most about 15 journeys, most automated at A2 | WA | Slow and flaky tests are costly for one person |
| E2E-D02 | No automated E2E on real documents | WA | Keeps real data out of CI and screenshots (SEC-INV-014) |
| E2E-D03 | Browser coverage: one browser automated, a second only for a manual smoke before pilot | WA | SKIP-05 |

## 6. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| E2E-R01 | UI changes break selectors constantly | Select by accessible role and label, not layout; keep the suite small |
| E2E-R02 | Test-only MFA seed leaks into production | Build-time flag, TEST-199 inspection that the flag is off in E-OWN and E-PROD |
| E2E-R03 | Screenshots or traces of failed runs capture real values | Artifacts from E-OWN are disabled; E-STG data is synthetic |

## 7. Dependencies and cross-references

[mvp-scope](../product/mvp-scope.md), [jobs-to-be-done](../product/jobs-to-be-done.md), [identity-and-access-control](../security/identity-and-access-control.md), [authorization-and-approval-flows](../security/authorization-and-approval-flows.md); UX documents (Squad 3, not yet written) will add journeys; A19 owns usability evaluation.

## 8. Open questions

- OQ-E2E-01 The final UI states for "unconfirmed", "needs your decision" and "flagged" (Squad 3 UX) fix the assertions of TEST-403 and 412.
- OQ-E2E-02 Whether a CA switches family by a selector or separate sessions (A15 and UX) changes TEST-407.

## 9. Verification method

Verified when each automated journey has a dated passing run in E-STG on a named commit and has been seen failing against a deliberately broken build (for example confirmation gate removed for TEST-412). Manual journeys carry a dated checklist record. None exists as of 2026-10-13.
