# Product Vision

- **Status:** Draft
- **Owner:** A01 (Principal Product Strategist)
- **Last updated:** 2026-10-13

## 1. Purpose and scope

States what [Company] is for, who it is for, and how the long-term direction is bounded. It does not specify features (see [mvp-scope.md](mvp-scope.md)) or market evidence (see [competitive-analysis.md](competitive-analysis.md), [customer-discovery.md](customer-discovery.md)). Nothing described here is implemented; the repository contains no code ([repository-assessment](../engineering/repository-assessment.md)).

Label key used in all four A01 docs: **[VF]** Verified fact, **[WA]** Working assumption, **[HYP]** Hypothesis requiring validation, **[OPEN]** Open decision, **[APP]** Approved decision.

## 2. Approved decisions and facts

| ID | Statement | Label |
|----|-----------|-------|
| VIS-001 | The company name is not yet chosen; [Company] is a placeholder. | [OPEN] D-001 |
| VIS-002 | Initial scope is India first. | [APP] D-002 |
| VIS-003 | Zero customer interviews have been done as of 2026-10-13; every statement about customers below is unvalidated. | [VF] per repository-assessment |
| VIS-004 | The founder is a solo student with limited weekly hours, no network in family offices yet, no funding, no chosen tech stack. | [VF] per FOUNDER_CONTEXT.md (self-reported) |

## 3. Vision statement

**VIS-010 [HYP]** Long-term (1-3 years, from founder goals): become the calm, read-only operations layer for small and mid-size Indian family offices, the segment between Excel-plus-a-CA and enterprise family-office ERPs.

**VIS-011 [HYP]** The product acts as an "AI chief of staff": it reads what a family already receives (statements, capital-call notices, later emails) and answers three questions: what is due, what changed, what needs a decision. Every answer points back to the source document.

**VIS-012 [WA]** Trust is the product. In this segment, being discreet, read-only and auditable is expected to matter more than breadth of features. This is untested.

## 4. Principles that bound the vision

These derive from the master instruction (MasterAgent.txt sections 3 and 6) and are binding on all product docs:

- **VIS-020 [APP-by-instruction]** Human control: the AI may read, summarise, draft and propose. It must not execute payments, trades, transfers, tax filings, legal commitments or permission changes.
- **VIS-021 [WA]** Privacy by default: collect the minimum, restrict by default, define retention before launch ([privacy-and-retention](../security/privacy-and-retention.md)).
- **VIS-022 [WA]** Brand voice (FOUNDER_CONTEXT.md): calm, precise, discreet. Avoid "AI-powered" as a headline and any claim such as "unhackable", "fully compliant" or replacing professional tax/legal/financial judgment.
- **VIS-023 [WA]** Evidence before breadth. The candidate capabilities in MasterAgent section 2 (property, staff, tax, vendor workflows) are options, not commitments.

## 5. Customer segments (distinguished, all [HYP])

| Segment | Description | Role in vision | Status |
|---------|-------------|----------------|--------|
| Small single-family office (SFO) | Family running finances with Excel, a CA and email; ~Rs 100-500 Cr per D-004 | Initial target for end value | [HYP] D-004 |
| Larger family office | Dedicated staff, likely already evaluating ERPs/platforms | Not targeted; different needs and security reviews | [HYP], deliberately deferred |
| Multi-family / advisor provider (CA firm, wealth manager serving 10+ families) | Holds the trust and serves many families | First channel; may also be the buyer | [HYP] founder context |

Open: whether the CA/advisor or the family is the economic buyer. See OQ-V1.

## 6. Decisions and rationale

- **VIS-030 [WA]** Start with one narrow, document-reading workflow rather than a platform. Rationale: founder time constraint, trust must be earned before sensitive data breadth, and master instruction prefers smallest valuable workflow.
- **VIS-031 [WA]** Position as a decision-support/administrative tool, not an advisor. Rationale: avoids regulated activity claims. Legal characterisation is **[OPEN]** (no legal review done; see OQ-V3).
- **VIS-032 [WA]** Delivery via trusted professionals (CA/wealth manager) is the preferred first path, as stated by founder. Unvalidated.

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| VIS-R1 | Vision is built on desk research only; the pain may not exist or may not be the top weekly pain. | Interview-first validation; stop conditions in [mvp-scope.md](mvp-scope.md) section 9. |
| VIS-R2 | Small number of buyers and slow sales cycles. | Treat advisor channel as multiplier; keep build effort in weeks so a stop is cheap. |
| VIS-R3 | Trust barrier: families may refuse to share statements with a student-founded startup. | Redacted/sample-first trials, read-only, explicit retention, no credentials. |
| VIS-R4 | Regulatory scrutiny (RBI on outbound flows, SEBI, DPDP) is unreviewed. | No money movement or cross-border flows; legal review is a gate before real data (OQ-V3). |

## 8. Dependencies and cross-references

- Problem: [problem-statement.md](problem-statement.md). Scope: [mvp-scope.md](mvp-scope.md), [out-of-scope.md](out-of-scope.md).
- Related (written by others, not relied on): [ideal-customer-profile.md](ideal-customer-profile.md), [personas-and-roles.md](personas-and-roles.md), [jobs-to-be-done.md](jobs-to-be-done.md), [competitive-analysis.md](competitive-analysis.md), [security-principles](../security/security-principles.md), [decision-log](../engineering/decision-log.md).

## 9. Open questions

- OQ-V1 Who is the economic buyer: family principal, family office head, or advisor/CA firm?
- OQ-V2 Is "operations layer for family offices" the right long-term frame, or does the wedge become an advisor tool (multi-family provider) only?
- OQ-V3 What legal/regulatory review is needed before processing real client financial documents (DPDP Act, SEBI, RBI)? Not yet done.

## 10. Verification method

The vision is considered supported only when interview evidence (see [customer-discovery.md](customer-discovery.md)) shows the three questions (due / changed / decision) map to a recurring pain, and at least one pilot reports time saved. Until then every [HYP] stays a hypothesis. Review by the founder is pending; no review has occurred.
