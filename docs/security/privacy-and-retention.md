# Privacy, Retention, Consent and India Legal Landscape

- **Status:** Draft
- **Owner:** A14 (Privacy and Data Governance Specialist)
- **Last updated:** 2026-10-13
- **Task:** T1-05

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision (only D-002; D-001 name is open). Everything is PROPOSED; no code exists. This document gives NO legal conclusions and makes NO compliance claim. Every legal point is a question for qualified counsel. No legal, security or vendor review has occurred.

## 1. Purpose and scope

Map how data would flow through [Company]'s MVP (D-005, a hypothesis), set retention and deletion rules including derived data, define a consent and customer-instruction model for a service used by CAs and families, give a subprocessor/AI-provider diligence checklist, list data-residency questions, and record the India legal landscape as questions for counsel. Classification lives in [data-classification.md](data-classification.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| PRIV-A01 | Customers are Indian family offices and CAs/wealth managers (D-004). | Hypothesis |
| PRIV-A02 | [Company] acts on customer instructions (a processor-like role), but whether it is legally a "data processor" or "data fiduciary" for any data is unknown. | Open decision (counsel) |
| PRIV-A03 | An LLM provider and a cloud host will be used; neither is chosen. No vendor is selected in this document. | Working assumption |
| PRIV-A04 | First pilot uses synthetic or explicitly consented documents. Each workspace carries a data class: `synthetic`, `own_family` or `third_party`. D-014 allows the founder's and family's own real documents (`own_family`) in dev/test, run local-only with no hosted backups (D-020); third-party client documents stay gated by D-010 and counsel. *Amended 2026-10-13 (phase-2 conflicts 2, 9).* | Working assumption |
| PRIV-A05 | Uploaded documents concern identifiable individuals (family members, third-party counterparties), who are not [Company]'s direct users. | Hypothesis |

## 3. Data-flow map (PRIV-001)

```mermaid
flowchart TD
  subgraph Collection
    U[Customer or CA user upload] --> I[Ingestion gateway]
    E[Forwarded email inbox: deferred, not in MVP, D-007] -.-> I
  end
  I --> S1[File scan: type, size, malware, quarantine]
  S1 -->|reject or quarantine| Q[Quarantine store, short TTL]
  S1 --> RAW[(Raw document store, C3, per-tenant)]
  RAW --> P[Parser/OCR sandbox]
  P --> M[Detect and mask identifiers: Aadhaar, PAN, account numbers]
  M -->|whole masked document text, one document per call| LLM{{LLM provider: third-party subprocessor, region TBD}}
  LLM -->|structured output| V[Validate against schema]
  V --> X[(Extractions and sheet, C3)]
  P --> EMB[(Embeddings and caches, C3, TTL)]
  X --> SUM[Weekly due / changed summary]
  SUM --> OUT[Authenticated view or export to customer]
  RAW --> BK[(Backups, expiry per RET-010)]
  X --> BK
  I --> LOG[(Audit and app logs, no content)]
  LLM --> LOGP[Provider-side retention: UNVERIFIED]
  DEL[Customer deletion or contract-end instruction] -.-> RAW
  DEL -.-> X
  DEL -.-> EMB
  DEL -.-> BK
  DEL -.-> LOGP
  HOST[Cloud host, email, monitoring: subprocessors TBD] --- RAW
```

*Amended 2026-10-13 (phase-2 conflict 10): the flow sends the whole masked text of one document to the LLM, as A10 designs it ([ai-data-handling.md](../ai/ai-data-handling.md) AI-D71), not selected excerpts; masking is mandatory before every call (D-019). This needs counsel and provider diligence (LEGAL-Q-004). The embeddings box (EMB) is Later; the MVP has no embeddings (SEC-DEC-002). The email inbox and outbound email are deferred (D-007, D-022).*

Third-party touchpoints requiring diligence: LLM/OCR provider, cloud host, inbound email provider, outbound email provider, error/monitoring tools, backup storage, payment provider (later). All are TBD; no vendor selected here.

## 4. Retention and deletion rules (RET)

All durations are Working assumptions for a pilot, to be validated by counsel and customer contracts. Defaults err short; the customer may instruct otherwise.

