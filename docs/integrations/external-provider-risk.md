# External Provider Risk Register

- **Status:** Draft
- **Owner:** A08
- **Last updated:** 2026-10-13
- **Task:** T2-02

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis, [OPEN] Open decision, [APP] Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015 only). PROPOSED. **No provider has been selected, and A08 has read no provider's terms.** Every provider fact below is therefore **OPEN / unverified** unless a source in this repository is cited, and even then it is recorded as secondary. Nothing here is legal advice or a compliance claim.

## 1. Purpose and scope

Records, for each external provider in [integration-inventory.md](integration-inventory.md), the diligence questions from A14's PRIV-030 checklist ([privacy-and-retention.md](../security/privacy-and-retention.md) s.6) as verification items to be filled with evidence, plus provider-specific risks, controls and exit considerations. The register is the place the founder records verified answers; until they are recorded, the corresponding gate stays closed. It does not create the evidence register A14 says the founder will create; it provides the item list and states what blocks what.

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| EPR-A01 | An external LLM provider will be used (D-016, D-005 hypothesis). A customer-run or local model option is a deferred alternative (OOS-026, MVP-X3). | [WA] |
| EPR-A02 | A provider's marketing and documentation can change; only the account-level terms and settings in force on the date checked count (DATA-045). | [WA] |
| EPR-A03 | Synthetic data may flow to any provider (PRIV-R08). D-014 own/family documents may flow before the gates only with the hygiene steps in the decision log, including recording the provider's retention terms. Third-party client documents stay gated (D-010). | [APP] D-014 for own/family scope |
| EPR-A04 | Secondary statement in this repository: [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md) s.6 reports that one provider's page states API inputs/outputs are auto-deleted within 30 days with exceptions and does not state training use on that page. That document labels it a Verified fact for the page text only; A08 has not re-read the page and treats it only as a pointer to what to verify, not as a fact about whichever provider is chosen. | Secondary, unverified by A08 |

## 3. INT-001 LLM provider: PRIV-030 verification items

Gate (from A14 and security-principles G-09): **no real third-party C3 data to the provider until items 1-6 and 9 are recorded as Verified with evidence.** Each row: Status starts OPEN. "Evidence" = document name, section, URL or screenshot, date, who checked (to be filled by the founder). "Design hook" = what our design does regardless of the answer.

| # | PRIV-030 question | Status | Blocks real data | Design hook |
|---|-------------------|--------|:----------------:|-------------|
| 1 | Is input/output retained, for how long, is it configurable or disable-able for our account tier? | OPEN | Yes | RET-006/007: we store no prompts or completions; provider retention target is zero/shortest; if it exceeds target the provider is not used with real data. `ai_run.provider_request_id` kept for deletion requests |
| 2 | Is customer data used for training or product improvement; is opt-out the default? | OPEN | Yes | PRIV-D04: no training on customer data; must be verified off in account settings, not assumed |
| 3 | Is data reviewed by humans (abuse monitoring) and under what conditions? | OPEN | Yes | Masking before the call reduces exposure but does not remove the question |
| 4 | Where is data processed and stored; can the region be pinned; does anything leave India? | OPEN | Yes | PRIV-040 / LEGAL-Q-004; design assumes a recorded region per provider (INT-R08) |
| 5 | Is a DPA offered; does it cover Indian law and our processor role; liability and indemnity? | OPEN | Yes | LEGAL-Q-013; counsel reviews |
| 6 | Provider's own sub-processors, change notice, objection right? | OPEN | Yes | Subscribe to change notices; quarterly re-check |
| 7 | Security attestations, pen-test summaries, encryption at rest/in transit, key control? | OPEN | No (before paid use) | Mark "unverified" if not seen |
| 8 | Breach notification commitments and timelines compatible with our obligations? | OPEN | Before pilot (LEGAL-Q-007) | Incident runbook (SEC-REQ-025) |
| 9 | Deletion: API/process, timeline, backup expiry, certificate of deletion? | OPEN | Yes | LC-008, LC-V06: provider-side status recorded as requested / not applicable / unverified; never "deleted" without provider confirmation |
| 10 | Provider staff access controls; government/legal-request handling and notification? | OPEN | No | Counsel question |
| 11 | Export/portability on exit; lock-in? | OPEN | No | Provider-agnostic interface (D-016, INT-R09) |
| 12 | SLA, availability, fallback if unavailable? | OPEN | No | Manual-entry fallback (DATA-047, ERR-D02) |
| 13 | Acceptable-use terms for financial data; end-user disclosure duties? | OPEN | Before pilot | Pilot consent text names the AI provider category (PRIV-010 s.5) |
| 14 | Change control: model/terms changes with notice? | OPEN | No | `ai_run` records model id and prompt version; re-run golden set on model change (A10) |

