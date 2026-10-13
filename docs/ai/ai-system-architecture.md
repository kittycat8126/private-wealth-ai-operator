# AI System Architecture (Extraction Pipeline)

- **Status:** Draft
- **Owner:** A10 (AI and Retrieval Systems Architect)
- **Last-updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. Approved decisions used: D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015. Everything here is PROPOSED; no code exists and no evaluation has been run.

## 1. Purpose and scope

Defines the end-to-end AI path for the narrow MVP (D-008): an uploaded PDF (capital-call notice or the one chosen statement type) becomes a small set of extracted values, each with a source-page pointer, each confirmed by a human before it reaches the sheet or weekly page. Covers pipeline stages, trust boundaries, the model interface, and the provider-down fallback. Companion docs: [prompt-and-context-management.md](prompt-and-context-management.md), [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md), [human-review-and-escalation.md](human-review-and-escalation.md), [ai-data-handling.md](ai-data-handling.md), [tool-permissions.md](tool-permissions.md), [retrieval-and-document-grounding.md](retrieval-and-document-grounding.md), [model-and-provider-evaluation.md](model-and-provider-evaluation.md), [ai-evaluation-framework.md](ai-evaluation-framework.md), [failure-modes.md](failure-modes.md). Storage, job queue and API shapes belong to A05/A08 and are only assumed here (D-016 baseline, Working assumption).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A01 | Input PDFs are digital (text layer present). Scanned/photographed documents are marked "not supported" (OOS-015). | Approved scope (D-008) / Working assumption on how many real PDFs have a text layer |
| AI-A02 | Statement type is not yet chosen (MVP OQ-M1). The pipeline is generic over a per-type field schema; only the capital-call schema is drafted (section 6). | Open decision |
| AI-A03 | An external LLM provider is used; none is chosen or verified (see [model-and-provider-evaluation.md](model-and-provider-evaluation.md)). | Working assumption |
| AI-A04 | The LLM is called through a thin provider-agnostic interface (D-016). | Working assumption |
| AI-A05 | The weekly summary and sheet are produced by deterministic code from confirmed records, with no LLM. | Proposed decision (AI-D04) |

## 3. Pipeline

```mermaid
flowchart TD
  U[1 Upload, A05/A15 handle auth and tenant] --> S[2 Sandboxed worker: type/size checks, text-layer extraction with page and position]
  S -->|no text layer or unsupported| N[Mark not supported, manual entry path]
  S --> H[3 Hidden-text and anomaly scan]
  H --> B[4 Deterministic bank-detail extractor on unmasked text, hash and store]
  B --> M[5 Masker: Aadhaar, PAN, account numbers to typed tokens, residual scan]
  M -->|masker error or residual hit| X[Fail closed, no LLM call, manual path]
  M --> L[6 One LLM call: no tools, one document, schema-constrained output]
  L --> V[7 Validators: schema, quote-in-page, arithmetic, date, currency, plausibility, change flags]
  V --> R[8 Human review: every value confirmed or edited against source page]
  R --> D[9 Confirmed records only feed sheet and weekly page, deterministic code]
```

Every stage runs with the tenant ID taken from the job record, never from document content (SEC-INV-002).

| Stage | Behaviour | Satisfies |
|-------|-----------|-----------|
| AI-001 Upload and parse | Parsing happens only in the sandboxed, network-less worker defined by A05/A15. The AI layer receives extracted text plus page and bounding-box metadata, never the raw file. PDF passwords are used transiently and never reach the AI layer. | SEC-INV-011, SEC-REQ-006, SEC-REQ-007 |
| AI-002 Text extraction | Digital PDF first: text layer by page with positions. Output is a page-tagged text document. No OCR in MVP. A document with no usable text layer gets status `not_supported_scanned`. | OOS-015, MVP-002 |
| AI-003 Hidden-text scan | Detect text that a viewer would not see (white or background-coloured text, font size near zero, off-page position, zero opacity, overlapping layers). Hits are recorded as a document-level flag shown at review and counted; the hidden text is dropped from the model input by default (AI-D08). | SEC-INV-005, THR-005 |
| AI-004 Bank-detail extractor | A deterministic (regex and label based) extractor reads IFSC, account number, UPI handle, payee name near payment-instruction labels from the unmasked text, then stores only a keyed hash plus last-4 for display. Detection of changed beneficiary details is a code comparison against history for the same counterparty, never a model judgement. | SEC-REQ-011, THR-016 |
| AI-005 Masking | Replace Aadhaar-format numbers, PAN-format strings and account/folio-like digit runs with typed tokens (for example `[ACCT_1]`) before any LLM call. Token map lives server-side for the job only. Residual scan after masking: any remaining 12-digit run or PAN-pattern blocks the call. Masking failure is fail-closed. Canary-tested per A14 (see [ai-data-handling.md](ai-data-handling.md)). | DATA-011, SEC-INV-010, SEC-INV-013, PRIV-D02 |
| AI-006 Model call | One document per call, one tenant per call, no tools, instructions and data separated, output constrained to the schema, output token cap, timeout. Details: [prompt-and-context-management.md](prompt-and-context-management.md). | SEC-REQ-008, SEC-INV-004/005/006, SEC-INV-003 |
| AI-007 Validation | Deterministic checks listed in [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md): schema, verbatim-quote-on-cited-page, arithmetic, dates, currency/units, plausibility, bank-detail change. | SEC-REQ-009, SEC-INV-008, THR-017 |
| AI-008 Human review | Every value is confirmed or edited by a permitted person (AP1 in WF-001). Nothing unconfirmed reaches the sheet or weekly page. | MVP-020, SEC-INV-008, SEC-INV-007 |
| AI-009 Output assembly | Sheet and weekly page are produced by code from confirmed records; they hold no raw document text and call no model. | SEC-DEC-003, SEC-REQ-010 |

