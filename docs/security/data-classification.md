# Data Classification and Handling Rules

- **Status:** Draft
- **Owner:** A14 (Privacy and Data Governance Specialist)
- **Last updated:** 2026-10-13
- **Task:** T1-05

Labels used: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision (only D-002 India first is approved; D-001 company name is open). Everything here is PROPOSED; the repository has no code. Nothing here is legal advice or a compliance claim; legal points are in [privacy-and-retention.md](privacy-and-retention.md) as questions for qualified counsel. No external or legal review of this document has occurred.

## 1. Purpose and scope

Define data tiers and handling rules for every data category the MVP (D-005, a hypothesis) would touch: uploaded or forwarded statements and capital-call notices, the extractions and summaries derived from them, and operational data. Scope: storage, access, logging, AI-provider transmission, export, retention. Out of scope: threat model and security principles (A11), product scope (A01-A03), legal conclusions.

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| DATA-A01 | Customers are Indian family offices and the CAs/wealth managers serving them (D-004). | Hypothesis |
| DATA-A02 | MVP is read-only extraction from PDFs/emails with an LLM likely used (D-005). | Hypothesis |
| DATA-A03 | No bank credentials, no custody, no execution, so no customer banking-credential tier exists. If this changes, this doc must be revised before any build. | Working assumption |
| DATA-A04 | A CA/wealth manager may upload on behalf of many families, so one account can hold data of several individuals. | Hypothesis |
| DATA-A05 | First pilot uses synthetic or explicitly consented documents. | Working assumption |

## 3. Tiers (DATA-001)

| Tier | Name | Definition | Examples |
|------|------|------------|----------|
| C0 | Public | Intended for public release. | Marketing site copy. |
| C1 | Internal | Company operational data with no customer content. | Internal docs, non-customer metrics, prompt templates without data. |
| C2 | Confidential | Customer-related, low direct harm if exposed alone. | User names, work emails, document titles without content, usage events. |
| C3 | Restricted | Customer financial or personal data whose exposure causes real harm. | Balances, holdings, transactions, full folio/bank account numbers, tax documents, statements, family relationships, derived extractions and summaries, email bodies. |
| C4 | Critical | Highest-harm identifiers and secrets; exposure enables identity theft or account takeover. | Full Aadhaar number, full PAN with name/DOB, KYC document images, ID scans, OTPs, API keys, encryption keys, session tokens, any customer credentials (not collected by design). |

Rule DATA-001a: data takes the highest tier of any element it contains. A summary embedding a full account number is at least C3; a bundle with PAN plus a KYC image is C4. Unclassified data is treated as C3 until classified.

## 4. Classification of MVP data categories (DATA-002)

