# Jobs To Be Done and Candidate Weekly Workflows

- **Status:** Draft
- **Owner:** A02 (Business Analyst and Workflow Specialist)
- **Last updated:** 2026-10-13

Label key: **VF** Verified fact / **WA** Working assumption / **HYP** Hypothesis requiring validation / **OD** Open decision / **AD** Approved decision.

## 1. Purpose and scope

Lists the functional, emotional and social jobs [Company] might serve, ranks candidate weekly workflows, recommends the single smallest valuable MVP workflow, and maps each workflow into automatable steps, human-judgement steps, exceptions and approval points. Personas are in `personas-and-roles.md` (PERS-xxx IDs).

Out of scope: pricing, competitor analysis, architecture, final MVP scope (owned by A01 in `mvp-scope.md`; this document is an input and recommendation, not the decision).

## 2. Evidence status

- **VF:** no customer interviews exist; no code exists (`../engineering/repository-assessment.md`). Only D-001 and D-002 are approved (`../engineering/decision-log.md`).
- **HYP:** every statement about what family offices do, hate, or pay for is unvalidated desk reasoning. Rankings below are a reasoned prior to be overwritten by interview evidence (FOUNDER_CONTEXT goal: talk to 10 people and find the one weekly task they hate most).
- **Tax dates:** the advance-tax instalment dates (15 Jun, 15 Sep, 15 Dec, 15 Mar) and the ITR due-date regime are commonly cited Indian rules but are **HYP until checked** against incometax.gov.in for the relevant year; the dates and thresholds must not be hard-coded from this document.

## 3. Jobs to be done

Format: "When [situation], I want to [motivation], so I can [outcome]." All HYP. Verification column gives the question or test.

### 3.1 Functional jobs

| ID | Job | Primary personas | Verification |
|----|-----|------------------|--------------|
| JTBD-001 | When statements and notices arrive from many institutions in different PDF/email formats, I want one consolidated view of what we hold, so I can answer the family without rebuilding a spreadsheet. | PERS-003, PERS-004 | "Last time the family asked what we hold, how long did it take and what did you open?" |
| JTBD-002 | When a capital-call or payment notice arrives, I want its amount, due date, payee and fund captured and tracked, so I can make sure funds are ready and nothing is missed or paid late. | PERS-003, PERS-004, PERS-001 | "Describe the last capital call: how did it arrive, who saw it, how close to the deadline was it handled?" |
| JTBD-003 | When something changes between weeks (new notice, value change, missing statement), I want a short list of what is due and what changed, so I can focus on decisions. | PERS-003, PERS-001 | "What do you check every Monday? What would you stop checking if someone did it?" |
| JTBD-004 | When tax season or a TDS/advance-tax date nears, I want a checklist of documents received and missing per entity, so I can hand the CA a complete set. | PERS-003, PERS-005, PERS-004 | "How do you currently know which documents the CA still needs?" |
| JTBD-005 | When recurring property or vendor dues come up, I want them listed with dates and owners, so I can avoid penalties and disputes. | PERS-008, PERS-003 | "Which recurring property or vendor payments have you been late on?" |
| JTBD-006 | When work is spread across staff, I want to see who owes what by when, so I can chase without calling everyone. | PERS-003, PERS-007 | "How do you know whether a document or task is stuck with someone?" |
| JTBD-007 | When I rely on a number, I want to trace it to its source document, so I can defend it to the family, CA or auditor. | PERS-003, PERS-005 | "When a number is challenged, how do you prove it?" |
| JTBD-008 | (CA/RM side) When I serve many families, I want each client's documents organised and gaps flagged, so I spend less time chasing. | PERS-005, PERS-006 | "How many hours per week do you spend chasing documents across clients?" |

### 3.2 Emotional jobs

| ID | Job | Verification |
|----|-----|--------------|
| JTBD-009 | Feel confident nothing important has been missed this week (relief from low-grade vigilance). Primary: PERS-003, PERS-001. | "What keeps you checking things you think someone else already checked?" |
| JTBD-010 | Feel in control of who sees what, and that nothing moves money without me (trust, not just convenience). All principals. | "What would make you refuse to try a tool, even a free one?" |
| JTBD-011 | Feel not exposed: no embarrassing late fee, missed call or wrong figure in front of the family. PERS-003, PERS-004. | "Tell me about a time a figure or date was wrong in front of the family." |
| JTBD-012 | Feel the work is not hostage to one person or one spreadsheet. PERS-001, PERS-003. | "What happens if the person who owns the tracker is away for a month?" |

### 3.3 Social jobs

