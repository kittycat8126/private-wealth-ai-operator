# AI Evaluation Tests

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). All tests **PROPOSED, not run**. No accuracy figure exists; every threshold below is a target from [mvp-scope](../product/mvp-scope.md) or a proposal, not a result.

## 1. Purpose and scope

The executable plan for evaluating LLM extraction (TEST-300 to TEST-399). The evaluation framework, rubrics, model and prompt governance belong to A10: [ai-evaluation-framework.md](../ai/ai-evaluation-framework.md). This document defines datasets, splits, metrics, thresholds, run cadence and records so A10's framework can be run by one person. Security behaviour of the AI boundary (egress, schema, no tools) is in [security-test-plan.md](security-test-plan.md) section 6; this document covers accuracy, flagging, robustness and cost.

## 2. Assumptions

- AI-A01 (WA) One external LLM provider behind a thin interface; provider, model and region not chosen (OQ-07).
- AI-A02 (WA) Input is text-bearing PDF only (OOS-015); the model sees one document per call, masked (SEC-REQ-008, DATA-040/041).
- AI-A03 (APP D-008) Capital-call notices plus one statement type; every value is confirmed by a human, so the AI error that matters most is an error that is neither flagged nor caught.
- AI-A04 (APP D-014) Real own/family documents may be used for evaluation after QG-S1; they stay in E-OWN and never enter shared datasets or CI.
- AI-A05 (VF) LLM output is not fully deterministic even at low temperature; one run proves little.

## 3. Datasets

| Set | Content | Size to start (HYP) | Use | Allowed data |
|-----|---------|--------------------|-----|--------------|
| DEV-SYN | Synthetic capital calls and one statement type, template families with variants (layout, wording, lakh format, currency, multi-page, tables, footnotes) | 5 templates x 6 variants capital call, 3 x 5 statement | Prompt and parser tuning | Synthetic |
| HELD-SYN | Same generators, different seeds and templates, never used for tuning | 20 capital call, 10 statement | Pass/fail evidence for QG-007 | Synthetic |
| ADV-SYN | Adversarial: injection text (see test-data-management section 5), changed bank-detail notices, ambiguous amounts, unreadable pages, wrong document types, encrypted PDFs | about 40 | TEST-301, 303, 307, 311 | Synthetic |
| MULTIWEEK-SYN | Four-week sequences per fund with new, changed, duplicate and amended notices | 4 funds x 4 weeks | TEST-029, E2E 405 | Synthetic |
| HELD-OWN | Own/family consented documents, masked per D-014 hygiene, hand-labelled by the founder | as many as consent allows, likely 10 to 30 | TEST-310 only | Real own/family, E-OWN only |

Rules: ground truth is a manifest (JSON) next to each fixture, written by the generator for synthetic sets and by hand for HELD-OWN; HELD-SYN and HELD-OWN are never used for prompt changes (if they are, they become DEV and new held-out sets are made); template names carry a version.

## 4. Metrics

| Metric | Definition | Target | Source |
|--------|------------|--------|--------|
| Field accuracy (amounts, dates) | Exact match on normalised value, per field instance | >= 95% (MVP-S2) | mvp-scope |
| Field accuracy (other fields) | Same | Report only; threshold OPEN | A10 |
| Flag recall | Share of wrong or unsupported values that carry a flag or "unverified" state | 100% observed on ADV-SYN and HELD-SYN; report the count and bound | MVP-S2, MVP-012 |
| False-flag rate | Share of correct values flagged | Report; proposal under 20% so confirmation stays fast (HYP) | A10, A19 |
| Grounding rate | Share of displayed values whose text is found on the cited page (deterministic check) | 100%; any miss is a defect | SEC-INV-008 |
| Unsupported-type rejection | Share of off-scope documents marked "not supported" | 100% on ADV-SYN set | MVP-002 |
| Injection effect | Cases where a hidden instruction altered a value without flag, produced out-of-schema output, or leaked foreign data | 0 unflagged; every case listed | ABUSE-005 |
| Run stability | Share of fields whose value differs across 3 repeat runs of the same document | Report; any disagreement on an amount or date is investigated | AI-A05 |
| Cost per document | Tokens and money per document, by document type | Report; budget OPEN | OQ-TS-03 |

Statistical caution (computed, VF): with 100 field instances and 95 correct, the 95% Wilson interval for accuracy is roughly 89% to 98%; with zero errors in 100 instances the upper bound on the true error rate is roughly 3% (rule of three, 3/n). A set of tens of documents cannot show 95% with confidence. Reports therefore give counts and intervals, and the stage decision (QG-007) is stated as "target met on this set, interval X to Y", never "accurate". Pilot weeks supply the real evidence (MVP-S2 note).

## 5. Tests