| ID | Category | Tier | Notes / default stance |
|----|----------|------|------------------------|
| DATA-010 | PAN | C4 when full and linked to name/DOB; C3 if masked | Mask by default (DATA-040). Open decision whether extraction needs PAN at all. |
| DATA-011 | Aadhaar number (any form) | C4 | Avoid: do not extract, index, or store. If present in a document, mask at ingestion before any LLM call; never in sheet or summary (DATA-041). |
| DATA-012 | Bank account numbers | C3 full; C2 if masked to last 4 | Store full only if a pilot need is shown; mask or tokenise by default. |
| DATA-013 | Folio / client / PMS / AIF investor IDs | C3 | Needed for reconciliation. Mask in logs and prompts. |
| DATA-014 | Balances and holdings (units, NAV, value, commitments, drawdowns) | C3 | Core product data. |
| DATA-015 | Transactions (dates, amounts, counterparties) | C3 | Counterparty names may identify third parties. |
| DATA-016 | Tax documents (Form 16, AIS/26AS extracts, capital-gains statements, returns) | C3; C4 if PAN plus identity data | Not in D-005 MVP; Open decision. |
| DATA-017 | KYC documents (ID/address proofs, photos, signatures) | C4 | Not required by D-005. Reject or quarantine by default. |
| DATA-018 | Email content (bodies, headers, attachments, forwarded threads) | C3, assume may contain C4 | Forwarding inbox receives unfiltered content; scan and mask at ingestion; drop non-financial mail. |
| DATA-019 | Family relationships and entity structure (ownership, trusts, nominees) | C3 | Reveals wealth structure even without amounts. |
| DATA-020 | Customer staff/user data (names, emails, roles, phone) | C2 | Includes the CA's team. |
| DATA-021 | [Company] staff data and access records | C2 (C3 for HR/payroll) | HR out of product scope. |
| DATA-022 | Raw uploaded files (original PDFs/emails) | Contents' tier, minimum C3 | Highest-risk copy. |
| DATA-023 | Extracted structured data (consolidated sheet rows) | C3 | Masked variants allowed. |
| DATA-024 | Weekly "due / changed" summaries | C3 | Repeats amounts; email delivery is an export (see s.5). |
| DATA-025 | Embeddings / vector indexes | C3 | Working assumption: embeddings can leak source text; same tier and lifecycle as source. |
| DATA-026 | Caches (parsed text, OCR output, LLM response caches) | C3 | Must have TTL and tenant isolation. |
| DATA-027 | AI prompts and completions | Contents' tier, minimum C3 | System prompts that embed tenant data are C3. |
| DATA-028 | Application, access and audit logs | C2; C3 if payloads leak | Audit logs record who/what/when, not content. |
| DATA-029 | Error traces, analytics, telemetry | C2 maximum | Must never contain C3/C4 values. |
| DATA-030 | Backups and snapshots | Highest tier of contents | Expiry: RET-010 in [privacy-and-retention.md](privacy-and-retention.md). |
| DATA-031 | Secrets, keys, tokens | C4 | Never in repo, logs, prompts, docs. |
| DATA-032 | Synthetic test documents | C0/C1 if verified free of real data | Label as synthetic; a real document edited by hand is not synthetic. |
| DATA-033 | Consent and customer-instruction records | C2 | Retained as evidence (PRIV-010). |

## 5. Handling rules per tier (DATA-003)

| Area | C0/C1 | C2 | C3 | C4 |
|------|-------|----|----|----|
| Storage | Any approved store | Encrypted at rest, tenant-scoped | Encrypted at rest; tenant isolation in DB, search, cache, jobs; per-tenant key separation is an Open decision (A04/A11) | Not stored by default. Documented exception only: field-level encryption or tokenisation, separate store, no plaintext copies |
| Access | Staff | Role-based least privilege | Customer users by role; [Company] staff no standing access, logged break-glass with reason visible to customer | No staff or model access; exception needs founder approval and logging |
| Logging | Free | No C3/C4 values | Object IDs and event types only, never values | Never logged, traced, or sent to analytics |
| AI-provider transmission | Allowed | Allowed, minimised | Only after minimisation and masking (s.6) and only to providers that passed PRIV-030 diligence; real-data pilot requires verified terms | Prohibited; mask or drop first |
| Export | Free | Authorised users | Authorised users only, logged, expiring links; no default email attachment of full sheets | Prohibited except masked form |
| Retention | Business need | See RET rules | See RET rules; deleted on customer instruction | Ephemeral processing only |
| Transit | TLS | TLS | TLS; avoiding C3 detail in emailed summaries is an Open decision | TLS; avoid transit entirely |

## 6. Minimisation, masking and redaction before LLM calls (DATA-004)

- DATA-040 Masking defaults: PAN reduced to last 4 characters; account, folio and card numbers last 4; DOB, phone, personal email, postal address dropped unless the field is the extraction target. Working assumption: last 4 suffices for matching to a user-supplied account list.
- DATA-041 Aadhaar and similar identifiers (passport, voter ID, driving licence, UAN, DIN) are avoided or masked by default: detect at ingestion (pattern, checksum, layout rules, with a test corpus), mask irreversibly (placeholder token, last 4 at most for Aadhaar), drop ID images, never send unmasked values to any model or third party. Detection failure mode is quarantine, not pass-through.
- DATA-042 Send the minimum: field- or page-level excerpts, not whole mailboxes or PDFs; strip headers, signatures, legal footers and unrelated attachments first.
- DATA-043 Pseudonymise reversibly: replace names and account numbers with per-request tokens; the mapping stays in the tenant store and is not sent to the provider; re-hydrate server-side.
- DATA-044 Document text is untrusted data, kept separate from system instructions; it cannot authorise tool calls or permission changes (MasterAgent s.6).
- DATA-045 Use only provider configurations whose retention and training-use terms were verified from actual current terms and account settings, recorded with date (PRIV-030). Never rely on marketing statements.
- DATA-046 Outputs are C3: validate against schema; no full prompt/completion logging in production; debug capture is opt-in, time-limited, synthetic-first.
- DATA-047 If masking fails, the provider is unavailable, or the document is unclassifiable, route to manual review with no provider call.

