# Disaster Recovery

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; nothing exists or was exercised (VF). Recovery targets are proposals to be measured, not benchmarks.

## 1. Purpose and scope

Say what happens when production is lost or unusable: provider or region outage, data corruption, account loss, ransomware, or the founder being unavailable. Targets are sized to weekly, non-real-time usage and a single operator. Backup mechanics are in [backup-and-restore.md](backup-and-restore.md); security incidents in [incident-runbooks.md](incident-runbooks.md); targets in [service-level-objectives.md](service-level-objectives.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| DR-A01 | The product is used mainly weekly; a day of downtime is inconvenient, not catastrophic, as long as no data is lost and the weekly summary is eventually correct. | WA (from FOUNDER_CONTEXT, MVP scope); validate in pilot |
| DR-A02 | Single region at the start; multi-region failover is not justified for the cost and effort. | WA |
| DR-A03 | Re-uploading documents is possible for customers, because the originals exist with them (read-only product, RET-012). | WA |
| DR-A04 | The founder is available about 10 hours a week, with periods of reduced availability. | AD (D-011) |

## 3. Recovery objectives (proposals)

| ID | Objective | Proposal | Basis | Label |
|----|-----------|----------|-------|-------|
| DR-O01 | RPO (maximum data loss) | 24 hours for confirmed data; zero tolerance for resurrecting deleted data | Weekly use; daily backups | HYP |
| DR-O02 | RTO (time to restore service) | 48 hours for pilot stage | Founder capacity; weekly use. To be measured by rebuild and restore tests (OPS-068, OPS-120) and then revised. | HYP |
| DR-O03 | Summary deadline survives disaster | The weekly summary can be regenerated from restored confirmed data; if not restorable in time, send a plain notice to affected users | Customers act on due dates | WA |

No industry benchmark is claimed; the numbers are set by need and verified by measurement.

## 4. Scenarios and recovery paths

| ID | Scenario | Likely cause | Recovery path | Dependencies |
|----|----------|-------------|---------------|--------------|
| DR-S01 | Application bad release | Defect | Rollback to previous artifact ([release-and-rollback.md](release-and-rollback.md)) | Retained previous artifact |
| DR-S02 | Data corruption or accidental delete (logical) | Bug, human error | Point-in-time recovery or snapshot restore into restore target, extract the missing rows or objects, apply with a reviewed script; or full restore if wide | BKP-01, OPS-120/121 |
| DR-S03 | Hosting region or provider outage | Provider incident | Wait if provider ETA is under RTO; otherwise rebuild in a second region from IaC and restore from the separate backup location. Decide at 12 hours of outage. | IaC, backups, DNS |
| DR-S04 | Production account lost or locked (billing, abuse flag, compromise) | Provider action or attacker | Use the separate backup account to rebuild in a new account; keep billing contact and payment method current; recovery contacts documented | OPS-111, DR-S05 |
| DR-S05 | Founder unavailable (illness, exams, loss of device, death) | Human | Emergency access package: sealed written instructions and password-manager emergency access held by a trusted person, who can only pause or shut down the service and notify customers, not read data. This tension with SEC-REQ-019 (no standing operator access) and THR-009 is acknowledged: the package grants shutdown and notices only, never data access: no database, object-store, backup or decryption credentials and no standing access to customer documents are in it. *Amended 2026-10-13 (phase-2 conflict 16); the tension is resolved by construction, subject to A11 confirmation.* | Trusted person named by the founder (OQ-DR-1) |
| DR-S06 | Founder reduced attention (exam weeks) | Planned | Put the service in paused or read-only mode; announce in advance; alerts digest only; no releases (release freeze, release-and-rollback.md) | Kill switches (RB-008) |
| DR-S07 | Ransomware or destructive compromise | Attacker | RB-006; rebuild from clean IaC in a new account; restore from locked backups; rotate everything | OPS-113 |
| DR-S08 | LLM provider outage or withdrawal | Provider | Queue documents; extraction waits; retry with backoff; second provider only if already diligenced (PRIV-030); otherwise notify users that processing is delayed | RB-005 |
| DR-S09 | Domain or DNS loss | Registrar error, expiry | Auto-renew, registrar MFA with hardware key, certificate expiry alerts | OPS-092 |
| DR-S10 | Loss of the CI or source host | Provider incident | Local clone of repository (encrypted) is the fallback; emergency deploy path in release-and-rollback.md | OPS-036 |

## 5. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| DR-D01 | Single region, rebuild-from-code as the DR strategy ("backup and restore" tier), no warm standby. | WA | Standby doubles cost with no weekly-use need. |
| DR-D02 | Customers are told RPO/RTO as targets, not guarantees, in pilot terms (counsel to review wording). | WA | Honesty; contract liability unknown (LEGAL-Q-013). |
| DR-D03 | A trusted-person shutdown package exists before third-party pilot. | WA | A solo founder is a single point of failure. |
| DR-D04 | Paused mode is a first-class state, not a failure. | WA | Founder capacity cannot be assumed. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-140 | Written rebuild procedure from empty account to working staging | Staging rebuilt once from the procedure; duration recorded | T1 |
| OPS-141 | DR tabletop for DR-S03/S04/S07 | Dated tabletop notes with gaps fixed | T1 (with SEC-REQ-025 tabletop) |
| OPS-142 | Emergency access package | Trusted person can pause the service following the written steps in a dry run, without reading data | Before third-party pilot |
| OPS-143 | Paused/read-only mode works | Switch tested on staging; users see a notice; no data loss on resume | T1 |
| OPS-144 | RPO/RTO measured and recorded | Test records exist; targets revised | T1 |
| OPS-145 | Provider status feeds and billing contact verified | Inspection | T1 |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| DR-K01 | Targets are optimistic because never measured | OPS-144; label targets HYP until measured |
| DR-K02 | Single operator unavailable during an incident | DR-S05, DR-S06, kill switches, advance announcements |
| DR-K03 | IaC and backups share a failure (same account) | Separate backup account; code in source host plus an encrypted local clone |
| DR-K04 | Customer data restored without deletions replayed | OPS-132 |
| DR-K05 | Regulatory reporting clocks run during outage | RB-007 outline; counsel |

## 8. Dependencies and cross-references

[backup-and-restore.md](backup-and-restore.md), [infrastructure-as-code.md](infrastructure-as-code.md), [incident-runbooks.md](incident-runbooks.md), [service-level-objectives.md](service-level-objectives.md), [release-and-rollback.md](release-and-rollback.md), [cost-management.md](cost-management.md); [threat-model.md](../security/threat-model.md) THR-009, THR-012; [security-principles.md](../security/security-principles.md) SEC-REQ-016, 019, 025.

## 9. Open questions

- OQ-DR-1 Who is the trusted person, and does the founder accept a shutdown-only package (no data access; consistent with SEC-REQ-019/THR-009, phase-2 conflict 16)?
- OQ-DR-2 Do pilot customers accept 48-hour RTO? Interviews should ask what they do when a tool is down for a day.
- OQ-DR-3 Is a second region worth the cost at any stage before paid launch?
- OQ-DR-4 Insurance (cyber) as a risk transfer option: out of scope, counsel/finance question.

## 10. Verification method

Staging rebuild timing, restore tests (backup-and-restore.md), tabletop notes, paused-mode test, dry run of the emergency package. None done.
