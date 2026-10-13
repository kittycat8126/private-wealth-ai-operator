# Legal Parameters by Stage

- **Status:** Draft
- **Owner:** A21 (Legal and Regulatory Research Specialist, India)
- **Last updated:** 2026-10-13
- **Task:** D-012 (Task 3 of 3)

Labels: **Verified fact** / **Reported** / **Working assumption** / **Hypothesis** / **Open decision**. This is research, not legal advice. "Probably fine without a lawyer" is a working assumption of risk, not a legal conclusion. No compliance claim is made.

## 1. Purpose and scope

The founder asked (D-012 c) for the legal parameters of every stage. Stages: 0 customer discovery; 1 manual walkthrough with redacted or sample documents; 2 build on synthetic documents only; 3 pilot with 3 real families; 4 paid launch and operating the company. Law IDs (LAW-xxx) are in [constitutional-and-statutory-map.md](constitutional-and-statutory-map.md); LEGAL-Q IDs are A14's, in [privacy-and-retention.md](../security/privacy-and-retention.md); benchmark IDs in [industry-practice-benchmark.md](industry-practice-benchmark.md). Product limits: [out-of-scope.md](../product/out-of-scope.md), [mvp-scope.md](../product/mvp-scope.md). Time budget: about 10 hours a week (D-011).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| STG-A01 | The founder is an individual (student) with no company yet. | Working assumption (FOUNDER_CONTEXT) |
| STG-A02 | Stages 0-2 never touch real client documents or real personal data of third parties. | Working assumption; must be enforced by process |
| STG-A03 | A pilot (Stage 3) uses real documents of families who are clients of CA firms. | Working assumption |
| STG-A04 | Main DPDP obligations commence about May 2027 (LAW-011, Reported). A pilot before then is not exempt from contract, confidentiality, IT Act s.43A or CA-ethics issues. | Hypothesis |

## 3. The sequencing recommendation

The founder plans to hire a lawyer after the build is complete. This works for building and for synthetic testing: Stages 0-2 do not need counsel first. It does not work for Stage 3 and 4. **Recommendation (not a refusal):** the build may finish before counsel is engaged, but no real client document should be uploaded, and no paid customer onboarded, until counsel has answered the pre-pilot LEGAL-Q set (Q-001, 002, 003, 004, 006, 007, 008, 009, 013, 014; A14 marks these "P"). This matches the open D-010 proposal and PRIV-R01. Practical consequence: schedule the one-hour counsel questions at the end of Stage 2 (they can run in parallel with finishing the build), not after Stage 3 starts. A pilot on synthetic documents (PRIV-R08) is allowed before counsel.

## 4. Stage 0: customer discovery interviews

| Item | Detail |
|------|--------|
| Activities | Interviews with CAs and family-office staff; notes; maybe recordings; asking for sample forms. See [customer-interview-script.md](../business/customer-interview-script.md). |
| Laws touched | Interviewee personal data (name, firm, opinions) is personal data; DPDP main duties not yet commenced (LAW-011, Reported). CA confidentiality (LAW-018) if the interviewee shares client facts. Contract-law basics for any NDA (LAW-021). |
| Probably fine now | Notes on professional opinions with a short spoken or written consent; no client identifiers; no recording unless agreed. |
| Question for counsel | None blocking. Optional: whether interview notes with identifiable names need a notice (Q-003 scope). |
| Low-cost steps | (1) Open every interview with: "I do not need any client names or documents; please do not share any." (2) Written or message consent: purpose, what is noted, whether recorded, deletion on request. (3) Store notes in one private folder; delete recordings after transcription. (4) Mutual NDA only if the interviewee asks; do not accept an NDA that covers the whole product idea or restricts you from talking to others. (5) Do not request Aadhaar, PAN or account numbers from anyone. (6) Ask the residency and CA-confidentiality questions (PRIV-040, Q-014) so counsel inherits evidence. |
| Lawyer needed? | No. |
| A14 Q IDs | Q-014 (evidence gathering only), Q-003 (design input). |

