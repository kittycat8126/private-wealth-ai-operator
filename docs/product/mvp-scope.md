# MVP Scope

- **Status:** Draft
- **Owner:** A01 (Principal Product Strategist)
- **Last updated:** 2026-10-13

## 1. Purpose and scope

Defines the smallest workflow that can build customer trust and show willingness to pay, how it is measured, how it is validated in weeks (not months) by a solo student founder, and when to pivot or stop. Exclusions are in [out-of-scope.md](out-of-scope.md). Problem background: [problem-statement.md](problem-statement.md). Nothing here is implemented, and no technology is chosen.

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis requiring validation, [OPEN] Open decision, [APP] Approved decision. The only Approved decision is D-002 (India first); D-001 (company name) is open. D-004 and D-005 are hypotheses.

## 2. Relationship to shared hypothesis D-005

D-005 [HYP]: MVP is read-only document reading (bank/MF/PMS/AIF statements, capital-call notices) producing one consolidated sheet and a weekly "due / changed" summary; no bank integrations, no credential storage, no custody, no execution.

A01 **keeps** D-005's read-only, no-integration, no-custody shape and **narrows** it:

| Item | D-005 as written | This document | Why |
|------|------------------|---------------|-----|
| Document types | Four-plus types | Capital-call notices plus **one** statement type, chosen after interviews (OQ-M1) | Each format needs extraction work and test data; weeks-not-months constraint |
| "Changed" | Implied from day one | Only meaningful after 2+ weekly cycles; ships as "new / changed since last confirmed week" | Needs prior state |
| Ingestion | Unspecified | Manual file upload by an authorised person; email forwarding deferred | Smallest trust surface |
| Automation | Implied | Every extracted value is confirmed by a human before it enters the sheet | Accuracy outranks speed (PRB-A3) |

This narrowing is a **recommendation [OPEN]** for founder decision.

## 3. The smallest valuable workflow

**MVP-000 [HYP]** "Upload this week's documents, review what was read, get one sheet and one page that says what is due and what changed."

1. A person (family assistant, CA or wealth-manager staff) uploads PDFs for one family.
2. The system extracts a short, fixed field set per document with a pointer to the source page.
3. The person confirms or corrects each value.
4. The system produces (a) a consolidated sheet and (b) a weekly "due / changed" summary, every line linked to its source document.

Why this one: it tests the core promise (trust plus time saved plus no missed dates) without integrations, credentials, chat, or a platform. Value is observable in a single weekly cycle.

## 4. Segments (all [HYP])

| Segment | MVP stance |
|---------|-----------|
| Small single-family office | Target end user; likely 1 family per pilot |
| Larger family office | Not targeted; requires access models, security reviews and integrations beyond MVP |
| Multi-family / advisor provider | Preferred first pilot route (D-004 and founder context); MVP serves one family workspace at a time, no multi-family dashboard |

## 5. MVP requirements and acceptance criteria

Priority: M = must for pilot, S = should, C = could. Security IDs refer to docs by A11/A14; they are not relied on for content.

