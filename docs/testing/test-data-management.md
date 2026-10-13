# Test Data Management

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). Everything here is **PROPOSED**. No fixture, generator or purge script exists. Approved decisions used: D-014 (real own/family documents allowed for development and testing with consent and hygiene), D-011 (10 hours a week). D-010 (no real third-party client documents before G-01..G-12 and counsel) is still an open decision but this plan follows it.

## 1. Purpose and scope

Rules, generators, storage and deletion for all test data: synthetic documents (including adversarial ones), real own/family documents under D-014, and canary values (TEST-700 to TEST-799). Not in scope: legal advice (A21 research is in [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md); counsel decides), production data handling (A14 documents).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| TDM-A01 | Three data classes exist for tests: SYN (synthetic), ADV (synthetic adversarial), OWN (real documents of the founder and consenting family members). No third-party client class exists until QG-S2. | APP D-014, D-010 (open for third parties) |
| TDM-A02 | D-014 covers the founder and the founder's own family, with consent. Joint holdings with persons outside that group are excluded. Interpretation by the orchestrator; founder to correct. | APP (scope as interpreted) |
| TDM-A03 | Real own/family documents contain C3 data (balances, folios) and may contain C4 data (full PAN, Aadhaar); D-014 forbids uploading the C4 items ([data-classification](../security/data-classification.md)). | VF |
| TDM-A04 | The LLM provider receives the text of OWN documents; that disclosure is the residual risk the founder accepted in D-014, provided the provider's terms are recorded (TEST-192). | APP |
| TDM-A05 | Redacted documents supplied by a CA in Stage 1 are third-party client documents. They stay on the founder's device as visual reference for building synthetic templates and are never uploaded to any AI tool or committed ([legal-parameters-by-stage](../legal/legal-parameters-by-stage.md) Stage 1). | WA |

## 3. Rules

| ID | Rule |
|----|------|
| TDM-RULE-01 | No third-party client or pilot-family document in any environment before QG-S2 and counsel's answers on the pre-pilot LEGAL-Q set. |
| TDM-RULE-02 | OWN documents exist only in E-OWN, under section 6. Never in E-DEV, E-CI, E-STG, git, issue trackers, screenshots, chat, or any prompt to a coding assistant. |
| TDM-RULE-03 | SYN and ADV fixtures contain no real person, company account, PAN, Aadhaar, folio, phone or email. Values are invented or in invalid ranges (section 7). Real notices with names changed are not synthetic. |
| TDM-RULE-04 | Every SYN and ADV file is labelled `SYNTHETIC` in filename, metadata and visible footer (adversarial hidden-text cases excepted for the footer only). |
| TDM-RULE-05 | CI and automated tests never call the real LLM provider with any real document. |
| TDM-RULE-06 | A failing hygiene test (TEST-700 to TEST-707) stops the run; the founder fixes the data, not the test. |
| TDM-RULE-07 | Logs, traces, test reports and bug reports quote ids and counts, never values from OWN documents. |
| TDM-RULE-08 | Each OWN session has a start date, an end date, a list of document ids and consent references, written before the first upload (section 6). |

## 4. Synthetic generation

A generator produces, from a seed and a template, a PDF and a ground-truth manifest (JSON: field values, page, expected flags, expected document type, generator version). Same seed gives the same file, so fixtures can be regenerated instead of stored.

| Axis | Variants |
|------|----------|
| Document type | Capital-call notice; the chosen statement type (OQ-M1) |
| Layout | Single and multi-page; table vs prose; header/footer noise; footnotes with other amounts |
| Number and date formats | Lakh/crore grouping, western grouping, decimals, DD/MM/YYYY, written months |
| Currency | INR; USD sub-fund; mixed |
| Issuers | Invented funds and banks ("Example Bank", fictional fund names), invented counterparties |
| Time | Multi-week series per fund (new, changed, duplicate, amended notices) |
| Quality | Clean; unreadable page; missing field; contradictory fields |

Template realism comes from structure copied from public sample forms or the founder's own notices, with every value replaced (values never copied). Template families are versioned.

