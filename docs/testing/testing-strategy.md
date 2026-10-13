# Testing Strategy

- **Status:** Draft
- **Owner:** A16 (Quality Engineering and Test Automation Specialist)
- **Last updated:** 2026-10-13

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OPEN) / Approved decision (APP; approved: D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015). Everything here is **PROPOSED**. No code exists (VF: [repository-assessment](../engineering/repository-assessment.md)), so **no test in this folder has been written or run**, and no result is claimed.

## 1. Purpose and scope

How a solo student founder (about 10 hours a week, APP D-011) tests the narrow MVP (APP D-008, upload-only APP D-007) well enough to protect the things that matter: tenant boundaries, hostile uploads, the AI boundary, extraction integrity and the human-confirm rule. It says what is automated, what is a manual checklist and what is skipped for now, with a reopen condition. Detail lives in the sibling documents:

| Doc | Content |
|-----|---------|
| [unit-and-integration-tests.md](unit-and-integration-tests.md) | Unit, integration, API contract, negative, migration tests (TEST-001 to TEST-099) |
| [end-to-end-tests.md](end-to-end-tests.md) | User journeys (TEST-400 to TEST-499) |
| [security-test-plan.md](security-test-plan.md) | Authorization, tenant isolation, upload hostility, AI security, secrets, audit, ops evidence (TEST-100 to TEST-199), backup, restore and deletion (TEST-600 to TEST-699), and the traceability tables |
| [ai-evaluation-tests.md](ai-evaluation-tests.md) | Executable extraction evaluations (TEST-300 to TEST-399) |
| [performance-and-load-testing.md](performance-and-load-testing.md) | Load, abuse and cost tests (TEST-500 to TEST-599) |
| [test-data-management.md](test-data-management.md) | Fixtures, real own/family documents, canaries, purge (TEST-700 to TEST-799) |
| [quality-gates.md](quality-gates.md) | Release-blocking criteria by stage (QG-xxx) and the G-01..G-12 traceability |

Out of scope: choosing tools or the stack (A05 ADRs pending; tools below are options only), writing the AI evaluation framework (owned by A10, see [ai-evaluation-framework.md](../ai/ai-evaluation-framework.md); this folder is its executable plan), CI/CD design (A17), operational runbooks (A18).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| TS-A01 | Architecture follows the D-016 baseline (modular monolith, one PostgreSQL, object storage, DB-backed job queue, thin LLM interface with masking). If A05's ADRs differ, test layer names stay and the targets change. | WA |
| TS-A02 | The founder is developer, tester, operator and release approver. No independent tester exists before T2. | VF (FOUNDER_CONTEXT, ASM-004) |
| TS-A03 | Test and QA work can take roughly 25 to 30 percent of build hours. | HYP |
| TS-A04 | The fixed field set and the second document type are not yet chosen (OQ-M1 in [mvp-scope](../product/mvp-scope.md)). Tests are written against one field-set table that can change. | VF |
| TS-A05 | The LLM provider is external and not chosen; CI never calls it live (a fake provider is used). | WA |
| TS-A06 | Email forwarding, search/Q&A, embeddings and weekly email are not built (APP D-007; [out-of-scope](../product/out-of-scope.md); [bucket](../../bucket.md)). Tests for them are skipped, not written. | APP |

## 3. Categories required by MasterAgent 5.H

| Category | Where defined | Level | First required at |
|----------|---------------|-------|-------------------|
| Unit | unit-and-integration-tests | A1 | Every build |
| Integration | unit-and-integration-tests | A1 | Every build |
| API contract | unit-and-integration-tests section 6 | A1 | Once A08 publishes the API spec |
| End-to-end | end-to-end-tests | A2 (few), M (rest) | Before own/family run: one journey |
| Authorization | security-test-plan section 4 | A1 | Before own/family run |
| Tenant isolation | security-test-plan section 4 | A1 | Before own/family run |
| Negative | unit-and-integration-tests section 7, security-test-plan | A1 | Every build |
| Security regression | security-test-plan section 9 | A1 | Pilot (grows from the first bug) |
| Migration | unit-and-integration-tests section 8 | A1 | First schema change after data exists |
| AI evaluations | ai-evaluation-tests | A2 | Before own/family run (small set) |
| Performance | performance-and-load-testing | A2 / M | Pilot |
| Backup restoration | security-test-plan section 8 | M (scripted) | Pilot (G-07) |

## 4. Automation levels (used in every test table)

