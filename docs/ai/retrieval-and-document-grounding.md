# Retrieval and Document Grounding

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

States what retrieval the MVP uses (none), how outputs are grounded in the source document, and what would have to change if search or document Q&A is added later. Pipeline context: [ai-system-architecture.md](ai-system-architecture.md).

## 2. Statement of position

**The MVP uses document-grounded extraction, not retrieval.** One uploaded document is converted to page-tagged text and sent alone, masked, in one model call. There is no embedding, no vector store, no search index over document content, no cross-document or cross-tenant context, no conversation memory. This follows bucket.md (free-form chatbot, search, embeddings: OOS-020, reopen only after AI security design) and SEC-DEC-002 / conflict C-03 in [threat-model.md](../security/threat-model.md) (Approved scope through D-008; design detail Proposed).

## 3. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A21 | A capital-call notice or one statement fits in a single model context after page tagging (tens of pages at most). Page-count cap enforced at upload. | Working assumption; check against real sample sizes |
| AI-A22 | Users get the value they need from extraction plus the weekly page; Q&A is not needed for the pilot (SEC-OQ-01). | Hypothesis |

## 4. How grounding works without retrieval

| ID | Mechanism | Satisfies |
|----|-----------|-----------|
| AI-101 | Text is tagged by page (and line/position metadata held by code). The model must return a page number and a verbatim quote for each value. | SEC-INV-008, MVP-011 |
| AI-102 | Code checks that the quote exists in the cited page text (normalising whitespace); failure marks the value flagged, not shown as read. | SEC-REQ-009 |
| AI-103 | Code checks that the value is derivable from the quote (for example the digits in the amount appear in the quote after lakh/crore/comma normalisation). | THR-017 |
| AI-104 | The review UI opens the PDF at the page with the quote highlighted using the stored position; if the highlight cannot be located, the page opens without it and the value is flagged. | MVP-011 |
| AI-105 | Only structured confirmed records move downstream; raw text is not kept beyond the job and cache TTL (see [ai-data-handling.md](ai-data-handling.md)). | SEC-INV-003, SEC-INV-015 |

Limits: a quote proves the text exists, not that the model chose the right occurrence (for example a prior-period amount). Hence the human check and plausibility rules.

## 5. What changes if search or Q&A is added (reopen conditions and design obligations)

Not in MVP. Reopen only when bucket.md condition is met ("Summaries prove insufficient; AI security design done") and A11 re-runs the threat model (conflict C-03, SEC-DEC-002).

| ID | New obligation | Why |
|----|----------------|-----|
| AI-111 | Per-tenant index and encryption boundary; tenant filter enforced in the data layer on every query, not in the prompt. | THR-001, THR-006, SEC-INV-003 |
| AI-112 | Embeddings classed C3, same lifecycle and deletion as source (DATA-025); deletion canary test across the index. | SEC-INV-015, THR-013 |
| AI-113 | Retrieved passages are untrusted data; indirect prompt injection test suite from A13; retrieval-manipulation tests. | THR-005 |
| AI-114 | Answers must cite document and page for every claim; uncited statements are suppressed. A refusal path for "not in the documents". | SEC-INV-008 |
| AI-115 | Authorisation of each retrieved item against the requesting user before it enters the context. A CA with several families must never have two tenants in one context. | SEC-REQ-023, ABUSE-008 |
| AI-116 | Query and answer logging policy (content not logged; DATA-027). Retention of conversation memory decided by A14. | SEC-INV-010 |
| AI-117 | New evaluation set: answer faithfulness, citation correctness, cross-tenant leakage under search. | EVAL framework extension |
| AI-118 | Still tool-less. Any tool (email draft, export) triggers [tool-permissions.md](tool-permissions.md) reopen conditions. | SEC-INV-006/007 |

## 6. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D21 | No retrieval or embeddings in MVP. Rationale: removes cross-tenant and deletion surface; extraction does not need it; solo-founder time (D-011). | Proposed, consistent with Approved D-008 |
| AI-D22 | Full masked document in one call rather than chunk retrieval. Rationale: simplest, no index; cost bounded by page cap. | Proposed |
| AI-D23 | Long documents beyond the page cap are rejected with a message, not chunked silently. Rationale: chunking invites missed items. | Proposed |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| AI-REQ-101 | No embedding, vector index or document search exists in the MVP codebase or infrastructure. | Dependency and infrastructure inspection at release gate. |
| AI-REQ-102 | 100% of displayed values carry a verified page pointer or a visible flag. | Test over the golden set. |
| AI-REQ-103 | No model call contains content from more than one document or tenant. | Payload canary test. |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R21 | Pressure to add "ask a question" during pilots. | Bucket rule; show reopen conditions to founder. |
| AI-R22 | Real notices exceed page cap or have attachments. | Measure on samples; adjust cap; reject, do not truncate. |
| AI-R23 | Quote check passes on the wrong occurrence. | Plausibility checks, human review. |

## 9. Dependencies and cross-references

[bucket.md](../../bucket.md), [out-of-scope.md](../product/out-of-scope.md), [threat-model.md](../security/threat-model.md), [security-principles.md](../security/security-principles.md), [data-classification.md](../security/data-classification.md), [tool-permissions.md](tool-permissions.md), [ai-evaluation-framework.md](ai-evaluation-framework.md).

## 10. Open questions

- OQ-AI-21 Do pilot users ask for search in Stage 1 conversations? If so, evidence goes to the founder before any design.
- OQ-AI-22 Typical real page counts for capital calls and the chosen statement type.

## 11. Verification method

AI-REQ-101 by inspection at each release gate; AI-REQ-102/103 by tests in [ai-evaluation-framework.md](ai-evaluation-framework.md). None run yet.