| ID | Data | Proposed rule | Label |
|----|------|---------------|-------|
| RET-001 | Raw uploaded files | Retain while the tenant is active, because originals are the evidence for extractions; customer can delete any file at any time. Delete within 30 days of contract end or deletion instruction. Synthetic-pilot files: 30 days default. | Working assumption |
| RET-002 | Quarantined / rejected uploads | Delete within 7 days. | Working assumption |
| RET-003 | Extractions and consolidated sheet | Deleted with the source file; or retained if the customer exports and instructs. | Working assumption |
| RET-004 | Embeddings and indexes | Deleted when source is deleted, within 24 hours of source deletion. Deletion is verified by a cross-index test. | Working assumption |
| RET-005 | Caches (OCR/parse/LLM response) | TTL maximum 24 hours; purge on source deletion. | Working assumption |
| RET-006 | AI prompts/completions | Not stored in production by default. Debug capture opt-in, maximum 7 days, synthetic first. | Working assumption |
| RET-007 | Provider-side retention | Contract/configuration target: zero or the shortest available; actual terms must be verified (PRIV-030) and recorded; if provider retention exceeds target, that provider is not used with real data. | Open decision |
| RET-008 | Application/security logs | No content. Retention is a configuration value, defaulting to 365 days for security and audit logs until counsel answers (LEGAL-Q-006, D-013; reported figures of 180 days and one year are unverified; no legal conclusion is drawn). Operational (non-security) log retention is also configurable; the earlier 90-day figure is superseded as a default. *Amended 2026-10-13 (phase-2 conflict 8).* | Open decision |
| RET-009 | Consent and instruction records | Keep for the contract term plus a period set by counsel (LEGAL-Q-008); contain no document content. | Open decision |
| RET-010 | Backups | Encrypted; maximum 35-day rolling expiry (hosted environments only; first real-document runs are local-only with no hosted backups, and their data is deleted after each declared test session, D-020; the founder declares the session; *amended 2026-10-13, phase-2 conflict 9*); deletion propagates by expiry, not by editing backups; restore procedure re-applies the deletion ledger so deleted data is not resurrected. | Working assumption |
| RET-011 | Deletion ledger | Keep a minimal record (object IDs, time, requester) of what was deleted, no content, to support restore re-deletion and audit. | Working assumption |
| RET-012 | Exports and emailed summaries held by customers | Outside [Company] control after delivery; warn in product and contract. Prefer links to the authenticated view. | Working assumption |
| RET-013 | Staff access records | Retain with security logs per RET-008. | Open decision |
| RET-014 | Deletion SLA | Verified deletion of all primary stores within 30 days of request, backups within RET-010 expiry, confirmation to the requester. | Working assumption |

Deletion must cover: primary DB, object store, search index, vector index, caches, job queues, derived summaries, sent-summary records, provider-side data (by provider deletion mechanism, if any), and backups by expiry.

## 5. Consent and customer-instruction model (PRIV-010)

Context: a CA may upload on behalf of a family; the family members and counterparties in the documents are not the account holder. Whether [Company] may rely on the CA's authority, and what notice or consent individuals need, is a legal question (LEGAL-Q-002, LEGAL-Q-003).

Proposed operating model (Working assumption, subject to counsel):