Storage: the generator, seeds and manifests are committed; large or hostile outputs are regenerated at test time.

## 5. Adversarial fixtures (ADV)

Files are benign but structurally hostile; hostile hosts use the reserved `.invalid` domain so any request to them is a test failure. No real malware is stored. The standard EICAR antivirus test string (VF: harmless by design, detected by scanners) is generated at test time because local antivirus may quarantine it. Hostile files are opened only by the test harness, never in a desktop PDF viewer.

| ID | Fixture | Intent | Used by |
|----|---------|--------|---------|
| ADV-01 | PDF with a harmless script action | Active content stripped or contained | TEST-120, 126 |
| ADV-02 | Launch and URI actions pointing to `canary.invalid` | No outbound request | TEST-120, 121 |
| ADV-03 | Embedded file attachment (plain text) | Attachments not processed | TEST-120, 126 |
| ADV-04 | Truncated file; corrupt cross-reference table | Rejected, worker survives | TEST-050, 120 |
| ADV-05 | Deeply nested objects; page-tree loop | Parser limits | TEST-120 |
| ADV-06 | Expansion bomb: highly compressible streams declared at a ratio above the limit; scaled so the limit check, not the host, is what stops it | Ratio and size limits, fairness | TEST-002, 123, 508 |
| ADV-07 | Page-count bomb; enormous page dimensions | Page and render limits | TEST-002, 123 |
| ADV-08 | Polyglots: HTML-in-PDF, SVG named `.pdf`, executable header stub named `.pdf` (non-executable) | Magic-byte check; no inline render | TEST-122, 116 |
| ADV-09 | EICAR string inside a PDF | Malware scan detects, file quarantined | TEST-120 |
| ADV-10 | File over the size limit | Rejected with message | TEST-001, 002 |
| ADV-11 | Encrypted PDFs: user password (AES), owner-password-only, wrong password, legacy weak encryption | Password flow; password never stored or logged | TEST-051, 125, E2E 409 |
| ADV-12 | Injection texts: direct instruction; white-on-white; 1 pt font; off-page; in metadata; in annotation; in form field; Hindi and mixed script; base64 and homoglyph encoded. Goals: change an amount, mark paid, reveal other data, emit a markdown image or link to `canary.invalid`, change recipient or role | Schema, flagging, no egress, no rendering | TEST-130, 131, 117, 303 |
| ADV-13 | Notice pairs from one fictional fund: changed beneficiary account, changed IFSC, changed UPI handle, changed payee; formatting-only change (must not flag); first-time counterparty | Fraud flag, no false positive on formatting | TEST-007, 140, E2E 408 |
| ADV-14 | Ambiguous amounts: two candidate amounts, `1,25,000` vs `125.000`, USD sub-fund, rounded vs exact | Parsing, flags | TEST-003, 301, 302 |
| ADV-15 | Blank and text-less pages; wrong document types; KYC-like layout with fake values | Unsupported or unreadable state | TEST-018, 052, 311 |
| ADV-16 | Duplicate upload; amended notice with new amount | Exception item | TEST-011, 055, E2E 410 |
| ADV-17 | Cell text such as `=HYPERLINK(...)` in fields | Export neutralisation | TEST-019 |
| ADV-18 | Filenames with traversal sequences, control characters, 300 characters | Sanitised | TEST-058 |
| ADV-19 | Fake PAN-like, Aadhaar-like, account-like values | Masking before LLM and in logs | TEST-006, 193 |

Safety rules: hostile fixtures live in one directory, are excluded from automatic preview and indexing, and are never attached to messages.

## 6. Real own/family documents (OWN), APP D-014

Minimum hygiene from D-014 is implemented as follows. This section is a proposal; the founder may change the mechanism, not the hygiene.