| Level | Meaning | Runs when |
|-------|---------|-----------|
| A1 | Automated, fast, deterministic, no network to the real provider | Every commit or merge, in CI or a local pre-push command |
| A2 | Automated but slow, costly or probabilistic (live-provider evals, load, DAST baseline) | On demand and on every release candidate |
| M | Manual checklist or hand-run script, with a dated record | Per the schedule in the test row |
| I | Inspection of configuration, document or decision record | Per gate |
| S | Skipped for now; reopen condition recorded in section 6 | Never until reopened |

## 5. Pyramid sized for one person at 10 hours a week

Design rule (WA): a test earns a place only if it protects a security boundary, a critical workflow (upload, extract, confirm, sheet, summary, delete) or a past bug. No test exists for coverage's sake.

```mermaid
flowchart TB
  M["Manual checklists and inspections (I, M): about 15% of effort"]
  E["End-to-end journeys (A2): 6 to 8 tests, about 10%"]
  I["Integration, contract, authz and tenant suites (A1): about 35%"]
  U["Unit, property and negative tests (A1): about 40%"]
  M --- E --- I --- U
```

Effort estimates (HYP, plus or minus 50 percent; testing hours only, on top of feature build; they conflict with MVP-S7, see TS-C04):

| Work package | Hours to first own/family run (minimum set, section 7) | Cumulative hours to third-party pilot |
|--------------|-----|-----|
| Test scaffolding and CI wiring | 3 | 5 |
| Synthetic PDF generator (basic, then adversarial) | 4 | 10 |
| Unit, property, negative | 4 | 10 |
| Integration and API contract | 2 | 10 |
| Authorization and tenant isolation | 3 | 8 |
| Upload hostility | 1 | 6 |
| AI evaluation harness and golden set | 3 | 12 |
| Data hygiene, purge, log and secret scans | 4 | 5 |
| Backup restore and deletion | 1 | 5 |
| End-to-end | 1 | 6 |
| Performance and abuse | 0 | 3 |
| Manual checklists and gate evidence | 1 | 5 |
| **Total** | **about 27** | **about 85** |

Reading: about three weeks of full founder capacity before the first own/family run and eight to nine weeks in total before a third-party pilot, if testing were the only work. Follow the order in [quality-gates.md](quality-gates.md); do not start a later package early.

Upkeep once the pilot starts (HYP): about one hour a week (triage failures, add one regression test per bug, review the weekly canary eval).

## 6. Explicitly skipped for now

| ID | Skipped | Reason | Reopen condition |
|----|---------|--------|------------------|
| SKIP-01 | Email-forwarding, spoofed-sender and quarantine tests (SEC-REQ-021, ABUSE-007) | APP D-007: feature not built | Email ingestion is approved (bucket OOS-013) and a threat review exists |
| SKIP-02 | Weekly summary email tests: recipient change, 24 h hold, content scan (email part of SEC-REQ-010, ABUSE-012) | No email in MVP (MVP-050, MVP-D3) | Summary-by-email enters scope |
| SKIP-03 | Search, Q&A, embeddings, index deletion tests (RET-004) | Not built (SEC-DEC-002; OOS-020) | Any retrieval feature is approved |
| SKIP-04 | Scanned or image documents, OCR accuracy | OOS-015; PDF text only | Scanned input approved |
| SKIP-05 | Cross-browser matrix, mobile viewport, visual regression | Cost over benefit for 3 pilots | A pilot reports a browser defect, or a mobile app is approved |
| SKIP-06 | Coverage thresholds as a gate | Coverage does not show security (MasterAgent 5.H) | Never as a gate; reported as information only |
| SKIP-07 | Mutation-testing tools, chaos engineering, multi-region DR | Maturity not warranted | After T2, or when a pilot has an availability commitment |
| SKIP-08 | Independent penetration test, independent tenant-isolation review (T2 part of SEC-REQ-028) | Budget; T2 item | Before paid or wider launch (A11 T2) |
| SKIP-09 | Authenticated full DAST crawl and continuous fuzzing | Time; baseline scan plus targeted suites instead | Before T2, or after a high finding in the baseline scan |
| SKIP-10 | Load above 10 times the pilot profile, soak tests | Not realistic for the stage | More than 5 active tenants, or a latency complaint |
| SKIP-11 | Automated accessibility audit | A19's scope; manual keyboard and contrast check only | A19 plan exists, or a pilot user needs assistive technology |
| SKIP-12 | Live-provider contract test on every commit | Cost and flakiness | Replaced by one weekly canary eval (TEST-308) |
| SKIP-13 | Tamper-evident audit verification (T2 part of SEC-REQ-012) | T2 | T2 start |
| SKIP-14 | Tests of per-tenant encryption keys | T2 evaluation | T2 start |

## 7. What must pass before the first real own/family-document run (summary)