## 4. Other providers: verification items

Same PRIV-030 questions apply where the provider can see content or holds data. Only the questions that matter are listed; all OPEN.

| Provider (INT id) | Sees content? | Relevant items | Specific questions (OPEN) |
|-------------------|:-------------:|----------------|---------------------------|
| Object store (INT-002) | Yes (originals, encrypted at rest) | 4, 5, 6, 7, 8, 9, 10, 11, 12 | Region pinning; versioning and replication defaults; deletion semantics including versions and delete markers (LC-V02); lifecycle expiry; who can read with provider-managed keys; backup copies |
| Database host (INT-003) | Yes | 4, 5, 6, 7, 8, 9, 12 | Region; backup retention maximum 35 days configurable? point-in-time recovery window; staff access; snapshot deletion behaviour |
| Backup storage (INT-008) | Yes | 4, 5, 9, 12 | Separate account/credentials possible; immutability; expiry enforcement |
| Hosted scanner (INT-004) | Yes (file bytes) | 1-6, 9 (like INT-001) | Does it retain files; does it share samples with threat-intelligence feeds; region; or choose self-run to avoid a new subprocessor |
| Identity provider, if hosted (INT-005) | Credentials, emails | 4, 5, 6, 7, 8, 9, 11 | Where credentials and MFA secrets live; export of password hashes on exit; breach history |
| Logging / error tracking, if hosted (INT-007) | Should not | 4, 5, 6, 9 | Can scrubbing be enforced server-side; retention; region (CERT-In log location question, LEGAL-Q-006) |
| Transactional email (INT-011) | Recipient addresses, event text | 4, 5, 6, 8 | Retention of message bodies; link tracking off; deliverability and SPF/DKIM/DMARC |
| Secret store / KMS (INT-006) | Secrets | 7, 9, 12 | Key deletion and recovery rules; separation of duties |

## 5. Risk register

