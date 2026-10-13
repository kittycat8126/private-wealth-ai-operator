# Ideal Customer Profile (India)

- **Status:** Draft
- **Owner:** A03 (Market Intelligence and Customer Discovery)
- **Last updated:** 2026-10-13

Labels used: Verified fact / Working assumption / Hypothesis requiring validation / Open decision / Approved decision. The only Approved decision is D-002 (India first); D-001 (company name) is open. D-004 and D-005 are hypotheses, not approved.

## 1. Purpose and scope
Define who [Company] might sell to in India, who buys, who uses, who decides, and which segment to approach first. Scope is India only (D-002). No interviews have been done (see [repository-assessment](../engineering/repository-assessment.md)); every statement about buyer behaviour below is a hypothesis unless tagged Verified fact with a source.

## 2. Verified market facts (secondary sources, accessed 2026-10-13)
| ID | Claim | Label | Source |
|----|-------|-------|--------|
| ICP-F01 | Knight Frank Wealth Report 2026 counts 19,877 individuals in India with $30M+ net worth and 207 billionaires. | Verified fact (as reported by press summaries of the report; report PDF not opened) | S1, S2 |
| ICP-F02 | EY/Julius Baer "Indian Family Office Playbook" reports single family offices rising from about 45 (2018) to nearly 300 (2024); Julius Baer cites about 13,000 UHNW families. | Verified fact (secondary press coverage; exact date of report unclear, sources disagree between "nearly 300" and "over 300") | S3, S4 |
| ICP-F03 | The "~$30B managed by SFOs" figure from earlier desk research was NOT re-confirmed. | Open: unverified, do not use | none |

Important gap: $30M+ individuals (about Rs 283 Cr) are mostly above or at the top of the Rs 100-500 Cr target band. No source found sizes the number of families at Rs 100-500 Cr. Segment size is therefore **unknown** (ASM-001 in [customer-discovery](customer-discovery.md)). Do not state a TAM.

## 3. Segments
Each ICP entry is a hypothesis requiring validation unless stated.

### ICP-001 Small single-family offices / "informal" family offices (Rs 100-500 Cr, 0-2 staff)
- Description: Promoter or business family; wealth tracked by a family accountant, in-house finance person, the group CA, and Excel. Often no formal "office"; no named CIO. (Hypothesis; ICP-F02 notes only a minority use formal legal structures, which hints many are informal, but that is not evidence about this band.)
- Economic buyer: patriarch/matriarch or the next-gen family member managing money. (Hypothesis)
- Users: family finance/accounts person, next-gen member, sometimes the CA's staff.
- Decision-makers / influencers: head of family decides; the group CA is a strong veto-holder because they own the existing process and trust relationship. (Hypothesis)
- Pain hypotheses: statements arrive by email/PDF from banks, MFs, PMS, AIFs; due dates (capital calls) tracked by memory or sheet.
- Fit with D-005: highest (document reading, no integration needed). Willingness to pay: unknown.
- Risk: smallest budget, highest privacy sensitivity, will not give a stranger student their statements.

### ICP-002 Larger single-family offices (Rs 500 Cr+, 3+ staff, own CIO/COO)
- Economic buyer: CIO/COO or principal. Users: operations/finance team. Decision: principal plus CFO; formal vendor and security review likely. (All hypotheses)
- Fit: they are the target of ERPs such as Eton AtlasFive (see [competitive-analysis](competitive-analysis.md) COMP-002), likely have bespoke needs and security questionnaires. Wrong first segment for a solo founder with no certifications.

### ICP-003 Multi-family offices / wealth managers / PMS-distributors serving 10+ families
- Economic buyer: founder/partner of the firm (pays per family served or per seat). Users: relationship managers and operations analysts. Decision: partner, compliance head. (Hypotheses)
- Upside: one sale yields many families; they already run reporting. Downside: they own regulatory obligations (SEBI-registered advisers/distributors), so security and compliance review is heavier; already use platforms such as WealthSpectrum (COMP-003) or Excel.
- Whether they hand client documents to a third-party tool is an open question.

### ICP-004 CA firms as channel (serving 10+ wealthy families)
- Economic buyer: CA firm partner (as a tool for their practice) and/or families paying through the CA. Users: CA firm's articled staff/managers. Decision: CA partner. Influence over the family: very high. (Hypotheses)
- Why potentially first: CAs already receive the statements, hold the trust, are reachable via referrals and professional networks, and the task (consolidating statements, tracking due dates) may be part of paid work they would like to do faster.
- Risks: the tool may reduce billable hours (a conflict of interest); the CA may regard it as a competitor to their service; ICAI professional-conduct and client-confidentiality duties may limit sharing client documents (to verify; see Open questions).