Detailed in [quality-gates.md](quality-gates.md) as QG-S1. Minimum set (APP D-014 hygiene turned into tests): TEST-702, 704, 705, 706, 707 (document hygiene, no real documents in git, consent, no assistant or sync access, provider terms fresh), TEST-150 and 151 (secret and log canary scans), TEST-602 and 703 (delete-everything proven), TEST-192 (provider terms recorded), TEST-181 (provider spend limit), TEST-024 and 005 (LLM adapter masking, no tools, schema), TEST-001 and 002 (upload limits), TEST-100 and 104 (authorization matrix and two-tenant canary), TEST-199 (environment separation).

## 8. Environments

| Env | Purpose | Data allowed | Notes |
|-----|---------|--------------|-------|
| E-DEV | Laptop development and A1 tests | Synthetic only | Fake LLM provider by default |
| E-CI | Ephemeral pipeline runner | Synthetic only | No secrets beyond a scoped test token; no live provider |
| E-STG | Staging copy of the managed hosting stack, for A2 tests, restore drills and security runs | Synthetic only | Needed for egress, backup and signed-link tests; WA that a low-cost tier is enough |
| E-OWN | Isolated instance for real own/family documents (APP D-014) | Real own/family documents with consent, nothing else | Separate database, storage, key and provider spend cap; defined in [test-data-management.md](test-data-management.md) |
| E-PROD | Third-party pilot | Third-party data only after QG-S2 | Not used for tests except the smoke checks in QG-S2 |

Rule: no data crosses from E-OWN or E-PROD to any other environment (SEC-INV-014, SEC-REQ-029).

## 9. Ownership and independence

| Role | Owner |
|------|-------|
| Write and run tests, keep records | Founder |
| Test design and plan upkeep | A16 |
| Independent review that tests really exercise the claimed controls | A20 (document and artifact review; before each stage exit) |
| Security cases beyond this plan | A11/A12/A13 (pending); external reviewer at T2 |

Limit (VF): the author of a feature also writes its tests, so shared blind spots are likely (RISK-011 in [abuse-cases](../security/abuse-cases.md)). Compensation: a security test (negative or canary) must be seen to fail once against a deliberately broken build before it is trusted; A20 spot-checks that.

## 10. Coverage expectations

- Required: every row of the traceability tables in [security-test-plan.md](security-test-plan.md) and [quality-gates.md](quality-gates.md) has a test ID with a dated run record.
- Informational only: line and branch coverage of the authorization, tenant-scoping, schema-validation, masking and confirmation-state modules is reported; a drop is investigated, never gated.
- A security test counts only if it has been shown to fail when the control is removed (section 9).

## 11. Tool options (not decisions; pending A05 ADRs)

| Need | Options |
|------|---------|
| Unit and integration runner | The mainstream runner of the language A05 chooses |
| Real database in integration tests | Throwaway PostgreSQL container or local instance (D-016) |
| API contract | Schema-driven tester against A08's API spec (OpenAPI-style, if adopted) |
| Browser E2E | One mainstream headless browser driver |
| PDF generation | A PDF library in the project's language plus a command-line PDF tool for structural edits |
| Secret scanning | Any open-source scanner that reads full history |
| Dependency audit | The package manager's audit plus one open-source SCA scanner |
| DAST baseline | An open-source baseline scanner against E-STG |
| Load | A small script or a mainstream open-source load tool (do not over-specify) |
| LLM red-team corpus | Hand-written corpus first; an open-source prompt-test runner only if time allows |

## 12. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| TS-D01 | Security boundaries and critical workflows get tests first; everything else follows bugs | WA | MasterAgent 5.H; 10 h a week |
| TS-D02 | CI never calls the real LLM provider; a fake provider plus a weekly canary eval | WA | Cost, flakiness, and real documents never enter CI |
| TS-D03 | Real own/family documents are used only for held-out AI evaluation and journey checks in E-OWN, never as unit fixtures | WA | Limits exposure under D-014; keeps the intent of MVP-043 |
| TS-D04 | Three test stages mirror A11: S0 synthetic trial (A11 T0), S1 own/family real (APP D-014, between T0 and T1), S2 third-party pilot (A11 T1 with G-01..G-12) | WA | See [quality-gates.md](quality-gates.md) |
| TS-D05 | Conflicts with Squad 1 are reported, not edited (section 13) | WA | Ownership boundaries |

## 13. Conflicts and tensions with Squad 1 documents

