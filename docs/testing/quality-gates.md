# Quality Gates

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). All gates are **PROPOSED**. No gate has been evaluated; no evidence exists (VF: no code).

## 1. Purpose and scope

Release-blocking criteria by stage, aligned to A11's pre-pilot gates G-01..G-12 ([security-principles](../security/security-principles.md) section 7.2) and A01's success criteria MVP-S1..S7 ([mvp-scope](../product/mvp-scope.md) section 7). A gate says which tests must have a dated passing record before data of a given kind is allowed in, or a release goes out. Coverage percentages are not a gate (SKIP-06); security boundaries and critical workflows are.

## 2. Assumptions

- QG-A01 (WA) Stages S0 to S2 below mirror A11's T0 and T1 with one added stage for APP D-014.
- QG-A02 (VF) The founder approves releases; no independent approver exists before T2. A20 reviews the evidence at each stage exit.
- QG-A03 (WA) A gate protects data exposure, not feature work: failing gates never stop the founder building, only stop real data from entering.
- QG-A04 (OPEN) Counsel's answers to the pre-pilot LEGAL-Q set are a non-test prerequisite for S2 ([legal-parameters-by-stage](../legal/legal-parameters-by-stage.md): Q-001, 002, 003, 004, 006, 007, 008, 009, 013, 014).

## 3. Stages

| Stage | Name | Data allowed | A11 tier | Authority |
|-------|------|--------------|----------|-----------|
| S0 | Synthetic trial | Synthetic only (owner-sanitised third-party samples only if the open point OQ-QG-02 is resolved) | T0 | A11 section 7.1 |
| S1 | Own/family real data | S0 data plus real documents of the founder and consenting family members, in E-OWN | none (new) | APP D-014 |
| S2 | Third-party pilot | Consented real documents, up to 3 families, named users | T1 | A11 section 7.2, D-010 |
| S3 | Paid or wider launch | Not planned here | T2 | A11 section 7.3; out of scope of this plan |

```mermaid
flowchart LR
  S0["S0 synthetic trial\nQG-S0"] --> S1["S1 own/family real data\nQG-S1"]
  S1 --> S2["S2 third-party pilot\nQG-S2 = G-01..G-12 + extras + counsel"]
  S2 --> S3["T2 launch\nnot planned here"]
```

## 4. Gate catalogue

Every gate lists the tests that must have a passing, dated record on the commit being released. "Basic" is the subset in the S0/S1 column.

| Gate | Criterion | Tests | S0 | S1 | S2 |
|------|-----------|-------|----|----|----|
| QG-001 | Baseline CI: unit, integration, contract, negative suites pass; secret scan clean; dependency audit has no known critical finding; CI proof that a failing security test blocks release | A1 suites of [unit-and-integration-tests](unit-and-integration-tests.md), TEST-150, 153, 154 | basic (150 and unit/integration) | yes | yes |
| QG-002 | Authorization and tenant isolation | TEST-100, 101, 102, 103, 104, 105, 108, 109, 135; plus 106, 107, 110, 113 at S2 | 100, 104 | 100, 101, 102, 104 | all |
| QG-003 | Upload hostility | TEST-001, 002, 120 to 126 | 001, 002 | 001, 002, 122 | all |
| QG-004 | AI boundary | TEST-005, 024, 130 to 133, 117, 193 | 005, 024 | 005, 024, 131 | all |
| QG-005 | Workflow integrity: confirmation gate, provenance, flagging, fraud flag, no payment affordance, core journeys | TEST-008, 009, 010, 012, 013, 140, 141, 144; E2E 400, 406, 407, 408, 412 | 008, 012, 013, 400 | same plus 412 | all |
| QG-006 | Data hygiene | TEST-700, 701 (synthetic); 702, 703, 704, 705, 706, 707 (OWN) | 700, 701 | 700 to 707 | 700, 701, 704, and 703 after any OWN session |
| QG-007 | Extraction accuracy and flag recall | TEST-300, 301, 302, 303, 307, 311, 312 | report only | report only (plus TEST-310 counts) | MVP-S2 target on held-out synthetic with counts and intervals; flag recall observed 100% with count; zero unflagged injection effects |
| QG-008 | Deletion, backup, restore | TEST-602 (S1), 600 to 606 | not required | 602, 703 | 600 to 606 |
| QG-009 | Audit and operator access | TEST-160, 161, 162, 163 | not required | not required | yes |
| QG-010 | Paperwork and decisions | TEST-181, 192, 194, 195, 196, 197, 198, 190, 191, 142 | not required | 181, 192, 707 | all |
| QG-011 | Performance, abuse, cost | TEST-180, 500 to 506 | not required | 181 only | yes (targets are OPEN until accepted) |
| QG-012 | Migration safety: any release with a schema change after real data exists | TEST-040, 041, 043 (042, 044 at S2) | not required | yes | yes |
| QG-013 | Waivers: a failed or missing gate may be waived only by a dated entry in the decision log naming the gate, the reason, the compensating control and an expiry of at most 14 days. No waiver for QG-002, 003, 004, 006 or 008 once real data is involved, nor for G-01 to G-12 items at S2 | decision log | rule | rule | rule |
| QG-014 | Regression rule: a security or data-handling defect is closed only with a regression test (security-test-plan section 9); the fast pack runs on every merge | sec-regression pack | rule | rule | rule |

