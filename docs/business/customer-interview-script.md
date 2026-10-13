# Customer Interview Script

- **Status:** Draft
- **Owner:** A03 (Market Intelligence and Customer Discovery)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis requiring validation / Open decision / Approved decision. Approved: D-002 only (D-001 name is open).

## 1. Purpose and scope
A 25-30 minute conversation guide for early problem and willingness-to-pay discovery with CAs, wealth managers, family-office staff and principals in India. It tests hypotheses D-004 and D-005 (both unverified) without leading the interviewee. No interview has happened yet; nothing here is evidence. Plan context: [customer-discovery](../product/customer-discovery.md); segments: [ICP](../product/ideal-customer-profile.md).

## 2. Ground rules for the interviewer
- Do not pitch, name the product, or mention AI in the first half (sections A-D).
- Ask about the past ("last time", "walk me through"), not opinions about the future ("would you").
- Never ask for statements, account numbers, PAN or client names. If offered, decline and say so.
- Silence is fine; follow with "tell me more" and "what happened next?".
- Record notes, not audio, unless the interviewee agrees in writing.

## 3. Consent and confidentiality note (read aloud at start)
"Thank you for your time. I am a student researching how families and their advisers keep track of investment statements and due dates. This is research, not a sales call. I will not ask for any client or account details; please do not share names or numbers. I will take written notes only. I will keep your name and organisation confidential, and will not quote you in any way that identifies you or your clients unless you agree afterwards. You can skip any question or stop at any time. Is that okay?" (Record yes/no in the note template.) Open decision: whether a written consent form is required for formal pilots; legal review pending.

## 4. Questions
### A. Context (3 min)
1. Tell me about your role and who you work with day to day.
2. Roughly how many families or entities do you handle? (range is fine)

### B. Past behaviour: the workflow (8 min)
3. Think of the last time you needed a full picture of a family's investments. Walk me through what you did, step by step.
4. Which documents or emails did you start from? Where did they come from?
5. What tools did you use (Excel, software, portals, a person)? Who else was involved?
6. How long did it take, and how often does this happen?
7. What was the most annoying or slowest part?
8. Tell me about the last time something was late, missed or wrong (a payment due, a capital call, a figure that did not reconcile). What happened and what did it cost?

### C. Current alternatives (4 min)
9. What have you tried to make this easier? What happened with it?
10. What do you pay for today in this area (software, staff, outside help)? Roughly how much, and who approves it?
11. Have you ever looked at a tool and decided not to use it? Why?

### D. Trust and security (4 min)
12. When you share financial documents with anyone outside the family or firm, what do you check first?
13. Has anyone refused a tool or vendor for security or privacy reasons? What was the reason?
14. Who has to approve a new vendor that sees financial documents? What would they ask?
15. What would make you uncomfortable about a tool reading documents you already receive? (Do not suggest answers.)

### E. Reveal (only now; 1 min)
Say: "I am exploring a read-only tool that reads statements and notices you already receive and produces one sheet plus a weekly list of what is due and what changed. It would not hold credentials or move money. I want to test whether this is even a real problem." Then ask: 16. What stands out, positively or negatively? 17. What is missing or wrong about how I described your situation?

### F. Willingness to pay and commitment (4 min)
18. If something like this existed, who would pay for it, you, the family, or the firm? How is that usually decided?
19. What do you pay for comparable help today, and what would feel too cheap to trust and too expensive to approve? (four-point price range)
20. How would you prefer to pay: per family, per user, per document, or other?
21. What would need to be true for you to try this with one family in the next 30 days? Would you be open to a small paid pilot or a written intent to try?
22. Who else should I speak to? May I mention your name when I contact them (yes/no)?

### G. Close (1 min)
23. Is there anything I should have asked and did not? Thank them; confirm confidentiality; ask permission for one follow-up.

## 5. Probing and interpretation guide
- Strong signal: specific recent incident with cost, current workaround, someone already spending money or staff time, introduces others.
- Weak signal: compliments, "sounds useful", hypothetical pay answers without a past spend. Do not count these as validation.
- Disconfirming signals to record: "Excel is fine", "CA does it", "we never share documents", "data cannot leave".

## 6. Note-taking template (copy per interview)
```
Interview ID: INT-___   Date:      Duration:     Interviewer:
Group (G1-G5):        Segment (ICP-001..004):     Source of intro:
Consent given (Y/N):  Notes only / audio consent:
Role and scale (ranges only, no names):
--- Past workflow ---
Last time example (quote):
Tools / people used:
Hours and frequency (self-reported):
Last failure/miss and cost (quote):
--- Alternatives ---
Tried and outcome:
Current spend and approver:
--- Trust ---
First checks / blockers (quote):
Vendor approval path:
--- Reaction after reveal ---
Positive (quote):   Negative (quote):   Missing:
--- Money ---
Payer:   Price range (too cheap / cheap / expensive / too expensive):
Preferred pricing unit:   Commitment offered (none / intro / pilot / paid):
--- Referrals --- (names only if consent)
--- Assumptions touched (ASM-ids): supported / refuted / unclear
--- Strength of evidence (0 anecdote .. 3 repeated past behaviour with cost):
--- Follow-ups:
```
Store notes without client names or identifiers; follow A14 data classification once available.

## 7. Assumptions
Interviewees are willing to speak with a student (ASM-013); 25 minutes is acceptable; English or Hindi both fine (translate neutrally).

## 8. Decisions and rationale
Past-behaviour-first, pitch-last ordering (Working assumption of good practice) reduces politeness bias. Notes not audio by default to lower confidentiality risk (Open decision).

## 9. Requirements / acceptance criteria
- AC-1: script used verbatim for first 3 interviews, then revised with a dated change note.
- AC-2: no pitch before section E in any interview.
- AC-3: each completed interview has a filled template within 24 hours.

## 10. Risks and mitigations
| Risk | Mitigation |
|------|------------|
| Leading questions | Review first 3 notes for leading wording |
| Interviewee shares confidential data | Stop politely; do not record; omit from notes |
| Student identity reduces credibility | Honest framing; warm introductions |
| Misrepresenting product maturity | Say it is exploratory; nothing is built |

## 11. Dependencies and cross-references
[customer-discovery](../product/customer-discovery.md), [ICP](../product/ideal-customer-profile.md), [competitive-analysis](../product/competitive-analysis.md), [decision-log](../engineering/decision-log.md).

## 12. Open questions
Is recorded consent required by the founder's institution? Should a Hindi version be prepared? Should the paid-pilot question wait until legal terms exist?

## 13. Verification method
After 3 interviews, check that answers contained concrete past events; revise unclear questions; track share of interviews with evidence strength 2 or higher. No external review has taken place.

## Sources
None external; method follows standard problem-interview practice (working assumption, not cited).
