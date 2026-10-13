# Human Review and Escalation

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

Defines the mandatory human confirmation step (AP1 in WF-001 of [jobs-to-be-done.md](../product/jobs-to-be-done.md); MVP-020, D-008), how review is designed to resist rubber-stamping, and when items escalate beyond the reviewer. Screen design belongs to Squad 3; this doc states AI-side requirements.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A61 | A permitted person (family assistant, CA staff, family member) reviews weekly; reviewer identity comes from the authenticated session (A15). | Working assumption |
| AI-A62 | Reviewers will be tempted to confirm quickly; automation bias is real and must be designed against. | Hypothesis |

## 3. Review requirements

| ID | Requirement | Satisfies |
|----|-------------|-----------|
| AI-501 | Every extracted value requires an explicit confirm or edit action before it enters the sheet or weekly page. No auto-confirm, no timeout-confirm, no "confirm all" for amount, date, currency or counterparty fields. | MVP-020, SEC-INV-008 |
| AI-502 | Each field shows the value beside the source page image with the quote highlighted; opening the source is one click and is the default view for Flagged fields. | MVP-011 |
| AI-503 | Confirm for high-risk fields (amount, due date, any bank-detail change) is enabled only after the source view has been displayed in that session (soft friction, not a blocker for the keyboard-accessible path). | AI-R61 |
| AI-504 | Edits store who, when, old value, new value, and are append-only in history. Editing a value reruns validators on the new value. | MVP-021, SEC-INV-009 |
| AI-505 | Order of work: Flagged first, then "Needs your decision" (bank-detail change, new counterparty), then the rest. | THR-016 |
| AI-506 | Reviewer may mark a document "wrong type / unreadable" and enter values manually; manual values go through the same validators. | MVP-002 |
| AI-507 | The review screen never shows model rationale text (none is requested) and never offers a payment action. | SEC-INV-007 |
| AI-508 | Reviewer actions emit audit events (view source, confirm, edit, reject) with identifiers only. | SEC-REQ-012 |
| AI-509 | Correction data (AI value vs final value) is stored as evaluation signal for that tenant only, subject to retention; it is not used to train any model and not shared across tenants. | PRIV-D04, SEC-INV-003 |

## 4. Escalation matrix

| Trigger | Who is told | Behaviour |
|---------|-------------|-----------|
| Bank/payee/IFSC/UPI/contact change or first-time counterparty (AI-408) | Reviewer in-app; appears under "Needs your decision" on weekly page | Prominent warning: verify through a known contact. Item cannot be marked "clean" without an explicit acknowledgement recorded in audit. The product never contacts anyone |
| Injection indicators or hidden text (AI-410) | Reviewer in-app; founder via counter/alert (no content) | Document labelled "contains unusual hidden content"; values still require confirmation |
| Schema failure or repeated extraction failure | Reviewer (document marked unread); founder via alert | Manual entry path |
| Provider outage | Reviewer (status banner) | AI-system-architecture fallback section 7 |
| Suspected cross-tenant content in a payload or output | Founder immediately; kill switch decision | Incident runbook (SEC-REQ-025) |
| Reviewer correction rate above threshold (proposal: more than 5% of values edited in a week, tune after baseline) | Founder in metrics review | Re-run evaluation; consider narrowing scope (MVP-X4) |
| Reviewer reports a wrong value that was Unverified-and-unflagged | Founder | Counts toward false-confidence rate (EVAL-004); add regression case |

## 5. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D61 | Human confirmation of every value is mandatory in MVP; no threshold above which values skip review. Relaxing it needs measured evidence and a founder decision. | Approved decision basis D-008 |
| AI-D62 | Friction is applied to high-risk fields only, to avoid fatigue. | Hypothesis |
| AI-D63 | Seeded known-error "attention checks" in live review are not used (deceptive to users); attention is measured offline in usability tests instead. | Open decision |

## 6. Acceptance criteria

| ID | Criterion (proposed, not run) |
|----|-------------------------------|
| AI-REQ-501 | Unconfirmed values never appear in sheet or summary (test over sheet and summary generators). |
| AI-REQ-502 | 100% of displayed values link to a source page. |
| AI-REQ-503 | Every edit has actor, time, old and new value. |
| AI-REQ-504 | Bank-detail change flags appear for 100% of seeded changes and require acknowledgement. |
| AI-REQ-505 | In usability sessions with synthetic documents containing seeded errors, report the share of seeded errors reviewers missed (no target set before baseline). |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R61 | Rubber-stamping defeats the control. | Source-first view, high-risk friction, no bulk confirm, measurement in usability tests. |
| AI-R62 | Reviewer is the attacker or a compromised account. | Out of AI scope; A15 identity controls; audit trail. |
| AI-R63 | Review burden makes the product slower than Excel. | Time-saved metric MVP-S4; flags prioritise attention. |

## 8. Dependencies and cross-references

[mvp-scope.md](../product/mvp-scope.md), [jobs-to-be-done.md](../product/jobs-to-be-done.md), [personas-and-roles.md](../product/personas-and-roles.md), [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md), [threat-model.md](../security/threat-model.md), [abuse-cases.md](../security/abuse-cases.md).

## 9. Open questions

- OQ-AI-61 Who may confirm: any workspace member or only owner/delegate roles (A15, authorization-and-approval-flows)?
- OQ-AI-62 Is a four-eyes check needed for bank-detail changes (second person acknowledges)? Probably not for a small office; ask in interviews.

## 10. Verification method

Tests listed above, usability session records, audit event inspection. None performed.
