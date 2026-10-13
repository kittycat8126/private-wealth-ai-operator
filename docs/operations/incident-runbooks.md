# Incident Runbooks

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; no system exists, no runbook was exercised (VF). Legal reporting content is reported, secondary-source material and is "to confirm with counsel"; this document gives no legal advice (D-012: a lawyer is to be hired after the build).

## 1. Purpose and scope

Provide a minimal, usable runbook set (SEC-REQ-025, G-10) for the highest-ranked threats in [threat-model.md](../security/threat-model.md): cross-tenant exposure (THR-001), account compromise (THR-003, THR-009), wrong extraction (THR-017), secret leak (THR-011), provider incident (THR-014), ransomware/backup compromise (THR-012). Includes kill switches, evidence preservation, notification, and a breach-reporting outline. One responder: the founder.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| IR-A01 | The founder is the only responder and may be slow to respond during exams; kill switches must work from a phone-sized interface. | AD (D-011) / WA |
| IR-A02 | No counsel is engaged yet (D-012: hired after the build). Until then the legal steps are placeholders-free outlines to take to counsel, not instructions. | AD (D-012) |
| IR-A03 | The first incidents are likely to involve only the founder's own tenant or a few pilot tenants. | WA |
| IR-A04 | Customer contact details are held in the app and also in a separate offline list maintained by the founder, because the app may be down. | WA |

## 3. Severity and common first steps (RB-000)

| Severity | Definition | Example |
|----------|-----------|---------|
| SEV-1 | Confirmed or likely exposure of customer data or loss of control of an admin credential | Cross-tenant read, operator account compromise, ransomware |
| SEV-2 | Integrity problem affecting what customers act on | Systematic wrong amount or date; missed due item |
| SEV-3 | Service degraded with no data exposure | Provider outage, queue stuck |

RB-000 first 30 minutes (all incidents):
1. Write the start time and how you became aware (this is the moment any reporting clock may start; counsel to confirm). Keep a running dated incident log with no customer content.
2. Classify severity. If SEV-1, use the kill switches in RB-008 first, investigate second.
3. Preserve evidence before changing anything that destroys it (section 4).
4. Decide who must be told (section 5) and set a time to decide again.
5. Do not discuss customer data in chat tools, tickets or email beyond opaque identifiers.
6. After containment: root cause, fix, retest, customer note, update the runbook, log in the register (RB-009).

## 4. Evidence preservation (applies to all)

| ID | Rule |
|----|------|
| OPS-200 | Freeze, do not delete: take a snapshot of the affected database and object versions into the restore target class of environment (quarantined, MFA, no public access), not production. Retention locks stay on. |
| OPS-201 | Export the relevant platform audit logs, application security events and CI logs for the incident window into a write-once location. Hash the export and record the hash in the incident log. |
| OPS-202 | Do not rotate or delete a leaked credential before recording where it was used (provider access logs), except when immediate revocation is necessary to stop abuse. If revocation comes first, record why. |
| OPS-203 | Keep a timeline with synchronised timestamps (in IST and UTC) of what was seen, what was done, by whom (the founder), and what was decided and why. |
| OPS-204 | Evidence containing customer content is C3/C4 and stays inside the controlled environment; screenshots with content are not taken. |
| OPS-205 | Retain incident records according to counsel's answer to LEGAL-Q-006/008; until then keep them at least 180 days (D-013 context). |

## 5. Who is notified

| Party | When | How | Note |
|-------|------|-----|------|
| Affected tenant's named contact (family owner or CA) | SEV-1 once containment is in place or scope is known; SEV-2 when affected summaries are identified | Pre-agreed contact method from the pilot agreement; also the offline list | Wording reviewed by counsel before the first pilot (template, RB-007) |
| Other tenants | Only if their data may be affected, or if a kill switch pauses their service | Plain notice | |
| Counsel | Any SEV-1 or any suspected personal-data breach | Counsel engaged by then (OQ-IR-1); until then, the founder records the question list in RB-007 | D-012 |
| LLM or hosting provider | When their service or terms are implicated, or to use their incident channels | Provider support, per the register | RB-005 |
| CERT-In | If counsel confirms the incident type and that the company is covered | Per RB-007 | Reported six-hour clock; unverified |
| Data Protection Board of India and affected individuals | If counsel confirms breach-notification duties apply and the date they commence | Per RB-007 | DPDP phase-in dates are reported and disputed across sources |
| CA's family clients | Through the CA or family owner, not directly, unless counsel advises otherwise | | Roles per PRIV-010 |
| Police / cyber-crime portal | Counsel's advice | | |
| Insurer | Only if a policy exists (none assumed) | | |

