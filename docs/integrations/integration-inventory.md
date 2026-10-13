# Integration Inventory (MVP)

- **Status:** Draft
- **Owner:** A08
- **Last updated:** 2026-10-13
- **Task:** T2-02

Labels: [VF] Verified fact, [WA] Working assumption, [HYP] Hypothesis, [OPEN] Open decision, [APP] Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015 only). PROPOSED: no integration exists, no vendor is selected, nothing has been tested or reviewed. Names of products are deliberately absent: choosing them is A05's ADR (D-016 is a [WA] baseline).

## 1. Purpose and scope

Lists every external system the MVP would touch, what data crosses each boundary, how each is isolated as its own trust boundary, and what happens when it fails. The MVP has **no customer-data integrations**: no bank, mutual-fund, PMS, AIF or account-aggregator connection, no mailbox or calendar (D-007, D-008, OOS-010, OOS-011, OOS-013, `bucket.md`). What remains is infrastructure and one AI processing provider. Provider diligence is tracked in [external-provider-risk.md](external-provider-risk.md). Boundary names TB1..TB6 come from [threat-model.md](../security/threat-model.md) s.6.

## 2. Assumptions

| ID | Assumption | Label |
|----|------------|-------|
| INT-A01 | The LLM provider, object store and database host are three independent vendors-or-services for risk purposes even if one cloud supplies several: each has its own credentials, its own failure mode and its own diligence record. | [WA] |
| INT-A02 | All outbound calls originate from the application/worker tier through a single egress path with an allowlist; the parser sandbox has no network (SEC-INV-011). | [WA] **[A05-ADR]** |
| INT-A03 | No inbound webhooks exist in the MVP (polling model, API-D04). If a scanner or auth provider requires webhooks, THR-010 controls (signature verification, replay protection) apply and this inventory is updated. | [WA] |
| INT-A04 | Customers' weekly summary is shown in-app; no email with financial content is sent in the MVP (D-007, MVP-D3, MVP-050). Transactional email for account events may still be needed (INT-011). | [WA] |

## 3. Inventory

"Data crossing" uses tiers from [data-classification.md](../security/data-classification.md). Status: **Proposed** means needed by the baseline design but not selected; **Deferred** means explicitly not in the MVP.

