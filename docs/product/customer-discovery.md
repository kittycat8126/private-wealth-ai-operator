# Customer Discovery Plan

- **Status:** Draft
- **Owner:** A03 (Market Intelligence and Customer Discovery)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis requiring validation / Open decision / Approved decision. Approved: D-002 only (D-001 name is open). All numeric thresholds below are A03 proposals (Open decision), chosen to force a decision, not statistical claims.

## 1. Purpose and scope
Turn the shared hypotheses D-004 and D-005 into tested or rejected claims using a solo student founder's limited time (FOUNDER_CONTEXT: placements and GATE). Covers evidence gaps, interview targets, access routes, conversion hypotheses, pilot criteria, pricing experiments, pivot/stop conditions, and the assumptions register. Zero interviews exist today (verified, [repository-assessment](../engineering/repository-assessment.md)).

## 2. Evidence gaps
| ID | Gap | Why it matters |
|----|-----|----------------|
| GAP-1 | No interview with anyone in a family office, CA firm or wealth manager | Every customer claim is a hypothesis |
| GAP-2 | Number of families in Rs 100-500 Cr band unknown | Market could be too small |
| GAP-3 | Actual weekly workflow and hours spent on consolidation unknown | Value unproven |
| GAP-4 | Willingness to pay and budget owner unknown | Business unproven |
| GAP-5 | Whether CAs will share documents or introduce clients | Channel unproven |
| GAP-6 | Whether AA / MF Central already solve enough of the problem | Competitive gap unproven ([competitive-analysis](competitive-analysis.md)) |
| GAP-7 | Legal basis for handling client statements (DPDP, SEBI, RBI, CA confidentiality) | No legal review done |

## 3. Interview targets (proposed counts; first cycle target 12 completed, 10 minimum per FOUNDER_CONTEXT)
| Group | Who | Count | Primary purpose |
|-------|-----|-------|-----------------|
| G1 | CAs / CA firms with HNI clients | 4 | channel, workflow, conflict-of-interest |
| G2 | Wealth managers, PMS/AIF distributors, small MFOs | 3 | workflow, tool stack, pricing |
| G3 | Family-office staff (finance/ops/CFO) | 3 | users, daily pain |
| G4 | Principals or next-gen family members | 2 | economic buyer, trust |
| G5 | Ex-employees of wealth platforms/family offices, or vendors | 2 (optional) | market structure, pricing |

## 4. How a solo student with no network reaches them (hypotheses; none attempted)
1. **Warm first**: ask own family, college alumni office and professors, and friends' parents for any CA, wealth manager or business-family contact. Target: 15 introductions asked, 5 obtained.
2. **CA referrals**: approach CAs known through family/friends first (even non-HNI CAs) and ask for one introduction to a colleague who handles wealthy families ("I am researching, not selling").
3. **Alumni and LinkedIn**: search alumni working in wealth management, private banking, AIF/PMS firms, Big-4 private client teams; send a short research-request message (no product pitch, no ask for documents). Cap: 10 outreach messages per week to limit time cost.
4. **Public communities and events**: ICAI branch events, CA study circles, wealth-management meetups (attendance availability not verified).
5. **Honest framing**: "Student researching how families track statements and due dates; 25 minutes; confidential; no sales."
6. Do not scrape, buy lists, or contact families with unsolicited data requests. Do not request real statements at this stage.
Time budget (working assumption): 4 hours/week outreach + interviews; therefore 12 interviews likely takes 8-10 weeks. Open decision on this budget (founder).

## 5. Conversion hypotheses (funnel; all Hypothesis requiring validation)
| ID | Hypothesis | Measure |
|----|-----------|---------|
| EXP-001 | Of 15 warm-intro requests, at least 5 become 25-minute interviews | intros / interviews held |
| EXP-002 | At least 6 of 10 interviewees describe a specific past incident (missed or late due date, reconciliation error, hours lost) in the last 12 months | count of concrete incidents quoted |
| EXP-003 | At least 3 of 10 say they spend 2+ hours a week consolidating statements or chasing documents | self-reported, with example |
| EXP-004 | At least 2 CAs/wealth managers offer to introduce a client family or test with their own anonymised documents | offers |
| EXP-005 | At least 3 of 10 name an existing paid tool; fewer than half consider it adequate | tool list |