| ID | Requirement | Pri | Acceptance criterion (testable) |
|----|-------------|-----|---------------------------------|
| MVP-001 | Authorised user uploads PDF documents for one family workspace | M | Upload of a valid PDF succeeds; non-PDF or oversize file is rejected with a clear message; a workspace never shows another family's files |
| MVP-002 | Supported types limited to capital-call notices and one chosen statement type | M | Documents of other types are marked "not supported", not guessed |
| MVP-010 | Extract a fixed field set (see 5.1) per document | M | On the labelled test set, meets MVP-S2 |
| MVP-011 | Each extracted value shows its source document and page | M | 100% of displayed values have a working source reference |
| MVP-012 | Low-confidence or missing fields are flagged, never silently filled | M | Seeded unreadable/ambiguous documents yield a flag, not a value, in all test cases |
| MVP-020 | Human confirms/edits each value before it enters the sheet | M | Unconfirmed values never appear in the sheet or summary |
| MVP-021 | Edits are recorded (who, when, old/new value) | S | Edit history viewable per value |
| MVP-030 | Produce one consolidated sheet (downloadable, spreadsheet-compatible) | M | Sheet totals equal the sum of confirmed values on a test set |
| MVP-031 | Weekly summary: "Due in next N days", "New this week", "Changed since last week", "Needs your decision (flagged items)" | M | Each line cites its source; an item with due date inside window appears; none outside |
| MVP-040 | Read-only posture: no credential storage, no bank/provider connections, no payment/trade/filing action, no outbound messages | M | Review of the product shows no such function; see [out-of-scope.md](out-of-scope.md) |
| MVP-041 | User can delete a document and its derived data on request | M | After deletion the document, its extracted values and its sheet rows are gone from the workspace; backup treatment per [privacy-and-retention](../security/privacy-and-retention.md) |
| MVP-042 | Default retention period stated to user before first upload | M | Retention text shown and acknowledged; value set in privacy doc (OQ-M4) |
| MVP-043 | No real third-party client data in development or tests; use synthetic or sanitised documents. Data class per workspace: `synthetic`, `own_family`, `third_party`. D-014 overrides synthetic-only for the founder's and family's own documents (`own_family`) only; third-party documents stay gated (D-010). *Amended 2026-10-13 (phase-2 conflict 2).* | M | Unit-test fixtures contain no real personal or financial data; own/family documents only in local-only evaluation runs (D-020) |
| MVP-050 | Weekly summary delivered in-app or as a downloadable page; no email sending in MVP | S | Summary retrievable by the authorised user |
| MVP-051 | Authentication appropriate for sensitive data (details in security docs) | M | Defined in [security-principles](../security/security-principles.md); not specified here |

### 5.1 Candidate field set [WA]

Document type, issuer/counterparty, account or folio reference (masked in display), statement or notice date, amount(s), currency, due date, instruction text reference, payee/beneficiary name, beneficiary_account_last4 (last four digits only) and IFSC. Final set to be confirmed in interviews (OQ-M1).

*Amended 2026-10-13 (phase-2 conflict 5): payee/beneficiary name, beneficiary_account_last4 and IFSC added so bank-detail change detection (SEC-REQ-011, G-05) is possible.*

## 6. MVP user journey

```mermaid
flowchart TD
  A[Intro via CA / wealth manager or insider] --> B[Consent and retention terms shown]
  B --> C[Authorised user uploads documents]
  C --> D{Supported type and readable?}
  D -- no --> E[Mark not supported or flagged]
  D -- yes --> F[Extract fields with source page]
  F --> G[User reviews and confirms or edits]
  E --> G
  G --> H[Consolidated sheet updated]
  H --> I[Weekly summary: due / new / changed / needs decision]
  I --> J[Human acts outside the product: pays, asks CA, decides]
  J --> K[Next week: upload again]
  K --> C
```

The product never performs step J. That boundary is a design requirement (MVP-040).

## 7. Success criteria (proposed targets, [WA], not evidence)

Targets are proposals for the founder to approve (OQ-M2). No baseline exists; all measured values must come from real pilot use.

