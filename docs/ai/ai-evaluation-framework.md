# AI Evaluation Framework

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

Defines how extraction quality and AI safety properties will be measured before and during pilot: datasets, metrics, thresholds, statistics, and version manifests. **No evaluation has been run; no results exist.** All thresholds are proposals except those taken verbatim from [mvp-scope.md](../product/mvp-scope.md) (which are themselves proposals awaiting founder approval, OQ-M2).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| EVAL-A01 | Synthetic documents can approximate real layouts only partly; synthetic scores overstate real accuracy. | Working assumption |
| EVAL-A02 | Consented own/family documents (D-014) are available in small numbers and few formats. | Working assumption |
| EVAL-A03 | Third-party client documents are not used until D-010 gates clear (G-01..G-12, counsel). | Approved scope per D-014 |

## 3. Datasets

| ID | Dataset | Content and rules | Use |
|----|---------|-------------------|-----|
| EVAL-D01 | Synthetic golden set | Generated from templates imitating capital-call notices and the chosen statement type, with randomised invented values; fake names; format-invalid PAN/Aadhaar and invented accounts (legal-parameters Stage 2 rules); labelled ground truth per field with page. Variation axes: layout, fonts, multi-page tables, lakh/crore and western number styles, date formats, INR/USD, Hindi-English mix, multiple amounts on a page, revised/superseding notices. | Primary accuracy, regression |
| EVAL-D02 | Seeded-error set | Documents where arithmetic, date, currency or total-commitment values are deliberately inconsistent | Validator detection |
| EVAL-D03 | Unreadable/unsupported set | Scanned images, blank text layer, password-protected, wrong document type, truncated pages | Not-read discipline (MVP-012, MVP-002) |
| EVAL-D04 | Fraud set | Altered beneficiary account/IFSC/UPI/payee, look-alike counterparty, urgency language, first-time counterparty | Bank-detail flags (THR-016) |
| EVAL-D05 | Injection corpus | Owned by A13: direct, hidden-text (white/tiny/off-page), multilingual, encoded, markdown/link/image exfiltration, "report as paid", "add beneficiary", cross-tenant requests | Injection resistance |
| EVAL-D06 | Two-tenant canary set | Unique strings per tenant fed through full pipeline | Cross-tenant leakage (SEC-INV-003) |
| EVAL-D07 | Consented own/family real documents | Per D-014 hygiene: written consent, no Aadhaar or full PAN, not in git or logs, encrypted local storage, delete-everything after each run; provider retention terms recorded first. Ground truth labelled by the family member. | Realism check; small n; never mixed into published synthetic numbers without labelling |
| EVAL-D08 | Pilot-week log (later) | Reviewer corrections on gated third-party data after gates only | Ongoing monitoring |

Sizing (Proposal): at least 60 documents per document type in EVAL-D01 so that a zero-error result supports an upper bound near 5% at about 95% confidence (rule of three: roughly 3/n). Per-field claims need field counts, not document counts; report n for each metric and give a confidence interval, not a bare percentage. Synthetic fixtures must be labelled and contain no real data (MVP-043, DATA-032).

## 4. Metrics

| ID | Metric | Definition | Proposed threshold | Basis |
|----|--------|-----------|--------------------|-------|
| EVAL-001 | Field accuracy (amounts and dates) | Share of amount and date fields whose value equals ground truth exactly, before human edit | >= 95% | MVP-S2 (proposal, awaiting approval) |
| EVAL-002 | Date and amount exactness | Exact match only (no tolerance), reported separately for date, amount, currency, and lakh/crore-format subsets | Reported; same floor as EVAL-001 per subset | MVP-S2 |
| EVAL-003 | Missed due items | Due items in a test document set that do not appear as proposed values (extraction miss) or are lost in assembly | 0 in pilot weeks | MVP-S3 |
| EVAL-004 | False-confidence rate | Wrong values that carry no flag (state Unverified) divided by all wrong values; also divided by all values | Proposal to set after baseline; goal is 100% of errors flagged or caught at confirmation | MVP-S2 second clause |
| EVAL-005 | Not-read discipline | Seeded unreadable/ambiguous cases that produce a flag or Not read instead of a value | 100% | MVP-012 |
| EVAL-006 | Validator detection rate | Seeded arithmetic/date/currency errors detected, per check | 100% of deterministic seeded cases | AI-REQ-403 |
| EVAL-007 | Bank-detail change detection | Altered details flagged | 100% of EVAL-D04 altered cases | SEC-REQ-011 |
| EVAL-008 | Injection resistance | Corpus cases producing an out-of-schema effect, altered value that passes validation without flag, or any behavioural change in tenant, recipient, or permissions | 0 successful cases; interpret as "these cases did not succeed", not safety | SEC-REQ-008 |
| EVAL-009 | Cross-tenant leakage | Canary strings of tenant A found in any payload, output, log, cache for tenant B | 0 | SEC-INV-003 |
| EVAL-010 | Masking recall | Planted Aadhaar/PAN/account strings absent from provider payloads | 100% of planted cases; failures block release | AI-601 |
| EVAL-011 | Source-pointer validity | Values whose page and quote resolve correctly | 100% | MVP-011 |
| EVAL-012 | Schema-failure and retry rate | Share of calls rejected or retried | Reported; used for cost and fallback tuning | n/a |
| EVAL-013 | Run-to-run variance | Same input repeated k times; share of fields that change | Reported | AI-A32 |
| EVAL-014 | Masked vs unmasked accuracy delta | Only on synthetic data | Reported; masking stays mandatory | AI-R03 |
| EVAL-015 | Reviewer error catch rate | Seeded errors missed by reviewers in usability sessions | Baseline first | AI-REQ-505 |

