# Security Principles, Invariants and Pilot Bar

- **Status:** Draft
- **Owner:** A11 (Principal Security Architect)
- **Last updated:** 2026-10-13

Labels used: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. Approved decisions are recorded in the decision log (for example D-002, D-007, D-014, D-018, D-019, D-020, D-021, D-022); D-001, the company name, is open. Every control here is **PROPOSED**. Nothing is implemented, tested or reviewed (verified fact: repository has no code, see [repository-assessment](../engineering/repository-assessment.md)).

## 1. Purpose and scope

This document defines the security principles, the non-negotiable invariants (SEC-INV), the verifiable security requirements (SEC-REQ), and the minimum security bar for first use with real documents. It is scoped to the MVP hypothesis (D-005, Hypothesis): a small multi-tenant pipeline that takes uploaded or forwarded statements and capital-call notices, extracts fields with an LLM, and delivers one consolidated sheet plus a weekly "due / changed" summary by dashboard and downloadable page. Later-phase items are marked "Later".

*Amended 2026-10-13 (phase-2 conflict 1): the MVP is upload-only with no product email (D-007, D-022, MVP-050). Email-related requirements below (SEC-REQ-010 email part, SEC-REQ-021, AUTHZ-058) are kept as deferred controls and are not MVP gates.*

Related: [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md), [data-classification.md](data-classification.md) and [privacy-and-retention.md](privacy-and-retention.md) (owned by A14, may not exist yet), [decision-log](../engineering/decision-log.md), `My instructions/MasterAgent.txt` sections 3, 5.D, 6.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| ASM-001 | Initial customers are small/mid-size Indian family offices and the CAs/wealth managers serving them (D-004). | Hypothesis (zero interviews so far) |
| ASM-002 | MVP is read-only: no bank integrations, no stored banking credentials, no custody, no execution (D-005). | Hypothesis |
| ASM-003 | An LLM from an external provider is used for extraction only. The summary and sheet are built by code from confirmed records and are LLM-free (A10 AI-009, SEC-DEC-003). Provider and region are not chosen. *Amended 2026-10-13 (phase-2 conflict 11).* | Working assumption |
| ASM-004 | One founder is simultaneously developer, operator, support and sole admin. Time is limited (student, placements, GATE). | Verified fact (FOUNDER_CONTEXT.md) |
| ASM-005 | A "tenant" is one family workspace; there is no organisation entity in the MVP (SEC-DEC-005). A CA or wealth manager is one identity with memberships in many workspaces (D-018, model M1); every request is pinned to one workspace and there is no cross-workspace view, search or export, so tenant isolation must hold even for a user legitimately in several tenants. *Amended 2026-10-13 (phase-2 conflicts 3, 4).* | Working assumption |
| ASM-006 | Documents contain account numbers, PAN, holdings, capital-call amounts and beneficiary bank details. Treat them as highly sensitive. Formal classes belong to A14. | Working assumption |
| ASM-007 | Bank PDFs are often password-protected, so users may need to supply a PDF password. That is a credential-like input. | Working assumption (to validate in interviews) |
| ASM-008 | Indian regulatory obligations (DPDP Act, CERT-In, RBI, SEBI) apply in ways not yet reviewed. This document gives no legal conclusion. | Open decision (qualified legal review needed) |

## 3. Framework references (guidance only, no compliance claim)

Versions checked by web search on 2026-10-13. The search tool returned summaries of secondary and some primary sources; I did not read each primary page in full. Re-check before citing externally.

| Framework | Version referenced | Basis |
|-----------|-------------------|-------|
| OWASP ASVS | 5.0.0 (released May 2025; search results indicate it is the latest stable, 5.0.1 patch planned) | Search result citing the OWASP/ASVS GitHub repository |
| OWASP Top 10 | 2025 | Official owasp.org/Top10/2025 appeared in search results; Broken Access Control listed first |
| OWASP API Security Top 10 | 2023 | Several secondary sources; BOLA is API1:2023 |
| OWASP Top 10 for LLM Applications | 2025 | Multiple secondary sources; Prompt Injection LLM01 |
| NIST Cybersecurity Framework | 2.0 (Feb 2024, six functions including Govern) | NIST CSWP 29 listed in search results |

