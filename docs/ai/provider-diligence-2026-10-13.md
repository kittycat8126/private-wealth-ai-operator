# Provider diligence: data-handling terms from primary vendor pages

- **ID:** PD-000
- **Purpose:** Record, from primary vendor pages, the data-handling terms that gate the founder's first run of real own/family documents (D-014; local-only per D-020; masked text only per D-019), so TEST-192 can be completed. Researcher notes, not legal advice and not a compliance claim.
- **Status:** Draft
- **Owner:** A22 (Provider Diligence Researcher)
- **Last-updated:** 2026-10-13
- **Access date for every source below:** 2026-10-13

**Bias disclosure.** The author is an Anthropic model. Anthropic routes were checked with the same method as the others and only primary pages are treated as evidence. The founder should treat any preference for Anthropic as a bias to correct.

## Assumptions

- PD-A01: Only masked text is sent (D-019), one document per call, no tools, no file uploads.
- PD-A02: Quotes below are the text returned by the fetch tool, which extracts and may summarise the page. The founder must re-read each operative sentence on the live page and keep a dated screenshot (PRIV-030 evidence) before signing TEST-192.
- PD-A03: Prices are list prices as printed on the access date; no totals computed. Model names are as printed on the pages (the 5.x names are as the pages show them).
- PD-A04: "Verified" means the sentence was read on the cited primary page. It does not mean the vendor's claim has been independently tested.

## Open questions

- PD-Q01: Does Anthropic's small-account tier allow ZDR, and what is the cost? Not stated on any page read.
- PD-Q02: Anthropic sub-processor list contents and Anthropic certifications: the trust centre pages returned only a title (PD-040, PD-043).
- PD-Q03: Does any route give India-pinned processing for Haiku/Sonnet-class models? Not found (see PD-021, PD-031, PD-061).
- PD-Q04: Does counsel accept transfer of masked text outside India (LEGAL-Q-004)? Out of scope here.

## Verification method

Fetched official vendor pages with WebFetch (search used only to locate URLs; none needed). For each item: URL, verbatim operative sentence under 25 words, status. A 403/404 got one alternative official URL, then "Page unreachable". Nothing was filled from memory or from the earlier unverified documents.

Status key: **V** Verified from primary page; **U** Page unreachable; **NS** Not stated on page; **C** Conflicting.

## 1. Route 1: Anthropic first-party API (api.anthropic.com)