| ID | Metric | Target for "continue" | Measured by |
|----|--------|-----------------------|-------------|
| MVP-S1 | Pilot users who complete >= 3 weekly cycles | >= 2 of 3 pilots | Usage log (metadata only) |
| MVP-S2 | Field-level accuracy of extraction on a labelled set (amounts and dates), before human edit | >= 95% on amounts and dates. Split (amended 2026-10-13, phase-2 conflict 15): **MVP-S2a flag recall (offline)**, every wrong or unsupported value carries a flag or "unverified" state, measured on the offline set with counts and intervals; **MVP-S2b human catch rate (pilot)**, share of remaining errors a person corrects at confirmation, measured in pilot sessions | Offline test set (S2a); pilot usability sessions (S2b); synthetic plus consented documents |
| MVP-S3 | Missed items: due items in documents that are absent from the weekly summary | 0 in pilot weeks | Pilot user cross-check against their own list |
| MVP-S4 | Time saved per week, as reported by the pilot user (baseline recorded in week 0) | Median >= 2 hours/week or >= 30% of baseline, whichever is lower | Self-report; label as self-reported |
| MVP-S5 | Willingness to pay | >= 2 of 3 pilots agree to a paid continuation or sign a written non-binding intent at a stated price | Conversation record; price point **[OPEN]** (OQ-M3) |
| MVP-S6 | Trust signal: pilots who upload real (unredacted) documents voluntarily | >= 2 of 3 | Observation |
| MVP-S7 | Founder effort to reach pilot 1 | Stage-based, not a single figure (amended 2026-10-13, phase-2 conflict 6; all numbers are hypotheses, not evidence). A05 estimates about 135-225 build hours across M0-M5 to the first security gates ([system-overview](../architecture/system-overview.md) s.6); A16 estimates about 27 test hours before the first own/family run and about 85 before a third-party pilot ([testing-strategy](../testing/testing-strategy.md) s.5). The earlier "~40 hours" claim is withdrawn. D-021: staged build, upload/extract/confirm loop first, locally on synthetic then own/family documents; weekly page, hardened sandbox, MFA hosting and third-party gates later. Adjust to the founder's true weekly hours (OQ-M5) | Founder time log |

## 8. Validation plan (staged, weeks-sized)

Weeks are elapsed, assuming limited founder hours; they may stretch around placements/GATE.

| Stage | Weeks | Activity | Exit criterion | Build? |
|-------|-------|----------|----------------|--------|
| 0 Discovery | 1-4 | 10-15 conversations with family-office staff, CAs, wealth managers; find one CA or insider (see [customer-discovery.md](customer-discovery.md)) | PRB-V1 to PRB-V3 in [problem-statement.md](problem-statement.md) | No |
| 1 Manual walkthrough | 3-6 | With 2-3 willing contacts, use redacted/sample statements; produce the sheet and summary semi-manually; ask "would you use this next week?" and a pricing question | >= 2 contacts ask to continue; document types and field set chosen (OQ-M1) | Minimal/none |
| 2 Weekend-sized tool | 5-9 | Build the MVP-001 to MVP-031 slice; evaluate on synthetic documents | MVP-S2 met on synthetic set; legal/consent gate (OQ-M6) cleared before any real data | Yes, <= MVP-S7 |
| 3 Pilot | 9-16 | 3 pilots, ideally via one CA/wealth manager, 3-4 weekly cycles; run the price conversation | MVP-S1 to MVP-S6 evaluated | Fixes only |

Rule: do not proceed to the next stage on a "polite" response. Evidence must be a behaviour (shared sample, repeated use, price commitment).

## 9. Pivot and stop conditions (proposed, [WA])

| ID | Trigger | Action |
|----|---------|--------|
| MVP-X1 | After 15 conversations, fewer than 5 name consolidation/due-date tracking among top-3 weekly frustrations | Stop building. Re-ask for the actual most-hated weekly task; pivot to that task (or stop) |
| MVP-X2 | No CA/wealth manager/insider found who will share even redacted documents after 8 weeks of outreach | Pause; test advisor-first or content-led trust building; reassess D-004 |
| MVP-X3 | Pain is real but buyers say they would never use an AI tool on their documents (trust refusal) | Reassess deployment (customer-run/local processing) or stop; do not weaken the read-only rule |
| MVP-X4 | Extraction accuracy cannot reach MVP-S2 on the chosen document types | Narrow to one document type or a human-in-the-loop service; do not ship uncertain numbers |
| MVP-X5 | After 3 pilot weeks, < 2 of 3 report meaningful time saved (MVP-S4) | Pivot the output (e.g. due-date only) or stop |
| MVP-X6 | Pilots value it but refuse to pay at any stated price | Test advisor-pays or per-family flat fee; if still no, stop or treat as free lead-gen only with explicit founder decision |
| MVP-X7 | Legal review indicates the offer needs a regulated licence or is unviable under data-protection law | Stop real-data processing until resolved |
| MVP-X8 | Founder cannot sustain effort (build exceeds MVP-S7 x2) | Reduce scope to Stage 1 manual service or pause |