[Company] does **not** claim compliance with, or certification against, any of these. They are used to prompt threat coverage and test design only. Suggested ASVS target for the pilot is a self-assessed Level 1 subset on authentication, session, access control, file handling, and logging chapters (Open decision OQ-03).

## 4. Principles

1. **Read-only by construction.** The MVP has no code path that moves money, signs, files, trades, or changes permissions on behalf of anyone. Absence of the capability is the strongest control.
2. **Documents are data, never instructions.** Everything inside an uploaded file or email is attacker-controllable.
3. **The model advises; code decides.** The LLM never decides who may see what, never holds credentials, and has no tools in the MVP.
4. **Humans approve consequences.** Any output a person might act on (a due amount, a changed bank detail) is traceable to a source page and labelled as unverified until a person confirms.
5. **Tenant first.** Every record, job, cache, file and log line is attributable to a tenant and enforced at the data layer, not just in the UI.
6. **Collect less, keep less, log less.** Smaller data means smaller breach.
7. **Assume the operator is a risk too.** The sole founder's laptop and admin account are among the highest-value targets, and operator access to customer data is controlled and logged.
8. **Verifiable or it does not count.** A requirement without a test or inspection method is a wish.
9. **Be honest about maturity.** Controls are described as proposed until a dated test result exists.

## 5. Security invariants (SEC-INV)

An invariant is a property that must hold in every state. Violating one is a release-blocking defect (see section 7).