## 6. Kill switches (RB-008)

Each switch is a single documented action that works without a code deploy (a configuration flag or platform control), is tested on staging before the third-party pilot, and is recorded in the incident log when used. Names are proposals.

| ID | Switch | Effect | Used by |
|----|--------|--------|---------|
| KS-01 | Disable uploads / ingestion | New files refused with a notice; existing data untouched | RB-001, RB-004, RB-006 |
| KS-02 | Disable LLM calls | Extraction jobs wait; no data leaves for the provider | RB-005, RB-004, RB-001 |
| KS-03 | Revoke all sessions and signed links | Everyone must log in again; pending download links die (SEC-INV-012, SEC-REQ-024) | RB-002, RB-001 |
| KS-04 | Disable weekly summary sending | No outbound email or summary generation | RB-001, RB-003 |
| KS-05 | Put application in read-only mode | Reads allowed, no writes | RB-003, RB-006 |
| KS-06 | Pause application entirely (maintenance page) | No access | RB-001, RB-006 |
| KS-07 | Disable a specific tenant | One tenant sealed pending review | RB-001, RB-002 |
| KS-08 | Revoke and rotate an API key or deploy credential | Cuts off a leaked secret | RB-004 |
| KS-09 | Disable delegate/CA grants | Removes CA multi-tenant access temporarily | RB-001, RB-002 |

Requirement OPS-210: each switch is exercised once before the third-party pilot (G-10) and its effect confirmed from the user's side.

## 7. Runbooks

### RB-001 Cross-tenant exposure (THR-001, THR-002, THR-006; SEC-INV-001/002/003)

Triggers: canary failure (OPS-087), customer report, A16 test failure in production-like environment, log or response showing another tenant's data.
1. KS-06 (pause) or at minimum KS-01, KS-02, KS-04, KS-09, KS-03 if pause is not possible. Seal affected tenants (KS-07).
2. Preserve evidence (section 4): audit trail, application security events, database and object versions.
3. Scope: which tenants, which documents, which fields, which time window, which actor. Use the audit trail (A15 [audit-logging.md](../security/audit-logging.md)) and opaque identifiers.
4. Root cause: reproduce on staging with synthetic data only (OPS-003). Fix, add a regression test to the authorisation matrix or tenant canary suite, rerun full security tests.
5. Resume tenants one at a time after retest.
6. Notify per section 5; start RB-007 outline immediately because personal-data breach analysis may apply.
7. Close with a written post-incident review (RB-009).

### RB-002 Account compromise (customer user, delegate CA, or operator; THR-003, THR-009)

Triggers: failed-login burst, impossible travel, unexpected recipient change, customer report, operator-login anomaly.
1. Customer or delegate account: lock the account, revoke its sessions and signed links (KS-03 scoped), invalidate MFA enrolments, require re-verification out of band through a known channel (THR-015: support never changes recipients or roles on request alone).
2. Review what the account accessed and changed (downloads, exports, recipient changes) from the audit trail; notify the tenant owner.
3. If the account is a CA or delegate with several tenants: KS-09, review every tenant it touches.
4. Operator account (founder): treat as SEV-1 and as RB-004 plus RB-006. Revoke console sessions, rotate all secrets, review platform audit logs, check backup location integrity, check source-host and CI tokens, consider the laptop compromised (rebuild from clean media). Use the emergency package (DR-S05) if locked out.
5. Notify per section 5.

### RB-003 Wrong-extraction incident (THR-017, THR-005, THR-016; SEC-INV-008)