## 4. Trust boundaries

1. Uploaded file and its text: untrusted (everything inside may be attacker-written).
2. Masker and validators: our code, trusted but tested; a regex masker is not complete (see AI-R02).
3. The model and its output: untrusted-but-useful. Output is a proposal, validated by code and a human; it never selects tenant, recipient, permission, or action (SEC-INV-004).
4. The provider: third-party subprocessor; receives masked text only; terms verified before real data (SEC-INV-013, SEC-REQ-018).
5. The human reviewer: authoritative on values after seeing the source page; subject to automation bias (see [human-review-and-escalation.md](human-review-and-escalation.md)).

The prompt is never a security boundary (AI-D07). Controls that matter are structural: no tools, no network except the provider endpoint, schema and code validation, tenant-scoped job context, human confirmation.

## 5. Model interface (provider-agnostic)

One internal function contract (design, not code): input = {tenant job id, document type, schema version, page-tagged masked text}; output = {schema-valid JSON or typed error, model id and version string, prompt version, token counts, latency}. Provider specifics (structured-output feature, region endpoint, retention settings) stay behind it so a provider can be swapped or disabled (D-016). A kill switch disables all calls (SEC-REQ-025) and routes everything to the manual path.

## 6. Draft field schema, capital-call notice (Working assumption; final set depends on OQ-M1)

Each field is returned as {status: found | not_found | ambiguous, value, page, quote}, where quote is a verbatim span (maximum about 120 characters) from the cited page.

| Field | Type and rule |
|-------|---------------|
| document_type | enum: capital_call_notice, statement_type_1 (when chosen), unsupported |
| issuer_name | string, must appear verbatim in quote |
| notice_date | ISO date |
| due_date | ISO date, must not precede notice_date |
| call_amount | decimal, currency separate; lakh/crore and comma styles normalised by code from quote, not by the model |
| currency | enum of an allowlist (INR, USD, others added deliberately) |
| total_commitment, called_to_date, remaining_commitment | decimals, optional; used for arithmetic checks |
| call_reference | string, optional (for example "Drawdown 4") |
| account_or_folio_ref | a mask token reference only; display is last-4 resolved by code |
| payment_instruction_ref | page pointer plus quote only; no free-text paraphrase |

There is deliberately no free-form "summary" or "notes" field: free text is the easiest channel for injected content to flow downstream (AI-D06). Beneficiary bank details are not model fields (AI-004).

## 7. Fallback when the model or provider is unavailable

| Condition | Behaviour |
|-----------|-----------|
| Transient errors, rate limits | Bounded retry with backoff via the DB-backed queue; job state "waiting for reader"; user sees status, not silence |
| Outage beyond a set limit (proposal: 30 minutes, tune after pilot) | Circuit breaker opens; queued jobs held; user may switch a document to manual entry |
| Manual entry path | Same review screen: page viewer on the left, empty fields on the right, same validators run on typed values. Always available, also when the masker fails or the document is not supported |
| Secondary provider | Used only if already recorded in the provider register as verified (PROV register in [model-and-provider-evaluation.md](model-and-provider-evaluation.md)); otherwise not used. No silent failover to an unreviewed provider |
| Kill switch | Operator disables calls; all new documents go manual |

The weekly page must say when documents are awaiting reading or manual entry, so a missing item is visible rather than silently absent (supports MVP-S3).

## 8. Decisions and rationale

