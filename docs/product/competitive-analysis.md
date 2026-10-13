# Competitive Analysis

- **Status:** Draft
- **Owner:** A03 (Market Intelligence and Customer Discovery)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis requiring validation / Open decision / Approved decision. Approved: D-002 only (D-001 name is open).

## 1. Purpose and scope
Record real alternatives that an Indian family office or its CA could use instead of [Company], with only what is verifiable. Everything was gathered on 2026-10-13 from web-search result summaries; most pages are vendor marketing or third-party directories (low reliability) and **primary vendor pages were not opened**. No pricing, capability or customer is invented. "Not confirmed" means exactly that. Pricing for any vendor is unknown unless a source is cited.

## 2. Competitor register
| ID | Alternative | Type | Verified (source, accessed 2026-10-13) | Not confirmed / unknown |
|----|-------------|------|-----------------------------------------|--------------------------|
| COMP-001 | Excel/Sheets + family accountant | Substitute | Spreadsheet reliance cited by earlier surveys (FundCount 2022, RBC/Campden 2025) as an operational risk: **not re-verified this session**. | Real prevalence in Rs 100-500 Cr families; hours spent per week. |
| COMP-002 | Eton Solutions AtlasFive | Family-office ERP | Launched in India July 2024; Catamaran (Narayana Murthy's family office) announced as launch customer; Eton HQ North Carolina, 300+ employees in Bengaluru; platform reported at $781B for 665 families worldwide (press release figures); stated plan for GIFT City presence (S1, S2). | Pricing; minimum size; whether it targets or serves smaller offices; any rollout status after July 2024 (none found). "Aimed at large offices" in FOUNDER_CONTEXT is a working assumption, not shown by the press release. |
| COMP-003 | WealthSpectrum (Applied Software Pvt Ltd) | Indian wealth/portfolio platform | Described as India-born, unifying front/middle/back office for wealth managers, investment managers, multi-family offices; a 2025-26 article says it is preparing AI-powered analytics (S3). | **"Adding AI agents" is NOT confirmed**: source shows only a forward plan for AI/analytics. Pricing, customer count unknown. |
| COMP-004 | Addepar | Global wealth reporting platform | Has an office in Pune (S4). Pricing not published; third-party estimates vary widely (about $50k+/yr entry to 0.8-3 bps; sources conflict) (S5). | Whether it sells to Indian family offices, Indian data feeds, Indian-statement parsing. Treat price estimates as unreliable. |
| COMP-005 | Masttro | Global family-office platform | Vendor/competitor marketing says it offers consolidated wealth views and "Documents AI" for capital-call/K-1 extraction, fixed subscription not tied to AUM (S6, S7). Bases listed as Switzerland, US, Mexico, Chile. | India presence not found; Indian document formats; price. Statements come from vendor-authored and rival-authored pages. |
| COMP-006 | Asora | Family-office data aggregation SaaS | Listing says it automates data capture, performance insights, reporting; European roots with US team (S7). | India presence, price, Indian custodians. |
| COMP-007 | Altoo | Swiss wealth overview platform | Directory says it oversees bankable and non-bankable assets for wealth owners and family offices; accounting/back-office outside core; pricing not published (S8). | India presence; price. |
| COMP-008 | Kubera | Low-cost portfolio tracker (US-oriented) | Reported pricing about $249-250/yr Essentials and $2,499-3,600/yr "Black" (sources conflict); white-label from about $299-399/month (S9, S10). | India-specific features/currency; accuracy of these figures (third-party reviews). |
| COMP-009 | MF Central / CAMS / KFintech CAS | Free investor-side mutual-fund consolidation | AMFI: CAS is a joint initiative of CAMS and KFintech giving consolidated statement across all MFs, emailed only to investors with registered email; MF Central is a joint hub for viewing/downloading portfolio and CAS, launched Sept 2021 (S11, S12, S13). | Covers mutual funds only per sources; does not cover PMS, AIF, bank statements (verify). |
| COMP-010 | Account Aggregator (AA) ecosystem | Consent-based data-sharing rails | Government figures as of 31 Mar 2026: 179 FIPs, 989 FIUs live; RBI-registered AAs reported at 17 (S14). CDSL lists Equity, Mutual Fund, ETF, IDR, CIS, AIF, InvIT, REIT units as FIP data types (S15). Sahamati advisory (March 2026): RTAs disabled account discovery and data fetch for **demat** MF folios via AA (KFIN Nov 2025, CAMS 1 Mar 2026); holdings still reachable via depository schema (S16). | Whether non-demat folios, PMS, and AIF capital-call notices flow through AA; who may become an FIU (regulatory eligibility); cost. Questions only. |
| COMP-011 | The CA / wealth manager's own process | Human service substitute | Not researched in sources. | Fees, turnaround, how they consolidate. Interview target. |
| COMP-012 | "Tamarind" (named in task brief) | Unresolved | Search returned nothing; could not identify what it refers to. | Identity unknown; do not use until clarified. |

## 3. Comparative observations (all hypotheses requiring validation)
1. The documented global/Indian vendors seem oriented to formal offices or wealth managers; no source examined shows a product aimed at Rs 100-500 Cr families, but absence in search results is **not evidence of absence**.
2. Free MF consolidation (COMP-009) probably covers part of the MF problem; PMS/AIF/bank documents and capital-call notices are the plausible gap. To verify by interview and by trying MF Central with a consenting user.
3. Masttro states document extraction for capital calls; this suggests the idea is not novel globally. [Company]'s differentiation (Indian formats, price, CA channel, read-only) is a hypothesis.
4. AA access may reduce the value of parsing for bank/MF data, but the March 2026 demat-MF change shows access can change. Treat the AA angle as a question.

## 4. Questions to verify (AA and statement-parsing angle only)
- Q-AA1: Can a small startup become an FIU, and what are the cost, timeline and compliance obligations?
- Q-AA2: Which asset classes held by a family office (PMS, AIF, unlisted, bank deposits) are actually available through AA today?
- Q-AA3: Can AIF capital-call notices be obtained through any rail, or only as emailed PDFs?
- Q-AA4: Is parsing a user-provided statement PDF permissible without user's login credentials and under DPDP obligations (legal review needed, none done).

## 5. Assumptions
- ASM-009 (customer-discovery): existing platforms are too heavy/expensive for the target band.
- ASM-010: free tools leave PMS/AIF/capital-call gaps.
- Both are unverified.

## 6. Decisions and rationale
No competitive decision is approved. Open decision OD-COMP-1: position as "complement to the CA and Excel" rather than "ERP replacement", because the substitute is probably Excel+CA (COMP-001, COMP-011). Needs interview evidence.

## 7. Requirements / acceptance criteria
- AC-1: each vendor row has a primary-source URL opened and read (currently secondary only).
- AC-2: obtain at least 3 demos/price quotes or a user's account of price for COMP-002..COMP-008, or mark "declined".
- AC-3: at least 5 interviewees describe what they use today, filling the substitute rows from evidence.

## 8. Risks and mitigations
| Risk | Mitigation |
|------|------------|
| Reliance on vendor-authored marketing | Mark low reliability; open primary pages in next pass |
| Incumbent adds Indian parsing | Monitor quarterly; interview question about vendor offers |
| AA/regulatory changes shift the landscape | Watch Sahamati advisories (S16) |

## 9. Dependencies and cross-references
[ideal-customer-profile](ideal-customer-profile.md), [customer-discovery](customer-discovery.md), [interview script](../business/customer-interview-script.md), [decision-log](../engineering/decision-log.md). Legal/regulatory review (RBI, DPDP, SEBI) is not done (see repository-assessment).

## 10. Open questions
Price levels in India for any listed vendor; who actually buys WealthSpectrum; what "Tamarind" refers to; whether CAMS/KFin positions on AA have changed since March 2026.

## 11. Verification method
Open primary vendor pages and regulators' pages; request demos; interview users; re-run this register quarterly and record access dates.

## Sources (all accessed 2026-10-13)
- S1 https://www.businesswire.com/news/home/20240710134450/en
- S2 https://www.wealthbriefing.com/html/article.php/eton-solutions-secures-big-india-win-for-erp-platform
- S3 https://andsimple.co/insights/powering-the-era-of-professionalised-wealth-management-in-india
- S4 https://www.crowdfundinsider.com/tag/ruchir-swarup/
- S5 https://www.kubera.com/blog/addepar-pricing (competitor-authored)
- S6 https://masttro.com/insights/best-family-office-software (vendor-authored)
- S7 https://www.asora.com/blog/masttro-competitors (competitor-authored)
- S8 https://andsimple.co/compare/altoo-vs-masttro (directory)
- S9 https://x1wealth.com/compare/kubera-alternatives (competitor-authored)
- S10 https://www.kubera.com/kubera-for-financial-advisors-wealth-managers
- S11 https://www.amfiindia.com/investor-corner/investor-center/cas.html
- S12 https://amfiindia.com/investor-corner/online-center/download-CAS.html
- S13 https://moneylife.in/article/onestop-common-mf-platform-launched-by-cams-and-kfintech/65199.html
- S14 https://financialservices.gov.in/account-aggregator-framework
- S15 https://www.cdslindia.com/Investors/FIP.html
- S16 https://sahamati.org.in/wp-content/uploads/2026/03/Sahamati_Advisory_MemberSuccess_2026-03_02.pdf
