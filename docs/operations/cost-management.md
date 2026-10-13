# Cost Management

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. All amounts are ESTIMATES. List prices come from the web searches of 2026-10-13 noted in section 3; those results were secondary sources (price trackers and blogs), not vendor pages, and must be re-checked on the vendor's own pricing page before relying on them. No vendor is chosen (A05 decides); no account exists.

## 1. Purpose and scope

Estimate the operating cost of the baseline (D-016) for three stages, set a monthly budget guardrail suited to a self-funded student founder (FOUNDER_CONTEXT: self-funded, student), and define alerts and levers that keep spend and cost abuse (THR-019, SEC-REQ-026) under control. Not in scope: pricing the product, tax treatment of the costs, founder salary or legal fees.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| COST-A01 | Stage S0 = founder and family real-document runs (D-014), local or one small hosted tenant; S1 = pilot with up to 3 families (T1 scope limit in security-principles 7.2); S2 = a handful of CA firms, out of scope for numbers. | WA |
| COST-A02 | Volume S0: 20 to 100 documents per month. S1: 100 to 400 documents per month. Each document 5 to 15 pages. | HYP (no interviews yet) |
| COST-A03 | Text volume 500 to 1,500 tokens per page after parsing and masking, so 2,500 to 22,500 input tokens per document; output about 1,000 tokens. | HYP (to measure with synthetic documents) |
| COST-A04 | Exchange rate for conversion: ₹90 per US dollar for planning; the real rate, card fees and GST on foreign-currency invoices are not computed. | WA, unverified |
| COST-A05 | One extraction call per document plus up to one retry; summaries are built from validated records without an LLM (A10 AI-D04; the earlier option of one small summary call per tenant per week is removed, amended 2026-10-13, phase-2 conflict 11). | WA (SEC-DEC-003) |

## 3. Estimate method

Cost per month = hosting fixed costs + storage and transfer + LLM calls (documents x tokens x list price x retry factor) + tooling + one-time items. Ranges use a low case (small documents, cheaper model class, no retry) and a high case (large documents, mid-class model, retry on 30% of calls). Re-run the method with measured token counts from the first synthetic test (OPS-170).

Verified list-price inputs (secondary sources, 2026-10-13):

| Item | Value reported | Source | Label |
|------|---------------|--------|-------|
| Claude Haiku 4.5 API | $1 input / $5 output per million tokens | https://developer.puter.com/tutorials/claude-api-pricing , https://www.cloudzero.com/blog/claude (search summaries) | Reported, unverified against vendor page |
| Claude Sonnet 4.6 API | $3 input / $15 output per million tokens | same | Reported |
| Newer models | Sources disagree on lineup and on introductory pricing; prices may differ by now | search summaries | Open; recheck |
| Prompt caching, batch discount | Cached input about 10% of base; batch about 50% off | search summaries | Reported |
| Managed PostgreSQL, smallest class, Mumbai on-demand | About $15 per month for a db.t4g.micro-class instance (1 GiB RAM, 2 vCPU), instance only; storage, backups and transfer extra | https://www.bytebase.com/dbcost/rds/instance/db.t4g.micro/ (third-party tracker, July 2026) | Reported, unverified; vendor not chosen |

Unverified inputs (not searched): app hosting and worker container, object storage, email sending, monitoring, domain, password manager and hardware keys. Marked HYP below.

Worked LLM arithmetic (illustrative, from the inputs above): a mid-size document at 10,000 input and 1,000 output tokens costs about $0.015 on the cheaper listed price ($1/$5) and about $0.045 on the mid-class price ($3/$15); doubling for retries gives about $0.03 to $0.09. At 400 documents a month that is about $12 to $36, or about ₹1,100 to ₹3,300.

## 4. Baseline estimate

| Line | S0 own/family (monthly) | S1 pilot, up to 3 families (monthly) | Basis | Label |
|------|------------------------|-------------------------------------|-------|-------|
| LLM calls | $0.2 to $9 (₹20 to ₹800) | $4 to $40 (₹350 to ₹3,600) | Section 3 arithmetic: 20-100 and 100-400 documents | Estimate |
| Managed PostgreSQL | $0 if local-only; about $15 to $20 hosted incl. small storage | $15 to $35 (backup storage included) | Reported Mumbai micro-class price plus a margin | Estimate |
| App and worker hosting (one web service, one worker) | $0 to $10 | $5 to $30 | Entry-tier container or app platform | HYP |
| Object storage plus backup copy | $0 to $1 | $1 to $5 | Hundreds of MB to a few GB, versioned | HYP |
| Monitoring, uptime check, error tracking | $0 | $0 to $15 | Free tiers likely; may rise with retention (180-day security logs question, D-013) | HYP |
| Email sending (verification, summaries) | $0 | $0 to $5 | Free tier likely | HYP |
| Domain and TLS | about ₹80 to ₹130 amortised (domain only) | same | HYP | HYP |
| Secret/password manager | $0 to $4 | $0 to $4 | HYP | HYP |
| **Monthly total** | **about $1 to $45 (₹100 to ₹4,000)** | **about $25 to $135 (₹2,300 to ₹12,000)** | Sum of ranges; low case assumes local-only S0 and free tiers | Estimate |
| One-time | Two hardware security keys (about ₹6,000 to ₹10,000 total, HYP), counsel and pen-test excluded | same | SEC-REQ-004, 031 | HYP |

The widest uncertainty is the hosting choice and the LLM model class. A18 does not choose either.