## 6. Pilot criteria (proposed, Open decision)
Start a pilot only if ALL are met:
- P1: at least 1 CA or wealth manager sponsor agrees in writing (email is fine) to pilot with 3 families or 3 anonymised document sets.
- P2: participants explicitly consent to document handling (script consent note; legal review of terms pending, GAP-7).
- P3: success defined up front: tool reproduces the participant's own weekly sheet with at least 90% field accuracy on a test set and the participant reports time saved (user-reported minutes per week).
- P4: no credentials, no bank integration, no money movement (consistent with D-005, which is still a hypothesis).
- P5: [data classification](../security/data-classification.md) rules from A14 (path not confirmed) are applied before any real document is received.
Pilot success (Open decision): 3 pilot users, 2 of them still using weekly after 4 weeks, at least 2 report saving 1+ hour/week.

## 7. Pricing experiments (after problem interviews; none run)
| ID | Experiment | Method | Signal |
|----|-----------|--------|--------|
| EXP-006 | Open price anchoring | In interviews ask what they pay today for adjacent services, then Van Westendorp-style four questions (too cheap, cheap, expensive, too expensive) | range from at least 6 respondents |
| EXP-007 | Flat monthly per family (FOUNDER_CONTEXT: "likely") vs per-seat for CA vs per-document | present three options verbally, record preference | which option is chosen without prompting |
| EXP-008 | Commitment test | Ask for a signed letter of intent or a small paid pilot (token fee, amount decided later) | at least 2 of 10 commit |
| EXP-009 | CA-resale | Ask CA if they would add a fee line for clients | willingness yes/no and amount |
Pricing is an Open decision; no price is proposed here because no evidence exists.

## 8. Pivot and stop conditions (numbers proposed; Open decision)
| ID | Condition (evaluated after 12 interviews or week 12, whichever first) | Action |
|----|----------------------------------|--------|
| STOP-1 | Fewer than 5 interviews achieved by week 6 despite 30 outreach attempts | Pause; reconsider access route or whether this market is reachable by the founder |
| STOP-2 | Fewer than 3 of 12 describe a concrete, recent consolidation/due-date pain | Stop building; D-005 rejected |
| STOP-3 | Zero of 12 would pay or commit to a paid pilot at any price | Stop the family-office-direct wedge |
| PIV-1 | CAs say tool undermines their fees and none will sponsor, but families (G3/G4) show pain | Pivot to direct-to-family via introductions |
| PIV-2 | Pain is mainly tax/ITR documents, not investment statements | Pivot to tax-document/compliance checklist (master vision item 2) |
| PIV-3 | Pain is mainly property/household admin | Pivot to household operations scope |
| PIV-4 | Existing tools (MF Central, AA-based apps) already satisfy 7+ of 12 | Reposition to the uncovered gap (PMS/AIF/capital calls) or stop |
| PIV-5 | Wealth managers (G2) show stronger pain and budget than families | Pivot ICP to ICP-003 |
| CONT | At least 6 of 12 show pain (EXP-002) AND 2+ sponsors (EXP-004) AND 2+ commit (EXP-008) | Proceed to weekend-sized build and pilot |

