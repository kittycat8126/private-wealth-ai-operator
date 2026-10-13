# Model and Provider Evaluation

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

A framework to compare LLM providers and routes (including options with India regions) for the extraction task, and a register of provider facts that are **OPEN verification items**. This document does **not** recommend a provider and does not declare any provider safe. No provider has been tested; no price is stated.

Disclosure: the author of this document is an AI model made by Anthropic. To avoid favouring that provider, the Anthropic routes are evaluated on the same criteria and the same unverified footing as the others, and the founder should treat any perceived preference as a bias to correct.

## 2. How facts were gathered and how to read them

On 2026-10-13 I ran web searches and read the returned summaries; I did **not** open and read the primary vendor pages in full. Search results mixed vendor pages with third-party commentary, and some third-party items cite events (for example announcements dated mid-to-late 2026) that I could not confirm from a primary source. Therefore every row below is labelled **Search-reported (unverified)** and each maps to a verification task. Per PRIV-030 ("not found" is recorded as unverified and blocks real-data use), nothing here clears a provider for real data. Label key: **Verified fact** (read from the primary source by a person, dated) is not yet reached for any item in this document.

## 3. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| PROV-A01 | The task is text-in, schema-JSON-out over masked digital-PDF text; no vision input in MVP. Vision/PDF-native input is excluded because it would send unmasked images (masking cannot be applied to pixels reliably). | Proposed decision |
| PROV-A02 | Spend is small (pilot scale) so price matters less than data terms, region and accuracy. | Hypothesis |
| PROV-A03 | Founder time (D-011, about 10 hours per week) favours a hosted API over self-hosting. | Working assumption |

## 4. Evaluation criteria

Weights are for the founder to set; the gate criteria are pass/fail first.

