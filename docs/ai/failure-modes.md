# AI Failure Modes

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

Failure modes of the AI extraction path, with detection, user-visible behaviour and mitigation. Scope: stages in [ai-system-architecture.md](ai-system-architecture.md). Security threats cross-refer to [threat-model.md](../security/threat-model.md). All entries are PROPOSED analysis; none observed.

## 2. Assumptions

Severity: H = could cause a wrong payment, missed obligation or data exposure if unmitigated; M = degraded or delayed service; L = nuisance. Likelihood is not scored because there is no data (Hypothesis for all). Labels: all rows Hypothesis.

## 3. Failure modes

| ID | Failure | Severity | Detection | Behaviour / mitigation | Refs |
|----|---------|----------|-----------|------------------------|------|
| FM-001 | Model misreads an amount digit or picks a different amount on the page | H | Value-from-quote check, arithmetic, history plausibility, human review | Flag; reviewer sees source highlight; no sheet entry until confirmed | THR-017, AI-403/406 |
| FM-002 | Lakh/crore or comma-style confusion (1,00,000 vs 100,000; "Cr" read as thousand) | H | Code re-parses quote; flag on ambiguity | Flag with both parses shown | AI-403, AI-405 |
| FM-003 | Currency wrong or defaulted to INR | H | Currency allowlist, same-quote rule | Flag; Not read if absent | AI-405 |
| FM-004 | Date wrong (day/month swap, fiscal-year phrasing, stale date from prior notice) | H | Date validity and window checks, ambiguity flag | Flag; reviewer confirms | AI-404 |
| FM-005 | Model hallucinates a field absent from the document | H | Quote-in-page check; not_found discipline | Flag "source not found"; value never displayed as read | AI-402, AI-411 |
| FM-006 | Right quote, wrong occurrence (prior-period, USD-equivalent, or "if paid late" amount) | H | Plausibility vs history; reviewer | Possible residual; reviewer must see surrounding page text | AI-R23 |
| FM-007 | Superseding or revised notice treated as new notice, or old one retained | H | Duplicate/conflict check on fund + call reference + dates | "Changed" flag; human decision | AI-409 |
| FM-008 | Multi-page table split; rows omitted | H | Arithmetic (line items vs total), page count of table | Flag when sums differ | AI-406 |
| FM-009 | Prompt injection in document alters a value or claims "paid" | H | Hidden-text scan, instruction phrases, quote check, human review | Hidden text dropped; flag; value needs confirm; no tools to abuse | THR-005, ABUSE-005 |
| FM-010 | Injection tries exfiltration via output (links, markdown images) | M | Schema rejects unknown fields/strings with URLs/markup | Reject output; manual path; never render | ABUSE-006 |
| FM-011 | Cross-tenant content in a call or output | H | Payload canary, tenant id in job record | Prevented structurally (one doc, one tenant); if suspected, kill switch and incident runbook | THR-006, SEC-INV-003 |
| FM-012 | Fraudulent notice with altered bank details accepted as normal | H | Deterministic bank-detail comparison; first-time counterparty flag | Prominent flag, "verify through known channel"; no pay affordance; residual when no history | THR-016, SEC-REQ-011 |
| FM-013 | Masker misses an identifier format; it reaches the provider | H | Residual scan; canary suite | Fail closed on residual hit; provider terms; fix rules and re-run | AI-601/602, THR-014 |
| FM-014 | Masker over-masks and removes needed context (accuracy falls) | M | EVAL-014; Not read rates rise | Tune rules; flags rather than guesses | AI-R03 |
| FM-015 | Masker crashes or is bypassed | H | Fault-injection test; job state | Fail closed, no call, manual path | AI-602 |
| FM-016 | Hidden-text drop removes legitimate content | M | Flag shown at review; count | Reviewer checks source page | AI-D08 |
| FM-017 | Provider outage or rate limit | M | Error rate, circuit breaker | Retry with backoff; status banner; manual path; verified secondary only | AI architecture sec. 7 |
| FM-018 | Provider silently changes model or behaviour | M | Scheduled canary rerun; version fields | Pinned id; re-evaluate; block release on regression | AI-212/213 |
| FM-019 | Provider retains or uses data contrary to assumption | H | Quarterly terms check, change notices | Disable calls (kill switch); request deletion; notify per agreement | THR-014, PRIV-K02 |
| FM-020 | Cross-region routing sends masked text outside India unexpectedly | M-H | Endpoint-type check in register; test | Pin endpoint type; record in register | PROV-C04 |
| FM-021 | Output not valid JSON or fails schema | L-M | Schema validator | Retry once; then unread, manual entry | AI-401 |
| FM-022 | Truncated output (token cap) drops later fields | M | Required fields missing; finish-reason check | Not read flag; retry with adjusted cap | AI-206 |
| FM-023 | Document exceeds page cap | L | Upload check | Reject with message; never silently chunk | AI-D23 |
| FM-024 | Scanned/photographed PDF | M | No text layer | "Not supported (scanned)" | AI-002, OOS-015 |
| FM-025 | Password-protected PDF | M | Parser error | User supplies password transiently; never stored or sent to model | SEC-REQ-007 |
| FM-026 | Unsupported document type guessed as supported | M | document_type enum, `unsupported` option, classification check | Mark not supported, not guessed | MVP-002 |
| FM-027 | Reviewer rubber-stamps wrong values (automation bias) | H | Correction-rate monitoring, usability tests (EVAL-015) | Source-first UI, no bulk confirm for high-risk fields | AI-501/503 |
| FM-028 | Alert fatigue from too many flags | M | Flag precision metrics | Tune thresholds on data | AI-R52 |
| FM-029 | Cost spike (loop, large uploads, abuse) | M | Spend alerts, quotas | Quota error; kill switch | SEC-REQ-026, THR-019 |
| FM-030 | Prompt/completion content lands in logs or traces | H | Canary log scan | Allowlisted log fields; scrub | AI-608, SEC-REQ-014 |
| FM-031 | Unconfirmed value leaks into sheet or weekly page | H | Generator tests | Generators read Confirmed/Edited only | AI-REQ-004 |
| FM-032 | Weekly page omits an item because extraction failed silently | H | Counters of documents in each state; page shows awaiting count | "Awaiting reading/entry" section; missed-item metric | MVP-S3, EVAL-003 |
| FM-033 | Edited value invalidates stored provenance | M | Validators rerun; provenance retained with edit history | History preserved; edit marked as manual | AI-504 |
| FM-034 | Mixed-language (Hindi/English) text misparsed | M | Evaluation subset | Flag; extend tests; narrow supported formats | AI-D32 |
| FM-035 | Non-deterministic outputs between runs for same input | L-M | EVAL-013 | Pin parameters; redundancy flag if adopted | AI-A32 |
| FM-036 | Deletion leaves derived AI data (cache, debug capture, provider-side) | H | Deletion canary test | Delete all derived stores; provider deletion per verified terms | AI-607, SEC-INV-015 |

## 4. Decisions and rationale

FM-D1: unknown and ambiguous cases degrade to "Not read" with manual entry, because a missing value is visible and a wrong value is not. Label: Proposed.

## 5. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| FM-REQ-1 | Each H-severity mode has at least one automated or recorded test. | Traceability list in A16 test plan. |
| FM-REQ-2 | The table is reviewed after the first evaluation run and after the first pilot month, adding observed modes. | Dated revision entry. |

## 6. Risks, dependencies, open questions

Risk: unknown unknowns; mitigated by FM-REQ-2 and logging error classes (not content). Dependencies: [ai-system-architecture.md](ai-system-architecture.md), [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md), [human-review-and-escalation.md](human-review-and-escalation.md), [ai-data-handling.md](ai-data-handling.md), [prompt-and-context-management.md](prompt-and-context-management.md), [ai-evaluation-framework.md](ai-evaluation-framework.md), [abuse-cases.md](../security/abuse-cases.md). Open question: severity and likelihood scoring once evaluation data exists (OQ-FM-1).

## 7. Verification method

Each row is verified by the test or inspection named in its Refs; table coverage reviewed by A13. Nothing has been tested.
