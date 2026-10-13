# Industry Practice Benchmark (Indian adjacent services)

- **Status:** Draft
- **Owner:** A21 (Legal and Regulatory Research Specialist, India)
- **Last updated:** 2026-10-13
- **Task:** D-012 (Task 2 of 3)

Labels: **Verified fact** = the page said it (a company's own claim, not independently verified as true) / **Reported** / **Working assumption** / **Hypothesis** / **Open decision**. Research, not legal advice. Every row records only what a fetched page said; "absent" means the fetched text did not contain it, which may also mean the fetch captured only part of a page.

## 1. Purpose and scope

The founder asked (D-012 b) to take reference from services already operating in India. This file records how adjacent companies present their legal footing in public pages, extracts patterns, and lists what a solo-founder product can copy in structure (never wording). It maps to [constitutional-and-statutory-map.md](constitutional-and-statutory-map.md) and [legal-parameters-by-stage.md](legal-parameters-by-stage.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| BENCH-A01 | A page that says "ISO 27001 certified" is a claim; no certificate was inspected. | Working assumption |
| BENCH-A02 | Public pages are a floor of what is expected, not proof of compliance by the company. | Working assumption |
| BENCH-A03 | The fetch tool returns a model-condensed view of each page, so quotes are short and can miss text. | Working assumption |

## 3. Per-company record (all pages accessed 2026-10-13)

| ID | Company / page | Role stated | Registrations claimed | Hosting and subprocessors | Retention and deletion | Security claims | Disclaimers and liability | AI / customer-data | Breach commitment |
|----|----------------|-------------|----------------------|---------------------------|------------------------|-----------------|---------------------------|--------------------|-------------------|
| BENCH-001 | MProfit Terms of Use (https://www.mprofit.in/terms-of-use, dated 12 Dec 2023) and Privacy (https://www.mprofit.in/privacy, same date) | Terms: MProfit Software Private Limited owns site/software; binding contract. Privacy: does not say controller or processor. | None found on these pages. | Hosting: no location named. Unnamed "companies, agents, or contractors" for IT, payments, analytics, support. | General "only as long as necessary"; account deletion via platform "shall automatically delete all your data"; other data by email to support; no periods. | "encryption, passwords, ... some physical security measures"; no certification. | "as is" without warranty; users told to "verify every information"; users to verify capital gain reports before filing; Section 44AB report "for informational purposes only"; page does not say "not investment advice". Liability limited to amounts paid in that calendar year; excludes indirect loss; Indian law, Mumbai courts, arbitration; claims barred after 60 days. | AI not mentioned. User "solely responsible" for data uploaded. | None; "cannot guarantee its absolute security". |
| BENCH-002 | ClearTax Privacy (https://cleartax.in/s/privacy). Terms and security pages returned 404 at the URLs tried. | Provided by Defmacro Software Private Limited; does not say controller/processor. | Names partners ClearSharp Technology (ERI for e-filing) and Right Horizon Investment Advisory Services as "Strategic Partners". | Hosting location absent. Unnamed service providers, payment gateways, advertisers; recipients include tax and market authorities. | General "as long as necessary"; completed ITR copies retained; correction via support; no deletion process described. | "industry-recognized security safeguards"; no certification. | Assumes "no responsibility" for losses from privacy/security breach; does not guarantee transmissions secure. | Not stated. | None. |
| BENCH-003 | Zerodha Privacy (https://zerodha.com/privacy-policy/) | Site owned by Zerodha Broking Limited; also covers Zerodha Commodities. Names a GDPR DPO and legal@ contact. | SEBI broker INZ000031633; depository IN-DP-431-2019; NSE/BSE/MCX/MSEI member (stated). | Hosting absent. Names Google Analytics, an e-Sign ASP that receives Aadhaar (says it does not share with Zerodha), DigiLocker, two partner firms; others unnamed. | "save such information as required by the law, and as directed by the regulators". | HTTPS, "SSL encryption in certain places"; no certification. | "Perfect security does not exist"; policy changes without notice; says it does not give stock tips. | Not stated. | None; only advises users to change passwords if compromised. |
| BENCH-004 | INDmoney Privacy (https://indmoney.com/privacy-policy) | Covers INDmoney Tech Pvt Ltd and subsidiaries; "Corporate Agent" for insurance. Grievance officer named. | INDstocks as SEBI stock broker INZ000305337 and DP. No RIA or RA number appears on the page. | States personal data stored/processed "exclusively within India", with exceptions (US stocks broker; data given to a user-connected AI assistant's provider "may be processed outside India"). AWS KMS named for stored NPS passwords; other vendors unnamed. | Not longer than necessary except law (SEBI IA Regs 2013, IRDAI, PMLA named); deletion by request in Settings subject to legal retention; anonymised data may be kept indefinitely. | "ISO 27001:2022 certified" and PCI DSS (claims); bug bounty; annual third-party assessment promised, "future commitment". | Disclaims third-party content and partners' practices; users indemnify for inaccurate information. | AI assistant data disclosure mentioned. | "legally required disclosures ... without any unreasonable delay"; no timeline. |
| BENCH-005 | Sahamati (https://sahamati.org.in/) | Industry alliance and self-described RBI-designated SRO for the AA ecosystem; not an AA. | Page lists 17 operational AAs, 2 certifiers, 176 FIPs, 1,076 FIUs (as stated). | n/a | n/a | Central Registry and certification services for trusted entities. | "This information cannot be shared without your consent." | Consent-driven principle. | n/a |
| BENCH-006 | OneMoney (https://www.onemoney.in/) | Calls itself an RBI-licensed Account Aggregator; no licence number on the fetched text. | "India's First RBI-Licensed Account Aggregator"; "Fully compliant with DPDP Act" (their claim). | Hosting absent. | Consent example shows one-year duration; deletion not described. | "End-to-end encryption"; no named certification. | Marketing claims, no liability text seen. | "We never store your banking credentials / access your financial information / analyze your personal financial data." | Not stated. |
| BENCH-007 | Anumati (https://www.anumati.co.in/) | Offered by Perfios Account Aggregation Services Pvt Ltd. | Footer cites NBFC-AA certificate number and date (a registration claim; number recorded on the page). | Hosting absent. | Not described. | Four third-party trust seals; what they verify is not explained. | Footer: RBI does not guarantee the company's financial soundness. | "Anumati cannot read, much less store, your data." | Not stated. |
| BENCH-008 | Eton Solutions (https://eton-solutions.com/) | Global family-office platform with India entities (Bengaluru LLP and a GIFT City entity named). Legal links listed: Privacy Policy, Data Processing Agreement, Data Controller Agreement, Information Security Policy Statement, Responsible AI Policy (contents not fetched). | Claims ISO 27001, ISO 27701, ISO 42001 and an AICPA SOC badge (report type not stated). | Hosting absent. Bring-your-own-key encryption offered. | Not on this page. | As in left columns (claims). | Not on this page. | Responsible AI Policy exists; "keep AI private, ethical, compliant" (claim). | Not on this page. |
| BENCH-009 | Anthropic privacy centre (a model-provider, relevant as our likely subprocessor) https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data | Provider of API. | n/a | n/a | API inputs/outputs auto-deleted within 30 days, with exceptions (zero data retention agreement, policy enforcement, legal); flagged content up to 2 years. | n/a | n/a | Page does not state training use; a separate article would. Not read. | n/a |

**Not reachable or empty (do not infer content):** Zerodha Coin/Console-specific terms (not tried separately); Kuvera privacy (https://kuvera.in/privacy-policy) returned only a title; ClearTax terms and security pages (404); MProfit privacy at /privacy-policy (404; the /privacy URL worked); CAMS (https://www.camsonline.com/Investors/Policies/Privacy-Policy) returned only a title; MF Central privacy (403); Finvu privacy (title only) and Finvu home page (404 for /; https://www.finvu.in/ not fetched usefully); AtlasFive product pages not fetched (Eton site only). KFintech and other global tools not tried.

## 4. Common patterns (Hypotheses drawn from the above)

| ID | Pattern | Seen in |
|----|---------|---------|
| BENCH-P01 | Entity is named with legal form; a grievance or data contact is given. | 001, 002, 003, 004 |
| BENCH-P02 | Role (controller/processor/fiduciary) is rarely stated explicitly; only Eton lists separate DPA and Data Controller Agreement documents. | 001, 002, 008 |
| BENCH-P03 | Regulatory registration numbers appear only for entities that hold them (broker, AA); none of the data-tool pages (MProfit, ClearTax) claim an adviser registration on these pages. | 003, 004, 007 |
| BENCH-P04 | Hosting location is usually not stated; INDmoney is the exception and states India-only with listed exceptions. | 004 |
| BENCH-P05 | Subprocessors are described by category, rarely named. | 001, 002, 003, 004 |
| BENCH-P06 | Retention is "as long as necessary or law requires"; no periods. | 001, 002, 003, 004 |
| BENCH-P07 | Security claims range from general encryption language to ISO 27001 / PCI / SOC claims. | 004, 008 |
| BENCH-P08 | Disclaimers: "as is", verify before filing, informational purposes, liability capped at fees paid, indirect loss excluded, unilateral changes. | 001, 002, 003 |
| BENCH-P09 | No page fetched gives a specific breach-notification timeline; at most "without unreasonable delay". | all |
| BENCH-P10 | Statements about AI use and training on customer data are mostly absent; AA firms make explicit "we do not store/read your data" claims. | 006, 007 |

Reading the patterns: the market norm is thin, generic policies. A DPDP-era product that states role, retention, deletion, subprocessors and a breach process specifically (as A14 proposes) would be more concrete than most of these pages. That is a trust opportunity, not evidence it is sufficient.

## 5. What a solo founder can reasonably copy in structure (not wording)

| ID | Structural element | Note |
|----|--------------------|------|
| BENCH-C01 | Named legal entity, address, grievance/contact email on every legal page. | Needs incorporation first. |
| BENCH-C02 | Separate Terms, Privacy Notice, and a one-page Security & Data Handling summary. | Eton's separate DPA/Information Security documents are a good model for later. |
| BENCH-C03 | Plain "what we are / are not" block: extracts and organises information from documents you provide; not investment, tax or legal advice; user confirms every value. | Ties to OOS-006. Counsel to review wording. |
| BENCH-C04 | Subprocessor list by category, then by name once chosen, with region. | Stronger than the norm. |
| BENCH-C05 | Retention and deletion table with periods (from A14 RET table once confirmed). | Only after counsel confirms. |
| BENCH-C06 | Liability section: cap tied to fees paid, exclusion of indirect loss, governing law, dispute forum. | Counsel decides numbers and enforceability. |
| BENCH-C07 | Breach process described in one paragraph (who is told, in what order), no invented timeline. | Align with LAW-014 and LAW-011 after counsel. |
| BENCH-C08 | Honest security wording: state what is done; do not claim certifications ([out-of-scope.md](../product/out-of-scope.md) OOS-032). | Note the benchmark companies' claims are theirs, unverified. |

**Warning: do not copy any company's wording verbatim.** Policies are copyrighted, were written for different facts (brokers, AAs, tax filers), and copied text can promise things (retention, hosting, certifications) that the product does not do, which becomes a misleading-claim risk. Use headings only; write the content from the product's real data flow ([privacy-and-retention.md](../security/privacy-and-retention.md)).

## 6. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| BENCH-D01 | Copy structure only; draft text from our own data flow; counsel reviews before any real customer sees it. | Working assumption | Different facts; accuracy of claims. |
| BENCH-D02 | Make no certification or "compliant" claims. | Working assumption | None obtained; OOS-032. |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| BENCH-K01 | Partial page capture misrepresents a company. | Treat table as indicative; re-read pages directly before citing publicly. |
| BENCH-K02 | Copied wording promises unsupported practices. | BENCH-D01. |
| BENCH-K03 | Benchmark firms are mostly regulated entities with different duties. | Do not infer our legal obligations from their pages. |

## 8. Dependencies, open questions, verification

Cross-references: [constitutional-and-statutory-map.md](constitutional-and-statutory-map.md), [legal-parameters-by-stage.md](legal-parameters-by-stage.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [competitive-analysis.md](../product/competitive-analysis.md). Open questions: (1) Which firms' full terms (Kuvera, CAMS, MF Central, Finvu, AtlasFive) can the founder read directly in a browser? (2) Do any CA-focused tools publish a CA-confidentiality statement (relevant to LAW-018)? Verification method: founder opens each URL in a browser, compares against this table, and records differences with date.

## 9. Sources (accessed 2026-10-13)

https://www.mprofit.in/terms-of-use ; https://www.mprofit.in/privacy ; https://cleartax.in/s/privacy ; https://zerodha.com/privacy-policy/ ; https://indmoney.com/privacy-policy ; https://sahamati.org.in/ ; https://www.onemoney.in/ ; https://www.anumati.co.in/ ; https://eton-solutions.com/ ; https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
