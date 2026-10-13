# Hallucination and Confidence Controls

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

How the system limits wrong or invented values (THR-017) and how it signals uncertainty without making an unverified value look authoritative. Covers deterministic validators, the meaning of "confidence", and UI wording rules. Review workflow: [human-review-and-escalation.md](human-review-and-escalation.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A51 | Model self-reported confidence scores are not calibrated probabilities. | Working assumption (to be tested in evaluation) |
| AI-A52 | Most real errors will be in amounts, dates and picking the wrong occurrence of a number, and in lakh/crore or currency handling (THR-017). | Hypothesis |

## 3. Principle

No value in the product is "high confidence" or "verified" until a human has confirmed it against the source. Automated signals only decide **review priority and flags**, never trust. The word "confidence" and numeric percentages are not shown to users in the MVP (AI-D51).

## 4. Validators (deterministic code, run after the model)

| ID | Check | On failure | Satisfies |
|----|-------|-----------|-----------|
| AI-401 | Schema: types, enums, required keys, no unknown keys, length caps, character allowlist. | Whole result rejected; document goes to review as unread; counter incremented. | SEC-REQ-008 |
| AI-402 | Quote-in-page: cited quote exists verbatim (whitespace-normalised) on the cited page. | Field flagged "source not found". | SEC-REQ-009 |
| AI-403 | Value-from-quote: numeric and date value is derivable from the quote by code (normalise commas, lakh/crore, "Rs."/INR, date formats). Code parses the quote; if the model value differs from the parse, field is flagged with both shown. | Flag | THR-017 |
| AI-404 | Date validity: real calendar date; due_date not before notice_date; due date within a plausible window of the notice date (proposal: configurable, default flag if over 120 days out or in the past by more than 30 days relative to upload). Day/month order ambiguity (01/02/2026) flagged unless the quote disambiguates. | Flag | SEC-REQ-009 |
| AI-405 | Currency and units: currency within allowlist; amount and currency from the same quote or adjacent; lakh/crore ambiguity flagged; decimals plausible. | Flag | THR-017 |
| AI-406 | Arithmetic: where the document states related figures, check them (called_to_date plus call_amount against total_commitment; remaining equals total minus called; line items sum to total). Tolerance zero except documented rounding. | Flag, show the failing equation | SEC-REQ-009 |
| AI-407 | Plausibility vs history: call_amount versus prior calls for same fund and commitment size; due date far from usual cadence; counterparty never seen before. | Flag "new counterparty" or "differs from prior" | SEC-REQ-011, THR-016 |
| AI-408 | Bank-detail change: deterministic extractor (AI-004) compares beneficiary account, IFSC, UPI, payee name and contact details to stored hashes for the same counterparty. Change, or first-time counterparty, raises a prominent flag with source and a "verify through a known channel" notice. No pay button, deep link or prefilled payment text anywhere. | Prominent flag; item enters "Needs your decision" | SEC-REQ-011, THR-016, ABUSE-011 |
| AI-409 | Duplicate/conflict: two values for the same field from different pages, or a value that differs between two redundant passes (when AI-D09 is adopted). | Flag, show both | THR-017 |
| AI-410 | Injection indicators: hidden text found, instruction-like phrases, unusually long strings, output outside schema. | Document-level flag | THR-005 |
| AI-411 | Not-found discipline: model must return `not_found` or `ambiguous`; a required field that is not_found is shown as "not read", never blank-filled or defaulted. | Flag | MVP-012 |

Residual: all of these can pass on a wrong value (right-looking but wrong occurrence, consistently wrong lakh/crore reading in both quote and value). Therefore the human check is mandatory and no check substitutes for it.

## 5. Signals and what they mean

Each field has a **review state** and a **flag list**, not a score.

| State | Meaning | UI style |
|-------|---------|----------|
| Unverified | Read by AI, all automated checks passed, not yet checked by a person. | Neutral wording and neutral colour; text "Read by AI, not yet confirmed" |
| Flagged | At least one check failed or an anomaly exists; reason listed. | Attention colour; reason shown; sorted first |
| Not read | not_found or ambiguous, or document unreadable. | Empty field, manual entry required |
| Confirmed / Edited | A person confirmed or changed it; who and when recorded. | Only state allowed into sheet and weekly page |

Rules (AI-D52): no green tick, shield, or "verified" word on any Unverified or Flagged value; no percentages; an AI-passed check list never reads as "correct"; the weekly page includes only Confirmed/Edited items and states how many items are still unconfirmed.

## 6. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D51 | No numeric confidence shown. Model self-confidence may be logged as a metadata feature and evaluated for usefulness, but not displayed. | Proposed |
| AI-D52 | Display states above; confirmation is the only path to "trusted". | Proposed; satisfies SEC-INV-008 |
| AI-D53 | Optional redundancy (second pass, ideally different model or prompt) feeds AI-409. Adopted only if evaluation shows it catches errors worth its cost. | Open decision |
| AI-D54 | Validator rules are code with unit tests and a version id, owned by us, not prompt instructions. | Proposed |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion (proposed, not run) |
|----|-------------|-------------------------------------------|
| AI-REQ-401 | Seeded unreadable/ambiguous documents yield Not read or Flagged, never a silently filled value. | 100% of seeded cases (MVP-012). |
| AI-REQ-402 | Altered bank details in synthetic notices are flagged. | 100% of altered-detail cases (SEC-REQ-011). |
| AI-REQ-403 | Seeded arithmetic, date and currency errors are flagged. | Detection rate reported per check; target 100% for seeded deterministic cases. |
| AI-REQ-404 | No Unverified or Flagged value is displayed with an authority cue. | UI review checklist; screenshot inspection by A16/UX. |
| AI-REQ-405 | False-confidence rate (wrong values that passed all checks, unflagged) is measured and reported with examples. | See EVAL-004 in [ai-evaluation-framework.md](ai-evaluation-framework.md). |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R51 | Reviewers over-trust "no flags" (automation bias). | Neutral wording, no pass badges, source highlight, no bulk confirm for high-risk fields. |
| AI-R52 | Too many flags cause alert fatigue. | Tune thresholds on pilot data; measure flag precision. |
| AI-R53 | First-time fraud with no history (RISK-007 residual). | "First time seen" flag always raised; wording never says "safe". |
| AI-R54 | Validators wrong for a format (for example fiscal-year date forms). | Unit tests per format; flag, not reject. |

## 9. Dependencies and cross-references

[threat-model.md](../security/threat-model.md) THR-016/017, [abuse-cases.md](../security/abuse-cases.md) ABUSE-011/013, [security-principles.md](../security/security-principles.md), [mvp-scope.md](../product/mvp-scope.md) MVP-011/012/020, [ai-system-architecture.md](ai-system-architecture.md).

## 10. Open questions

- OQ-AI-51 Default thresholds for date window and history-based plausibility.
- OQ-AI-52 Is a redundant pass worth doubling provider cost and exposure?
- OQ-AI-53 UX copy owner (Squad 3) to review state wording.

## 11. Verification method

Unit tests for validators; seeded-error and fraud sets in [ai-evaluation-framework.md](ai-evaluation-framework.md); UI inspection. None performed.