| ID | Risk | Provider | Threat ref | Likelihood/impact (judgement) | Controls in our design | Residual / owner |
|----|------|----------|------------|-------------------------------|------------------------|------------------|
| EPR-K01 | Provider retains inputs longer than assumed or uses them for training | INT-001 | THR-014 | Unknown until verified | Gate on items 1, 2, 9; masking; no tools; minimal excerpts; no content stored by us; kill switch | RISK-006 (Medium target). Founder, A14 |
| EPR-K02 | Processing outside India conflicts with customer or legal expectations | INT-001, 003, 007 | PRIV-K05 | Unknown | Record region; counsel Q-004; fallback to manual or region-pinned provider | Open; counsel |
| EPR-K03 | Masking fails, so identifiers reach the provider | INT-001 | THR-014, DATA-K02 | Medium | Detect/quarantine on doubt; payload-capture canary tests (DATA-R02); no pass-through on failure (DATA-047) | A10, A11 |
| EPR-K04 | Provider outage or rate limits halt the weekly workflow | INT-001 | THR-019 | Medium | Manual entry path; retries; document queue; second provider is an option behind the same interface | Residual: delay, not data loss |
| EPR-K05 | Provider changes models silently, reducing accuracy | INT-001 | THR-017 | Medium | Pin model id where possible; record on `ai_run`; golden-set regression on change | A10 |
| EPR-K06 | Provider breach exposes masked excerpts | INT-001 | THR-014 | Low-Medium (judgement) | Minimisation; no full identifiers sent; contractual breach duty | Residual accepted only by founder (ESC-002) |
| EPR-K07 | Subprocessor chain expands without notice | all | PRIV-K02 | Medium | Change notices; quarterly review; register dated | Founder |
| EPR-K08 | Object-store versioning/replication keeps deleted files | INT-002 | THR-013 | Medium | Config in A05 ADR; verification lists versions (LC-V02) | A05, A08 |
| EPR-K09 | Single cloud account holds production and backups | INT-002/003/008 | THR-012 | Medium | Separate credentials/account; immutability; hardware key | A05, founder |
| EPR-K10 | Hosted logging/analytics receives content by accident | INT-007 | THR-011 | Medium | Allowlisted log fields; canary scan; content-free events | A05, A15 |
| EPR-K11 | Vendor lock-in | all | | Low-Medium | Provider-agnostic LLM interface; plain SQL and object API; exports of our own data | A05 |
| EPR-K12 | Provider terms forbid or require disclosure for financial-data use | INT-001 | PRIV-030 #13 | Unknown | Read acceptable-use terms before selection | Founder, counsel |

## 6. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| EPR-D01 | All provider facts start as OPEN; "not found" is recorded as unverified and blocks real-data use. | [WA] | DATA-045, PRIV-030, MasterAgent s.6: verify actual terms. |
| EPR-D02 | Require the provider interface to support plain text-in, schema-out requests only. | [WA] | Keeps replacement cheap and rules out provider-side memory/file storage (INT-R09). |
| EPR-D03 | Choose a provider after reading terms of at least two candidates for items 1-6 and 9. | [OPEN] | Avoids picking on price alone; founder time cost is small relative to the risk. A05/A10 to name candidates. |
| EPR-D04 | Prefer configuration that disables retention and training where the tier allows it, and record the setting date. | [WA] | SEC-REQ-018. |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Needed before |
|----|-------------|----------------------|---------------|
| EPR-R01 | Items 1-6 and 9 for INT-001 recorded Verified with evidence, date, checker. | Register entry per item | Any third-party real document (D-010 gate; G-09) |
| EPR-R02 | Items for INT-002/003/008 recorded. | Register entries; region recorded | Pilot with real data |
| EPR-R03 | Re-check cadence. | Dated re-check at least quarterly and on any notice (PRIV-K02) | Ongoing after first real data |
| EPR-R04 | Kill switch and fallback exercised. | Drill record: LLM disabled, documents flow to manual entry | Pilot |
| EPR-R05 | D-014 own/family hygiene. | Provider retention terms for the account actually used are written down with date before the first own-family document | Before first own/family real document |

## 8. Dependencies and cross-references

[integration-inventory.md](integration-inventory.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [data-classification.md](../security/data-classification.md), [threat-model.md](../security/threat-model.md), [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md), [data-lifecycle.md](../data/data-lifecycle.md), [database-design.md](../data/database-design.md), [decision-log.md](../engineering/decision-log.md). Depends on A05 (candidate selection and ADR), A10 (provider interface and masking), A14 (checklist ownership, counsel questions).

## 9. Open questions

OQ-P1 Which provider candidates and regions? OQ-P2 Do provider terms differ by account tier and can a small customer obtain the retention/training settings we need? OQ-P3 Does a deletion API exist keyed by request id? OQ-P4 Is a region-pinned or self-hosted model acceptable on cost and accuracy (MVP-X3 fallback)? OQ-P5 Who records evidence: founder (per PRIV-030) with A14 review.

## 10. Verification method

For each item: read the current account-level terms and settings, record evidence and date, and re-check on notice and at least quarterly. Counsel reviews the DPA and cross-border position (LEGAL-Q-004, -005, -007, -013). No item has been verified.