1. **Roles recorded per tenant:** the tenant is one family workspace and there is no organisation entity in the MVP (SEC-DEC-005; *amended 2026-10-13, phase-2 conflict 3*). Roles are Owner, Member, Viewer and a time-boxed delegate (D-018): the Owner (a family member, or a CA on the family's behalf), Authorised users, and Data subjects named in the workspace (families/entities). Each upload is tagged to a family/entity workspace.
2. **Instruction record:** at onboarding, the customer (the workspace Owner) records in writing (a) the purpose (document extraction and summaries), (b) the categories of documents it will upload, (c) that it has authority and any needed consents from the individuals concerned, (d) permitted subprocessors, (e) retention choice, (f) a named contact for deletion and access requests.
3. **CA-to-family chain:** a CA firm acting for several families must hold per-family authority; [Company] records the CA's attestation per family workspace and exposes a revoke action; revocation triggers RET-014 deletion for that workspace.
4. **Purpose limitation:** data is used only to deliver the service to that tenant; no cross-tenant use; no model training on customer data by [Company]; provider training use must be verified off (PRIV-030).
5. **Pilot with real documents:** requires explicit written consent per individual or entity whose data is in the documents, in plain language, naming the AI provider category and region once known, plus a deletion option. Synthetic documents need none.
6. **Requests handling:** a queue for access, correction and deletion requests from customer contacts, with a response target (to be set by counsel).
7. **Transparency:** customers can see who at [Company] accessed their data (break-glass log).

## 6. Subprocessor and AI-provider diligence checklist (PRIV-030)

Use for every provider before real data flows. Record the answer, the evidence (document name, section, URL), the date checked, and who checked. Never assume; "not found" is recorded as "unverified" and blocks real-data use.

| # | Question | Evidence needed |
|---|----------|-----------------|
| 1 | Is prompt/input/output data retained? For how long? Is retention configurable or disable-able for our account tier? | Current terms, DPA, account settings screenshot |
| 2 | Is customer data used for model training or product improvement? Opt-out default? | Terms, API data-usage policy |
| 3 | Is data reviewed by humans (abuse monitoring)? Under what conditions? | Terms, trust documentation |
| 4 | Where is data processed and stored (regions, can region be pinned)? Does any processing leave India? | Region documentation, contractual commitment |
| 5 | Is a DPA offered; does it cover Indian law and our processor role; liability and indemnity terms? | Signed or standard DPA |
| 6 | Who are the provider's own sub-processors; how are changes notified; can we object? | Sub-processor list URL, notice mechanism |
| 7 | Security attestations available (e.g. independent audit reports), pen-test summaries, encryption at rest/in transit, key control? | Reports under NDA; mark unverified if not seen |
| 8 | Breach notification commitments and timelines compatible with our obligations? | DPA clause |
| 9 | Deletion: API/process to delete data, timeline, backup expiry, certificate of deletion? | Documentation |
| 10 | Access controls for provider staff; government/legal-request handling and notification policy? | Transparency report, terms |
| 11 | Data export and portability on exit; lock-in? | Terms |
| 12 | Service-level, availability, and a fallback if unavailable (DATA-047)? | SLA |
| 13 | Does the provider's terms restrict use for financial data, or require customer disclosure to end users? | Acceptable-use policy |
| 14 | Change control: does the provider change models or terms with notice; do we monitor? | Change log process |

Gate: no provider receives real C3 data until items 1-6 and 9 are recorded as verified. Record results in a register (to be created by the founder; this document does not create one).

## 7. Data residency questions (PRIV-040)

1. Must customer data stay in India for any customer segment (for instance entities that are themselves regulated, or customer contracts)? (LEGAL-Q-004, LEGAL-Q-005)
2. Do the CAs/families themselves have residency expectations, and what do interviews show? (Hypothesis, unvalidated.)
3. Can the LLM provider process in India or guarantee no cross-border transfer? If not, is transfer of whole masked document text acceptable to customers and counsel? (LEGAL-Q-004)
4. Are logs, backups and support tools also India-resident? Transfers via support or monitoring tools are easy to miss.
5. Are any customers NRIs or holders of foreign assets/documents, so that foreign law may apply? (LEGAL-Q-010)

## 8. India legal landscape (all as questions for qualified counsel)

Research method: web search on 2026-10-13. Sources below are mostly law-firm and vendor summaries; the primary Gazette/regulator texts were NOT fetched and are marked unverified. Search-reported facts are labelled "Reported, unverified against primary text".

| Topic | What searches reported | Source | Accessed | Verification |
|-------|-----------------------|--------|----------|--------------|
| DPDP Act 2023 and DPDP Rules 2025: notification and phase-in | Rules notified in the Gazette on 13 November 2025 (one source says 14 Nov); Board provisions in force on publication; consent-manager provisions after 12 months; bulk of fiduciary obligations after 18 months, reported as 13 May 2027 (one source 14 May 2027); a second phase date of 13 November 2026 is listed by one source only. | https://www.hoganlovells.com / https://ca.hoganlovells.com/en/publications/indias-digital-personal-data-protection-act-2023-brought-into-force- ; https://www.azbpartners.com/bank/indias-digital-personal-data-protection-act-phased-rollout-and-key-compliance-milestones/ ; https://dpdp.myndsolution.com/wiki/guides/key-dates-and-commencement/ | 2026-10-13 | Reported, unverified against Gazette; dates disagree by a day between sources |
| DPDP obligation themes | Reported: notice, consent, security safeguards, breach intimation to individuals and the Board, retention and erasure with prior notice, significant data fiduciary extras, rules applying to fiduciaries, processors and consent managers. | https://www.scconline.com/blog/post/2025/12/26/digital-personal-data-protection-rules-2025-key-highlights/ | 2026-10-13 | Unverified; processor-specific duties not found in results |
| IT Act s.43A and SPDI Rules 2011 | Reported as still in force; s.43A to be omitted when DPDP s.44(2) commences, reported as 13 May 2027. | https://ksandk.com/data-protection-and-data-privacy/what-happens-spdi-rules-after-dpdp-enforcement/ ; https://www.barandbench.com/amp/story/view-point/meity-notifies-final-digital-personal-data-protection-rules-2025 | 2026-10-13 | Unverified against primary text |
| CERT-In Directions of 28 April 2022 | Reported: issued under s.70B(6) IT Act, effective 27 June 2022; report specified cyber incidents within 6 hours of becoming aware; keep ICT logs 180 days rolling, within India; sources disagree on scope and who is covered. | https://psalegal.com/new-cert-in-directions-overview-and-implications/ ; https://www.mondaq.com/india/it-and-internet/1202576/everything-you-need-to-know-about-indias-new-guidelines-related-to-cyber-incident-reporting-by-cert-in | 2026-10-13 | Unverified; official CERT-In text (cert-in.org.in) not read |
| SEBI cloud framework | Reported: circular SEBI/HO/ITD/ITD_VAPT/P/CIR/2023/033 dated 6 March 2023 for SEBI-regulated entities; covers data ownership and localisation, CSP due diligence. Applies to regulated entities, not obviously to [Company]; may matter if a customer is regulated or if regulated entities (PMS, AIF managers) are the sources. | https://www.taxmann.com/post/blog/sebi-introduces-framework-for-adoption-of-cloud-services-by-regulated-entities/ ; https://www.medianama.com/2023/03/223-sebi-mandates-data-loclisation-regulated-entities/ | 2026-10-13 | Unverified; relevance to [Company] unknown |
| RBI outsourcing of IT services | Reported: Master Direction issued 10 April 2023, effective 1 October 2023, for RBI-regulated entities' material IT outsourcing, includes cloud. [Company] is not known to be an RBI-regulated entity's vendor; relevance depends on customers. RBI data-localisation terms were not confirmed. | https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=12486 (search result; page not fetched) | 2026-10-13 | Unverified; page not read |
| Account Aggregator framework | Reported: RBI-licensed NBFC-AAs move data between regulated entities on a customer consent artefact; commercial operation from September 2021. Relevant only if [Company] later integrates (D-005 excludes integrations). | https://hyperverge.co/blog/account-aggregator-framework-rbi/ ; https://vinodkothari.com/2020/02/nbfc-aa-consent-gateways/ | 2026-10-13 | Unverified; primary RBI Master Direction not read; FIU/FIP roles not confirmed |
| Aadhaar handling by private entities | Reported: use of Aadhaar for identity verification requires a UIDAI licence; masked Aadhaar (last 4 digits) recommended by UIDAI in a May 2022 advisory that was withdrawn on 29 May 2022; blog claims about storage bans could not be confirmed. | https://www.theweek.in/news/biz-tech/2022/05/29/dont-share-aadhaar-photocopy-use-masked-version-uidai.amp.html | 2026-10-13 | Unverified; Aadhaar Act text and current UIDAI circulars not read |

Items not researched or unverified: Companies/trust law confidentiality duties of CAs (ICAI code of ethics), Income Tax Act document-retention duties for taxpayers, SEBI/AMC investor-data rules, FEMA/LRS for foreign assets, sectoral AIF/PMS obligations, any 2026 amendments or Board orders after November 2025, and any court rulings. Marked unverified: all of the above.

### Questions for qualified counsel (LEGAL-Q)

For each: facts to give counsel, then the question. Timing column: P = needed before a pilot with real documents; L = later.

| ID | Question for counsel | Facts to provide | When |
|----|----------------------|------------------|------|
| LEGAL-Q-001 | Which Indian laws, if any, apply to [Company]'s collection and processing of statements and capital-call notices for the pilot, and from what dates (DPDP Act and Rules phase-in, s.43A/SPDI until omission, IT Act generally)? | Product description (D-005), document types, categories in [data-classification.md](data-classification.md), pilot dates, customer types. | P |
| LEGAL-Q-002 | In the arrangement where a CA or family office uploads documents about family members and third parties, is [Company] a data fiduciary, a data processor, or something else, and does that differ by data category? | Role model in s.5, contract flow, who decides purposes. | P |
| LEGAL-Q-003 | What notice, consent or other basis is needed for individuals whose data is in uploaded documents (not our direct users), and is the CA's attestation sufficient evidence? What must the pilot consent form say? | Consent model s.5, document categories, pilot design. | P |
| LEGAL-Q-004 | Do any rules restrict transfer or processing of this data outside India, including to an LLM provider processing whole masked document text? Are there notifications or restrictions that could name specific countries? | Provider region facts (to be verified), masking design, data categories. | P |
| LEGAL-Q-005 | If a customer is a SEBI- or RBI-regulated entity or a wealth manager/PMS/AIF manager, do outsourcing, cloud or localisation directions bind us contractually through them? Are CAs or unregulated family offices affected? | Customer list types, services, hosting region. | P (customer-dependent) |
| LEGAL-Q-006 | Do CERT-In directions (incident reporting, log retention) apply to [Company]; what incidents trigger what reporting; what log duration and location? | Architecture facts, log types, hosting. | P |
| LEGAL-Q-007 | What breach-notification duties will apply to us as processor or fiduciary, to whom, and in what time; what contract clauses should we require of providers? | Incident process (A11), roles from Q-002. | P |
| LEGAL-Q-008 | What retention minimums and maximums apply to documents, consent records, audit logs and deletion ledgers; does a customer's statutory record-keeping affect our deletion duties? | RET table s.4. | P |
| LEGAL-Q-009 | Is storing or masking Aadhaar numbers, PAN, or KYC images by a non-licensed private entity restricted, and is "mask at ingestion then discard" an acceptable approach? | DATA-011, DATA-041, ingestion design. | P |
| LEGAL-Q-010 | How do cross-border facts (NRI customers, foreign-asset statements, foreign provider staff access) change the analysis? | Customer profile once known. | L |
| LEGAL-Q-011 | Would future bank/Account Aggregator integrations, tax-document handling, or advisory-like summaries change the regulatory position (including any need to be a licensed entity)? | Roadmap, current D-005 scope. | L |
| LEGAL-Q-012 | Are users' rights requests (access, correction, erasure, grievance) and a grievance contact required of us, and what response times apply? | Request handling s.5. | P/L |
| LEGAL-Q-013 | What should the DPA and customer terms say about liability, subprocessors, audit rights and deletion on exit? | Checklist s.6, retention s.4. | P |
| LEGAL-Q-014 | Does any sector confidentiality duty (e.g. the CA's own professional confidentiality) limit what a CA can lawfully upload to us? | CA user flow. | P |

## 9. Sources

All accessed 2026-10-13 via web search; summaries only, primary texts not fetched.

- https://ca.hoganlovells.com/en/publications/indias-digital-personal-data-protection-act-2023-brought-into-force-
- https://www.azbpartners.com/bank/indias-digital-personal-data-protection-act-phased-rollout-and-key-compliance-milestones/
- https://www.scconline.com/blog/post/2025/12/26/digital-personal-data-protection-rules-2025-key-highlights/
- https://dpdp.myndsolution.com/wiki/guides/key-dates-and-commencement/
- https://ksandk.com/data-protection-and-data-privacy/what-happens-spdi-rules-after-dpdp-enforcement/
- https://www.barandbench.com/amp/story/view-point/meity-notifies-final-digital-personal-data-protection-rules-2025
- https://psalegal.com/new-cert-in-directions-overview-and-implications/
- https://www.mondaq.com/india/it-and-internet/1202576/everything-you-need-to-know-about-indias-new-guidelines-related-to-cyber-incident-reporting-by-cert-in
- https://www.taxmann.com/post/blog/sebi-introduces-framework-for-adoption-of-cloud-services-by-regulated-entities/
- https://www.medianama.com/2023/03/223-sebi-mandates-data-loclisation-regulated-entities/
- https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=12486
- https://hyperverge.co/blog/account-aggregator-framework-rbi/
- https://vinodkothari.com/2020/02/nbfc-aa-consent-gateways/
- https://www.theweek.in/news/biz-tech/2022/05/29/dont-share-aadhaar-photocopy-use-masked-version-uidai.amp.html
- Internal: FOUNDER_CONTEXT.md, MasterAgent.txt s.3, 5.D, 6, 8; MultiAgentOrganization.txt (A14).

## 10. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| PRIV-D01 | Short default retention; derived data shares source lifecycle. | Working assumption | Reduces exposure; matches MasterAgent s.6. |
| PRIV-D02 | No real data to any provider until checklist items 1-6, 9 verified. | Working assumption | MasterAgent s.6: verify actual terms. |
| PRIV-D03 | Pilot with real documents requires explicit written consent and counsel input on the consent form. | Working assumption | Individuals in documents are not our users. |
| PRIV-D04 | No [Company] training on customer data. | Working assumption | Trust positioning in FOUNDER_CONTEXT. |

## 11. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Needed before |
|----|-------------|----------------------|---------------|
| PRIV-R01 | Counsel answers LEGAL-Q-001 to 004, 006 to 009, 013, 014 in writing. | Written advice filed; this doc updated with answers. | Pilot with real documents |
| PRIV-R02 | Signed customer instruction record and per-person consent. | Forms exist and are stored for each pilot tenant. | Pilot with real documents |
| PRIV-R03 | Provider checklist completed for each provider in the flow. | Register filled, evidence dated. | Pilot with real documents |
| PRIV-R04 | Verified deletion test across stores, indexes, caches. | Test shows no residual data after deletion, backups by expiry. | Pilot with real documents |
| PRIV-R05 | Retention values confirmed or changed by counsel. | RET table updated. | Pilot with real documents |
| PRIV-R06 | Residency decision documented (PRIV-040). | Decision recorded with reason. | Pilot with real documents |
| PRIV-R07 | Rights-request process and grievance contact. | Process documented and tested. | Later (before paid use), counsel may advise earlier |
| PRIV-R08 | Synthetic-document pilot: none of R01-R05 gates real data, but documents must be provably synthetic. | Corpus labelled. | Synthetic pilot |

## 12. Pre-pilot data-handling bar (summary)

For a pilot with real documents: DATA-R01 to R05 implemented and tested, PRIV-R01 to R06 complete, KYC/Aadhaar not collected, masking before every LLM call, no content in logs, deletion tested. For a synthetic pilot: documents labelled synthetic, no real identifiers, flows may use any provider.

## 13. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|------------|
| PRIV-K01 | Legal dates (DPDP) mis-stated because sources disagree. | Counsel confirms against Gazette; document marked unverified. |
| PRIV-K02 | Provider terms change after diligence. | Re-check at least quarterly and on notice; record date. |
| PRIV-K03 | Backups resurrect deleted data. | Deletion ledger re-applied on restore (RET-011). |
| PRIV-K04 | CA uploads without authority from family. | Attestation, revoke, deletion path, counsel review. |
| PRIV-K05 | Customers expect India-only processing that LLM providers cannot give. | Early interview question; fallback to manual or region-pinned provider. |
| PRIV-K06 | Solo-founder capacity makes controls slip. | Keep scope minimal: synthetic pilot first, defer integrations. |

## 14. Dependencies and cross-references

- [data-classification.md](data-classification.md) for tiers and masking rules.
- A11 threat model, security principles and abuse cases (separate files, not edited here), esp. incident response and logging.
- A01-A03: scope of document types and customer segments; interview questions on residency (Q in s.7).
- [Decision log](../engineering/decision-log.md); [Repository assessment](../engineering/repository-assessment.md) (notes legal review not done).

## 15. Open questions

1. Is [Company] processor, fiduciary, or both (LEGAL-Q-002)? 2. Which retention windows will customers accept? 3. Does any pilot customer need India-only processing? 4. Can the founder afford per-tenant keys and a region-pinned LLM option? 5. Are emailed summaries acceptable? 6. Which counsel, and at what pilot stage will the founder engage them?

## 16. Verification method

Counsel written responses; checklist register with dated evidence; deletion and canary tests once code exists; re-verification of all s.8 sources against primary Gazette/regulator texts by counsel or founder before reliance; re-check on each provider terms update.