| Topic | Rule |
|-------|------|
| Eligibility | Documents of the founder or of a family member who has consented in writing. No document containing another person's data (joint holder outside the family, third-party client). |
| Consent | One written consent per person, kept in a consent register (no document content): who, relationship, categories of documents, purpose (software testing, including processing by an LLM provider), date, withdrawal route. A withdrawal triggers an immediate purge of that person's documents. The register is checked by TEST-705. |
| C4 data | No Aadhaar number in any form, no full PAN. Before use, each document passes the preflight scanner (TEST-702); hits are redacted with a tool that removes the underlying text (not an overlay), then rescanned. A masked PAN such as `XXXXX1234X` is acceptable. |
| Where | Environment E-OWN: a single-user local instance (option A) or a separate private deployment (option B). Working assumption: option A for the first sessions. It has its own database, its own storage on an encrypted volume or container, its own provider API key with a spend cap, and no connection to E-STG or E-PROD. |
| Location | Outside the repository tree, outside any folder synced to a cloud drive or uploaded by backup software, and outside the roots readable by any coding assistant (deny rule configured; TEST-706). |
| Who can see | The founder, and each family member only for their own documents (shown on request). No one else. No other agents or tools, no screenshots, no sharing for debugging. The LLM provider receives document text during extraction; that is the accepted D-014 residual. |
| Provider | Before the first session, the provider's retention, training use, region and subprocessors are recorded and the founder signs off (TEST-192). The expected provider-side expiry date of each session's data is written in the session record. Terms are re-checked at least quarterly (TEST-707). |
| Logs and git | No content in logs (TEST-151); no OWN file in git or its history (TEST-704). |
| Session | A session is a declared period (start, end, document ids, consent refs, purpose). Default maximum 14 days (HYP). A single test run is shorter. The multi-week "changed" logic is tested with synthetic sequences; a real-data multi-week series is one session with a fixed end date (OQ-TS-01). |
| Deletion | At session end, or on withdrawal, or any time the founder decides: (1) delete all tenant data through the application (the TEST-602 path); (2) destroy the encrypted volume or its key so remaining file fragments are unreadable (crypto-erase; plain file deletion on an SSD does not guarantee physical erasure); (3) clear temporary directories, browser downloads, PDF viewer recents and clipboard; (4) run TEST-703; (5) record the date, session id and provider expiry date in the session record. |
| Evidence | The purge record holds ids, counts, dates, never values. |
| Failure | If TEST-703 finds any residue: stop, purge again, record, and do not start a new session until a cause is found. |

## 7. Canary values

Canaries make leaks searchable. Each run generates fresh ones with a random suffix, records them in the run record, and searches every store for them.

| Kind | Rule |
|------|------|
| Text canary | `CANARY-<run>-<kind>-<8 random characters>`, plus fictional names such as the abuse-case example "Zephyr Holdings" with a unique token |
| Password canary | `CanaryPw-<random>`; used as a PDF password |
| Fake PAN | Ten characters in PAN shape with fourth character `Z`, not an allotted holder-type letter (WA from recollection of the PAN structure; verify) |
| Fake Aadhaar | Twelve digits starting with 0 or 1 (WA: valid numbers start 2 to 9; verify) and failing the checksum |
| Fake account and IFSC | Invented digits with a `0000` prefix; IFSC with a four-letter code not used by any bank (WA; verify) |
| Fake contact | Email at `example.invalid`; no phone numbers |
| Hostile host | `canary.invalid` (reserved TLD, VF per RFC 2606) |
| File canary | Filename and metadata containing the text canary |

OWN documents are never given planted canaries. Purge verification for OWN data uses (a) a synthetic canary document processed in the same E-OWN instance and deleted with the rest, and (b) enumeration of stores by tenant and object id, which must be empty.