## 5. Budget guardrail (proposal for the founder to approve)

| ID | Guardrail | S0 | S1 | Label |
|----|-----------|----|----|-------|
| COST-G01 | Soft monthly total cap (alert to digest) | ₹1,500 | ₹4,000 | Proposal |
| COST-G02 | Hard monthly total cap (PAGE-OPS, then kill switch or pause) | ₹3,000 | ₹8,000 | Proposal |
| COST-G03 | LLM sub-cap, soft / hard, enforced by the provider's own spend limit where available and by app quotas | ₹300 / ₹800 | ₹1,500 / ₹3,000 | Proposal |
| COST-G04 | Per-tenant and global quotas: documents per day, pages per document, retries per document | Set from measured sizes | Same | SEC-REQ-026 |
| COST-G05 | No commitments: no reserved instances, annual prepay or savings plans before the second pilot month | Yes | Yes | Proposal |
| COST-G06 | Stage rule: ENV-STAGING is destroyed when not in use and kept below ₹500 a month | Yes | Yes | Proposal (ties to ENV-D01) |

Rationale: the guardrail should be small enough not to hurt a student's budget (a few thousand rupees a month) and large enough to run a meaningful pilot. The numbers are anchored to the S0 and S1 estimates, with the hard cap about double the soft cap, and are not a benchmark.

## 6. Cost controls and abuse protection

| ID | Control | SEC reference |
|----|---------|---------------|
| OPS-160 | Provider-level spend limits on LLM and hosting accounts, with a distinct API key per environment. | SEC-REQ-026 |
| OPS-161 | App quotas per tenant and globally (uploads per day, pages per upload, decompressed size, retries) and rate limits. | SEC-REQ-005, 006, 026 |
| OPS-162 | Daily spend metric and alert (observability OPS-085, OPS-093). | THR-019 |
| OPS-163 | KS-02 (disable LLM calls) pulled automatically or manually at the hard cap. | incident-runbooks KS-02 |
| OPS-164 | Billing alerts and a monthly 15-minute cost review recorded in the SLO review. | SLO-012 |
| OPS-165 | Idle resources are shut down or destroyed (staging, restore targets, test databases). | COST-G06 |
| OPS-166 | A new service or paid tool requires an inventory entry with price and an exit plan (lock-in, D-016 portability). | MasterAgent s7 vendor lock-in |
| OPS-170 | First synthetic test measures real tokens per page and per document; the table in section 4 is recalculated. | Estimate method |
| OPS-171 | Model-class choice is a cost lever: use the cheapest class that meets the extraction accuracy target (MVP-S2) as measured by A10/A16. | A10 decision |
| OPS-172 | Cost per processed document and per active tenant is a tracked metric (counts from telemetry, spend from billing); informs pricing (OD for the pricing model). | FOUNDER_CONTEXT |

## 7. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| COST-D01 | Hard caps with automatic degradation (LLM off) beat surprise bills. | WA | A student cannot absorb an abuse event. |
| COST-D02 | Prefer free tiers and pay-as-you-go for the first pilot month; no reserved capacity. | WA | Demand is unproven. |
| COST-D03 | Treat security tooling cost (hardware keys, backup copy, retention) as non-negotiable and trim elsewhere. | WA | Gates G-02, G-07. |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-160..165 | Cost controls active | Spend alert fires in a staged test; quota exceed returns controlled error; LLM-off switch verified | T1 (SEC-REQ-026) |
| OPS-170 | Estimate recomputed from measurements | Section 4 updated with measured tokens | Before pilot budget is approved |
| COST-G01..G06 | Guardrail approved by the founder | Founder decision recorded in the decision log | Before first hosted resource |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| COST-K01 | Estimates far off because token counts and volumes are guesses | OPS-170 measurement; ranges, not points |
| COST-K02 | Provider price or model changes | Re-check quarterly with provider diligence (PRIV-K02) |
| COST-K03 | Abuse or bug triggers runaway LLM spend | OPS-160 to OPS-163 |
| COST-K04 | Hidden costs: foreign-currency fees, GST, log retention growth, backup storage | Include in monthly review; unverified here |
| COST-K05 | Security tooling is dropped to save money | COST-D03 |

## 10. Dependencies and cross-references

[environment-strategy.md](environment-strategy.md), [observability.md](observability.md), [service-level-objectives.md](service-level-objectives.md) SLO-012, [backup-and-restore.md](backup-and-restore.md), [incident-runbooks.md](incident-runbooks.md); [security-principles.md](../security/security-principles.md) SEC-REQ-026; [threat-model.md](../security/threat-model.md) THR-019; A05 hosting ADR, A10 model selection.

## 11. Open questions

- OQ-COST-1 Which hosting and model class (A05, A10), which drives the largest cost range?
- OQ-COST-2 Does the founder approve the proposed caps, or want a lower limit?
- OQ-COST-3 Do any startup credit programmes for students apply (not researched)?
- OQ-COST-4 What is the actual tax and fee treatment of foreign-currency invoices (finance/counsel)?

## 12. Verification method

Re-run the estimate with measured data; compare billing to estimate monthly; staged alert and quota tests; reconfirm list prices from vendor pricing pages and record date. No bills exist yet.

Sources (search summaries, 2026-10-13): https://developer.puter.com/tutorials/claude-api-pricing ; https://www.cloudzero.com/blog/claude ; https://www.bytebase.com/dbcost/rds/instance/db.t4g.micro/