## 5. Stage exit bundles

### QG-S0 Synthetic trial (A11 T0)

A11 requires SEC-REQ-013 (no secrets in repo) and SEC-REQ-029 (environment separation, synthetic fixtures). Tests: TEST-150, 199, 700, 701. Added by this plan because third parties will use the system: QG-002 (basic), QG-003 (basic), QG-004 (basic), TEST-181 (spend limit) and an upload size cap.

### QG-S1 First own/family real-document run (APP D-014)

Must all hold before the first real document is uploaded. Minimum test set (about 27 testing hours, HYP, see testing-strategy section 5):

| Group | Tests | Why |
|-------|-------|-----|
| D-014 hygiene | TEST-702 preflight (no Aadhaar, no full PAN), 705 consent register, 704 no real documents in git, 706 no assistant/sync/backup access, 707 provider terms fresh | D-014 minimum hygiene items |
| Leak scans | TEST-150 secrets, 151 log canary scan | "no real documents in git or in logs" |
| Delete-everything proven | TEST-602 deletion canary, 703 purge verification (dry run on synthetic data) | "delete-everything step after each test" |
| Provider | TEST-192 terms recorded and signed off, 181 spend limit and scoped key | "provider's retention terms recorded" |
| AI boundary basics | TEST-005 schema, 024 adapter (masking, no tools, one document per call) | Real text will leave the machine |
| Boundary basics | TEST-100 authorization matrix, 104 two-tenant canary, 001 and 002 upload limits | Cheap and architecture-defining |
| Environment | TEST-199 environment separation (E-OWN separate, no test-only flags) | SEC-INV-014 intent |

Not required at S1 (deferred to S2): sandbox proof, restore drill, audit completeness, MFA hardware key, pilot agreement, independent items. Residual accepted by the founder under D-014: the provider receives the text of the documents.

### QG-S2 Third-party pilot (A11 T1)

All of: QG-001 to QG-012 at the S2 column; the G-01..G-12 rows of section 6; QG-S2-only extras (SEC-REQ-003, 005, 015, 020, 022, 024, 026, 027, 028, 029); counsel's answers to the pre-pilot LEGAL-Q set (QG-A04); written pilot agreement and CA attestation per family; deletion date written in advance per family (legal-parameters Stage 3). Scope limits per A11: at most 3 families, named users, no inbound email, no integrations, no search or Q&A, no data shared among families.

## 6. Traceability of A11 gates G-01..G-12

Requirement id to test id to automation level to gate. Full requirement rows are in [security-test-plan.md](security-test-plan.md) section 10.