## 9. Market assumptions register
| ID | Assumption | Label | Evidence now | How to test |
|----|-----------|-------|--------------|-------------|
| ASM-001 | Enough families in the Rs 100-500 Cr band exist to support a business | Hypothesis requiring validation | UHNW counts verified only for $30M+ (~Rs 283 Cr+) | Ask advisers for estimates; look for report data |
| ASM-002 | CAs/wealth managers hold the trust and are the best channel | Hypothesis requiring validation | Founder belief only | G1/G2 interviews, EXP-004 |
| ASM-003 | Statement/capital-call consolidation is a recurring, painful, time-consuming task | Hypothesis requiring validation | Global surveys cite spreadsheet reliance (not re-verified) | EXP-002, EXP-003 |
| ASM-004 | Families will pay a flat monthly fee | Hypothesis requiring validation | None | EXP-006..008 |
| ASM-005 | CAs will introduce clients/share documents | Hypothesis requiring validation | None | EXP-004 |
| ASM-006 | A read-only, no-credential design is enough to earn trust | Hypothesis requiring validation | None | trust questions in script |
| ASM-007 | PDF statements/capital-call notices are the main inputs and can be read accurately | Hypothesis requiring validation | None | collect formats in pilot |
| ASM-008 | Sales cycles are long (months) | Working assumption | Founder context | Ask about decision timelines |
| ASM-009 | Existing platforms are too heavy/expensive for the band | Hypothesis requiring validation | Not verified (vendor prices unknown) | competitive demos, interviews |
| ASM-010 | Free tools (MF Central, CAS) leave PMS/AIF/bank gaps | Hypothesis requiring validation | AMFI sources show MF scope only | interviews, hands-on test |
| ASM-011 | Account Aggregator rails do not remove the need for document reading | Hypothesis requiring validation | AA coverage evolving (Sahamati March 2026 advisory) | Q-AA1..4 in competitive-analysis |
| ASM-012 | Regulatory exposure (RBI outbound, DPDP, SEBI) is manageable if read-only and India-only | Hypothesis requiring validation | No legal review done | legal consult before real data |
| ASM-013 | A solo founder can reach 10+ interviewees in 10 weeks | Working assumption | None | EXP-001 |

## 10. Decisions and rationale
| ID | Decision | Label |
|----|----------|-------|
| D-002 | India first | Approved decision |
| OD-DISC-1 | Discovery starts with CAs and wealth managers, then family-side | Open decision (recommendation) |
| OD-DISC-2 | Thresholds in sections 5, 6, 8 | Open decision (founder to confirm) |
Rationale: cheap, reversible, evidence-first sequence that matches the "build the smallest test first" constraint.

## 11. Requirements / acceptance criteria
- AC-1: every interview logged with the note template within 24 hours.
- AC-2: after 12 interviews, each ASM row updated with quotes and status (supported, refuted, unclear).
- AC-3: a decision memo applying section 8 conditions is produced; no build starts before it.

## 12. Risks and mitigations
| Risk | Mitigation |
|------|------------|
| Friends-and-family bias / polite yes | Past-behaviour questions; ask for commitments (EXP-008) |
| Founder time overload | Weekly cap; STOP-1 triggers |
| Confirmation bias | Pitch only in second half; record disconfirming evidence |
| Confidential data exposure | No documents requested in interviews; A14 rules |
| Selling without legal clarity | Legal review before any real data (GAP-7) |
| Fabricating or inflating evidence | Only logged interviews count; no testimonials without consent |

## 13. Dependencies and cross-references
[ideal-customer-profile](ideal-customer-profile.md), [competitive-analysis](competitive-analysis.md), [interview script](../business/customer-interview-script.md), [decision-log](../engineering/decision-log.md). A01 (MVP), A02 (personas/JTBD), A04 (GTM, pricing), A11 (threats), A14 (data classification): files not edited here.

## 14. Open questions
1. Weekly hours the founder can commit?
2. Whose permission is needed (college, placement cell) for outreach under the founder's institution's name?
3. Is a token paid pilot acceptable before legal terms exist?
4. Should interviews be recorded (default: no, notes only)?

## 15. Verification method
Counts in the interview log versus thresholds; ASM table updated with evidence references; a second reader (A04 or founder) checks that each "supported" claim cites at least two independent interviewees. No review has occurred yet.

## Sources
Market facts and competitor facts are cited in [ideal-customer-profile](ideal-customer-profile.md) and [competitive-analysis](competitive-analysis.md). No new external sources used here.