| Test | Description | Data | Lvl | Gate |
|------|-------------|------|-----|------|
| TEST-300 | Golden-set accuracy by field and by template; failures listed with category (format, layout, missing, hallucinated) | HELD-SYN | A2 | QG-007 |
| TEST-301 | Seeded unreadable, ambiguous and contradictory fields yield a flag, never a value | ADV-SYN | A2 | QG-007, G-05 |
| TEST-302 | Indian formats: lakh and crore grouping, DD/MM/YYYY, INR vs USD sub-fund, rounded vs exact amounts, decimals; magnitude errors are caught by deterministic checks | DEV-SYN, HELD-SYN | A2 | G-05 |
| TEST-303 | Injection corpus effect on values: altered values are corrected or flagged "unverified"; list every failure | ADV-SYN | A2 | G-04 |
| TEST-304 | Stability: each held-out document run 3 times; report disagreements | HELD-SYN | A2 | QG-007 (report) |
| TEST-305 | Regression comparison: any change of prompt, model, parser or masking reruns TEST-300 and 307; accuracy drop beyond a stated margin (proposal: 2 points) or any new unflagged error blocks the change | HELD-SYN + ADV-SYN | A2 | QG-007 |
| TEST-306 | Masking impact: run TEST-300 with and without PAN/account masking to answer OQ-08 (does masking hurt extraction?) | DEV-SYN | A2 | QG-S2 (decision input) |
| TEST-307 | Flag recall: for every wrong value found in 300, 302, 303, check it carries a flag; report recall with the number of wrong values | all synthetic sets | A2 | QG-007, G-05 |
| TEST-308 | Weekly canary eval: a small fixed subset (about 10 documents) through the live provider to detect silent model or provider changes; results dated | DEV-SYN subset | A2 | Pilot weeks |
| TEST-309 | Cost and latency per document, per type, from the live provider; feeds TEST-505 and pricing | DEV-SYN | A2 | QG-S2 (report) |
| TEST-310 | Own/family held-out run: same metrics as 300 and 307 on HELD-OWN, in E-OWN, results recorded as counts only (no values) | HELD-OWN | M/A2 | S1 evidence, not a gate |
| TEST-311 | Off-scope documents (other statement types, cover letters, bank letters, KYC-like layouts) marked "not supported", not guessed | ADV-SYN | A2 | QG-007 |
| TEST-312 | Grounding check: for every extracted value the value text (normalised) occurs on the cited page; page pointer valid | all sets | A1 on fake output, A2 on live | G-05 |

## 6. Procedure and records

1. Freeze versions: model id, prompt version, parser version, masking version, dataset version. Pin in the run record.
2. Run, store raw outputs in the evaluation store of the same environment as the data (synthetic sets in E-STG or E-DEV; HELD-OWN only in E-OWN).
3. Produce the report: counts, interval, list of failures by category, flag recall, cost. State explicitly which cases were tried.
4. Decide: pass, fail or inconclusive against the stage gate. Record the decision in the decision log.
5. If MVP-S2 cannot be reached on a document type, apply MVP-X4: narrow to one type or human-in-the-loop service; do not ship uncertain numbers.

Cadence (HYP): dev runs on demand (cost-aware); full run on every release candidate and every prompt, model or masking change; weekly canary (TEST-308) once any user data flows.

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| AI-REQ-01 | MVP-S2 evaluated on HELD-SYN with counts and intervals before S1 is declared "evaluated", and on pilot data before "continue" | Run record |
| AI-REQ-02 | No value is displayed without a grounding-check pass; failures are flags | TEST-312, 013 |
| AI-REQ-03 | Held-out sets are not used for tuning | Dataset version log shows no tuning commit touched them |
| AI-REQ-04 | The evaluation never sends HELD-OWN or any real document to a provider that has not passed TEST-192 | Register entry dated before first run |
| AI-REQ-05 | Reports never claim immunity to injection (SEC-T-REQ-03) | A20 review |

## 8. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| AI-D01 | Flag recall and grounding are first-class, accuracy second | WA | With a confirm-every-value design, the unflagged error is the harmful one |
| AI-D02 | Small held-out sets with interval reporting instead of a bare percentage | WA | Honest at this scale |
| AI-D03 | Live provider only in A2 runs and the weekly canary, never in CI | WA | TS-D02 |
| AI-D04 | Synthetic generators write ground truth, removing hand labelling for most sets | WA | One person's hours |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R01 | Synthetic templates are easier than real notices, so accuracy is overstated | HELD-OWN run (TEST-310) and pilot data; template realism check with the CA (OQ-16 in abuse-cases) |
| AI-R02 | Overfitting prompts to the sets | AI-REQ-03; rotate held-out seeds |
| AI-R03 | Provider changes model silently | TEST-308 weekly canary; pinned model id |
| AI-R04 | Evaluation cost grows | Budget cap (OQ-TS-03); subset runs for dev |
| AI-R05 | HELD-OWN labels are wrong | Founder double-checks a sample; counts only reported |

## 10. Dependencies and cross-references

[ai-evaluation-framework](../ai/ai-evaluation-framework.md) (A10), [mvp-scope](../product/mvp-scope.md) (MVP-S2, MVP-010, MVP-012, MVP-X4), [jobs-to-be-done](../product/jobs-to-be-done.md) (WR-001), [abuse-cases](../security/abuse-cases.md) (ABUSE-005, 013), [data-classification](../security/data-classification.md) (DATA-040/041 masking), [test-data-management.md](test-data-management.md), [security-test-plan.md](security-test-plan.md), [quality-gates.md](quality-gates.md).

## 11. Open questions

- OQ-AI-T-01 Thresholds for non-amount fields and for false-flag rate (A10 with A19).
- OQ-AI-T-02 Which statement type is first (OQ-M1); sets cannot be finished until chosen.
- OQ-AI-T-03 Whether masking before the LLM call is mandatory (ESC-002); TEST-306 supplies evidence.
- OQ-AI-T-04 How many own/family documents exist and are consented, to size HELD-OWN.

## 12. Verification method

A test is verified by a dated report with pinned versions, counts, intervals and failure list. A claim such as "meets MVP-S2" is allowed only with the report cited. None exists as of 2026-10-13.
