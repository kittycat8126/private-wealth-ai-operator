# Out of Scope

- **Status:** Draft
- **Owner:** A01 (Principal Product Strategist)
- **Last updated:** 2026-10-13

## 1. Purpose and scope

Lists what the MVP ([mvp-scope.md](mvp-scope.md)) deliberately does not do, and what conditions would reopen each item. Items marked "permanent boundary" come from the master instruction and require a documented founder decision plus separate legal, security and product assessment to change. Others are deferrals for founder time or evidence reasons.

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis requiring validation, [OPEN] Open decision, [APP] Approved decision. Only D-002 is an approved decision (D-001 name is open).

## 2. Exclusions

### 2.1 Permanent boundaries (human control and professional limits)

| ID | Exclusion | Basis | Reopen condition |
|----|-----------|-------|------------------|
| OOS-001 | Executing or initiating payments, transfers, capital-call payments or any money movement | MasterAgent s3, s6 | Separate legal, operational and security assessment; explicit founder approval; approval workflow |
| OOS-002 | Executing trades or investment orders | MasterAgent s3, s6 | Same as OOS-001 |
| OOS-003 | Submitting tax returns or statutory filings | MasterAgent s3, s6 | Same as OOS-001 |
| OOS-004 | Signing, accepting or making legal commitments (including acknowledging capital calls on the client's behalf) | MasterAgent s3, s6 | Same as OOS-001 |
| OOS-005 | Changing security permissions by AI action | MasterAgent s3 | Same as OOS-001 |
| OOS-006 | Investment, tax or legal advice or recommendations; the product reports and flags, humans decide | MasterAgent s6; legal characterisation of "advice" is [OPEN] (OQ-P3 in [problem-statement.md](problem-statement.md)) | Legal review |
| OOS-007 | Cross-border money movement or any outbound-flow functionality | Founder context: RBI scrutiny risk [HYP] | Regulatory review |

### 2.2 Data access and trust surface (MVP deferrals)

| ID | Exclusion | Rationale | Reopen condition |
|----|-----------|-----------|------------------|
| OOS-010 | Bank, MF, PMS or AIF integrations, aggregator or API connections | D-005 [HYP]; trust boundary and effort | Pilots show document upload is the blocker, plus security design |
| OOS-011 | Storing user credentials or login details for any financial institution | D-005 [HYP]; extreme risk | Not reopened without alternative design |
| OOS-012 | Custody of money or assets; holding client funds | D-005 [HYP] | Not applicable to the product thesis |
| OOS-013 | Email inbox or calendar connection (OAuth) and automatic email ingestion | Larger attack surface; founder time. Founder context lists emails as a source, so this is a sequencing deferral [WA] | After MVP-S1 to S6 met; needs integration threat review |
| OOS-014 | Sending emails or messages to anyone on the user's behalf | Human control; BEC-style abuse risk | Draft-only first, then approval workflow |
| OOS-015 | Scanned or photographed documents, images, handwriting, non-PDF formats | Extraction effort and parser risk | After PDF accuracy is proven |
| OOS-016 | Document types beyond capital-call notices and one chosen statement type | Weeks-not-months constraint | Per-type decision after pilot |

### 2.3 Product breadth (deferred, [HYP] demand)

| ID | Exclusion | Reopen condition |
|----|-----------|------------------|
| OOS-020 | General chatbot / free-form question answering over documents | Evidence that summaries do not meet the need; requires AI security docs ([ai-security] to be written by others) |
| OOS-021 | Property, vendor, staff, household management, tax-checklist workflows (MasterAgent s2 candidates) | Interview evidence for a specific workflow |
| OOS-022 | Multi-family advisor dashboard, cross-family reporting, client portals | Advisor channel proven; needs tenant-isolation design |
| OOS-023 | Role hierarchies, approvals, delegated access for many family members | Larger-office needs validated; MVP roles are Owner, Member, Viewer plus a time-boxed delegate for a CA (D-018, SEC-REQ-023); anything richer stays out. *Amended 2026-10-13 (phase-2 conflict 4).* |
| OOS-024 | Portfolio analytics: performance, XIRR, valuation, benchmarking, tax-lot accounting | Not the wedge; competes with existing platforms (see [competitive-analysis.md](competitive-analysis.md)) |
| OOS-025 | Mobile apps, offline mode, white-labelling, localisation beyond English | After desktop/web pilot value |
| OOS-026 | Self-hosting, private cloud, on-premise deployment | Reopen if MVP-X3 trust refusal occurs; decision is **[OPEN]** |
| OOS-027 | Payments or billing automation for [Company]'s own subscription | Pilots invoiced manually until pricing is validated |

### 2.4 Markets and customers

| ID | Exclusion | Basis |
|----|-----------|-------|
| OOS-030 | Markets outside India | D-002 [APP] |
| OOS-031 | Large family offices (enterprise-ERP class) and enterprise security-review sales | Segment deferred [HYP]; solo founder capacity |
| OOS-032 | Claims of certification, "fully compliant", "unhackable", "bank-grade" or replacing professional judgment | MasterAgent s5J; no certifications exist [VF: none obtained] |

## 3. Assumptions

- OOS-A1 [WA] The founder's choice of an irreversible permanent boundary (section 2.1) is consistent with the master instruction.
- OOS-A2 [HYP] The deferrals in 2.2 and 2.3 do not prevent proving value; if pilots say they do, reopen by decision.

## 4. Decisions and rationale

- **OOS-D1 [WA]** The exclusion list is binding for the MVP until a change is logged in [decision-log](../engineering/decision-log.md). Rationale: scope creep is the main threat to a solo founder's timeline.
- **OOS-D2 [WA]** Each reopen requires evidence from pilots or interviews, a threat review for the affected surface, and an updated mvp-scope.

## 5. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| OOS-R1 | Customers will not value the product without email or integrations | Treat as validated learning in Stage 1/3; reopen OOS-013 or OOS-010 by evidence |
| OOS-R2 | Users misread summaries as advice | Wording on every summary: information only, source cited, confirm with your CA/advisor (copy to be reviewed) |
| OOS-R3 | Users ask the product to "just pay it" | Product has no such function by design (OOS-001); document the response in pilot onboarding |

## 6. Dependencies and cross-references

[mvp-scope.md](mvp-scope.md), [vision.md](vision.md), [problem-statement.md](problem-statement.md), [abuse-cases](../security/abuse-cases.md), [threat-model](../security/threat-model.md), [security-principles](../security/security-principles.md), [competitive-analysis.md](competitive-analysis.md).

## 7. Open questions

- OQ-O1 Does the founder accept deferring email ingestion (OOS-013) even though FOUNDER_CONTEXT.md lists emails as a source?
- OQ-O2 Is a customer-run or local-processing option (OOS-026) a likely requirement for this segment's trust? Ask in discovery.
- OQ-O3 Where does "flagging an item for decision" end and "recommendation" (OOS-006) begin? Needs legal input.

## 8. Verification method

Before each release or pilot, inspect the product for any function matching an OOS-0xx item (no payment, trade, filing, signing, outbound message, credential field, or integration) and record the result. Not yet performed since nothing is built. No review has occurred on this document.