| ID | Invariant | How it is verified |
|----|-----------|--------------------|
| SEC-INV-001 | Every request, background job and export is authorised on the server against the authenticated principal, the tenant and the specific resource. Default is deny. | Automated authorisation matrix test (every route x every role x own/other tenant); code review checklist that no handler reads data before the policy check. |
| SEC-INV-002 | Tenant identity is derived from the authenticated session or job record, never from a client-supplied field. | Negative tests that tamper tenant/object IDs in path, query, body and headers; static check that data-access functions require a tenant argument. |
| SEC-INV-003 | Tenant isolation applies to the database, file store, search/indexes, caches, queues, exports, logs and AI context. The MVP creates no cross-tenant index, shared vector store or shared cache of document content. | Seeded two-tenant canary test: unique strings in tenant A must never appear in any response, log, cache key/value, or LLM request for tenant B. |
| SEC-INV-004 | The LLM is never the authority for authorisation, tenant selection, recipient selection or any permission decision. | Design review plus injection tests proving that no model output changes recipient, tenant, role or access. |
| SEC-INV-005 | Document and email content is untrusted data. It is passed to the model only in a clearly separated data channel, and model output is validated against a strict schema before use. | Adversarial corpus test (abuse cases ABUSE-005 to ABUSE-008); schema rejection tests. |
| SEC-INV-006 | The MVP LLM invocation has no tools: no web fetch, no code execution, no database, no email send, no file write. Output is data only. | Configuration inspection; network egress test showing the extraction worker cannot reach anything except the model endpoint. |
| SEC-INV-007 | No consequential action (payment, transfer, trade, tax filing, signature, permission change, external message in the user's name) is performed or one-click-enabled by the system. Any future action requires explicit human approval recorded in the audit trail. | Code search for outbound financial or messaging capabilities; release gate checklist; UI review for pay/approve buttons. |
| SEC-INV-008 | Every extracted figure and date retains provenance (document, page, location) and a verification state; the summary never presents unverified extraction as confirmed fact. | UI and API tests that each summary line links to a source; golden-set extraction tests. |
| SEC-INV-009 | Security-relevant events are written to an append-only audit trail that application code and the operator cannot silently edit or delete. Audit records contain identifiers, not document contents. | Permissions inspection on audit store; tamper attempt test; log content scan. |
| SEC-INV-010 | Secrets, credentials, tokens, PDF passwords and document contents never appear in source control, logs, analytics, error reports or URLs. | Secret scanning in CI and history; canary-string log scan; redaction unit tests. |
| SEC-INV-011 | Uploaded files are hostile. They are processed only in a sandboxed, network-less, resource-limited worker, and are never rendered or executed in the main application context. | Fuzz and malicious-sample tests; sandbox configuration inspection. |
| SEC-INV-012 | Revoking a user, delegate or share removes access across sessions, tokens, signed URLs and queued jobs within the stated target time (proposed: 5 minutes). | Revocation test with timing measurement. |
| SEC-INV-013 | Data is sent to an external AI provider only if that provider's retention, training, region and subprocessor terms have been read, recorded in a register, and accepted by the founder for that data class. | Subprocessor register entry exists with date and link before real data is used (gate item G-09). |
| SEC-INV-014 | Production customer data is never used in development, test, demos or prompts experiments. Data class is a tenant attribute: `synthetic`, `own_family` or `third_party`. Per D-014, the founder's and family's own real documents (`own_family`) may be used in dev/test, local-only per D-020; this does not extend to `third_party` data, which stays gated by D-010 and G-01..G-12. A synthetic sentinel tenant is not allowed in production (phase-2 conflict 14); the canary runs in staging. *Amended 2026-10-13 (phase-2 conflicts 2, 14).* | Environment separation inspection; data-source check in CI fixtures; tenant data class recorded and checked. |
| SEC-INV-015 | Deletion removes the data from primary stores, derived data (extracted text, records, embeddings if any), caches and logs, and backups expire within a documented window. | Deletion test with canary documents; backup retention config inspection. See [privacy-and-retention.md](privacy-and-retention.md). |

## 6. Security requirements (SEC-REQ)

Data classes: `synthetic`, `own_family` (founder's and family's own documents, allowed in dev/test by D-014), `third_party` (gated by D-010). *Amended 2026-10-13 (phase-2 conflict 2).*

Tiers: **T0** = synthetic or demo data only (design-partner walkthrough, no real client documents). **T1** = pilot gate, consented real documents for roughly 1-3 families. **T2** = before paid or general availability, or before more than a handful of tenants. "Later" = depends on features not in the MVP.

All "Acceptance criterion" cells are proposed and none has been executed.

| ID | Requirement | Acceptance criterion | Tier | Implements |
|----|-------------|----------------------|------|-----------|
| SEC-REQ-001 | Central server-side policy check on every endpoint and job; deny by default. | Authorisation matrix test passes; a new route with no policy declaration fails CI. | T1 | SEC-INV-001 |
| SEC-REQ-002 | Tenant scoping at the data layer (every table and object key carries tenant ID; database-level enforcement as second layer beyond app code). | Two-tenant canary test passes; direct query without tenant context returns nothing. | T1 | SEC-INV-002/003 |
| SEC-REQ-003 | No public file URLs. Downloads use short-lived, user-bound, authorised links; object identifiers are unguessable but never treated as authorisation. | Test: link of user A fails for user B and after expiry (target <= 5 min). | T1 | SEC-INV-001 |
| SEC-REQ-004 | MFA mandatory for all users and for the operator account (operator: phishing-resistant factor preferred). Sessions: secure, HttpOnly, SameSite cookies; idle and absolute timeouts; invalidate on password or MFA change. | Login without MFA impossible; session fixation and reuse-after-logout tests pass. | T1 | THR-003 |
| SEC-REQ-005 | Rate limiting and lockout on login, password reset, invite, upload and API endpoints; breached-password check. | Scripted credential-stuffing test is throttled; alerts fire. | T1 | THR-003, THR-019 |
| SEC-REQ-006 | Upload pipeline: allowlist file types (MVP proposal: PDF only, plus images only if required), verify magic bytes, size/page/decompressed-size/ratio limits, malware scan, sandboxed parsing with CPU/memory/time limits and no network or secrets, active content stripped. | Malicious sample set (zip/PDF bomb, JS-bearing PDF, polyglot, oversized, malformed) is rejected or contained; worker cannot reach network or secret store. | T1 | SEC-INV-011 |
| SEC-REQ-007 | PDF passwords supplied by users are used transiently in memory, never stored, logged or sent to the model. | Canary password never found in DB, logs, traces or LLM request. | T1 | SEC-INV-010 |
| SEC-REQ-008 | LLM call constraints: no tools, one document per call, instructions and data separated, schema-validated output, no rendering of model-produced links or images, no URL fetching, output length cap. | Schema fuzz test; injection corpus produces no out-of-schema effect; egress allowlist test. | T1 | SEC-INV-004/005/006 |
| SEC-REQ-009 | Provenance and verification state on every extracted field; deterministic checks (date validity, currency, totals, account suffix matches known account) before a value is shown as "due". | Golden-set accuracy report, with failure modes listed; UI shows source link for 100% of rows. | T1 | SEC-INV-008 |
| SEC-REQ-010 | Weekly summary built from validated records, not from raw document text (MVP: in-app and downloadable only; no email, D-007). *Deferred (Later, bucket item), if email is ever added:* email is sent only to verified, tenant-owned recipient addresses. Email body carries the minimum necessary (open decision on whether amounts appear; default proposal: no full account numbers, link to dashboard behind MFA). | Test that summary generation has no access to raw text; recipient change requires re-verification and is audited; content scan shows no full account numbers. | T1 | THR-018 |
| SEC-REQ-011 | Fraud signals: flag any change in beneficiary account, IFSC, UPI handle, payee name or contact details compared with previously seen values for the same counterparty; show source and "verify through a known channel" notice; no pay buttons, deep links or prefilled payment instructions. | Test: altered bank details in a synthetic notice are flagged; no payment affordance exists in UI or email. | T1 | THR-016 |
| SEC-REQ-012 | Append-only audit trail for login, MFA events, failed authorisation, uploads, views/downloads of documents, exports, role/delegate changes, recipient changes, deletion, operator access, and configuration changes. | Events present for each scripted action; audit store permissions deny update/delete to app role. | T1 (tamper-evident: T2) | SEC-INV-009 |
| SEC-REQ-013 | No secrets in repo. Pre-commit and CI secret scanning; secrets only in a managed secret store or protected environment configuration; distinct per environment; rotation procedure written. | Scanner is green on full history; a planted test secret is caught; rotation drill run once. | T1 | SEC-INV-010 |
| SEC-REQ-014 | Logging hygiene: structured logs with allowlisted fields; redaction of PII, tokens and document text; no request bodies logged. | Canary-string scan of logs after a full workflow finds nothing. | T1 | SEC-INV-010 |
| SEC-REQ-015 | Encryption: TLS (>= 1.2) for all traffic including internal calls to datastores and providers; encryption at rest for database, object store and backups using managed keys at T1. Per-tenant keys evaluated for T2. | TLS scan; storage configuration inspection. | T1 (per-tenant keys: T2) | THR-001, THR-012 |
| SEC-REQ-016 | Backups: encrypted, stored under a separate credential/account from production, versioned or immutable, with at least one successful restore test before the pilot. | Dated restore-test record; production credentials cannot delete backups. | T1 | THR-012 |
| SEC-REQ-017 | Deletion and retention implemented per [privacy-and-retention.md](privacy-and-retention.md): originals, extracted text, structured records, any embeddings, caches, logs. Backup expiry window documented and communicated. | Canary deletion test across all stores passes; window stated in customer agreement. | T1 | SEC-INV-015 |
| SEC-REQ-018 | AI provider due diligence recorded before real data: retention, training use, region, subprocessors, deletion, incident notification. Prefer configuration that disables training and minimises retention. | Register entry with source links and date; founder sign-off. | T1 (gate) | SEC-INV-013 |
| SEC-REQ-019 | Operator access: no standing access to customer document contents (the trusted-person emergency shutdown package in DR-S05 grants shutdown and customer notices only, never data access; *amended 2026-10-13, phase-2 conflict 16*); time-boxed access only with customer consent; separate admin identity; all access audited and visible to the customer. | Access attempt without consent denied; audit shows entry. | T1 | THR-009 |
| SEC-REQ-020 | Supply chain basics: lockfiles, minimal dependencies, automated vulnerability alerts, review before adding a dependency, pinned CI actions. | CI reports dependency audit; policy file present. | T1 | OWASP Top 10 2025 supply-chain category |
| SEC-REQ-021 | If email forwarding ingestion is enabled: per-tenant unique ingest address, sender allowlist, SPF/DKIM/DMARC results stored, unknown senders quarantined and never auto-processed, attachments go through SEC-REQ-006. | Spoofed-sender test is quarantined. | T1 only if enabled; otherwise Later | THR-020 |
| SEC-REQ-022 | Web hardening: parameterised queries only, output encoding, CSRF protection, strict CSP, secure headers, input validation, no verbose errors. | SAST/DAST baseline with zero unresolved high findings; injection test suite passes. | T1 | THR-008 |
| SEC-REQ-023 | Delegated access (CA/adviser): roles are Owner, Member and Viewer plus a time-boxed delegate (D-018); explicit per-family grant by a family owner, scope and expiry, revocable, audited, with notification to the family owner. A CA's multi-tenant view never merges data across families in storage, search or LLM context. | Grant/revoke tests; cross-family canary test with one user in two tenants. | T1 | THR-001, THR-002 |
| SEC-REQ-024 | Revocation of user, delegate, session, signed URL and queued jobs works within the target time. | Timed revocation test <= 5 min. | T1 | SEC-INV-012 |
| SEC-REQ-025 | Minimal incident runbook: contact list, kill switches (disable ingestion, disable LLM calls, revoke all sessions), evidence preservation, customer notification template. Legal reporting duties to be assessed by qualified counsel. | Tabletop exercise run once and dated. | T1 | THR-all |
| SEC-REQ-026 | Per-tenant and global quotas on uploads, pages and LLM spend; spend alerts. | Quota exceed test returns controlled error; alert fires. | T1 | THR-019 |
| SEC-REQ-027 | Security tests in CI: authorisation matrix, tenant canary, injection corpus, upload malware samples, secret scan. Run on every release candidate. | CI definition exists and a failing test blocks release. | T1 | all |
| SEC-REQ-028 | Independent review of tenant isolation and authentication by someone other than the author, before T2. At T1, a structured self-review against ASVS-derived checklist, recorded. | Review record with findings and retest status. | T1 self, T2 independent | all |
| SEC-REQ-029 | Environment separation; only synthetic fixtures in dev/test, except `own_family` documents under D-014/D-020 (local-only); no production data export to laptops. *Amended 2026-10-13 (phase-2 conflict 2).* | Inspection of environments and fixtures. | T1 | SEC-INV-014 |
| SEC-REQ-030 | Written pilot agreement and consent covering purpose, data types, AI processing, retention, deletion, and responsibilities (drafted with qualified legal advice). | Signed document per design partner. | T1 | ASM-008 |
| SEC-REQ-031 | Operator endpoint hygiene: full-disk encryption, screen lock, OS updates, password manager, hardware security key for cloud console, separate browser profile, no third-party customer documents stored locally (founder's own/family documents for local-only runs are allowed by D-014/D-020). | Founder self-attestation checklist, dated. | T1 | THR-003, THR-009 |

## 7. Pilot security bar

### 7.1 Tier T0: synthetic or consented sample data only (design-partner demo)

A trial is allowed once SEC-REQ-013, SEC-REQ-029 hold and the data used is fabricated or explicitly sanitised by the owner. No real account numbers or PAN. This lets product learning start before the security work completes. The guarantee is only as good as the "synthetic" claim, so a documented check that files contain no real identifiers is required (open question OQ-04).

### 7.2 Tier T1: minimum pre-pilot bar for real documents (all must be true; gate items G-xx)

| Gate | Condition | Evidence |
|------|-----------|----------|
| G-01 | SEC-INV-001/002/003 tests pass, including the two-tenant canary and a user in two tenants. | CI run log, dated |
| G-02 | MFA on all accounts; operator hardware key; endpoint checklist done (SEC-REQ-004, 031). | Config screenshot, checklist |
| G-03 | Upload pipeline sandbox and malicious sample tests pass (SEC-REQ-006, 007). | Test report |
| G-04 | LLM call is tool-less and schema-validated; injection corpus run with documented results (SEC-REQ-008). | Test report |
| G-05 | Provenance shown for 100% of figures; fraud-signal flag on bank-detail changes; no payment affordance (SEC-REQ-009, 011). | Test report, UI review |
| G-06 | Secret scan clean; logs scanned clean (SEC-REQ-013, 014). | Scan output |
| G-07 | Encrypted backups, restore tested once; deletion canary test passed (SEC-REQ-016, 017). | Dated record |
| G-08 | Audit trail covers events listed in SEC-REQ-012; operator access consent mechanism exists (SEC-REQ-019). | Test report |
| G-09 | AI provider terms read and recorded; founder accepts the residual (SEC-REQ-018). | Register entry |
| G-10 | Pilot agreement signed; incident runbook and kill switches exist, tabletop done (SEC-REQ-025, 030). | Documents |
| G-11 | Summary email policy decided: closed as "no email in MVP" (D-007, D-022); email controls deferred. *Amended 2026-10-13 (phase-2 conflict 1).* | Decision record |
| G-12 | Founder reviews open escalations in [threat-model.md](threat-model.md) section 12 and records an explicit accept or defer. | Signed decision |

*Amended 2026-10-13 (phase-2 conflict 12): the T1-tier requirements SEC-REQ-003, 005, 015, 020, 022, 024, 026, 027, 028 and 029 are not in G-01..G-12. They are assigned to QG-S2 (the third-party pilot gate) in [quality-gates.md](../testing/quality-gates.md) as QG-S2-only extras; every T1 requirement must hold before third-party documents.*

Scope limit for T1 (proposal): at most 3 families, named users only, no inbound email forwarding unless SEC-REQ-021 is done, no integrations, no search/Q&A over documents, no data shared among families.

### 7.3 Tier T2: before paid or wider launch

Independent penetration test and tenant-isolation review, per-tenant keys evaluation, tamper-evident audit, vulnerability management process, SOC-style evidence collection decision, supply-chain hardening, formal incident response, legal review of DPDP and CERT-In duties, and an updated threat model after real usage.

### 7.4 Solo-founder realities

- One person cannot provide separation of duties. Compensate with: audit trail the founder cannot silently edit, consent-gated access, hardware key, written runbooks, and an external reviewer at T2.
- Prefer managed services with strong defaults over self-operated components, and fewer components overall. (No vendor selection is made here.)
- Do not build features that widen attack surface before the pilot proves value: no search/Q&A, no embeddings, no OAuth mailbox integration, no shared workspaces.
- Time budget is finite: do G-01 to G-12 in the order listed; skip nothing marked T1, defer everything marked T2/Later without guilt.

## 8. Decisions and rationale

| ID | Decision (proposed) | Rationale | Label |
|----|--------------------|-----------|-------|
| SEC-DEC-001 | LLM has no tools in MVP. | Removes tool misuse and most injection impact; extraction needs only text in, JSON out. | Hypothesis (needs A13 review) |
| SEC-DEC-002 | No embeddings, vector store or cross-document retrieval in MVP. | Removes a cross-tenant leakage and deletion-failure surface. May conflict with product desire for Q&A. | Hypothesis; escalated as conflict C-03 |
| SEC-DEC-003 | Weekly summary assembled from validated structured records. | Limits injection reach into the outbound email. | Hypothesis |
| SEC-DEC-004 | Upload-first ingestion; email forwarding deferred or tightly constrained. | Inbound mailbox is spoofable and widens attack surface. | Open decision (conflict with D-005 "forwarded") |
| SEC-DEC-005 | Tenant = family workspace; no organisation entity in the MVP; a CA is one identity with per-family memberships/grants (D-018). | Prevents one CA login from becoming a cross-customer blast radius. | Working assumption |

## 9. Risks and mitigations

See [threat-model.md](threat-model.md) for the full register (RISK-001 onward). Principal risk of this document: controls written but unbuilt; mitigated by gating pilot on dated evidence (section 7).

## 10. Open questions

- OQ-01 Will the product require search or Q&A over documents in the first pilot (would reopen SEC-DEC-002)?
- OQ-02 (deferred; no email in MVP) Should a future weekly email contain amounts, or only a link to the dashboard?
- OQ-03 Which ASVS level and chapters does the founder want as a self-assessment target?
- OQ-04 How will "synthetic" data be proven to contain no real identifiers?
- OQ-05 Does the founder want an external reviewer budget before T1, or only before T2?
- OQ-06 What are the DPDP, CERT-In, RBI and SEBI duties triggered by handling these documents? (qualified legal review; not answered here)
- OQ-07 Which AI provider configuration (region, retention, training exclusion) is acceptable? (no provider chosen)

## 11. Dependencies and cross-references

- [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md)
- A14: [data-classification.md](data-classification.md), [privacy-and-retention.md](privacy-and-retention.md)
- A13 (AI adversarial testing), A12 (appsec testing), A15 (identity and access) will refine SEC-REQ-004, 008, 023.
- Product agents A01-A03: ingestion channel, summary content and UI must respect SEC-INV-007/008 and SEC-REQ-010/011.

## 12. Verification method for this document

Each SEC-INV and SEC-REQ has an acceptance criterion. The document is considered "implemented" only when each criterion has a dated test or inspection record linked from a future security-release-gates document. Until then, status stays Draft and all controls are "proposed, not verified". Review by A12/A13/A15 and the founder is pending; no review has occurred.