| Gate | A11 condition (short) | Requirement ids | Test ids | Level | Evidence record | Coverage |
|------|-----------------------|-----------------|----------|-------|-----------------|----------|
| G-01 | Isolation tests incl. two-tenant canary and user in two tenants | SEC-INV-001/002/003, SEC-REQ-001/002/023 | 100, 101, 102, 103, 104, 105, 108, 109, 135, 020 | A1 | CI run log with commit and date | Full |
| G-02 | MFA on all accounts; operator hardware key; endpoint checklist | SEC-REQ-004, 031 | 111, 113, 194, 163, E2E 411 | A1+A2+M | Test report; dated checklist and key inspection | Full; hardware key by inspection only |
| G-03 | Upload sandbox and malicious samples | SEC-REQ-006, 007; SEC-INV-011 | 001, 002, 051, 120 to 126 | A1+A2 | Test report with sample list | Full; TEST-124 conditional on scan design |
| G-04 | Tool-less schema-validated LLM call; injection corpus run | SEC-REQ-008; SEC-INV-004/005/006 | 005, 024, 117, 130, 131, 132, 133, 193, 303 | A1+A2+I | Test report with every failure listed | Full for tested cases; a pass is not proof of immunity |
| G-05 | Provenance for 100% of figures; fraud flag; no payment affordance | SEC-REQ-009, 011; SEC-INV-007/008 | 003, 007, 012, 140, 141, 144, 300, 312, 408 | A1+A2+M | Test report; UI review record | Full once the field set includes payee, account suffix, IFSC (TS-C03) |
| G-06 | Secret scan and log scan clean | SEC-REQ-013, 014; SEC-INV-010 | 014, 125, 150, 151, 152 | A1+M | Scan output; rotation drill record | Full |
| G-07 | Encrypted backups; one restore tested; deletion canary passed | SEC-REQ-016, 017; SEC-INV-015 | 600, 601, 602, 603, 604, 606 | A1+M+I | Dated records | Full |
| G-08 | Audit trail covers listed events; operator-access consent exists | SEC-REQ-012, 019 | 025, 160, 161, 162, 163 | A1+M+I | Test report | Full |
| G-09 | AI provider terms read, recorded; residual accepted | SEC-REQ-018; SEC-INV-013 | 192, 193 | I | Register entry | Inspection only |
| G-10 | Pilot agreement; incident runbook; kill switches; tabletop | SEC-REQ-025, 030 | 190, 191, 195 | M+I | Documents; drill records | Inspection and drill only |
| G-11 | Summary email policy decided and implemented | SEC-REQ-010 | 134, 143, 196 | A1+I | Decision record | Reduced: with APP D-007 the decision is "no email in MVP" (TS-C02) |
| G-12 | Founder reviews escalations ESC-001..004 | threat-model section 12 | 197 | I | Signed decision record | Inspection only |

Coverage statement: 12 of 12 gates have at least one test or inspection id (verified against the tables above, not by execution). G-09, G-10, G-12 are inspection or drill evidence by nature; G-05 depends on a field-set change; G-11 is reduced by D-007.

## 7. Alignment with A01 success criteria

| Criterion | Role of this plan | Not a test gate because |
|-----------|-------------------|-------------------------|
| MVP-S2 accuracy >= 95% on amounts and dates (S2a flag recall offline; S2b human catch rate in pilot; split 2026-10-13, phase-2 conflict 15) | QG-007 gives an offline pre-pilot signal with intervals (ai-evaluation-tests); pilot data decides | A small synthetic set cannot prove 95% (interval roughly 89% to 98% at 100 values); human "caught" depends on pilot behaviour (TS-C07) |
| MVP-S3 zero missed items | TEST-010 property test removes logic-caused omissions; pilot cross-check finds the rest | Misses caused by the extractor failing to see a notice are an accuracy matter |
| MVP-S1 weekly cycles, S4 time saved, S5 willingness to pay, S6 trust, S7 effort | Not testable by software tests. TEST-405 and E2E 405 support the weekly "changed" cycle | Behavioural measures from pilots |
| MVP-X4 accuracy cannot reach S2 | QG-007 failure triggers the action in mvp-scope section 9 | Product decision |

## 8. Evidence record format

Every gate decision cites records with these fields; a result without them does not count.