## 5. Stage 1: manual walkthrough with redacted or sample documents

| Item | Detail |
|------|--------|
| Activities | Founder (or a CA) walks through a capital-call notice by hand; possibly receives a redacted copy; no software with real data. |
| Laws touched | CA confidentiality (LAW-018): the CA, not the founder, carries the duty; IT Act s.72A and contract confidentiality (LAW-013) if a CA gives non-redacted material; DPDP (LAW-010) potential if personal data is received; Aadhaar restrictions (LAW-015). |
| Probably fine now | Public sample documents from fund or AMC websites; documents the CA fully redacts and confirms in writing contain no identifiable client or counterparty information; documents the founder makes up. |
| Question for counsel | Is "redacted" enough to avoid personal data of third parties? What counts as sufficient redaction (names, folio numbers, amounts, fund names)? (Q-003, Q-014). |
| Low-cost steps | (1) Written redaction checklist sent to the CA: remove names, PAN, Aadhaar, account/folio numbers, addresses, signatures, QR codes, barcodes, document metadata; amounts may remain only if the CA confirms they cannot identify the client. (2) Ask the CA to do the redaction and confirm by message. (3) Founder opens the file, looks for leftover identifiers (including PDF metadata and hidden layers); if any, deletes it and tells the CA. (4) Never accept originals "just this once". (5) Keep files on the founder's own device only; do not upload to any AI tool. |
| Lawyer needed? | Not unless a real document is received. |
| A14 Q IDs | Q-003, Q-009, Q-014. |

## 6. Stage 2: build on synthetic documents only

| Item | Detail |
|------|--------|
| Activities | Writing code; creating synthetic capital-call and statement PDFs; calling an LLM API; hosting a dev environment; using open-source libraries. |
| Laws touched | Contract and terms of every vendor accepted (LAW-021); copyright and IP in code and outputs (LAW-026); open-source licences (LAW-027e); IT Act (LAW-012) is not engaged by synthetic data. DPDP (LAW-010) not engaged if no real personal data. |
| LLM provider use | Provider terms still apply to synthetic prompts (usage policy, account terms). Retention terms are vendor claims: one provider's page states API inputs/outputs auto-deleted within 30 days with exceptions, and does not state training use on that page (BENCH-009; Verified fact for the page text only). Record the actual terms for the chosen tier in the PRIV-030 checklist; do not rely on memory. |
| Probably fine now | Synthetic data created from nothing real (or from public templates with invented values), any provider, any region; developer-account signups in the founder's own name; common permissive open-source licences. |
| Question for counsel (can wait, cheap) | (1) Ownership of code and IP if the founder is a student: does the university or any employer have a claim? Check institutional policy yourself first. (2) Who owns outputs (LAW-026)? (3) Is the founder personally liable before incorporation? |
| Low-cost steps | (1) Synthetic-data rules: values invented or randomised; names from a fake-name list, not real people; PANs/Aadhaar in the format-invalid range or clearly marked fake; account numbers invented; no copying real notices with only names changed; label the corpus "SYNTHETIC" in the filename and metadata (PRIV-R08). (2) Never paste a real document into any tool "just to test". (3) Keep a licence list of dependencies and avoid copyleft licences (e.g. GPL/AGPL) in the shipped service until counsel reviews; keep a simple record of each dependency's licence. (4) Keep API keys out of the repository ([threat-model.md](../security/threat-model.md)). (5) Complete the PRIV-030 provider checklist for the chosen LLM and host now; it is a pilot gate. (6) Build features that A14 requires anyway (deletion, no-content logs, masking) so that counsel reviews a real design. (7) Register and read the host's and LLM provider's data-processing terms and note whether a DPA is available. |
| Lawyer needed? | Not for the build. Book the first one-hour counsel call near the end of this stage, while the build wraps up, so Stage 3 is not delayed. |
| A14 Q IDs | Q-004 (provider region), Q-013 (terms), Q-001 (framing). |