## 4. Which segment first (recommendation, not an approved decision)
**Open decision OD-ICP-1: start discovery with ICP-004 (CA firms with wealthy-family clients), with ICP-003 small wealth managers as the second stream; do not target ICP-001 directly or ICP-002 at all in the first cycle.**

Reasoning:
1. Founder context says the founder has no family-office network; CAs are the most accessible gatekeeper (referrals, alumni, LinkedIn) and the founder context already names them the "first channel". Hypothesis that this is the most reachable path.
2. One CA relationship can provide access to 5-20 families, so interviews and pilots are less dependent on cold trust.
3. ICP-002 requires security reviews and certifications [Company] does not have (no certification is claimed anywhere in this repo).
4. ICP-001 is the likely end user but cannot be reached cold; reach them through the CA.
5. Counter-evidence to watch: if CAs say the tool threatens their fees or they cannot share documents, switch to ICP-003 or direct ICP-001 via warm introduction (see pivot conditions EXP-/PIV- in [customer-discovery](customer-discovery.md)).

## 5. Requirements / acceptance criteria for this document to be considered "validated"
- AC-1: at least 10 interviews logged using [customer-interview-script](../business/customer-interview-script.md), at least 5 with CAs/advisers and at least 3 with family-side principals or finance staff.
- AC-2: for each segment, buyer, user and decision-maker are confirmed or rewritten from interview evidence, not from this document.
- AC-3: segment sizing is replaced by a sourced count or explicitly left "unknown".

## 6. Assumptions
- ASM-001..ASM-012 are held in the register in [customer-discovery](customer-discovery.md). This document specifically relies on ASM-002 (CAs hold the trust), ASM-003 (statement consolidation is a recurring pain), ASM-005 (CAs will share documents/introduce).

## 7. Decisions and rationale
| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| D-002 | India first | Approved decision | Founder instruction |
| D-004 | Target small/mid family offices plus CAs/wealth managers | Hypothesis requiring validation | Desk research only |
| OD-ICP-1 | Approach CA-led channel first | Open decision (A03 recommendation) | Reachability and leverage; needs founder and A04 agreement |

## 8. Risks and mitigations
| Risk | Mitigation |
|------|------------|
| Rs 100-500 Cr band is too small or too informal to be a business | Interviews decide; stop condition STOP-1 in customer-discovery |
| CA sees tool as threat | Ask directly in interviews; test CA-as-reseller vs CA-as-user |
| Misreading $30M+ counts as target market | Explicitly marked unknown (ICP-F03 and above) |
| Client-confidentiality blocks pilots | Use founder-made synthetic or consenting-owner documents first; see [data classification](../security/data-classification.md) (A14, path to be confirmed) |

## 9. Dependencies and cross-references
- [customer-discovery](customer-discovery.md), [competitive-analysis](competitive-analysis.md), [interview script](../business/customer-interview-script.md)
- Parallel agents' files (not edited here; paths are expected, not confirmed): personas/JTBD from A02 in docs/product; vision/MVP from A01; threats from A11; data classification from A14.
- [decision-log](../engineering/decision-log.md), [FOUNDER_CONTEXT](../../FOUNDER_CONTEXT.md)

## 10. Open questions
1. How many families sit in the Rs 100-500 Cr band and who serves them?
2. Do these families have one consolidated sheet owner, and who is it?
3. Can a CA lawfully/contractually share client statements with a third-party tool; with what consent?
4. Does a CA pay for tools, or pass cost to client?
5. Are multi-family offices willing to try a tool from a solo student founder?

## 11. Verification method
Run the interview programme in [customer-discovery](customer-discovery.md); log notes with the template in the script; update segment entries only with quoted evidence; re-check sources S1-S4 against primary report PDFs.

## Sources (accessed 2026-10-13; via web search result summaries, primary pages not all opened)
- S1 https://www.knightfrank.com/research/article/2026/4/wealth-sizing-model-2026-results
- S2 https://www.businesstoday.in/amp/personal-finance/news/story/india-among-top-global-wealth-creators-ranks-6th-in-ultra-rich-population-report-527127-2026-04-23
- S3 https://www.juliusbaer.com/en/insights/wealth-insights/family/the-indian-family-office-playbook/
- S4 https://india.entrepreneur.com/news-and-trends/indias-family-offices-reach-300-in-2024-report/493918
