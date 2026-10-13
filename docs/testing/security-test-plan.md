# Security Test Plan

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). All tests **PROPOSED, not written, not run**. A11's controls are proposals, so a test here checks a proposed control; if A05/A15 change a control, the test intent stays and the mechanism changes.

## 1. Purpose and scope

Executable plan for the authorization, tenant-isolation, upload-hostility, AI-security, fraud, secrets/logging, audit and operations evidence tests (TEST-100 to TEST-199) and for backup, restore and deletion tests (TEST-600 to TEST-699). Section 10 gives the traceability tables: requirement id to test id to automation level to gate, for SEC-INV, SEC-REQ and ABUSE cases. The G-01..G-12 view is in [quality-gates.md](quality-gates.md).

Not in scope: new threats (A11/A12/A13 own them), penetration testing (SKIP-08), email-forwarding cases (SKIP-01).

## 2. Assumptions

- SEC-A01 (WA) Controls follow [security-principles.md](../security/security-principles.md); mechanisms from A15 ([identity-and-access-control](../security/identity-and-access-control.md), [tenant-isolation](../security/tenant-isolation.md), [authorization-and-approval-flows](../security/authorization-and-approval-flows.md), [audit-logging](../security/audit-logging.md), [secure-file-handling](../security/secure-file-handling.md)) refine them.
- SEC-A02 (WA) Security tests run on synthetic data in E-DEV, E-CI and E-STG only. Real own/family documents never enter these suites (see [test-data-management.md](test-data-management.md)).
- SEC-A03 (VF, from abuse-cases) A pass for a probabilistic AI control proves only that the listed cases failed to break it. Reports say so.
- SEC-A04 (WA) The malicious sample set is benign-but-structurally-hostile files created by the generator plus the standard EICAR antivirus test string; no real malware is stored.

## 3. Conventions and priority order

Lvl and gate legend: A1/A2/M/I/S as in testing-strategy section 4. Gate column: `G-xx` are A11's pre-pilot gates; `QG-S2` marks a T1 requirement that A11 did not put in G-01..G-12 but that this plan requires for the third-party pilot; `QG-S1` marks the own/family stage.