Triggers: user reports a wrong amount, date, counterparty or bank detail; golden-set regression; detected injection in a document; a changed bank detail not flagged.
1. Determine whether the wrong value was confirmed by a human or shown as unverified. SEC-INV-008 says unverified values are never presented as confirmed fact; if that was violated, the incident is also a defect against the invariant.
2. Identify the affected document type, extraction version, model/prompt version, and tenants using it. Stop new use of that version (KS-02 or KS-04).
3. Contact affected users promptly with the specific item, the correct value from the source page if known, and the instruction to verify with the original document. The product is read-only and moves no money; the user's action is outside it (SEC-INV-007), but the notice still goes out.
4. Check whether any weekly summary built on the wrong value was sent (KS-04); issue corrections.
5. Root cause: model change, document layout, masking effect, parser fault, prompt injection. Add the document (synthetic reconstruction, never the real file) to the golden set and rerun MVP-S2 style accuracy check.
6. Resume only after regression passes. Record in the incident register (RB-009).
7. Bank-detail fraud pattern (THR-016): if a fraudulent notice slipped through unflagged, treat as SEV-1 for the tenant and advise out-of-band verification.

### RB-004 Secret leak (THR-011; SEC-INV-010)

Triggers: secret scanner hit, secret in a log or chat, accidental commit or public paste, provider alert of exposed key, laptop loss.
1. Identify which secret and which environment; classify: LLM key, database credential, storage key, email key, deploy credential, session-signing key, IaC state.
2. Check provider access logs for the key's use since exposure (OPS-202) then revoke and rotate (KS-08). If abuse is ongoing, revoke first.
3. Session-signing or encryption-key leak: KS-03 and plan key rotation with data re-encryption as needed (A15/A05 design).
4. Remove the secret from history only after rotation; history rewrite does not undo exposure. Delete the leaked material from CI logs and caches if possible.
5. Review whether any data was accessed with the secret; if so, treat as RB-001/RB-002 depending on the effect.
6. Add the pattern to scanner rules, and record a lesson. The rotation procedure is exercised once before the third-party pilot (OPS-012).

### RB-005 Provider incident (LLM provider, host, email provider; THR-014, THR-010)