## 10. Assumptions

- MVP-A1 [HYP] A person on the family or advisor side will do the weekly upload and confirmation.
- MVP-A2 [WA] A model-based reader can reach acceptable accuracy on a small number of PDF formats. Unmeasured; no benchmark exists.
- MVP-A3 [HYP] Spreadsheet-compatible output is acceptable as the "one view" at first.
- MVP-A4 [WA] Pilots can be run with one family workspace at a time (no multi-tenant dashboard needed). A workspace may have several members: roles Owner, Member, Viewer plus a time-boxed delegate (D-018, SEC-REQ-023); one identity may belong to many workspaces but every request is pinned to one, with no cross-workspace view, search or export. Tenant = family workspace; no organisation entity in the MVP. *Amended 2026-10-13 (phase-2 conflicts 3, 4).*
- MVP-A5 [OPEN] Where and by whom documents are processed (including any third-party model provider, retention, region) is undecided and affects trust and legal exposure; owner of that decision is the architecture/security squad (see [data-classification](../security/data-classification.md)).

## 11. Decisions and rationale

- **MVP-D1 [WA]** Concierge-before-code: Stage 1 uses manual or semi-manual work to test value before building. Rationale: cheaper stop.
- **MVP-D2 [WA]** Human confirmation for all values in MVP. Rationale: a wrong due date or amount destroys trust faster than slowness costs.
- **MVP-D3 [WA]** In-app/downloadable output only; no email send, no integrations. Rationale: fewest trust boundaries.
- **MVP-D4 [OPEN]** Narrow document types per section 2 (founder to approve).

## 12. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| MVP-R1 | Trust: no one shares documents | Redacted-first, intro via CA, explicit read-only/retention terms |
| MVP-R2 | Extraction errors cause wrong decisions | MVP-011, MVP-012, MVP-020, synthetic evaluation set before real data |
| MVP-R3 | Handling real financial/identity data without legal review | Gate in Stage 2 exit; no real data before OQ-M6 resolved |
| MVP-R4 | Scope creep (email, chat, integrations) | [out-of-scope.md](out-of-scope.md) is binding until re-opened by decision |
| MVP-R5 | Founder bandwidth | Stage gates, time log, stop MVP-X8 |
| MVP-R6 | "Changed" feature unreliable on first weeks | Label as available from week 2; test with synthetic multi-week sets |
| MVP-R7 | Selling to small offices that will not pay | Test advisor-pays hypothesis; MVP-X6 |

## 13. Dependencies and cross-references

[vision.md](vision.md), [problem-statement.md](problem-statement.md), [out-of-scope.md](out-of-scope.md), [customer-discovery.md](customer-discovery.md), [ideal-customer-profile.md](ideal-customer-profile.md), [personas-and-roles.md](personas-and-roles.md), [jobs-to-be-done.md](jobs-to-be-done.md), [threat-model](../security/threat-model.md), [abuse-cases](../security/abuse-cases.md), [data-classification](../security/data-classification.md), [privacy-and-retention](../security/privacy-and-retention.md), [decision-log](../engineering/decision-log.md).

## 14. Open questions

- OQ-M1 Which statement type, and which exact capital-call formats, first? (Decide after Stage 0/1.)
- OQ-M2 Does the founder approve the targets in sections 7 and 9?
- OQ-M3 Pilot price point and who pays (family or advisor)?
- OQ-M4 Default retention period and deletion behaviour for uploaded documents.
- OQ-M5 Founder's real weekly hours; this sets the true calendar length of each stage.
- OQ-M6 What legal and consent steps are required before processing a real family's documents (DPDP Act, contractual terms with the CA/advisor)?

## 15. Verification method

- Each MVP-0xx requirement is verified by the stated acceptance criterion in a test or inspection, and recorded when performed (none performed yet).
- Success criteria are verified only with data from real pilot weeks; proposed targets are not results.
- Stage exits are recorded in the decision log with date and evidence. No review has occurred on this document.