| ID | Criterion | Type | Verification |
|----|-----------|------|--------------|
| PROV-C01 | Input/output retention: duration, configurability, zero-retention option for our tier | Gate (PRIV-030 #1) | Current terms, DPA, account settings evidence |
| PROV-C02 | No training on our data; default and contractual position | Gate (#2) | Terms, API data-usage policy |
| PROV-C03 | Human review of prompts (abuse monitoring) conditions | Gate (#3) | Terms, trust docs |
| PROV-C04 | Processing and storage region; can inference be pinned to India; does any request path leave India (including cross-region inference or failover) | Gate for the residency decision (#4, PRIV-040) | Region docs, contract, test of endpoint |
| PROV-C05 | DPA offered, covering our processor role, Indian law, liability | Gate (#5) | DPA text |
| PROV-C06 | Sub-processor list and change notice | Gate (#6) | URL |
| PROV-C07 | Deletion process and timeline | Gate (#9) | Docs |
| PROV-C08 | Security attestations, breach notification terms | Gate before T2; needed before pilot (#7, #8) | Reports |
| PROV-C09 | Structured output with schema constraint; deterministic settings | Capability | Docs and test |
| PROV-C10 | Model version pinning and deprecation notice period | Capability (#14) | Docs |
| PROV-C11 | Extraction accuracy on our evaluation set, masked input, including Indian number formats and mixed-language text | Quality | [ai-evaluation-framework.md](ai-evaluation-framework.md) |
| PROV-C12 | Injection resistance on A13 corpus (relative comparison only) | Quality | Evaluation |
| PROV-C13 | Latency and rate limits for batch weekly uploads | Operational | Test |
| PROV-C14 | Availability/SLA and outage history | Operational (#12) | SLA |
| PROV-C15 | Cost per document (method in section 7) | Economic | Method below |
| PROV-C16 | Acceptable-use terms for financial documents (#13) | Gate | Policy |
| PROV-C17 | Lock-in and exit: portable prompts and schema, interface in D-016 | Strategic | Design |
| PROV-C18 | Indian-language and layout support (if mixed Hindi/English notices appear) | Quality | Evaluation |

## 5. Candidate routes and search-reported facts (all UNVERIFIED)

Access date for all rows: 2026-10-13. "Reported" means a search summary said it; the verification column is the task needed.

| ID | Route | Reported (not verified) | Source | OPEN verification items |
|----|-------|-------------------------|--------|-------------------------|
| PROV-R01 | Anthropic first-party API | Page states API inputs/outputs auto-deleted within 30 days with exceptions (zero-retention agreement, policy enforcement, legal), flagged content up to 2 years (as recorded in BENCH-009 in [industry-practice-benchmark.md](../legal/industry-practice-benchmark.md); I did not re-read the page). | https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data | C01 to C08, C16 for the commercial terms and the training position (not on that page); region options and whether India processing exists: unknown to me. |
| PROV-R02 | Anthropic Claude models via Amazon Bedrock, India | AWS posts report Claude models available through an India geographic cross-Region endpoint processing between Mumbai and Hyderabad, plus a separate global cross-Region option that can route outside India. | https://aws.amazon.com/blogs/machine-learning/amazon-bedrock-expands-claude-model-availability-to-india-cross-region-inference/ ; https://aws.amazon.com/blogs/machine-learning/access-anthropic-claude-models-in-india-on-amazon-bedrock-with-global-cross-region-inference | Which endpoint type is used (geographic India vs global); exact models offered; Bedrock data-protection terms (training, retention, abuse monitoring); model-provider access to data; whether our account can pin India only; the one source discussing cross-region movement of prompts says input may move outside the source Region, so confirm this per endpoint type. |
| PROV-R03 | OpenAI first-party API | Secondary sources report: inputs/outputs may be kept up to 30 days for service and abuse monitoring; zero data retention is endpoint-specific and must be requested; India listed as storage-only region, with processing possibly outside India. Several details conflict between sources. | https://ecorpit.com/openai-zero-data-retention-limits-endpoints-india-residency-2026/ ; https://www.techplained.com/llm-api-data-residency-india ; https://ai.icai.org/articles_details.php?id=235 | All of C01 to C08 against OpenAI's own data controls and DPA pages; whether in-India inference exists; ZDR eligibility for the endpoint used. |
| PROV-R04 | OpenAI models via Microsoft Azure | A Microsoft community Q&A reports availability in South India and Central India, with some preview models only via Global; no information on data processing found. | https://learn.microsoft.com/en-gb/answers/questions/2245190/requirement-for-azure-open-ai-services | Official model-region table for needed models; deployment type (regional vs global); abuse-monitoring and data-processing terms; modified abuse monitoring availability; DPA. |
| PROV-R05 | Google Gemini via Vertex AI | Google data-residency page (via search) lists Mumbai (asia-south1) as an in-region option for several Gemini model versions; a third-party guide says zero data retention is contractually gated and the global endpoint gives no residency guarantee; a third-party item about later Mumbai/Delhi hosting could not be confirmed. | https://cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency ; https://www.techplained.com/llm-api-data-residency-india | Exact model-region match; whether caching or logging retains prompts by default; ZDR availability in asia-south1; training terms; DPA. |
| PROV-R06 | Sarvam AI (India) document intelligence | Vendor pages say document AI processes and stores data in India, API inputs not used for training, schema-based field extraction, on-premise option, 22 Indian languages plus English. Accuracy numbers on vendor pages were unnamed-benchmark claims. | https://sarvam.ai/try/document-ai ; https://docs.sarvam.ai/api/api-guides-tutorials/document-intelligence/overview.md | Vendor claims only; contract terms, retention, sub-processors, whether it accepts text input (not images) and supports our schema, accuracy on our masked text, company diligence (maturity, financial strength). |
| PROV-R07 | Self-hosted open-weight model in an India region | Not researched. Hypothesis: gives full data control but needs GPU operation and evaluation effort; poor fit for founder capacity. | n/a | Cost, ops load, accuracy; defer unless trust refusal (MVP-X3) demands it. |
| PROV-R08 | Non-LLM extraction (templates/regex/layout rules) as a baseline and fallback | Hypothesis: for a few fixed formats a rule-based extractor may match LLM accuracy and has no provider exposure. | n/a | Compare in evaluation; useful as a redundant check and manual-path assist. |

## 6. Comparison and selection process

1. Start with gate criteria C01 to C07, C16 for each route; record answers in the provider register (the founder creates it; fields = PRIV-030 table plus date, URL, checker). Any gate answered "not found" stays "unverified" and blocks real third-party data (and own/family data under D-014 requires retention terms recorded at least).
2. For routes that pass gates, run the same synthetic evaluation set with masked input at pinned versions (PROV-C09, C11, C12, C13), at least two routes plus the PROV-R08 baseline.
3. Score on the weights chosen by the founder; present results with confidence intervals (see rule of three in [ai-evaluation-framework.md](ai-evaluation-framework.md)).
4. Record the choice as an ADR/decision-log entry; re-check terms quarterly and on notice (PRIV-K02).
5. Keep the second route integrated at the interface level so outage fallback (AI architecture section 7) can use it only if its gates are also verified.

Synthetic-data testing can start with any provider (legal-parameters Stage 2), but terms still apply to synthetic prompts and are recorded.

## 7. Cost estimation method (no prices stated)

Per-document cost = (input tokens x input price + output tokens x output price) x attempts factor x redundancy factor, where:

- Input tokens = prompt/schema tokens (measure once) + pages x tokens per page (measure on sample documents with the provider's tokenizer, because tokenisers differ and Indian numerals/mixed scripts can change counts).
- Output tokens = fields x tokens per field (including value, page and a quote of up to about 120 characters) measured on the evaluation run.
- Prices: copied from the provider's current price page on the date of estimate, with URL and date; never from memory. Currency conversion at a recorded rate.
- Attempts factor: 1 + retry rate + manual re-run rate, measured in evaluation (range, for example 1.0 to 1.3 as a planning range only until measured).
- Redundancy factor: 1 for single pass, 2 if AI-D09 is adopted.
- Volume scenarios (planning only, to be replaced by interview data): documents per family per week low/medium/high, families 1 to 3 in pilot (MVP-A4), weeks 4. Report a low-to-high range, plus a worst case from the quota cap (SEC-REQ-026).
- Add: provider minimum commitments, region surcharges, and the cost of the human review time, which likely dominates (MVP-S4).

Output: a table with low / expected / high per month, with every input traceable. Not yet produced because no prices or token counts were collected.

## 8. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| PROV-D01 | No provider is recommended or declared safe here. | Proposed |
| PROV-D02 | Text-only masked input in MVP; no file/vision upload to providers. | Proposed |
| PROV-D03 | Interface stays provider-agnostic (D-016); two routes evaluated before choosing. | Working assumption |
| PROV-D04 | Prefer routes where in-India inference is contractually pinned, subject to accuracy; residency is a customer-trust and counsel question, not a verified legal requirement (LEGAL-Q-004). | Hypothesis |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| PROV-R-01 | Search-reported facts are wrong or stale. | Primary-source verification task per item; dated register. |
| PROV-R-02 | Cross-region routing silently sends data abroad. | Check endpoint type and test; record in register. |
| PROV-R-03 | Model deprecation breaks reproducibility. | Pinned ids; re-evaluate on change. |
| PROV-R-04 | Vendor claims (for example accuracy percentages) taken at face value. | Evaluate on our own set only. |

## 10. Dependencies and cross-references

[privacy-and-retention.md](../security/privacy-and-retention.md) (PRIV-030, PRIV-040, PRIV-K02), [threat-model.md](../security/threat-model.md) THR-014 and ESC-002, [security-principles.md](../security/security-principles.md) SEC-INV-013 and SEC-REQ-018, [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md), [industry-practice-benchmark.md](../legal/industry-practice-benchmark.md), [ai-data-handling.md](ai-data-handling.md), [ai-evaluation-framework.md](ai-evaluation-framework.md).

## 11. Open questions

- OQ-PROV-1 Is in-India inference a hard requirement for pilot customers (ask in Stage 0/1 interviews; PRIV-K05)?
- OQ-PROV-2 Which two routes does the founder want evaluated first, given existing cloud accounts and credits?
- OQ-PROV-3 Does the founder want a rule-based baseline (PROV-R08) built first?

## 12. Verification method

Each OPEN item is closed only by a person reading the primary source and recording URL, section, date and name in the register; a closed item is then a Verified fact as of that date. Accuracy claims are closed only by runs of the evaluation framework with version manifests. Neither has been done.