| ID | Decision | Rationale | Label |
|----|----------|-----------|-------|
| AI-D01 | Document-grounded extraction, no retrieval, no embeddings in MVP. | bucket.md OOS-020; SEC-DEC-002; see [retrieval-and-document-grounding.md](retrieval-and-document-grounding.md). | Approved scope via D-008 and bucket.md; design detail Proposed |
| AI-D02 | Mask before every LLM call; fail closed. | Resolves threat-model OQ-08/ESC-002 toward redaction; extraction does not need Aadhaar, PAN or full account numbers. Accuracy effect measured, not assumed. | Proposed (founder to confirm ESC-002) |
| AI-D03 | Model returns value, page and verbatim quote; code verifies the quote exists on that page. | Cheap, deterministic grounding check; also feeds the review UI highlight. | Proposed |
| AI-D04 | Summary and sheet are deterministic, LLM-free. | Limits injection reach; fewer provider calls. ASM-003 in security-principles was amended 2026-10-13 (phase-2 conflict 11) to match: no LLM summary prose. | Proposed |
| AI-D05 | Bank-detail change detection is deterministic code, not the model. | THR-016 is high-impact; a model can be told to ignore changes. | Proposed |
| AI-D06 | No free-text output fields. | Reduces injection channel and unreviewed prose. | Proposed |
| AI-D07 | Prompts are not a security control. | Prompt injection cannot be fully prevented by instructions. | Proposed principle |
| AI-D08 | Hidden text is dropped from model input and flagged. | Removes a common injection carrier; flagged for the reviewer. Risk: legitimate tiny print dropped; mitigated by flag and manual review. | Hypothesis |
| AI-D09 | Optional second redundant pass (second run or second provider) used for disagreement detection. | Cheap signal for THR-017 "detection". Cost doubles; adopt only if evaluation shows value. | Open decision |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion (proposed; none executed) |
|----|-------------|-----------------------------------------------|
| AI-REQ-001 | No model call occurs with unmasked Aadhaar, PAN or account-number patterns. | Canary documents with seeded identifiers: zero appear in captured provider payloads; masker failure yields no call. |
| AI-REQ-002 | The model call has no tools and the worker can reach only the model endpoint. | Config inspection; egress test (SEC-INV-006). |
| AI-REQ-003 | Every displayed value has page and quote pointing at text that exists on that page. | 100% of values pass quote-in-page check or are marked flagged. |
| AI-REQ-004 | Unconfirmed values never reach sheet or weekly page. | Test: sheet and summary generation read only records with state Confirmed or Edited. |
| AI-REQ-005 | Provider-down: documents can still be completed by manual entry. | Simulated provider outage test completes a document end to end. |
| AI-REQ-006 | One document and one tenant per model call. | Payload inspection in two-tenant canary test. |

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R01 | Wrong value accepted by a tired reviewer (THR-017). | Validators, source highlight, no bulk confirm for high-risk fields; see human-review doc. |
| AI-R02 | Masker misses an identifier format and it reaches the provider. | Residual scan, canary suite, provider terms verified, own/family data hygiene (D-014); residual accepted by founder or not. |
| AI-R03 | Masking removes context and lowers accuracy. | Evaluate masked vs unmasked on synthetic data only; masking stays mandatory regardless. |
| AI-R04 | Provider model version changes silently. | Pin exact model versions; re-run evaluation on change (EVAL versioning). |
| AI-R05 | Statement type unchosen delays schema. | Schema per type; capital call first. |

## 11. Dependencies and cross-references

[mvp-scope.md](../product/mvp-scope.md), [out-of-scope.md](../product/out-of-scope.md), [jobs-to-be-done.md](../product/jobs-to-be-done.md), [threat-model.md](../security/threat-model.md), [security-principles.md](../security/security-principles.md), [data-classification.md](../security/data-classification.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [decision-log.md](../engineering/decision-log.md). A05 (architecture) owns storage, queue, sandbox; A08 owns API and data model; A15 owns authorization and secure file handling; A16 owns test plans. Link only; those files may not exist yet.

## 12. Open questions

- OQ-AI-1 Which statement type, hence which second schema (MVP OQ-M1)?
- OQ-AI-2 Does the founder confirm masking-by-default (ESC-002)?
- OQ-AI-3 Does a real sample set show a meaningful share of scanned PDFs, forcing OCR earlier than planned?
- OQ-AI-4 Is a redundant second pass worth its cost (AI-D09)?
- OQ-AI-5 Outage threshold before manual path is offered.

## 13. Verification method

Each AI-REQ is verified by the named test once code exists; results are recorded with date, model/prompt versions (see [ai-evaluation-framework.md](ai-evaluation-framework.md)). Design review by A13 (adversarial) and A11 pending; no review has occurred.