## 7. Stage 3: pilot with 3 real families

| Item | Detail |
|------|--------|
| Activities | CA firms upload real capital-call notices and statements about families; extraction; CA confirms each value; weekly due page; feedback calls. |
| Laws touched | DPDP Act and Rules phase-in (LAW-010, 011: main duties about May 2027, but notice, consent and security design is expected); IT Act s.43A / SPDI Rules (LAW-012, in force until reportedly omitted); CERT-In incident reporting and log duties (LAW-014); Aadhaar restrictions (LAW-015); CA confidentiality (LAW-018); contract and liability (LAW-021); SEBI advice characterisation (LAW-017); regulated-customer outsourcing (LAW-020) if a customer is a PMS/AIF manager; BSA/evidence (LAW-023, minor); constitutional background: privacy as a fundamental right under Article 21 per Puttaswamy (LAW-006) informs how courts read these statutes. |
| Probably fine now | Nothing involving real client documents. Fine now: a synthetic pilot (PRIV-R08), a written pilot agreement draft, a consent form draft. |
| Questions for counsel (pre-pilot gate) | Q-001 which laws apply and from what dates; Q-002 fiduciary or processor; Q-003 notice/consent for individuals in the documents and whether the CA's attestation is enough; Q-004 LLM provider transfer; Q-006 CERT-In applicability; Q-007 breach duties and provider clauses; Q-008 retention minimums; Q-009 Aadhaar/PAN masking approach; Q-013 pilot agreement and DPA terms; Q-014 CA confidentiality limits; Q-005 if any customer is a regulated entity. Plus LAW-017: does the weekly due page, as designed, risk being advice. |
| Low-cost steps | (1) Written pilot agreement signed by the CA firm: purpose, document types, no advice, human confirms values, retention and deletion on request, subprocessors list, breach contact, fees (if any), liability, termination. (2) Written CA attestation per family: authority to upload, consent from the individuals, awareness that an AI provider processes masked text (A14 s.5). (3) Plain-language consent text naming categories of data, the provider category and region (once known), deletion option; counsel to review. (4) Do not collect or store Aadhaar; mask PAN and account numbers before any LLM call. (5) Do not use real documents to develop or tune beyond the pilot instance; no training on customer data (PRIV-D04). (6) Prepare an incident runbook that fits a six-hour reporting question; know who to call. (7) Make security claims narrow and true; no "secure"/"compliant" copy. (8) Keep pilot to 3 families and write each one's deletion date in advance. |
| Lawyer needed? | **Yes, before the first real document.** Treat this as the gate, with the pre-pilot Q set answered in writing (PRIV-R01) and the pilot agreement and consent text reviewed. |
| A14 Q IDs | Q-001, 002, 003, 004, 005, 006, 007, 008, 009, 013, 014 (pre-pilot); Q-012 (rights requests, may be needed before paid use). |

## 8. Stage 4: paid launch and operating the company