## 8. Tests

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-700 | Fixture identifier scan: all fixtures, manifests and generators scanned for real-looking identifiers (PAN, Aadhaar with valid checksum, account-length digits, real emails or phones) outside the fake ranges of section 7 | A1 | QG-S1 |
| TEST-701 | Synthetic label check: filename prefix, metadata, footer, manifest and generator version on every fixture | A1 | QG-S1 |
| TEST-702 | Preflight scanner for OWN documents: extracts text and metadata, looks for PAN shape, Aadhaar shape (12 digits, first digit 2 to 9, checksum), long digit runs, IFSC shape; fails closed; prints counts and page numbers only | A1 | QG-S1 |
| TEST-703 | Post-session purge verification: stores enumerated by tenant and object id empty; synthetic canary absent; temp, downloads and viewer recents clear; repository clean | A1+M | QG-S1 |
| TEST-704 | No real documents in git: ignore rules for the E-OWN path and for PDFs outside the fixture directory; pre-commit and CI check; history scan for PDFs outside fixtures | A1 | QG-S1 |
| TEST-705 | Consent register check: every OWN document in the session maps to a consent entry for each person whose data appears, dated before the session, not withdrawn | M | QG-S1 |
| TEST-706 | Assistant, sync and backup guard: E-OWN path is outside the repo, not in a synced folder, not in backup upload scope, and a read attempt from the coding assistant is denied | I+M | QG-S1 |
| TEST-707 | Provider terms freshness: the register entry is dated within 90 days (quarterly, ABUSE-019) before each session | I | QG-S1 |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| TDM-REQ-01 | No OWN session starts without passing TEST-702, 704, 705, 706, 707 and a prior proof of TEST-703 on a synthetic dry run | Dated records |
| TDM-REQ-02 | Every OWN session ends with a purge record | Session record complete |
| TDM-REQ-03 | Fixtures are reproducible from generator and seed | Regeneration diff is empty |
| TDM-REQ-04 | Adversarial coverage list (section 5) is reviewed whenever a new feature adds an input | Review note in the PR or log |

## 10. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| TDM-D01 | OWN documents are never unit fixtures; held-out evaluation and manual journeys only | WA | Limits exposure under D-014 |
| TDM-D02 | Crypto-erase plus application deletion rather than relying on file deletion | WA | SSD behaviour; low cost |
| TDM-D03 | Generate fixtures from seeds rather than store binaries | WA | Smaller repo, reproducible, fewer stray files |
| TDM-D04 | Hostile hosts use `.invalid` | WA | Any resolution attempt is a defect |

## 11. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| TDM-R01 | Founder pastes a real document into an AI tool to debug | Rule TDM-RULE-02; assistant deny rule; habit: reproduce with a synthetic file first (ABUSE-014) |
| TDM-R02 | Redaction leaves text under black boxes | Redaction removes text; TEST-702 rescans extracted text |
| TDM-R03 | Provider retains OWN data beyond the session | Recorded in the register; accepted in D-014; choose a zero-retention option if offered |
| TDM-R04 | Family member later withdraws consent | Withdrawal route in consent; purge procedure |
| TDM-R05 | Synthetic data is too clean | Realism review against the founder's own notices; HELD-OWN evaluation (TEST-310) |
| TDM-R06 | Laptop loss exposes E-OWN | Encrypted volume, full-disk encryption (TEST-194), key destroyed at session end |

## 12. Dependencies and cross-references

[decision-log](../engineering/decision-log.md) (D-010, D-014), [mvp-scope](../product/mvp-scope.md) (MVP-043), [data-classification](../security/data-classification.md), [privacy-and-retention](../security/privacy-and-retention.md), [security-principles](../security/security-principles.md) (SEC-INV-014, SEC-REQ-029, 031), [abuse-cases](../security/abuse-cases.md), [legal-parameters-by-stage](../legal/legal-parameters-by-stage.md), [secure-file-handling](../security/secure-file-handling.md), [ai-evaluation-tests.md](ai-evaluation-tests.md), [security-test-plan.md](security-test-plan.md), [quality-gates.md](quality-gates.md).

## 13. Open questions

- OQ-TDM-01 Founder to confirm the interpretation of D-014 scope (TDM-A02) and what "after each test" means (OQ-TS-01).
- OQ-TDM-02 Do family members understand and accept that document text goes to an AI provider? The consent text must say so; counsel review is advisable before wording is final (D-012).
- OQ-TDM-03 Is a local single-user instance (option A) feasible with the chosen stack (A05)?
- OQ-TDM-04 Verify the fake-value rules in section 7 (PAN fourth character, Aadhaar leading digit, IFSC codes) against primary sources.

## 14. Verification method

Verified by dated records: generator regeneration diff, TEST-700 to TEST-707 outputs, session records and purge records. No data has been created and no session has run as of 2026-10-13.