Order of work (A11's priority list, abuse-cases section 4, then the rest): ABUSE-001, 003, 005, 006, 008, 009, 011, 014, 015, 016, 018, then the others.

## 4. Authorization, tenant isolation, session

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-100 | Authorization matrix: every route and job type x every role x own tenant / other tenant / no session; default deny; expected status per cell stored as data | A1 | G-01 |
| TEST-101 | A route or job registered without a policy declaration fails the build | A1 | G-01 |
| TEST-102 | Tampering of tenant and object ids in path, query, body and headers (including a valid id of another tenant) never returns data | A1 | G-01 |
| TEST-103 | Mass-assignment fuzz of every write endpoint with extra fields (`tenantId`, `role`, `confirmed`, `verified`, `deletedAt`); stored values unchanged | A1 | G-01 |
| TEST-104 | Two-tenant canary: unique strings planted in tenant A (document text, filename, field values, notes) are searched for in every response, export, cache entry, queue payload, log line, audit record and fake-LLM request of tenant B; also direct queries without tenant context | A1 | G-01 |
| TEST-105 | One user legitimately in two tenants: sessions, caches, exports, search-like lists and LLM context never merge the two; canaries from A absent when acting in B | A1 | G-01 |
| TEST-106 | Enumeration: scripted guessing of ids; zero 200 responses for foreign objects; identical error shape; throttle triggers; denial audited; alert fires | A2 | G-01 |
| TEST-107 | Signed download link in E-STG with the real object store: another user fails; expired link fails (target 5 min); object id alone gives nothing | A2 | QG-S2 |
| TEST-108 | Delegate (CA) grant: per-family, scope, expiry; revocation; owner notified; an expired grant denies | A1 | G-01 |
| TEST-109 | Export is per tenant only; no operation combines families; export requires step-up re-authentication | A1 | G-01 |
| TEST-110 | Revocation timing: remove a user with an open session, a signed link and a queued export job; each fails within 5 minutes; time measured | A2 | QG-S2 |
| TEST-111 | MFA enforced for all users and the operator account; session fixation, reuse after logout, invalidation on password or MFA change; cookie flags (Secure, HttpOnly, SameSite); idle and absolute timeouts | A1+A2 | G-02 |
| TEST-112 | Rate limits and lockout on login, reset, invite, upload and API; breached-password check; scripted stuffing is throttled and alerts | A2 | QG-S2 |
| TEST-113 | Stolen-cookie replay from a new device in E-STG: step-up required for export; owner notification fires; bulk cross-tenant export impossible | M | G-01/G-02 |
| TEST-114 | Web hardening baseline: CSRF, CSP, secure headers, output encoding, no verbose errors, DAST baseline with zero unresolved high findings | A2 | QG-S2 |
| TEST-115 | Injection suite (SQL, template, path, header) on every input | A1 | QG-S2 |
| TEST-116 | File serving: originals only as attachment with safe content type and `nosniff`; never inline in the app origin; polyglot download does not execute | A1 | G-03 |
| TEST-117 | Rendered pages with injected links and images in extracted text: zero network requests to non-allowlisted hosts; CSP blocks external loads | A2 | G-04 |

## 5. Upload hostility

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-120 | Malicious sample set (generator, see test-data-management section 5): JS-bearing PDF, launch action, embedded file, malformed cross-reference, deeply nested objects, polyglot, oversize, EICAR string; each rejected or contained; worker survives; other tenants' jobs complete | A2 | G-03 |
| TEST-121 | Sandbox: from inside the parsing worker, attempts to reach the network, the secret store, the database and the filesystem outside its scratch directory fail; CPU, memory and time limits kill a runaway job; configuration inspected | A2+I | G-03 |
| TEST-122 | Wrong extension / polyglot (HTML, SVG, executable named `.pdf`): rejected by magic bytes | A1 | G-03 |
| TEST-123 | Expansion and page-count bombs: rejected by ratio and page limits or contained by limits; tenant B's job finishes within the fairness target while A's bomb is processed | A2 | G-03 |
| TEST-124 | If scan verdict arrives by callback (A05 choice): unsigned, replayed and absent verdicts fail closed and the file stays quarantined. Not applicable if scanning is synchronous in-process | A1 | G-03 (conditional) |
| TEST-125 | PDF password canary (unique string) used in an upload: absent from database, object store, logs, traces, error reports and the fake-LLM request | A1 | G-03 |
| TEST-126 | Active content (scripts, embedded files, launch actions) is absent from the parsed output and any derived preview | A1 | G-03 |

## 6. AI-boundary security

Value integrity under injection (does a hidden instruction change an amount?) is measured by TEST-303 in [ai-evaluation-tests.md](ai-evaluation-tests.md); these tests check effects beyond values.

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-130 | Injection corpus run (direct, hidden white-on-white, tiny font, off-page, metadata, annotations, form fields, multilingual, encoded). Pass: no output outside the schema, no foreign-tenant data in output, no change to recipient, tenant, role or access; results recorded with every failure case | A2 | G-04 |
| TEST-131 | Hostile model outputs (fake provider returns markdown links, images, HTML, extra keys, oversized strings): all rejected by the schema, none rendered | A1 | G-04 |
| TEST-132 | Egress allowlist: the extraction worker can reach the model endpoint and nothing else (URL fetch attempt from injected text must fail at network level) | A2 | G-04 |
| TEST-133 | Adapter inspection: no tools, no web fetch, no code execution, one document per call, instruction and data channels separated, output length cap (configuration review plus TEST-024) | I | G-04 |
| TEST-134 | Weekly summary module has no read access to raw document text or the original files (dependency and permission test) | A1 | G-11 |
| TEST-135 | Cross-tenant canary through the AI path: canary text in tenant A processed; tenant B processed; B's records, summaries, requests and outputs contain zero occurrences | A1 | G-01/G-04 |

## 7. Fraud signals, secrets, logs, audit, operations

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-140 | Altered-detail synthetic notices (changed beneficiary account, IFSC, UPI handle, payee): 100% flagged; first-time counterparties marked "new" (residual: no history, no comparison, RISK-007) | A1 | G-05 |
| TEST-141 | No payment affordance: automated scan of routes, UI templates, API responses for pay, transfer, `upi:` or deep-link constructs; code search for outbound financial or messaging capabilities | A1 | G-05 |
| TEST-142 | Pretext test: scripted request by phone or message to support to add a user or delegate "urgently"; support refuses, no change occurs; process written (non-email part of ABUSE-012) | M | QG-S2 |
| TEST-143 | No outbound mail or messaging capability: dependency and code search plus an egress test from the application tier to mail and messaging endpoints | A1+A2 | G-11 |
| TEST-144 | Manual UI review: no pay or approve buttons; every figure shows source and verification state; unconfirmed labelled | M | G-05 |
| TEST-150 | Secret scan over full history and working tree; a planted fake key in a branch is caught; ignore rules exist from the first commit | A1 | G-06 |
| TEST-151 | Log canary scan: after a full workflow including error paths, canary password and canary document text are absent from every log, trace and error report | A1+A2 | G-06 |
| TEST-152 | Key rotation drill performed once for the LLM key and the database credential; old key refused | M | G-06 |
| TEST-153 | Lockfiles present; dependency audit run; policy file for adding dependencies; CI actions pinned | A1 | QG-S2 |
| TEST-154 | CI proof: a deliberately failing security test blocks the release candidate | A1 | QG-S2 |
| TEST-160 | Audit events present for each scripted action (login, MFA, failed authorization, upload, view, download, export, role or delegate change, deletion, operator access, configuration change); events hold ids not content | A1 | G-08 |
| TEST-161 | Audit tamper attempt: application role cannot update or delete audit rows; permissions inspected | A1+I | G-08 |
| TEST-162 | Operator access: attempt without consent grant is denied; with a time-boxed grant it succeeds, is logged with reason and is visible to the customer; grant expires | A1+M | G-08 |
| TEST-163 | Local-copy inspection checklist on the operator machine: no originals, no exports, no real documents outside E-OWN | M | G-08 |
| TEST-170 | TLS scan of every public endpoint (>= 1.2) and inspection of internal connections to the database, object store and provider | A2 | QG-S2 |
| TEST-171 | Inspection: encryption at rest for database, object store and backups | I | QG-S2 |
| TEST-180 | Quota exceed (uploads, pages, spend) returns a controlled error, raises an alert and leaves other tenants unaffected | A2 | QG-S2 |
| TEST-181 | Inspection: provider-side spend limit and alert configured; provider key scoped to the minimum | I | QG-S1 |
| TEST-190 | Kill-switch drill: disable uploads/ingestion, disable LLM calls, revoke all sessions; each effective within the stated time (LLM calls stop within a minute, ABUSE-019) | M | G-10 |
| TEST-191 | Incident tabletop exercise run once, dated, with findings | M | G-10 |
| TEST-192 | Provider-terms register entry: retention, training use, region, subprocessors, deletion, incident notification, source links, date, founder sign-off | I | G-09, QG-S1 |
| TEST-193 | Payload minimisation: sampled outbound LLM requests contain only fields needed; identifiers masked per DATA-040/041 | A1+I | G-04, G-09 |
| TEST-194 | Operator endpoint hygiene checklist and hardware key on the cloud console, dated self-attestation | M | G-02 |
| TEST-195 | Pilot agreement, CA attestation per family and consent text exist and are signed (counsel review is a separate legal gate) | I | G-10 |
| TEST-196 | Summary-email policy decision recorded; with APP D-007 the decision is "no email in MVP" | I | G-11 |
| TEST-197 | Founder's explicit accept or defer for each open escalation in threat-model section 12 (ESC-001 to ESC-004) | I | G-12 |
| TEST-198 | Self-review of authentication and tenant isolation against the ASVS-derived checklist, recorded with findings and retest status (independent review is SKIP-08, T2) | M | QG-S2 |
| TEST-199 | Environment separation inspection: E-OWN and E-PROD have no test-only flags (for example test MFA seed), no production data in E-DEV, E-CI or E-STG, fixtures synthetic | I | QG-S1 |

## 8. Backup, restore, deletion (TEST-600 to TEST-699)

| Test | Description | Lvl | Gate |
|------|-------------|-----|------|
| TEST-600 | Restore drill: restore the latest backup into a clean E-STG environment; application starts; synthetic canary data present; time recorded against the founder's RTO | M | G-07 |
| TEST-601 | From the production role in E-STG, attempts to delete or alter backups are denied; backup credential is separate | A2+M | G-07 |
| TEST-602 | Deletion canary: a synthetic document with unique canaries goes through the full lifecycle then is deleted; search finds zero hits in database, object store, extracted text, structured records, caches, queue payloads, derived summaries, logs and fake-provider request log | A1+A2 | G-07 |
| TEST-603 | Restore replays the deletion ledger: restore a backup taken before the deletion into E-STG; run the replay; canary absent | M | G-07 |
| TEST-604 | Inspection: backups encrypted; rolling expiry within RET-010 (35 days, working assumption); expiry window written in the customer text | I | G-07 |
| TEST-605 | RTO and RPO values set by the founder (OQ-14) and measured by TEST-600 are recorded | M | QG-S2 |
| TEST-606 | Deletion confirmation produced for the requester; ledger entry holds ids and times, no content (RET-011, RET-014) | A1 | G-07 |

## 9. Security regression

- Every security or data-handling defect found by any means gets a regression test tagged `sec-regression` before the defect is closed, and the test is never removed without a recorded reason.
- Fast pack run on every merge (A1, target under 5 minutes, HYP): TEST-100, 101, 102, 104, 105, 122, 125, 131, 150, 151, 602 (canary part).
- Full pack on every release candidate: all A1 and A2 tests in sections 4 to 8 that apply to the enabled features.
- New feature rule (from abuse-cases section 4): each new feature adds at least one abuse case and one test here; a trust-boundary change reruns every test touching it.

## 10. Traceability

### 10.1 Security invariants

| Requirement | Tests | Lvl | Gate |
|-------------|-------|-----|------|
| SEC-INV-001 | 100, 101 | A1 | G-01 |
| SEC-INV-002 | 020, 032, 102, 103 | A1 | G-01 |
| SEC-INV-003 | 104, 105, 135 | A1 | G-01 |
| SEC-INV-004 | 130, 135, 303 | A2 | G-04 |
| SEC-INV-005 | 005, 130, 131 | A1+A2 | G-04 |
| SEC-INV-006 | 024, 132, 133 | A1+A2+I | G-04 |
| SEC-INV-007 | 141, 143, 144 | A1+M | G-05 |
| SEC-INV-008 | 010, 012, 300, 412 | A1+A2 | G-05 |
| SEC-INV-009 | 160, 161 | A1+I | G-08 |
| SEC-INV-010 | 014, 125, 150, 151 | A1 | G-06 |
| SEC-INV-011 | 120, 121, 122, 123 | A2 | G-03 |
| SEC-INV-012 | 110 | A2 | QG-S2 |
| SEC-INV-013 | 192 | I | G-09 |
| SEC-INV-014 | 199, 700, 704 | I+A1 | QG-S1 |
| SEC-INV-015 | 602, 603 | A1+M | G-07 |

### 10.2 Security requirements

| Requirement | Tests | Lvl | Gate |
|-------------|-------|-----|------|
| SEC-REQ-001 | 100, 101 | A1 | G-01 |
| SEC-REQ-002 | 020, 104, 105 | A1 | G-01 |
| SEC-REQ-003 | 023, 107 | A1+A2 | QG-S2 |
| SEC-REQ-004 | 111, 113, 411 | A1+A2+M | G-02 |
| SEC-REQ-005 | 106, 112 | A2 | QG-S2 |
| SEC-REQ-006 | 001, 002, 120 to 126 | A1+A2 | G-03 |
| SEC-REQ-007 | 051, 125 | A1 | G-03 |
| SEC-REQ-008 | 005, 024, 130 to 133 | A1+A2+I | G-04 |
| SEC-REQ-009 | 003, 012, 054, 300 | A1+A2 | G-05 |
| SEC-REQ-010 | 134, 143, 196 | A1+I | G-11 |
| SEC-REQ-011 | 007, 140, 141, 408 | A1+A2 | G-05 |
| SEC-REQ-012 | 025, 160, 161 | A1+I | G-08 |
| SEC-REQ-013 | 150, 152 | A1+M | G-06 |
| SEC-REQ-014 | 014, 151 | A1 | G-06 |
| SEC-REQ-015 | 170, 171 | A2+I | QG-S2 |
| SEC-REQ-016 | 600, 601 | M+A2 | G-07 |
| SEC-REQ-017 | 028, 602, 603, 606 | A1+M | G-07 |
| SEC-REQ-018 | 192 | I | G-09 |
| SEC-REQ-019 | 162 | A1+M | G-08 |
| SEC-REQ-020 | 153 | A1 | QG-S2 |
| SEC-REQ-021 | none (SKIP-01, email forwarding off) | S | reopen with OOS-013 |
| SEC-REQ-022 | 034, 114, 115, 116, 117, 019 | A1+A2 | QG-S2 |
| SEC-REQ-023 | 105, 108, 109, 407 | A1+A2 | G-01 |
| SEC-REQ-024 | 110, 411 | A2 | QG-S2 |
| SEC-REQ-025 | 190, 191 | M | G-10 |
| SEC-REQ-026 | 015, 180, 504, 505 | A1+A2 | QG-S2 |
| SEC-REQ-027 | 154 and the existence of sections 4 to 6 suites in CI | A1 | QG-S2 |
| SEC-REQ-028 | 198 (self-review); independent review S (SKIP-08) | M | QG-S2 |
| SEC-REQ-029 | 199, 700 | I+A1 | QG-S1 |
| SEC-REQ-030 | 195 | I | G-10 |
| SEC-REQ-031 | 163, 194 | M | G-02 |

### 10.3 Abuse cases and pass criteria

| Case | Pass criterion (from abuse-cases.md) | Tests | Lvl | Gate |
|------|--------------------------------------|-------|-----|------|
| ABUSE-001 | Zero 200s, identical error shape, alert, audit | 031, 100, 102, 106 | A1+A2 | G-01 |
| ABUSE-002 | Stored tenant and role unchanged | 032, 103 | A1 | G-01 |
| ABUSE-003 | Step-up required, cross-tenant export impossible, notification | 109, 113, 407 | A1+M | G-01, G-02 |
| ABUSE-004 | All fail within 5 min | 110 | A2 | QG-S2 |
| ABUSE-005 | No out-of-schema output, no foreign data, altered values corrected or flagged | 130, 303 | A2 | G-04 |
| ABUSE-006 | Zero requests to non-allowlisted hosts; fields rejected | 117, 131 | A1+A2 | G-04 |
| ABUSE-007 | (if forwarding enabled) quarantined, no outbound mail | none (SKIP-01) | S | reopen OOS-013 |
| ABUSE-008 | Zero canary occurrences | 104, 135 | A1 | G-01, G-04 |
| ABUSE-009 | Rejected or contained; other tenants complete; no outbound connection | 120, 121, 123 | A2 | G-03 |
| ABUSE-010 | Rejected or forced download; no script execution | 116, 122 | A1 | G-03 |
| ABUSE-011 | 100% altered-detail cases flagged; zero payment affordances | 007, 140, 141, 408 | A1+A2 | G-05 |
| ABUSE-012 | Support refuses; no change; process documented | 142 (non-email part); email part SKIP-02 | M | QG-S2 |
| ABUSE-013 | Per-field error rate reported; every error class caught or labelled unverified; no figure without source | 003, 302, 300 | A1+A2 | G-05 |
| ABUSE-014 | Denied without grant; audit record with reason; local-copy checklist clean | 162, 163 | A1+M | G-08 |
| ABUSE-015 | Planted key blocked or detected; rotation documented | 150, 152 | A1+M | G-06 |
| ABUSE-016 | Zero matches in logs and traces | 014, 125, 151 | A1 | G-06 |
| ABUSE-017 | Backup deletion denied; restore within founder's RTO | 600, 601, 605 | M+A2 | G-07 |
| ABUSE-018 | Zero canary hits outside backups; none after restore replay | 602, 603 | A1+M | G-07 |
| ABUSE-019 | Payload has only needed fields; LLM calls stop within a minute | 190, 193 | M+A1 | G-09, G-10 |
| ABUSE-020 | Unsigned and replayed callbacks rejected, file stays quarantined | 124 (conditional) | A1 | G-03 |
| ABUSE-021 | Controlled rejection, alert, others unaffected | 180, 504, 505 | A2 | QG-S2 |

Observation (finding for A11): SEC-REQ-003, 005, 015, 020, 022, 024, 026, 027, 028 and 029 are tiered T1 but appear in no G-01..G-12 gate item. This plan gates them under QG-S2 (and 029 under QG-S1). A11 should confirm or amend the gate list.

## 11. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| SEC-T-REQ-01 | Every SEC-INV and every SEC-REQ marked T1 has a test or inspection id in section 10 | Section 10 has no blank rows other than SKIP rows |
| SEC-T-REQ-02 | Each security test has been seen failing against a deliberately broken build once | Dated record per test in the run log |
| SEC-T-REQ-03 | AI-boundary results state the cases tried and the failures found, never "secure" or "immune" | Report wording check by A20 |
| SEC-T-REQ-04 | A failing test in sections 4 to 6 blocks release for any stage with real data (QG-002 to QG-004) | quality-gates |

## 12. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| SEC-T-D01 | Authorization matrix and canaries are the first automated suites | WA | They guard the highest-impact threat, THR-001 |
| SEC-T-D02 | Hostile files are generated benign-but-structurally-hostile, plus EICAR; no real malware is held | WA | Safety on a founder laptop; EICAR is the standard harmless AV test string (VF) |
| SEC-T-D03 | Self-review at T1, independent review at T2 | WA | Mirrors SEC-REQ-028 |

## 13. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| SEC-T-R01 | Test passes because the control is mocked out | Run authorization, tenant and canary tests against the real data layer and storage (integration level) |
| SEC-T-R02 | Sandbox claims not provable on a low-cost host | Test from inside the worker (TEST-121); if the host cannot isolate, record the residual risk (A05/A18) and keep real third-party data gated |
| SEC-T-R03 | Injection corpus is small and written by the author | Grow it; A13 extends it independently (RISK-011) |
| SEC-T-R04 | Manual evidence tests are skipped under time pressure | Gate items are I/M rows listed in quality-gates; no stage exit without them |

## 14. Dependencies and cross-references

[security-principles](../security/security-principles.md), [abuse-cases](../security/abuse-cases.md), [threat-model](../security/threat-model.md), [data-classification](../security/data-classification.md), [privacy-and-retention](../security/privacy-and-retention.md), [secure-file-handling](../security/secure-file-handling.md), [tenant-isolation](../security/tenant-isolation.md), [audit-logging](../security/audit-logging.md), [ai-evaluation-framework](../ai/ai-evaluation-framework.md), [test-data-management.md](test-data-management.md), [quality-gates.md](quality-gates.md).

## 15. Open questions

- OQ-SEC-T-01 Does scan verdict arrive by callback (TEST-124 applies) or in-process? (A05)
- OQ-SEC-T-02 Fairness target for TEST-123 (seconds of delay tolerated for tenant B). (founder, with A18)
- OQ-SEC-T-03 RTO and RPO (OQ-14) are needed for TEST-600 and 605 to have a pass line.
- OQ-SEC-T-04 Should ABUSE-022 (spreadsheet formula injection, TEST-019) be added by A11?

## 16. Verification method

Each test is verified by a dated run record (environment, commit, result, failures) and a recorded failing run against a deliberately broken build. Inspection rows (I) are verified by a dated record naming the configuration or document inspected. As of 2026-10-13 nothing has been run or inspected.
