# Problem Statement

- **Status:** Draft
- **Owner:** A01 (Principal Product Strategist)
- **Last updated:** 2026-10-13

## 1. Purpose and scope

Records the problem [Company] hypothesises it solves, for whom, and what evidence is needed before treating it as real. Scope: the document-consolidation and due-date problem for small/mid Indian family offices and their advisors. Not covered: solution detail ([mvp-scope.md](mvp-scope.md)), personas ([personas-and-roles.md](personas-and-roles.md)), jobs ([jobs-to-be-done.md](jobs-to-be-done.md)).

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis requiring validation, [OPEN] Open decision, [APP] Approved decision.

## 2. Evidence status

- **PRB-001 [VF]** No customer interviews have been conducted. All problem statements below are desk-research hypotheses ([repository-assessment](../engineering/repository-assessment.md)).
- **PRB-002 [VF, self-reported by founder, source not independently checked]** FOUNDER_CONTEXT.md states India has ~20,000 people worth $30M+ and 300+ single-family offices. This document does not use these figures to size a market and does not treat them as verified.
- **PRB-003 [APP]** India first (D-002).

## 3. Problem statement

**PRB-010 [HYP]** Small and mid-size Indian family offices (D-004, ~Rs 100-500 Cr) receive financial information as separate PDFs, emails and statements from banks, mutual funds, PMS providers and AIFs. A CA, an assistant or a family member consolidates it by hand into Excel. As a result:

1. **PRB-011 [HYP]** Consolidation is repetitive manual work done on a recurring cycle.
2. **PRB-012 [HYP]** Time-sensitive items (for example capital-call notices with payment due dates) can be missed or found late because they arrive as unstructured documents, not clean feeds.
3. **PRB-013 [HYP]** Nobody has a single, trustworthy "what is due this week, what changed since last week" view; changes are noticed only on manual comparison.
4. **PRB-014 [HYP]** Private-market documents (AIF/PMS PDFs) are not covered by feed-based aggregators; whether this is true and how much it matters is untested. Do not assert competitor capabilities (see [competitive-analysis.md](competitive-analysis.md) for sourced claims).

**PRB-020 [HYP]** Current alternative: Excel plus a CA plus email (founder context). Cost of that alternative (hours per week, missed-deadline frequency) is **unknown**.

## 4. Who has the problem (segments, all [HYP])

| Segment | Likely experience of the problem | Note |
|---------|----------------------------------|------|
| Small single-family office | Family or one assistant plus external CA does consolidation | May not have the budget or the appetite to buy software |
| Larger family office | Likely has staff/systems; problem may be different (reporting, governance) | Out of initial target |
| Multi-family / advisor provider | Repeats the same consolidation across 10+ families; pain multiplied, and holds client trust | Candidate first channel and buyer; unvalidated |

## 5. What would make this a real problem (validation thresholds, proposed)

These thresholds are **proposals by A01 [WA]**, not evidence; the founder should approve or change them (OQ-P2).

| ID | Criterion | Threshold |
|----|-----------|-----------|
| PRB-V1 | Interviewees (family-office staff, CAs, wealth managers) who name document consolidation or due-date tracking among their top 3 recurring weekly frustrations | >= 5 of the first 10 |
| PRB-V2 | Interviewees who can describe a concrete missed/late item in the past 12 months (without naming the family) | >= 3 of 10 |
| PRB-V3 | Interviewees willing to do a walkthrough using redacted or sample documents | >= 3 |
| PRB-V4 | Time spent per week on manual consolidation reported by those with the pain | Recorded as a distribution; no threshold until data exists |

If PRB-V1 is not met after 15 conversations, see stop conditions in [mvp-scope.md](mvp-scope.md) section 9.

## 6. Assumptions

- **PRB-A1 [WA]** Documents are mostly PDFs/emails in English with some regional/bank-specific formats. Untested.
- **PRB-A2 [WA]** Families will tolerate uploading or forwarding documents if retention and read-only behaviour are explicit. Untested; trust is the main risk.
- **PRB-A3 [WA]** Missing a due date or misreading an amount is more damaging than slowness, so accuracy and traceability outrank automation.

## 7. Decisions and rationale

- **PRB-D1 [WA]** Frame the problem as "documents to a decision-ready view", not "wealth management". Rationale: narrow, testable, avoids regulated-advice territory (legal view **[OPEN]**, OQ-P3).
- **PRB-D2 [WA]** Treat the advisor (CA/wealth manager) as a co-primary hypothesis user because they repeat the pain across families and carry the trust.

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| PRB-R1 | Pain exists but is tolerated (no willingness to pay). | Pricing question in every interview; LOI/paid-pilot test; see [mvp-scope.md](mvp-scope.md). |
| PRB-R2 | Selection bias: interviewees are friendly contacts. | Record source of each interview; weight non-friend interviews separately. |
| PRB-R3 | Founder leads questions toward the desired answer. | Use a fixed script; ask about past behaviour, not hypothetical features (see [customer-discovery.md](customer-discovery.md)). |
| PRB-R4 | Misreading numbers by the product creates harm. | Source citation and human confirmation in MVP (MVP-020, MVP-021). |

## 9. Dependencies and cross-references

[vision.md](vision.md), [mvp-scope.md](mvp-scope.md), [out-of-scope.md](out-of-scope.md), [customer-discovery.md](customer-discovery.md), [jobs-to-be-done.md](jobs-to-be-done.md), [ideal-customer-profile.md](ideal-customer-profile.md).

## 10. Open questions

- OQ-P1 Which single weekly task do interviewees hate most? (Founder's own short-term goal; may not be document consolidation.)
- OQ-P2 Does the founder accept the thresholds in section 5?
- OQ-P3 Is summarising a client's holdings and due items treated as advice or any regulated activity? Needs legal input; none obtained.
- OQ-P4 Which document types dominate pain: capital calls, MF statements, PMS/AIF reports, bank statements?

## 11. Verification method

Problem is "validated" only when PRB-V1 to PRB-V3 are met with interview notes stored per [customer-discovery.md](customer-discovery.md). Interview counts and quotes must come from real conversations; none exist yet. No review has occurred.
