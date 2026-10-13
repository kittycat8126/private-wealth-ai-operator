# AI Data Handling

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

What data enters, leaves and persists in the AI path: masking, minimisation, provider retention gating, caches, logs, deletion, and use of own/family documents in development (D-014). Classes follow [data-classification.md](../security/data-classification.md); retention values belong to A14 ([privacy-and-retention.md](../security/privacy-and-retention.md)) and are not set here.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A71 | Extraction does not need Aadhaar, PAN or full account numbers. | Working assumption; account/folio reconciliation handled in code via tokens and last-4 |
| AI-A72 | Names, fund names, amounts and dates are sent to the provider (C3). Masking is not anonymisation. | Verified fact about design; legal effect Open (LEGAL-Q-004) |
| AI-A73 | A regex masker has less than 100% recall on messy PDFs. | Working assumption |

## 3. Data flow table

| Data | Sent to provider? | Stored by us | Note |
|------|-------------------|--------------|------|
| Original PDF | No | Object store, tenant-scoped (A05) | Never sent as a file in MVP |
| Page text, unmasked | No | Transient in worker memory; not persisted by AI layer | Bank-detail extractor reads it, keeps hashes and last-4 only |
| Masked page text | Yes | Optional cache with short TTL, tenant-scoped, deleted with document (DATA-026) | Cache is off unless needed; decision A05/A14 |
| Mask token map | No | Job memory only | Never logged |
| Model output JSON | Returned | Stored as extraction record with versions, page and quote | Quote is document text, C3 |
| Prompts/completions in logs | n/a | Not stored (AI-215) | Logs hold ids, versions, token counts, latency, error class |
| Aadhaar number | Never | Never | DATA-011 |
| Full PAN, full account/folio | Never | Not by AI layer; hashed/last-4 for bank-detail compare | DATA-010, 012 |
| PDF passwords | Never | Never | SEC-REQ-007 |

## 4. Requirements

| ID | Requirement | Satisfies | Acceptance criterion (proposed) |
|----|-------------|-----------|----------------------------------|
| AI-601 | Mask Aadhaar-format (12 digits, optionally checksum-valid), PAN-format, and account/folio digit runs (including those following labels such as "A/c", "Folio", "IFSC" neighbours) before any LLM call. | DATA-011, SEC-INV-013, THR-014 | Canary documents containing planted identifiers in varied layouts (spaced, hyphenated, split across lines, in tables): none found in captured provider payloads. Report recall per pattern; failures block release. |
| AI-602 | Residual scan after masking blocks the call on any remaining identifier-like run. Fail closed. | SEC-INV-010 | Test with masker disabled by fault injection: no provider call is made. |
| AI-603 | Masker rules are versioned and canary-tested per A14 on every change. | PRIV-D02 | CI test exists. |
| AI-604 | No real data goes to any provider until PRIV-030 items 1-6 and 9 are recorded as verified for that provider and configuration, and the founder accepts the residual. Synthetic data may use any provider (PRIV-R08, STG). Own/family data under D-014 additionally requires the provider's retention terms recorded and written consent. | SEC-INV-013, SEC-REQ-018, D-014 | Register entry dated, with URL and who checked. |
| AI-605 | Provider account configured for minimum retention and no training where the provider offers it; configuration screenshot stored as evidence. | THR-014 | Evidence file. |
| AI-606 | Region pinned where the provider offers it; region recorded; cross-border position decided with counsel (LEGAL-Q-004, PRIV-040). | PRIV-040 | Decision record. |
| AI-607 | Deletion of a document deletes extraction records, any text cache and any debug capture; provider-side deletion is requested or relied on per verified terms (PRIV-030 item 9). | SEC-INV-015, MVP-041 | Canary deletion test across stores. |
| AI-608 | AI logs and metrics contain no document text, quotes, values or identifiers. | SEC-REQ-014, DATA-029 | Canary-string log scan. |
| AI-609 | Corrections and extraction results are used only inside the owning tenant's workspace and for our offline evaluation of own/family/synthetic data; never to fine-tune or train. Evaluation sets use synthetic or consented own/family documents only (D-014); third-party client documents stay gated (D-010). | PRIV-D04, SEC-INV-014 | Dataset provenance register. |
| AI-610 | D-014 hygiene for own/family test documents: written consent per person; no Aadhaar or full PAN uploaded (removed before upload); no real documents in git or logs; local or encrypted storage; delete-everything step after each test run, including provider-side per verified terms. | D-014 | Checklist signed per test session. |

## 5. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D71 | Send the whole masked document text rather than selected excerpts. privacy-and-retention data-flow text says "masked excerpts only"; excerpt selection would itself need a pre-reader. Treat this as a documented deviation for A14 to confirm. *Amended 2026-10-13 (phase-2 conflict 10): privacy-and-retention data flow now states whole masked document text; the design still needs counsel and provider diligence (LEGAL-Q-004).* | Resolved in docs; counsel/provider diligence open |
| AI-D72 | The model never sees mask tokens' real values, and the display of masked references is resolved by code. | Proposed |
| AI-D73 | Operational log retention for AI events follows A14's RET values (a configuration value, default 365 days for security and audit logs pending counsel; amended 2026-10-13, phase-2 conflict 8); D-013 stays open. | Open decision |

## 6. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R71 | Identifier leaks through unusual layout (image-embedded text is not extracted, so not sent either). | Canary suite; residual scan; provider terms; consented data only until gates. |
| AI-R72 | Names and amounts still reach a foreign provider. | Residency decision, counsel, customer disclosure. |
| AI-R73 | Provider retention longer than assumed (for example abuse-monitoring logs). | Verification items in model-and-provider-evaluation; quarterly re-check (PRIV-K02). |
| AI-R74 | Debug captures linger on a laptop. | Off by default; TTL; D-014 delete step. |

## 7. Dependencies and cross-references

[data-classification.md](../security/data-classification.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md), [security-principles.md](../security/security-principles.md), [model-and-provider-evaluation.md](model-and-provider-evaluation.md), [ai-evaluation-framework.md](ai-evaluation-framework.md), [decision-log.md](../engineering/decision-log.md).

## 8. Open questions

- OQ-AI-71 Is name masking needed (hypothesis: no, names are needed for matching fund and addressee)?
- OQ-AI-72 Do folio numbers need to be tokenised, or only account numbers (they are C3, DATA-013, "mask in prompts")? Current design masks both.
- OQ-AI-73 Counsel view on masked-text transfer abroad (LEGAL-Q-004).

## 9. Verification method

Canary tests (A14 and A16), configuration inspection, register review, deletion test. None performed.