| Field | Content |
|-------|---------|
| Record id | Date plus counter |
| Test id and name | As in the test tables |
| Environment and commit | E-DEV / E-CI / E-STG / E-OWN; commit hash; for AI runs also model, prompt, parser, masking and dataset versions |
| Result | Pass, fail, inconclusive; counts for AI runs |
| Failures and residual | Listed, never summarised away |
| Broken-build proof | Date the test was seen failing against a deliberately broken build (security tests) |
| Reviewer | A20 or founder, with date |

Records contain ids and counts, never document values (TDM-RULE-07).

## 9. Release procedure (proposed)

1. Tag a release candidate; CI runs QG-001 and the A1 sets of the gates applicable to the current stage.
2. Run the A2 sets for the stage (security A2, AI evaluation, E2E, performance at S2).
3. Founder completes manual and inspection items on the stage checklist.
4. A20 reviews evidence before each stage change (S0 to S1, S1 to S2), not each release.
5. The founder records the decision (go, no-go, waiver) in the decision log with links to records.
6. A release that changes a trust boundary or adds a feature reruns the gates it touches and adds an abuse case.

## 10. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| QG-D01 | Add S1 between A11 T0 and T1 | WA | Implements APP D-014 without weakening the gates for third-party data |
| QG-D02 | Gate on named tests, not coverage | WA | MasterAgent 5.H |
| QG-D03 | QG-S2 includes T1 requirements that A11 left outside G-01..G-12 | WA | A11 tiers them T1; security-principles s.7.2 now names QG-S2 as their home (amended 2026-10-13, phase-2 conflict 12) |
| QG-D04 | No waivers for isolation, upload, AI boundary, hygiene or deletion once real data is involved | WA | These are where a defect is a breach |
| QG-D05 | Accuracy gate uses counts and intervals | WA | Honest at small n |

## 11. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| QG-R01 | Gates are skipped under time pressure | Gates block data, not building; the S1 set is the smallest honest set |
| QG-R02 | Self-approval by one person | A20 review at stage change; external reviewer at T2 |
| QG-R03 | Evidence records are stale (old commit) | Record must name the released commit or a later commit with no change to the touched modules |
| QG-R04 | Gate list drifts from A11 | Review on any change of security-principles section 7 |

## 12. Dependencies and cross-references

[security-principles](../security/security-principles.md), [abuse-cases](../security/abuse-cases.md), [threat-model](../security/threat-model.md), [mvp-scope](../product/mvp-scope.md), [decision-log](../engineering/decision-log.md), [legal-parameters-by-stage](../legal/legal-parameters-by-stage.md), [testing-strategy.md](testing-strategy.md), [security-test-plan.md](security-test-plan.md), [ai-evaluation-tests.md](ai-evaluation-tests.md), [performance-and-load-testing.md](performance-and-load-testing.md), [test-data-management.md](test-data-management.md), [end-to-end-tests.md](end-to-end-tests.md), [unit-and-integration-tests.md](unit-and-integration-tests.md).

## 13. Open questions

- OQ-QG-01 Founder to confirm S1 as a distinct stage and the QG-S1 set.
- OQ-QG-02 May owner-sanitised third-party samples be used at S0 (A11 T0 allows; D-010 is still open for third-party data)? If yes, they need the TEST-702 preflight and an explicit rule.
- OQ-QG-03 Acceptance of the performance targets (PERF-A03, section 4 of performance doc).
- OQ-QG-04 Who is the A20 equivalent for S2 evidence review once agents are not available?
- OQ-QG-05 (closed 2026-10-13, phase-2 conflict 12: security-principles s.7.2 now assigns these to QG-S2 explicitly; independent confirmation still pending) A11 to confirm the gate list covers SEC-REQ-003, 005, 015, 020, 022, 024, 026, 027, 028, 029 or accept QG-S2 as the home for them.

## 14. Verification method

A gate is verified when every test in its row has an evidence record meeting section 8 on the release commit and A20 has reviewed the bundle for a stage change. As of 2026-10-13 no gate has been evaluated.