| Item | Detail |
|------|--------|
| Activities | Incorporation; bank account; invoicing; terms and privacy policy; support access to customer data; marketing; breach response; vendor management. |
| Laws touched | Companies Act 2013 / LLP Act 2008 and optional DPIIT recognition (LAW-024); GST (LAW-025, Not found; check with a CA); Income-tax Act 2025 for the company's own tax from 1 April 2026 (LAW-016, Reported); DPDP full obligations, if commenced (LAW-010, 011); CERT-In (LAW-014); contract law and consumer law (LAW-021, 022); evidence (LAW-023); IP (LAW-026); SEBI advice (LAW-017); advertising and misleading claims (no source read; Not found). |
| Probably fine now | Drafting terms and policy outlines from the structure in the benchmark (BENCH-C01..C08); choosing an entity type after a CA conversation. |
| Questions for counsel | Q-011 advisory-like summaries and licensing; Q-012 rights requests, grievance officer and response times; Q-013 customer terms, DPA, liability cap, subprocessors, exit deletion; Q-010 if NRIs or foreign assets appear; entity choice and founder liability; whether DPIIT recognition is worth the effort; who is responsible for breach notices to the Board and individuals. |
| Low-cost steps | (1) Incorporate before charging anyone; a CA can advise on company vs LLP and GST. (2) Written terms and a privacy notice built from your own data flow, not copied (BENCH-D01). (3) Support-access rules: break-glass with customer-visible log (PRIV s.5 item 7). (4) Keep a subprocessor register and re-check provider terms quarterly (PRIV-K02). (5) Marketing: avoid "secure", "bank-grade", "compliant", "certified" unless true and proven; the Out-of-Scope list already bans such claims (OOS-032). (6) Footer on every summary: information only, source cited, confirm with your CA (OOS-R2). (7) Invoice manually until pricing is validated (OOS-027). |
| Lawyer needed? | Yes, as an ongoing but light-touch relationship: terms, DPA, privacy notice, rights-request process, and a review after the Rules commence. |
| A14 Q IDs | Q-011, 012, 013, 010; reconfirm Q-001, 007 against actual commencement dates. |

## 9. Cross-cutting "never do" list (tied to OOS)

| ID | Never | OOS link | Why (research basis) |
|----|-------|----------|----------------------|
| STG-N01 | Never move, initiate or schedule money, including "pay this call". | OOS-001 | Licensing/RBI scope unknown; Art. 19(6) permits reasonable licensing restrictions (LAW-004). |
| STG-N02 | Never place trades or investment orders. | OOS-002 | SEBI regime (LAW-017). |
| STG-N03 | Never submit tax returns or statutory filings. | OOS-003 | Professional and tax law; CA domain (LAW-016, 018). |
| STG-N04 | Never sign, accept or acknowledge a capital call for a client. | OOS-004 | Contract law (LAW-021); authority. |
| STG-N05 | Never change security permissions through an AI action. | OOS-005 | Security design; s.43A reasonable security (LAW-012). |
| STG-N06 | Never phrase output as a recommendation ("you should redeem", "this is a good investment") or take a fee for advice. | OOS-006 | LAW-017; wording is a counsel review item. |
| STG-N07 | Never build or advertise cross-border money flows or outbound-flow features. | OOS-007 | FEMA/RBI scrutiny (LAW-027a, Hypothesis). |
| STG-N08 | Never collect, extract or store Aadhaar numbers; never upload real client documents before the Stage 3 gate; never claim certification or compliance. | DATA-011; OOS-032 | LAW-015; A14 gate. |

## 10. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| STG-D01 | Counsel is not needed to finish the build (Stages 0-2). | Working assumption | No real data, no customers. |
| STG-D02 | Counsel answers the pre-pilot Q set before Stage 3 starts. | Working assumption (recommendation to founder; D-010 is Open) | Real third-party personal data; CA confidentiality; unclear roles. |
| STG-D03 | Counsel is booked near the end of Stage 2. | Working assumption | Avoid dead time within a 10 h/week plan. |

## 11. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Before |
|----|-------------|----------------------|--------|
| STG-R01 | Interview consent and no-client-data opener in use. | Script updated and a sample note stored. | Stage 0 interviews |
| STG-R02 | Redaction checklist sent to every CA who offers a sample. | Message sent; CA confirmation saved. | Stage 1 |
| STG-R03 | Synthetic corpus labelled and a repository check for real identifiers. | Label present; spot-check logged. | Stage 2 |
| STG-R04 | PRIV-030 checklist items 1-6 and 9 recorded for LLM and host. | Dated evidence in register. | Stage 3 |
| STG-R05 | Pre-pilot Q set answered in writing, agreement and consent text reviewed. | Advice filed; docs updated. | Stage 3 |
| STG-R06 | Entity incorporated; terms and privacy notice reviewed; breach runbook written. | Documents exist and are dated. | Stage 4 |