| ID | Where | Tension | Proposed resolution |
|----|-------|---------|--------------------|
| TS-C01 | MVP-043, SEC-INV-014, SEC-REQ-029, SEC-REQ-031 say synthetic data only in dev/test and no customer documents on laptops | APP D-014 allows real own/family documents before gates | Treat D-014 as an override for own/family data only. Amended 2026-10-13 (phase-2 conflict 2): mvp-scope MVP-043 and security-principles SEC-INV-014/SEC-REQ-029/031 now say so. This plan implements D-014 hygiene in E-OWN |
| TS-C02 | SEC-REQ-010, G-11, T1 scope and ABUSE-012 assume a weekly summary email | APP D-007 and MVP-050: in-app only, no email | G-11 becomes a decision record plus a test that no outbound mail path exists (TEST-143) |
| TS-C03 | SEC-REQ-011 and G-05 require bank-detail change detection; the candidate field set (mvp-scope 5.1) has no beneficiary account, IFSC or payee field | A field cannot be compared if it is not extracted | Add payee, beneficiary account suffix and IFSC to the field set (WR-001 already lists payee) |
| TS-C04 | MVP-S7 (about 40 build hours to pilot 1) | Section 5 estimates about 85 hours of testing alone for G-01..G-12 | MVP-S7 amended 2026-10-13 (phase-2 conflict 6) to a stage-based hypothesis (A05 135-225 h, A16 about 27 h before first own/family run and about 85 h before a pilot; D-021 staged build); founder still decides scope; A01 owns |
| TS-C05 | WR-005 lists "expected-but-missing" in the summary | Not among the MVP-031 summary categories | Tests cover MVP-031 categories only; expected-but-missing deferred (OPEN) |
| TS-C06 | D-014 requires "delete-everything after each test"; "changed since last week" and MVP-S1 need multi-week persistence | A multi-week real-data series cannot satisfy per-test deletion | Treat a declared multi-week series as one session with a fixed end date and purge; use synthetic multi-week sets for "changed" logic. Founder to confirm (OQ-TS-01) |
| TS-C07 | MVP-S2 "100% of errors either flagged or caught at confirmation" | "Caught" depends on a human | The offline test measures flag recall (system); the human catch rate is measured in pilot usability sessions. Resolved 2026-10-13 (phase-2 conflict 15): mvp-scope splits MVP-S2 into S2a (flag recall, offline) and S2b (human catch rate, pilot) |

## 14. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| TS-R01 | Test effort (about 85 h) displaces features, and the founder skips security tests | Order of work in quality-gates; gates block data exposure, not feature work |
| TS-R02 | False confidence from tests the author wrote | Section 9 (see it fail once), A20 review, external reviewer at T2 |
| TS-R03 | AI results are probabilistic; a pass proves little | Report intervals, keep the adversarial corpus growing, never claim immunity (ai-evaluation-tests) |
| TS-R04 | Fixtures contain real identifiers | TEST-700, 701, 704 |
| TS-R05 | Field set or API changes invalidate tests | Tests read the field set from one table; contract tests catch drift |
| TS-R06 | Flaky A2 tests get ignored | A2 results are recorded with run date; a test failing twice without a fix is quarantined with an owner and date, never silently deleted |

## 15. Dependencies and cross-references

[mvp-scope](../product/mvp-scope.md), [out-of-scope](../product/out-of-scope.md), [jobs-to-be-done](../product/jobs-to-be-done.md), [threat-model](../security/threat-model.md), [security-principles](../security/security-principles.md), [abuse-cases](../security/abuse-cases.md), [data-classification](../security/data-classification.md), [privacy-and-retention](../security/privacy-and-retention.md), [legal-parameters-by-stage](../legal/legal-parameters-by-stage.md), [decision-log](../engineering/decision-log.md), [bucket](../../bucket.md); A15 documents: [identity-and-access-control](../security/identity-and-access-control.md), [tenant-isolation](../security/tenant-isolation.md), [authorization-and-approval-flows](../security/authorization-and-approval-flows.md), [audit-logging](../security/audit-logging.md), [secure-file-handling](../security/secure-file-handling.md); A10: [ai-evaluation-framework](../ai/ai-evaluation-framework.md). Architecture (A05), data and API (A08) and operations (A18) documents are dependencies by owner; their file names are not fixed here.

## 16. Open questions

- OQ-TS-01 Does "after each test" in D-014 mean per test run or per declared session? (founder)
- OQ-TS-02 Is a staging environment affordable on the chosen low-cost hosting, or are E-STG tests run in a throwaway copy of the production configuration? (A05, A18)
- OQ-TS-03 What monthly budget caps live-provider evaluation runs? (founder)
- OQ-TS-04 Who provides the second pair of eyes for A20-style review before each stage exit, given no external budget before T2? (founder; see OQ-05 in security-principles)

## 17. Verification method

This document is verified when (a) each category in section 3 has at least one test ID with a dated run record, (b) the section 7 minimum set has run records before the first real own/family-document run, and (c) A20 has reviewed it. None of these has happened as of 2026-10-13.