| ID | PRIV-030 item | Quote (verbatim) | URL | Status |
|----|---------------|------------------|-----|--------|
| PD-001 | 1 Default retention | "we automatically delete inputs and outputs on our backend within 30 days of receipt or generation." (page also covers chat products) | https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data | V |
| PD-002 | 1 ZDR and how to get it | "Anthropic does not store customer prompts or responses at rest after the API response is returned." / "To request ZDR for your organization, contact the Anthropic sales team" | https://platform.claude.com/docs/en/manage-claude/api-and-data-retention | V (eligibility for a small account NS) |
| PD-003 | 2 Training | "Anthropic may not train models on Customer Content from Services." (Commercial Terms, section B) | https://www.anthropic.com/legal/commercial-terms | V |
| PD-004 | 3 Human review / abuse monitoring | "if a chat or session is flagged, Anthropic may retain inputs and outputs for up to 2 years." Human review itself is not mentioned. | https://platform.claude.com/docs/en/manage-claude/api-and-data-retention | Retention V; human review NS |
| PD-005 | 4 Region, leave India, pin | "Only "us" and "global" are available." Default: "Inference may run in any available geography". Workspace geo: only "us". No India option. | https://platform.claude.com/docs/en/manage-claude/data-residency | V (data can leave India; cannot pin India) |
| PD-006 | 5 DPA | DPA "is incorporated into these Terms by reference." | https://www.anthropic.com/legal/commercial-terms | V |
| PD-007 | 6 Sub-processors | Notice before access, objection "within fifteen (15) days"; list at https://www.anthropic.com/subprocessors, which redirects to trust.anthropic.com/subprocessors, which returned only a page title | https://www.anthropic.com/legal/data-processing-addendum ; https://trust.anthropic.com/subprocessors | Terms V; list contents NS |
| PD-008 | 8 Breach notice | "without undue delay, but in any event within 48 hours" (DPA G.1) | https://www.anthropic.com/legal/data-processing-addendum | V |
| PD-009 | 9 Deletion | "Recipient will destroy Discloser's Confidential Information promptly upon request." (E.4; Customer Content is Customer's Confidential Information, E.1). DPA H.1.b: "delete all copies of Customer Data" | commercial-terms; DPA | V |
| PD-010 | 7 Certifications | Not read: trust centre returned only "Anthropic Trust Center" | https://trust.anthropic.com/subprocessors | NS / U |
| PD-011 | Pricing (list, per MTok, input / output) | Claude Haiku 5.5 (prompts up to 100,000 tokens): $0.10 / $0.50. Claude Sonnet 5.5: $2 / $10. Claude Haiku 4.5: $1 / $5. Claude Sonnet 4.6: $3 / $15. US-only inference is "1.1x the standard rate". | https://platform.claude.com/docs/en/about-claude/pricing ; data-residency page | V |
| PD-012 | Spend controls | "Each of the Start, Build, and Scale tiers carries a monthly spend cap" (Start: $500 USD). "You can also set your own spend limit below your tier's cap". Workspace spend limits exist; "You cannot set limits on the Default Workspace". At own limit: "requests return HTTP 400". | https://platform.claude.com/docs/en/api/rate-limits ; https://platform.claude.com/docs/en/manage-claude/workspaces | V |
| PD-013 | Scoped keys | "API keys can be scoped to a single workspace." | workspaces page | V |
| PD-014 | Version pinning / change notice | Dated IDs exist (e.g. claude-haiku-4-5-20251001, claude-sonnet-4-5-20250929); 5.x IDs are shown undated (claude-haiku-5-5). "at least 60 days' notice before model retirement for publicly released models." | https://platform.claude.com/docs/en/about-claude/model-deprecations | V |
| PD-015 | 12 SLA, 10 gov requests, 11 export, 13 AUP | Not fetched | n/a | NS |

## 2. Route 2: Claude on AWS Bedrock

| ID | PRIV-030 item | Quote (verbatim) | URL | Status |
|----|---------------|------------------|-----|--------|
| PD-020 | 1 Retention and ZDR | Modes: "none ... Zero data retention. No request or response data is written to durable storage by AWS or shared with the model provider." Fable 5 / 5.1: "all traffic will be retained for up to 30 days". Haiku 5.5 and Sonnet 5.5 are not named in the abuse-detection list; their own mode must be read from the API (GET model shows allowed_modes). | https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html ; .../abuse-detection.html | V for the mechanism; Haiku/Sonnet 5.5 default NS |
| PD-021 | 4 Region, leave India, pin | Model cards for Claude Haiku 5.5 and Sonnet 5.5: ap-south-1 (Mumbai) and ap-south-2 (Hyderabad) are "Global" only (In-Region and Geo not supported). Geo profiles listed: US, EU, AU (Haiku also JP). No India profile. The general geo page mentions an `in` prefix. "Don't rely on the geographic prefix in an inference profile ID alone". | .../model-card-anthropic-claude-haiku-5-5.html ; .../model-card-anthropic-claude-sonnet-5-5.html ; .../geographic-cross-region-inference.html | C (general page names an `in` prefix; the two model cards list none). Treat India-only as not available for these models until checked with ListInferenceProfiles from ap-south-1. |
| PD-022 | 4 Data location if cross-region | "your input prompts and output results might move outside of your source Region during cross-Region inference." | geographic-cross-region-inference.html | V |
| PD-023 | 2 Training | Not found on pages read. Related: "model providers don't have access to Amazon Bedrock logs or to customer prompts and completions." | https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html | Training NS; provider access V |
| PD-024 | 3 Human review | "AWS reviews content only for models whose provider requires human review." Anthropic's Bedrock page: "Anthropic personnel have no access to the inference infrastructure". | data-retention.html ; https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock | V |
| PD-025 | 5 DPA, 6 sub-processors, 7 certifications, 8 breach, 9 deletion | Not fetched (AWS Data Privacy FAQ, DPA, Artifact not read); the compliance page returned only a title | https://docs.aws.amazon.com/bedrock/latest/userguide/security-compliance.html | NS / U |
| PD-026 | Pricing | AWS pricing page did not return Anthropic rates in the text read; no Mumbai Anthropic rate seen. Regional endpoints "carry a 10% pricing premium over global endpoints" (Anthropic page). First-party list prices: see PD-011. | https://aws.amazon.com/bedrock/pricing/ ; claude-in-amazon-bedrock page | U for rates |
| PD-027 | Spend controls | "run an action on your behalf when a budget exceeds a certain cost or usage threshold" (apply IAM policy or SCP). Not a per-key hard cap. | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html | V (alert/action, not hard cap) |
| PD-028 | Version pinning | IDs undated (anthropic.claude-haiku-5-5); "EOL no sooner than: October 7, 2027" (Haiku 5.5 card) | model card | V |

## 3. Route 3: OpenAI first-party API

| ID | PRIV-030 item | Quote (verbatim) | URL | Status |
|----|---------------|------------------|-----|--------|
| PD-040 | 1 Retention | "By default, abuse monitoring logs are generated for all API feature usage and retained for up to 30 days," | https://developers.openai.com/api/docs/guides/your-data | V |
| PD-041 | 1 ZDR | "Currently, these controls are subject to prior approval by OpenAI"; page says to contact sales about eligibility | same | V |
| PD-042 | 2 Training | "data sent to the OpenAI API is not used to train or improve OpenAI models" | same | V |
| PD-043 | 3 Human review | "such content will be excluded from human review unless required by applicable law." (Private Retention with PSP only; default-mode human review NS) | same | Partial |
| PD-044 | 4 Region | India listed for data residency, storage only; "If your selected Region does not support regional processing" content may be processed outside the region. | same | V (processing can leave India) |
| PD-045 | 5-9, 7 DPA, sub-processors, deletion, certifications | 403 on openai.com DPA, enterprise-privacy, sub-processor list, and the alternative help.openai.com page | https://openai.com/policies/data-processing-addendum/ ; https://openai.com/enterprise-privacy/ ; https://openai.com/policies/sub-processor-list/ | U |
| PD-046 | Pricing (input / output per 1M tokens, standard, short context) | gpt-6-luna $0.10 / $0.50; gpt-5-mini $0.25 / $2.00; gpt-5.4-mini $0.75 / $4.50; gpt-6-sol $2.00 / $10.00; gpt-5.6-terra $2.00 / $12.00 (first URL 403; alternative worked; tool reformatted the rows and the "mid-tier" grouping is its own) | https://developers.openai.com/api/docs/pricing | V with caveat |
| PD-047 | Spend controls | "Enforce a monthly organization or project cap," with affected requests returning a 429. Rate limits at organization and project level. | https://developers.openai.com/api/docs/guides/rate-limits | V (setup steps NS) |
| PD-048 | Version pinning | Not fetched | n/a | NS |

## 4. Route 4: Gemini on Vertex AI, Mumbai (asia-south1)

| ID | PRIV-030 item | Quote (verbatim) | URL | Status |
|----|---------------|------------------|-----|--------|
| PD-060 | 2 Training | "Google won't use your data to train or fine-tune any AI/ML models without your prior permission or instruction." | https://docs.cloud.google.com/vertex-ai/generative-ai/docs/data-governance | V |
| PD-061 | 1 Retention, caching, ZDR | "By default, Google's published Gemini models cache Customer Data to reduce latency and accelerate responses." Disable via the project cacheConfig (needs roles/aiplatform.admin). "To achieve zero data retention, customers must take specific actions within each of these areas:" | same | V |
| PD-062 | 3 Abuse monitoring / human review | "Google may log prompts to detect potential abuse and violations of its Acceptable Use Policy." ZDR customers can request an exception. Human review: not mentioned. | same | Logging V; human review NS |
| PD-063 | 4 Region | Mumbai is listed for Gemini models, but "Endpoints don't guarantee data residency or in-region ML processing." Global endpoint: "you can't control or know which region your ML processing requests are sent to." The separate Data residency page was not read. | https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/locations | V (no residency guarantee on this page); residency page NS |
| PD-064 | 5 DPA | DPA "is incorporated into the Agreement(s) (as defined below) between Google and Customer." | https://cloud.google.com/terms/data-processing-addendum | V |
| PD-065 | 6 Sub-processors | "at least 30 days before the New Subprocessor starts processing any Customer Data"; objection by terminating within 90 days. List: https://cloud.google.com/terms/subprocessors (page text; its hyperlink target differs, so the list itself was not read) | same | Terms V; list NS |
| PD-066 | 8 Breach | "promptly and without undue delay after becoming aware of a Data Incident." No hour limit stated. | same | V |
| PD-067 | 9 Deletion | "a recovery period of up to 30 days"; "within a maximum period of 180 days" | same | V |
| PD-068 | Pricing | Pricing page returned no readable rate table (page title only, then size error on the alternative URL) | https://cloud.google.com/vertex-ai/generative-ai/pricing | U |
| PD-069 | Spend controls | "Setting an alerts-only budget doesn't automatically cap Google Cloud or Google Maps Platform usage or spending." Spend-cap budgets exist for "supported services"; whether Vertex AI is supported was not read. | https://docs.cloud.google.com/billing/docs/how-to/budgets | Alerts V; hard cap for Vertex NS |
| PD-070 | 7 Certifications, version pinning | Not fetched | n/a | NS |

## 5. Route 5: India-based provider

PD-080: Not attempted. The task made it optional and the four routes consumed the fetch budget; no Indian provider's terms were read. Status: NS.

## 6. Comparison

| Item | Anthropic API | Bedrock (Haiku/Sonnet 5.5) | OpenAI API | Vertex Gemini Mumbai |
|------|---------------|----------------------------|------------|----------------------|
| Default retention | 30 days (V) | Mode-dependent; model default NS | 30 days abuse logs (V) | Cache on by default; prompt logging for abuse (V) |
| ZDR | Sales contact; per org (V) | `none` mode exists; per-model eligibility needs AWS/Anthropic (V) | Prior approval via sales (V) | Per-area actions; exception request (V) |
| Training on API data | No (V) | NS | No (V) | No without permission (V) |
| Human review | NS | Only where model requires it (V) | Partial | NS |
| Processing in India | No (us/global only) | No India profile on the two model cards (C) | Storage only | No guarantee stated |
| DPA | Incorporated (V) | NS | U | Incorporated (V) |
| Sub-processor list read | No | No | No (U) | No |
| Hard spend cap | Yes: own limit and workspace limit (V) | No: alert/action (V) | Yes: org or project cap (V) | Alerts V; cap NS |
| Scoped keys | Workspace-scoped (V) | IAM roles/tokens (V, other pages) | Project-level limits (V) | NS |
| Certifications | NS | U | U | NS |
| Small-model list price (in / out per MTok) | Haiku 5.5 $0.10 / $0.50 | See Anthropic prices; AWS rates U | gpt-6-luna $0.10 / $0.50; gpt-5-mini $0.25 / $2.00 | U |

## 7. PRIV-030 gate view (items 1-6 and 9)

| Route | Items verified | Items open |
|-------|----------------|------------|
| Anthropic API | 1, 2, 4 (answer: not India), 5, 9 | 3 (human review NS), 6 (list not read), ZDR eligibility |
| Bedrock | 4 (answer: not India for these models, C), 3 | 1 (model default), 2, 5, 6, 9 |
| OpenAI | 1, 2, 4 (answer: not India processing) | 3 (partial), 5, 6, 9 (pages 403) |
| Vertex Mumbai | 2, 5, 9 | 1 (partly), 3, 4 (residency page), 6 (list) |

## 8. Verdict for the founder (ORCHESTRATOR INPUT, not a decision)

For "masked text only, own/family documents, local-only, small spend cap", the Anthropic first-party API is the route with the most items readable on primary pages and the only one whose spend control is a documented hard limit on a scoped workspace. Reasons: 30-day deletion, no training, DPA incorporated, 48-hour breach notice, own spend limit plus workspace limit. Caveats: the author is an Anthropic model; no verified route processes in India (Anthropic offers only us/global; OpenAI India is storage only; Bedrock has no India profile on the two cards; Vertex gives no residency guarantee on the page read); so the residual in D-014 is that masked text leaves India. OpenAI is a viable cost comparator (similar prices, hard project cap) but its DPA, sub-processor and deletion pages were 403 to this tool. Bedrock adds AWS-side retention modes and zero operator access but no hard cap and an unconfirmed India route. Vertex was not priced.

Open before the first real-document run (TEST-192 needs terms recorded and founder sign-off):
1. Re-read PD-001 to PD-009 on the live pages and save dated screenshots.
2. Read the Anthropic sub-processor list (PD-007) in a browser; this tool saw only a title.
3. Decide whether the human-review gap (PD-004) is acceptable or ask Anthropic in writing.
4. Decide whether 30-day provider retention is acceptable, since RET-007 says to prefer zero; ZDR needs a sales conversation (PD-Q01).
5. Record the transfer outside India as accepted or not (PD-Q04, counsel).
6. Record the model and its ID chosen; use a dated ID where one exists (PD-014).
7. Confirm masking and one-document-per-call tests (TEST-193, 024) pass before any real call.

## 9. Steps to get a key with a hard spend cap and the available opt-outs

Anthropic first-party (steps taken from the workspaces and rate-limits pages; the exact key-creation click path was not on the pages read, so confirm it in the Console):
1. Sign up at the Claude Console (platform.claude.com) with a business/API account, not a consumer chat account, so Commercial Terms apply (PD-003).
2. Settings > Workspaces > Create workspace (for example "own-family-test"). Do not use the Default Workspace: limits cannot be set on it.
3. Settings > Billing > Spend limits > Set limit (or Adjust limit). Enter a low monthly figure; it cannot exceed the tier cap (Start: $500).
4. Settings > Workspaces > select the workspace > Spend limits; set a workspace cap and optional alert thresholds.
5. Create the API key inside that workspace so it is workspace-scoped (PD-013). Store it only in the E-OWN environment.
6. Optionally set workspace rate limits on the Rate limits page.
7. Test that the cap works: when it is reached, the page says requests return HTTP 400 beginning "You have reached your specified API usage limits".
8. Training: no switch found or needed; the terms say Anthropic may not train on Customer Content (PD-003). Retention: no self-serve setting seen; the only route to zero is a ZDR agreement via https://claude.com/contact-sales (PD-002). Region: set workspace `allowed_inference_geos` and `default_inference_geo` in the Console only to "us" or "global"; there is no India option.

If OpenAI is chosen instead: set an organization or project spend limit (hard cap, 429) in the dashboard Limits/spend limits settings (setup steps not read); ZDR needs sales approval.
If Bedrock is chosen: set data retention mode via the Bedrock control plane `PUT /data-retention` with mode `none` where the model allows it; budgets only alert or apply a deny policy.

## Sources (all accessed 2026-10-13)

- https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
- https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- https://www.anthropic.com/legal/commercial-terms
- https://www.anthropic.com/legal/data-processing-addendum
- https://trust.anthropic.com/subprocessors (title only)
- https://platform.claude.com/docs/en/about-claude/pricing
- https://platform.claude.com/docs/en/api/rate-limits
- https://platform.claude.com/docs/en/manage-claude/workspaces
- https://platform.claude.com/docs/en/manage-claude/data-residency
- https://platform.claude.com/docs/en/about-claude/model-deprecations
- https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock
- https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/abuse-detection.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-haiku-5-5.html
- https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5-5.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html
- https://aws.amazon.com/bedrock/pricing/ (Anthropic rates not shown in text read)
- https://developers.openai.com/api/docs/guides/your-data
- https://developers.openai.com/api/docs/guides/rate-limits
- https://developers.openai.com/api/docs/pricing
- https://openai.com/policies/data-processing-addendum/ , https://openai.com/enterprise-privacy/ , https://openai.com/policies/sub-processor-list/ , https://openai.com/api/pricing/ , help.openai.com article (all 403)
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/data-governance
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/locations
- https://cloud.google.com/terms/data-processing-addendum
- https://docs.cloud.google.com/billing/docs/how-to/budgets
- https://cloud.google.com/vertex-ai/generative-ai/pricing (no readable rates)