Triggers: provider status page or emails (outage, breach, policy change, retention change), unexplained error rates (OPS-085).
1. Outage only: KS-02 if errors pile up; queue holds jobs; tell users processing is delayed; retry with backoff; no workaround that sends data through an unreviewed provider.
2. Provider security incident or retention/terms change: stop sending real data (KS-02); record the provider's statement and date; read the diligence checklist PRIV-030 items 1-6 and 9 again; decide continue, change configuration, or switch (only to a diligenced provider).
3. Determine what the company sent to that provider in the window (counts and tenants only, from telemetry; content is not logged by design), and whether masking applied.
4. Notify affected tenants and counsel per section 5; RB-007 outline if personal data may have been exposed at the provider (the provider's own notification duties and timelines are in the DPA once one exists).
5. Update the provider register (PRIV-K02: re-check at least quarterly and on notice).

### RB-006 Ransomware, destructive action or backup compromise (THR-012)

Triggers: unexpected mass deletion or encryption, ransom note, storage policy change alert, backup age alert, attacker with admin credentials.
1. KS-06 (pause), revoke all console and CI credentials, disable the compromised identity. Do not pay or negotiate; take counsel's advice on the legal aspects.
2. Preserve evidence (section 4): platform audit logs, last good backup identifiers. Verify that backups are intact and locked (OPS-113); if the backup location is compromised, treat it as lost and use the next best copy.
3. Rebuild into a new account from code and clean artifacts (DR-S07); restore the data into the quarantined target, replay the deletion ledger (OPS-132), verify with synthetic canaries, then promote.
4. Rotate every secret in the inventory (OPS-011); rebuild the founder's workstation if the entry point was the laptop.
5. Notify per section 5; start RB-007 immediately: the outage, the data's exposure, and any exfiltration question all matter.
6. Post-incident review; update IaC and permissions.

### RB-007 Breach-reporting outline (to confirm with counsel; no legal conclusion)

Purpose: a structure the founder can complete in the first hours and hand to counsel. All legal facts below are reported by A21 and A14 from secondary sources and are not verified against primary texts (legal-parameters-by-stage, LAW-010/011/014; privacy-and-retention LEGAL-Q-006/007).

| Step | Content to prepare | To confirm with counsel |
|------|--------------------|--------------------------|
| 1 Awareness | Exact time and manner of becoming aware; who knew when | Whether and from when any reporting clock runs (reported: CERT-In six hours for specified incidents) |
| 2 Classification | Is it a cyber incident of a type CERT-In lists (reported)? Is it a personal-data breach (DPDP, reported)? Is a regulated customer's data involved (LEGAL-Q-005)? | Applicability to the company as processor or fiduciary (LEGAL-Q-002) and commencement dates (reported disputed, around 13 May 2027 for most obligations) |
| 3 Facts record | Systems, tenants, categories of data (data-classification C-levels), counts, period, cause if known, containment done, evidence kept | Content and format required for the report |
| 4 Report to CERT-In | Prepare the facts record and contact method | Whether the company must report, the channel and deadline |
| 5 Report to Data Protection Board and individuals | Prepare summary of nature, extent, timing, likely consequences, mitigation | Whether, when and who must be told, and whether the customer or the company reports (LEGAL-Q-007) |
| 6 Customers | Short plain notice: what happened, what data, what we did, what they should do, contact | Wording; contract duties to notify |
| 7 Log duty | Preserve logs for the incident window; check log retention in force | The 180-day and one-year questions (D-013, observability.md 7.1) |
| 8 Follow-up | Remediation record and post-incident review | Further regulator communications |

OPS-220: before the third-party pilot, counsel reviews this outline and the customer notice template, and the answers replace the "to confirm" column. Until then it is an agenda, not a process.

### RB-009 Incident register and review

Every incident and near miss gets a register line: identifier, dates, severity, trigger, summary, scope, actions, root cause, follow-up items, link to evidence location, reviewed date. Review within 7 days of closure. Content-free. Quarterly the register is reviewed for patterns; threat-model.md is updated by A11 on request.

## 8. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| IR-D01 | Contain first, investigate second for SEV-1. | WA | Weekly use means a pause costs little. |
| IR-D02 | Kill switches work from configuration without deploy. | WA | A deploy path may be compromised. |
| IR-D03 | Customers hear from us before they find out. | WA | Trust positioning in FOUNDER_CONTEXT. |
| IR-D04 | Legal steps are an outline for counsel. | AD (D-012) | No counsel yet; no legal claims by us. |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-200..205 | Evidence preservation | Dry run captures and hashes an export from staging | T1 |
| OPS-210 | Kill switches tested | Each switch triggered on staging with confirmed effect, dated | T1 (G-10) |
| OPS-211 | Tabletop exercise of RB-001 and RB-006, plus one for RB-004 | Dated notes; gaps closed | T1 (G-10, SEC-REQ-025) |
| OPS-212 | Contact lists (customers, providers, counsel, trusted person) exist offline | Inspection | T1 |
| OPS-220 | Counsel review of RB-007 and notice template | Written review filed | Before third-party pilot |
| Own/family stage | Minimum | KS-01, KS-02, KS-03 exist; RB-004 read; contact list of the family members exists | Before first own/family run |

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| IR-K01 | Founder unreachable when a SEV-1 starts | Alert design (observability OPS-100), DR-S05 package, pause mode |
| IR-K02 | Evidence overwritten during rushed fixes | OPS-200..203 |
| IR-K03 | Over- or under-reporting to regulators | Counsel; RB-007 |
| IR-K04 | Runbook never exercised so it fails when needed | OPS-210, OPS-211 |
| IR-K05 | Runbooks themselves contain secrets or contacts that leak | Contacts offline and encrypted; no secrets in this document |

## 11. Dependencies and cross-references

[observability.md](observability.md), [backup-and-restore.md](backup-and-restore.md), [disaster-recovery.md](disaster-recovery.md), [release-and-rollback.md](release-and-rollback.md), [environment-strategy.md](environment-strategy.md); [threat-model.md](../security/threat-model.md); [security-principles.md](../security/security-principles.md) SEC-REQ-025, G-10; [privacy-and-retention.md](../security/privacy-and-retention.md) PRIV-030, LEGAL-Q; [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md); A15 [audit-logging.md](../security/audit-logging.md), [tenant-isolation.md](../security/tenant-isolation.md), [identity-and-access-control.md](../security/identity-and-access-control.md).

## 12. Open questions

- OQ-IR-1 Which counsel and when (D-012 says after the build; SEC-REQ-025 and G-10 need a runbook before the third-party pilot)?
- OQ-IR-2 Must the company report as a body corporate to CERT-In, and for what incident classes (LEGAL-Q-006)?
- OQ-IR-3 Is the founder willing to be paged at night for SEV-1 given the reported six-hour clock?
- OQ-IR-4 What notification terms will the pilot agreement carry (LEGAL-Q-013)?

## 13. Verification method

Tabletop exercises (dated), kill-switch tests on staging, evidence-export dry run, counsel's review of RB-007. None performed.