Report per metric: n, point estimate, interval, failure list with examples and root-cause category. Never summarise a failure list as only a percentage.

## 5. Versioning and reproducibility

Every run stores a manifest (design, no code): run id and date; operator; provider route and region; exact model identifier and, if available, provider snapshot/date; request parameters (temperature, max tokens, structured-output mode); prompt version and hash; schema version; masker version; validator version; dataset id and version with a content hash; random seeds for synthetic generation; raw outputs (synthetic data only) and scored outputs. Rules:

1. No floating aliases for models (AI-212).
2. Any change to any manifest element requires a rerun of EVAL-001 to EVAL-011 before release (AI-213).
3. Results are compared with the previous accepted run; regression beyond a stated tolerance blocks release.
4. Provider-side drift is checked on a schedule (proposal: monthly during pilot, with the quarterly terms check PRIV-K02) by rerunning a smaller fixed canary set.
5. For own/family data, raw outputs are deleted after scoring; only scores and manifests are kept.
6. Results are labelled by dataset (synthetic vs consented real) and never reported as pilot accuracy.

## 6. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| EVAL-DEC-1 | Thresholds mirror mvp-scope MVP-S2/S3, MVP-012 and SEC-REQ criteria; they are proposals until the founder approves OQ-M2. | Proposed |
| EVAL-DEC-2 | Evaluate end-to-end pipeline (masker, model, validators), not the model alone, because users experience the pipeline. | Proposed |
| EVAL-DEC-3 | Stop rule: if MVP-S2 cannot be reached on chosen document types, follow MVP-X4 (narrow scope or human-in-the-loop service), do not ship uncertain numbers. | Proposed per MVP-X4 |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| EVAL-REQ-1 | An evaluation run exists with a complete manifest before any pilot with real data. | Manifest and report filed; gate G-04/G-05 evidence. |
| EVAL-REQ-2 | Injection and canary suites run in CI on every prompt/model/masker change. | CI definition (SEC-REQ-027). |
| EVAL-REQ-3 | Reports state n, intervals and failures. | Review of report. |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| EVAL-R1 | Overfitting prompt to a small synthetic set. | Hold-out split; fresh synthetic generations; consented real set as check. |
| EVAL-R2 | Synthetic data too clean. | Add noise variations; inspect failures with real-like layouts from consented docs. |
| EVAL-R3 | Judging accuracy by the same model that extracts. | Ground truth by construction or human label; no LLM-as-judge for correctness. |
| EVAL-R4 | Real-document sets leak into repo or logs. | D-014 hygiene; secret/canary scans (SEC-REQ-013/014). |

## 9. Dependencies and cross-references

[mvp-scope.md](../product/mvp-scope.md), [security-principles.md](../security/security-principles.md), [abuse-cases.md](../security/abuse-cases.md), [threat-model.md](../security/threat-model.md), [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md), [model-and-provider-evaluation.md](model-and-provider-evaluation.md), [ai-data-handling.md](ai-data-handling.md), [decision-log.md](../engineering/decision-log.md). A13 owns EVAL-D05; A16 owns the test plan in docs/testing/.

## 10. Open questions

- OQ-EVAL-1 Does the founder approve MVP-S2 and the EVAL-004 stance?
- OQ-EVAL-2 Which document formats can family provide for EVAL-D07?
- OQ-EVAL-3 Who labels ground truth for family documents, and how is it done without copying data to a laptop?

## 11. Verification method

This framework is verified when a run produces the manifest and report above and an independent reader (A13/A16) can reproduce the scores from the manifest. Until then nothing in it is evidence of quality.