| ID | System | Purpose | Data crossing (tier) | Direction | Boundary | Authenticates with | If it fails | Status / decision owner |
|----|--------|---------|----------------------|-----------|----------|--------------------|-------------|-------------------------|
| INT-001 | LLM provider (thin provider-agnostic interface, D-016) | Extract the fixed field set with source page from masked document text | **Masked excerpts of one document per call** (C3 content, identifiers masked or dropped per DATA-040..042); schema-constrained JSON back (C3). Never: Aadhaar, full PAN, KYC, other tenants' text, tools | Egress request/response | TB5 | Server-held API credential from the secret store (C4, DATA-031); least-privilege key; separate key per environment | Retry with backoff, then document `extraction_failed` and manual entry; kill switch to stop calls (SEC-REQ-025) | Proposed. **Provider, region, retention terms OPEN.** A05 ADR + A10 + A14 gate |
| INT-002 | Object store | Hold original PDFs, exports | Original files (C3 minimum; may contain identifiers present in the uploaded file) | App <-> store | TB4 | Service identity with prefix-scoped permissions; no public access; short-lived presigned links only (SEC-REQ-003) | Uploads and downloads fail with ERR-016; no data loss; temp keys swept | Proposed. A05 |
| INT-003 | Managed database and compute host | Run API, worker, PostgreSQL baseline | All tenant data (C3) at rest and in memory | Internal | TB2/TB4 | Role-based DB credentials (`app_rw`, `migrator`, `purge_worker`), TLS | Service unavailable; recover from backup | Proposed (D-016 [WA]). A05 |
| INT-004 | Malware/file scanner | Scan uploads before parsing | File bytes (C3) | App -> scanner (hosted) or local (self-run) | TB3 if self-run; TB5 if hosted | Per vendor / local process | Upload stays `scanning`; fail closed (never parse unscanned) | Proposed. **Hosted vs self-run OPEN** (threat-model OQ-12). If hosted, it is a third party receiving client documents and needs the same diligence as INT-001 |
| INT-005 | Identity / authentication component (hosted or in-app) | Login, MFA, sessions | Credentials, MFA secrets, sessions (C4, DATA-031); user email (C2) | Internal or external | TB2 or TB5 | n/a | Users cannot sign in; no data exposure | Proposed. **Build vs hosted OPEN** (A05/A15). Domain tables hold only `user.id` and profile |
| INT-006 | Secret store / key management | Hold API keys, DB credentials, encryption keys | Secrets (C4) | App -> store | TB6/TB4 | Workload identity | App cannot start or decrypt; fail closed | Proposed. A05/A15 |
| INT-007 | Logging, metrics and error tracking | Operations | C2 maximum, no content (DATA-029, SEC-REQ-014) | App -> sink | TB5 if hosted | API key | Lose observability; app unaffected | Proposed. **Vendor and region OPEN**; hosted sinks need diligence (logs can leak content if misconfigured) |
| INT-008 | Backup storage | Encrypted backups, 35-day retention | Highest tier of source (DATA-030) | DB/object store -> backup | TB4 | Separate credential from production (SEC-REQ-016) | Restore impossible; alert | Proposed. A05/A18 |
| INT-009 | Edge: DNS, TLS, CDN/WAF | Serve the web app | Request metadata; **no workspace content may be cached** (API-016) | Inbound | TB1/TB2 | n/a | Site unreachable | Proposed. Caching of authenticated routes must be off |
| INT-010 | Source control and CI/CD | Build and release | Code, test fixtures (synthetic only), secrets scanner results | Build time | TB6 | Short-lived tokens | Release blocked | Proposed (D-003 open). Not on the data path; fixtures are synthetic (SEC-REQ-029) |
| INT-011 | Transactional email (account events only) | Invitations, verification, MFA enrolment notices, grant notifications to owners | Recipient address (C2), event text with **no document content or amounts** | Outbound | TB5 | API key | Invites delayed; no data loss | Proposed, **OPEN**: needed by A15 flows even though the weekly summary is not emailed (INT-A04). Conflict note in s.8 |
| INT-012 | Customer-side tools (CA's own email, Excel) | Source of PDFs and consumer of exports | Exports leave our control (RET-012) | Manual upload / download | TB1 | User session | n/a | Not an integration; documented for completeness |

### Explicitly not integrated (MVP)

| ID | Item | Why not | Reopen |
|----|------|---------|--------|
| INT-X01 | Bank, MF, PMS, AIF, account aggregator | OOS-010; trust and legal surface | Per `bucket.md`: pilots show upload is the blocker; security and legal review |
| INT-X02 | Email inbox forwarding or OAuth | D-007 approved deferral; THR-020 | MVP success criteria met plus spoofing design |
| INT-X03 | Calendar | OOS-013 | After forwarding design |
| INT-X04 | Payment or subscription billing provider | OOS-027 (manual invoicing) | Pricing validated |
| INT-X05 | Product analytics SaaS | Usage measured from metadata in own database (MVP-S1); avoids sending usage about families to a third party | If founder chooses; needs content-free events only |
| INT-X06 | Search or vector service | OOS-020; DATA-025 | AI security design done |
| INT-X07 | Outbound webhooks or public API | No partner use case | Separate threat review |

## 4. Trust-boundary rules (apply to each INT row independently)

| ID | Rule | Satisfies |
|----|------|-----------|
| INT-R01 | Each external system has its own credential, scoped to the minimum actions, stored in the secret store, rotated on a documented schedule; no credential is shared between systems or environments. | SEC-REQ-013, THR-010 |
| INT-R02 | Responses from any external system are untrusted input: validate against a schema, cap sizes, never execute or render. For INT-001, output is data only. | SEC-INV-005, SEC-REQ-008 |
| INT-R03 | A failing integration degrades one function and never blocks reading, correcting or deleting existing data. | THR-014 fallback |
| INT-R04 | No external call occurs inside a database transaction (DB-030); calls are idempotent steps in jobs with bounded retries and timeouts. | DB-030 |
| INT-R05 | Each boundary has a kill switch (disable LLM calls, disable scanner-dependent parse) and an owner. | SEC-REQ-025 |
| INT-R06 | No real data to any provider whose PRIV-030 items 1-6 and 9 are not recorded as verified ([external-provider-risk.md](external-provider-risk.md)). Synthetic data may flow to any provider under its terms; D-014 own/family data is allowed before the gates only with the hygiene steps in the decision log (provider retention terms recorded, delete-everything step). | PRIV-D02, D-014 |
| INT-R07 | Data minimisation at the boundary: INT-001 receives masked excerpts of one document; INT-007 receives ids and codes only; INT-011 receives no document content. Enforced by tests that capture the outbound payload (DATA-R02). | DATA-042, SEC-REQ-014 |
| INT-R08 | Region of each system is recorded; transfers outside India are an open legal question and a recorded decision, not an accident (PRIV-040). | LEGAL-Q-004 |
| INT-R09 | Provider-specific features (proprietary tool calling, hosted memory, fine-tuning on our data, provider-side file storage) are not used; the interface is plain request/response so providers are replaceable. | D-016 provider-agnostic interface, PRIV-D04 |

## 5. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| INT-D01 | Treat the LLM provider and the object store as separate, independent trust boundaries with separate diligence records. | [WA] | Different data, different failure modes, different legal terms. |
| INT-D02 | No customer-data integrations in the MVP. | [APP] D-007 for email, D-008 for narrowed scope; the full list follows out-of-scope.md | Smallest trust surface for a solo founder. |
| INT-D03 | Prefer one cloud for INT-002/003/006/008 only if the accounts and credentials remain separate. | [OPEN] A05 | Cost and operational load vs concentration risk (THR-012). |
| INT-D04 | Hosted scanner and hosted logging are treated as subprocessors. | [WA] | They see or can see content. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| INT-R10 | Inventory matches reality: every outbound network destination in the deployed config appears in s.3. | Egress allowlist diff against this document, dated |
| INT-R11 | Outbound payload tests. | Seeded PAN/Aadhaar/account canaries never appear in captured INT-001 requests (DATA-R02) |
| INT-R12 | Sandbox egress denial. | Parser worker cannot reach any INT system (SEC-INV-011) |
| INT-R13 | Provider diligence register exists before real third-party data flows. | Register entries per [external-provider-risk.md](external-provider-risk.md) with evidence and date |
| INT-R14 | Kill switches work. | Disabling INT-001 moves new documents to manual entry; no error pages |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| INT-K01 | Provider terms differ from assumptions or change. | Register, quarterly re-check, change notices; PRIV-K02 |
| INT-K02 | A hosted logging or error-tracking tool captures content. | Log redaction, allowlisted fields, canary scan; choose self-hosted or content-free config |
| INT-K03 | Concentration: one cloud account compromise reaches data and backups. | Separate backup credentials/account (SEC-REQ-016), hardware key on console (SEC-REQ-031) |
| INT-K04 | Cost spike from LLM misuse. | Quotas and spend alerts (SEC-REQ-026) |
| INT-K05 | Auth provider choice drives data location and cost. | A05/A15 ADR before schema freeze |

## 8. Dependencies, conflicts, cross-references

[external-provider-risk.md](external-provider-risk.md), [database-design.md](../data/database-design.md), [data-lifecycle.md](../data/data-lifecycle.md), [api-design-standards.md](../api/api-design-standards.md), [threat-model.md](../security/threat-model.md), [privacy-and-retention.md](../security/privacy-and-retention.md), [data-classification.md](../security/data-classification.md), [out-of-scope.md](../product/out-of-scope.md), `bucket.md`. Depends on A05 (vendors, region, egress), A10 (provider interface and prompts), A15 (identity component and account emails), A14 (diligence verification).

Conflict note: the threat model (A11) still describes a weekly summary email and an optional inbound email handler; D-007 and mvp-scope MVP-050/MVP-D3 make the MVP upload-only and in-app. This inventory follows the approved decisions and keeps INT-011 for account events only.

## 9. Open questions

OQ-I1 LLM provider, model and region. OQ-I2 Hosted or self-run scanner. OQ-I3 Hosted or in-app identity. OQ-I4 Vendor for logs and error tracking, or self-run. OQ-I5 Is transactional email acceptable for invitations if the customer insists on no email at all? OQ-I6 Single cloud vs split accounts (INT-D03).

## 10. Verification method

Egress allowlist and outbound payload capture tests; configuration inspection per row; dated diligence records. None exist yet.