| ID | Job | Verification |
|----|-----|--------------|
| JTBD-013 | Be seen by the family as organised and reliable (office head's standing). PERS-003. | "How is your performance judged by the family?" |
| JTBD-014 | Be seen by the CA/advisers as a tidy client who hands over complete data. PERS-003, PERS-005. | "What does your CA say about how documents reach them?" |
| JTBD-015 | (CA/RM) Be seen as the adviser who brought a modern, careful tool without putting client data at risk; reputation on the line when recommending. PERS-005, PERS-006. | "What would you need to see before recommending a tool to a client?" |
| JTBD-016 | Preserve family discretion: outsiders and non-authorised family members do not see sensitive information. PERS-001, PERS-002. | "Who in the family must never see what?" |

## 4. Candidate weekly workflows

All five are HYP. Selection criteria (WA): (a) frequency and pain, (b) value of an error avoided, (c) input tractability (document variety), (d) fit with read-only no-credential boundary, (e) time-to-first-value for a solo founder, (f) trust required to start. Scores 1 (low) to 5 (high) are my judgement, **not data**; for (f) and (d) higher is better (less trust needed / better fit). Ranking is by sum.

| Rank | ID | Workflow | a | b | c | d | e | f | Sum | Reasoning (HYP) |
|------|----|----------|---|---|---|---|---|---|-----|-----------------|
| 1 | WF-001 | Capital-call and due-date tracking from notices and statements | 4 | 5 | 4 | 5 | 4 | 4 | 26 | Few fields (fund, amount, due date, payee, status), recurring, high cost of a miss, no execution needed. Input still varies by sender. |
| 2= | WF-002 | Statement consolidation (bank/MF/PMS/AIF into one sheet) | 5 | 3 | 2 | 5 | 2 | 3 | 20 | Highest frequency but widest format variety and hardest reconciliation (holdings, valuations, NAV dates); trust needed to ingest full portfolio data. |
| 2= | WF-003 | Tax-document collection for ITR, advance tax, TDS | 3 | 4 | 3 | 5 | 3 | 3 | 21 | Strongly seasonal, so weak for a "weekly" test; value high near deadlines; checklist is tractable, but jurisdictional rules need CA input. |
| 4 | WF-004 | Property and vendor obligations | 3 | 3 | 3 | 4 | 3 | 3 | 19 | Recurring, but inputs are photos, informal receipts, and small amounts; many small parties. |
| 5 | WF-005 | Staff coordination | 3 | 2 | 3 | 3 | 2 | 2 | 15 | Generic task management; crowded category; needs scoped permissions and org change. |

Note: WF-002 (20) and WF-003 (21) are effectively tied; I did not break the tie because the scores are judgement, not data. Positions 2 to 5 are low-confidence (HYP).

### 4.1 Recommendation: WF-001 is the smallest valuable MVP candidate

**Recommendation (HYP, for A01 and founder to decide; OD):** build the first test around **WF-001: capital-call and due-date tracking**, producing the weekly "due this week / changed" summary from the notices and statements a family already receives.

Reasoning:
1. **Smallest extraction surface:** a handful of fields per document, versus full holdings and valuations for consolidation. Fewer fields means easier human verification and a more honest accuracy claim.
2. **Highest cost of failure avoided:** a missed or late call (penalty or default consequences vary by fund; HYP, verify) is a concrete, memorable loss; this is the clearest "I would pay to avoid that" test.
3. **Weekly rhythm:** due dates are checked weekly, which fits the product's summary cadence; tax work is seasonal.
4. **Fits the safety boundary:** purely read and remind; no money movement, credentials or custody.
5. **Founder constraint:** solo student; narrowest first build (FOUNDER_CONTEXT: "smallest test first").
6. **Foundation for the rest:** the same pipeline (receive, extract, verify, record) extends to statements (WF-002) later.

Honest limits: WF-001 may not be the task users hate most; it may be rare in a Rs 100-500 Cr office (few private-market holdings, HYP) and then WF-002 or WF-003 could win. **Kill/switch condition (proposed):** if fewer than a stated share of the first interviewees (threshold to be set by A03 in `customer-discovery.md`) report capital calls or recurring dues as a recurring problem, switch to the workflow they do name.

### 4.2 Relationship to shared hypothesis D-005

D-005 bundles consolidation of statements and capital-call notices plus the weekly summary. This document recommends **narrowing the first slice**: capital calls and dated obligations first, statement consolidation second. See section 9 conflicts.

## 5. Workflow maps

Legend: **A** = automatable (system can do, human can inspect), **H** = needs human judgement, **AP** = approval point. All steps HYP; none implemented.

### 5.1 WF-001 Capital-call and due-date tracking

```mermaid
flowchart TD
  S1[1 Document arrives by email or upload\nA: intake, virus and type check] --> S2[2 Classify: capital call / notice / statement / other\nA: classify, flag low confidence]
  S2 -->|low confidence or unknown| E1[Exception: human classifies]
  S2 --> S3[3 Extract fund, amount, due date, payee, reference\nA: extract with source highlight]
  S3 --> S4[4 Verify against source\nH + AP1: permitted user confirms or corrects]
  S4 -->|rejected| E2[Exception: correct or discard]
  S4 --> S5[5 Create or update obligation, detect duplicate or amended notice\nA: dedupe, propose link]
  S5 -->|possible duplicate or amendment| E3[Exception: human decides which is current]
  S5 --> S6[6 Weekly summary: due this week, changed, unconfirmed, missing\nA: compile, cite sources]
  S6 --> S7[7 Review and send summary to principal\nH + AP2: office head releases]
  S7 --> S8[8 Funding and payment decision and execution\nH, OUTSIDE [Company]]
  S8 --> S9[9 Mark obligation done with evidence\nH: user marks; A: reminds if overdue]
```

| Step | Automatable | Needs human judgement | Exceptions | Approval point |
|------|-------------|-----------------------|------------|----------------|
| 1 Intake | Receive, scan, type-check, store | Whether the document belongs to this tenant | Unreadable, password-protected, wrong tenant, hostile file | None |
| 2 Classify | Propose class with confidence | Unclear or novel documents | Low confidence, multi-document PDFs | None |
| 3 Extract | Propose fields with source location | None | Scanned images, multiple currencies, ambiguous dates (day/month), amounts in words | None |
| 4 Verify | Show highlight and flag anomalies | Confirm or correct values | Mismatch with prior notice, unusual payee/bank change | **AP1:** permitted user confirms; unconfirmed items stay marked |
| 5 Record | Dedupe, link amendments | Which version is current | Duplicate, revised or cancelled notice | None |
| 6 Summarise | Compile with source links | None | Missing expected notice or statement | None |
| 7 Release | Draft | Read before it goes to others | Summary includes unconfirmed items | **AP2:** office head releases; [Company] never sends externally without review |
| 8 Pay | Nothing ([Company] does not execute) | Everything | Insufficient funds, disputed call | Outside [Company] |
| 9 Close | Overdue reminders | Mark as done | Paid but no evidence | Optional confirm |

Workflow invariants (WA, per MasterAgent section 6): no figure is "confirmed" without a human; payee or bank detail changes are always flagged to the human (business-email-compromise pattern; see `../security/threat-model.md`); model output and document text are untrusted and cannot trigger actions; the system never performs step 8.

### 5.2 WF-002 Statement consolidation (second slice)

```mermaid
flowchart LR
  A[Statements arrive\nbank, MF, PMS, AIF] --> B[Classify and extract\nholdings, values, as-of date: A]
  B --> C[Normalise to one sheet: A]
  C --> D{Reconcile\nvs prior period: A flags}
  D -->|difference| E[Human reviews variance: H, AP]
  D -->|ok| F[Consolidated sheet and changes list]
  E --> F
  F --> G[Office head reviews: H, AP release]
```
Human judgement: valuation basis and as-of dates, classification of instruments, entity attribution (individual, HUF, trust, company), interpretation of unexplained variance. Exceptions: missing statement, different as-of dates, corporate actions, currency, duplicate folios. Approval: reviewed before release.

### 5.3 WF-003 Tax-document collection (seasonal)

Steps (HYP): derive checklist per entity from prior year and CA template (H: CA defines what is needed) -> track received vs missing (A) -> remind holders to supply missing documents (A drafts, H releases) -> package for CA (A organise; AP: office head approves sharing) -> CA prepares and files (H, outside [Company]). Exceptions: documents held by third parties (bank, employer, deductor), late TDS certificates, corrections. [Company] never computes final liability or files (MasterAgent section 6).

### 5.4 WF-004 Property and vendor obligations

Steps (HYP): capture contract/recurring dues (H enters or A extracts) -> schedule reminders (A) -> manager uploads proof (A reads receipts) -> office head approves spend above limit (H, AP; limit OD) -> payment outside [Company]. Exceptions: cash payments, disputed invoices, vendor change.

### 5.5 WF-005 Staff coordination

Steps (HYP): assign task with owner and date (H) -> reminder (A) -> completion with evidence (H) -> escalate overdue to office head (A prompts, H acts). Permission scoping per `personas-and-roles.md` section 3. Exceptions: leave, staff change (access revocation).

## 6. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| JD-01 | WF-001 recommended as first test slice. | HYP / OD (founder and A01 decide) | Section 4.1. |
| JD-02 | Every extracted value requires human confirmation before it is treated as confirmed. | WA | Human control; accuracy unproven. |
| JD-03 | Payment execution is permanently outside the weekly workflow in the MVP. | WA (consistent with shared D-005) | MasterAgent section 6. |
| JD-04 | Rankings are provisional and are replaced by interview evidence. | WA | No interviews yet. |

## 7. Requirements and acceptance criteria (input to functional requirements)

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| WR-001 | For each capital-call/notice, capture fund, amount, currency, due date, payee, reference, with source location. | On a synthetic test set, each field is present or explicitly marked missing, each with a source highlight. Accuracy target to be set by the evaluation owner, not asserted here. |
| WR-002 | Unconfirmed items are visibly distinct in every view and summary. | Summary test: an unconfirmed item is labelled in output. |
| WR-003 | Changes to payee/bank details between notices are flagged. | Synthetic notice with changed bank detail triggers a flag. |
| WR-004 | Duplicates and amended notices are surfaced for human decision, not silently merged. | Duplicate pair produces an exception item. |
| WR-005 | The weekly summary lists due this week, changed since last week, unconfirmed, and expected-but-missing, each with source links. | Summary generated from a fixed synthetic corpus matches an expected list. |
| WR-006 | No workflow step sends data outside the tenant without an approval record. | Attempted external send without approval is blocked and logged. |
| WR-007 | No step initiates or instructs a financial transaction. | Review of the capability list shows no execute/pay action. |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|------------|
| R-J1 | WF-001 is not the real pain; family offices at this size have few capital calls. | Interview first; kill/switch condition 4.1; keep pipeline generic. |
| R-J2 | Extraction errors cause a missed or wrong due date and shift blame to [Company]. | Human confirmation (JD-02); source highlight; explicit "decision-support, verify" framing; evaluation set before pilots. |
| R-J3 | Fraudulent notice (fake capital call or changed bank details) is ingested as genuine. | WR-003; flag unverified sender; payment verification stays with humans outside [Company]. |
| R-J4 | Users over-trust the summary. | Show confidence and unconfirmed state; avoid authoritative styling of unverified output. |
| R-J5 | Documents arrive by WhatsApp, calls or paper rather than email/PDF. | Discovery question on channels; upload path; defer messaging integrations. |
| R-J6 | Narrowing the slice conflicts with the founder's stated consolidation value proposition. | Explicit conflict flag (section 9); founder decision. |

## 9. Conflicts with shared hypotheses

- **D-005 vs this recommendation (conflict, mild):** D-005 puts consolidation of statements in the MVP. I recommend a narrower first slice (WF-001) because statement extraction is a larger and less verifiable surface. Resolution is an open decision for A01 and the founder.
- **D-004 (potential tension):** the persona work suggests the buyer may differ from the user, and the CA/RM may be channel rather than customer. Not a contradiction, but D-004 treats them as one segment; recommend separating in `ideal-customer-profile.md`.

## 10. Dependencies and cross-references

`personas-and-roles.md`; `vision.md`, `problem-statement.md`, `mvp-scope.md`, `out-of-scope.md` (A01); `ideal-customer-profile.md`, `customer-discovery.md`, `competitive-analysis.md` (A03); `../security/threat-model.md` (A11); `../security/data-classification.md` (A14); `../engineering/decision-log.md`.

## 11. Open questions

1. Which weekly task do real users hate most? (HYP; answered only by interviews)
2. How do capital calls, statements and tax documents actually arrive (email, portal download, WhatsApp, courier)? (HYP)
3. How frequent are capital calls for a Rs 100-500 Cr family? (HYP; do not assume)
4. What accuracy and speed would make users trust extraction enough to rely on it? (OD; evaluation owner)
5. Who confirms extracted values and who releases summaries, in practice? (OD)
6. Is the summary consumed on paper, PDF, WhatsApp or email, and does delivery channel create new data-exposure risk? (HYP)
7. Which consequences of a late capital call apply (penalty, default, dilution), and does that vary by fund? (HYP; fund documents and interviews)

## 12. Verification method summary

- Run the verification questions in sections 3 and 5 in the first 10 interviews; record answers in `customer-discovery.md` (A03).
- Replace section 4 scores with interview-derived counts; re-rank; update JD-01.
- Test the WF-001 map with 2 to 3 office heads or CAs by walking through a real (anonymised, with consent) last capital call and marking where the map differs.
- Evaluate extraction (WR-001) only on synthetic or sanitised documents, not real customer data.
- No claim in this document has been reviewed by anyone other than its author; no review has occurred.