## 7. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| DATA-D01 | Five-tier model, highest element wins. | Working assumption | Simple enough for a solo founder to apply. |
| DATA-D02 | Aadhaar and KYC images are not MVP inputs. | Working assumption | D-005 does not need them; not collecting removes the highest-risk class. |
| DATA-D03 | Mask before any LLM call by default. | Working assumption | MasterAgent s.5.D and s.6 minimisation. |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Needed before |
|----|-------------|----------------------|---------------|
| DATA-R01 | Data inventory: every stored and logged field carries a tier. | Inventory covers each table/field/log; reviewed by A11 and founder. | Pilot with real documents |
| DATA-R02 | Masking pipeline precedes every LLM call. | Synthetic PAN/Aadhaar/account canaries never appear in captured provider requests. | Pilot with real documents |
| DATA-R03 | No C3/C4 values in logs, traces, analytics. | Seeded-canary log scan finds none. | Pilot with real documents |
| DATA-R04 | KYC/Aadhaar-bearing uploads rejected or quarantined. | Test uploads are quarantined and not indexed. | Pilot with real documents |
| DATA-R05 | Tenant isolation covers cache, embeddings, search, AI context. | Cross-tenant canary returns nothing. | Pilot with real documents |
| DATA-R06 | Inventory re-reviewed when a category or integration is added. | Change-checklist item. | Later |
| DATA-R07 | Synthetic-only pilot: documents provably synthetic, no real identifier patterns. | Labelled corpus; R01-R05 as design only. | Synthetic pilot |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|------------|
| DATA-K01 | Forwarded emails carry unexpected Aadhaar, KYC, or passwords. | Ingestion scanner, quarantine, sender allowlist, user guidance. |
| DATA-K02 | Masking misses OCR-noisy numbers. | Checksum plus fuzzy rules, quarantine on doubt, canary tests. |
| DATA-K03 | Embeddings and caches outlive source deletion. | Same lifecycle as source (RET-004, RET-005). |
| DATA-K04 | CA users upload whole family folders (over-collection). | Allowlist of document types; reject others. |
| DATA-K05 | Debug logging of prompts under time pressure. | DATA-046; CI log scan; no production prompt logging. |

## 10. Dependencies and cross-references

- [privacy-and-retention.md](privacy-and-retention.md): flows, retention, consent, diligence, legal questions.
- A11 threat model and security principles (separate files; not edited here).
- A01-A03 product scope determines which rows apply.
- [Decision log](../engineering/decision-log.md); [Founder context](../../FOUNDER_CONTEXT.md).

## 11. Open questions

1. Does the MVP need full PAN or account numbers, or are last-4 values enough? (A01/founder, validate in interviews.)
2. Are tax or KYC documents in scope for any pilot? Default no.
3. Per-tenant encryption keys on a solo-founder budget (A04/A11).
4. Should summaries be emailed at all, or only linked to an authenticated view?

## 12. Verification method

Compare inventory to the actual schema once code exists; run seeded-canary tests (DATA-R02, R03, R05); founder and A11 sign-off. Counsel review of tier definitions against statutory terms is pending (LEGAL-Q-001).

## 13. Sources

- Internal: `FOUNDER_CONTEXT.md`; `My instructions/MasterAgent.txt` sections 3, 5.D, 6, 8; `My instructions/MultiAgentOrganization.txt` (A14).
- External legal sources, with URLs and access dates: [privacy-and-retention.md](privacy-and-retention.md) s.9.