## 12. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| STG-K01 | A CA sends real documents at Stage 1 or 2. | Redaction checklist; delete on sight; tell the CA. |
| STG-K02 | Founder, being busy, skips the counsel step before the pilot. | Calendar the call at Stage 2 end; make it a go/no-go. |
| STG-K03 | Dates or duties change (DPDP Rules, Board). | Re-check LAW-011 before each stage gate. |
| STG-K04 | Customer-facing copy overclaims. | OOS-032; counsel reviews launch copy. |
| STG-K05 | Founder's personal liability before incorporation. | Incorporate before paid use; ask counsel earlier if a contract is signed. |

## 13. Questions to bring to the lawyer (ranked by urgency)

Engagement size is a rough guess from the shape of the question, not a fee statement.

| Rank | Question | A14 ID | Size |
|------|----------|--------|------|
| 1 | Are we a data fiduciary, processor or both, and what duties follow now vs. from May 2027? | Q-002, Q-001 | One-hour call to scope; written view is bigger |
| 2 | What do we need from the CA and from the individuals in the documents (notice, consent, attestation)? Review the pilot agreement and consent text. | Q-003, Q-013, Q-014 | Document review: bigger engagement |
| 3 | Is sending masked text to a foreign LLM provider acceptable, and which provider terms are needed? | Q-004, Q-013 | One-hour question plus a provider-terms review |
| 4 | CERT-In and breach notification: do they bind us, and what is our runbook? | Q-006, Q-007 | One-hour question |
| 5 | Is our Aadhaar/PAN "mask at ingestion then discard" approach acceptable? | Q-009 | One-hour question |
| 6 | Retention and deletion minimums for documents, logs and consent records. | Q-008 | One-hour question |
| 7 | Could the weekly due-and-changed summary be characterised as investment advice? Review wording. | Q-011 / OOS-006 | One-hour question, then a copy review |
| 8 | Regulated customers (PMS/AIF managers, wealth managers): do outsourcing directions flow to us? | Q-005 | One-hour question, customer-dependent |
| 9 | Customer terms: liability cap, indemnity, IP/output ownership, governing law, DPA. | Q-013 | Bigger engagement (drafting) |
| 10 | Incorporation, founder liability, student IP, DPIIT recognition, GST. | none | Mostly CA/company-secretary work; small legal check |
| 11 | Rights requests, grievance contact, NRI and foreign-asset facts. | Q-012, Q-010 | Later; one-hour question each |

## 14. Dependencies, open questions, verification method

Dependencies: [constitutional-and-statutory-map.md](constitutional-and-statutory-map.md), [industry-practice-benchmark.md](industry-practice-benchmark.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [data-classification.md](../security/data-classification.md), [threat-model.md](../security/threat-model.md), [decision-log.md](../engineering/decision-log.md) (D-010 open, D-012), [out-of-scope.md](../product/out-of-scope.md), [customer-interview-script.md](../business/customer-interview-script.md).

Open questions: (1) Does D-010 become an approved decision binding the founder to the Stage 3 gate? (2) Which university or employer policy governs a student founder's IP? (3) Will any pilot CA be a SEBI-registered adviser themselves? (4) Is the pilot unpaid, and does that change the contract analysis?

Verification method: each stage gate (before Stage 2, 3, 4) the founder checks the requirement rows STG-R01..R06, re-reads LAW-011 dates, and records the result with a date here. Counsel's written answers replace the "probably fine" labels in this file.

## 15. Sources

All statute and regulation sources are listed with URLs and access dates (2026-10-13) in [constitutional-and-statutory-map.md](constitutional-and-statutory-map.md) section 11 and [industry-practice-benchmark.md](industry-practice-benchmark.md) section 9. Internal sources: A14's [privacy-and-retention.md](../security/privacy-and-retention.md); A01's [out-of-scope.md](../product/out-of-scope.md); [decision-log.md](../engineering/decision-log.md).
