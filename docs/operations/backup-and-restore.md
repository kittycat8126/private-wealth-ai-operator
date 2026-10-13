# Backup and Restore

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; no data store exists (VF). Tool names are options pending A05's ADRs. No backup or restore has been run.

## 1. Purpose and scope

Make backups that survive accidental deletion and a compromised production account (SEC-REQ-016, THR-012), restore that is tested not assumed (G-07), and expiry that honours the 35-day rolling target (RET-010) so deleted data is not kept longer than promised (SEC-INV-015, RET-014). Scope: PostgreSQL, object storage (uploaded PDFs), configuration and secrets inventory, and the deletion ledger (RET-011). Disaster scenarios are in [disaster-recovery.md](disaster-recovery.md); incident response for ransomware in [incident-runbooks.md](incident-runbooks.md) RB-006.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| BKP-A01 | The managed database offers automated snapshots and point-in-time recovery; the object store offers versioning and some form of write-once or object lock. Not verified for any vendor. | HYP |
| BKP-A02 | Data volume in the pilot is small (documents in the low thousands at most, hundreds of MB to a few GB). | WA |
| BKP-A03 | The 35-day rolling expiry is a target, not a promise (RET-010 is a Working assumption pending counsel). | WA |
| BKP-A04 | Backups of real data are themselves C3/C4-grade stores and need the same protections as production (data-classification). | VF (policy) / WA |

## 3. What is backed up

| ID | Asset | Class | Method (options) | Frequency / RPO proposal | Expiry |
|----|-------|-------|------------------|--------------------------|--------|
| BKP-01 | PostgreSQL database | C3 | Managed daily snapshot plus point-in-time recovery if offered; plus a nightly encrypted logical dump copied to the separate backup location | Daily snapshot, PITR continuous if available; target RPO 24 h (proposal, SLO-006) | 35 days rolling |
| BKP-02 | Object storage (uploaded originals, quarantine excluded) | C3 | Bucket versioning plus replication or scheduled copy to a separate account/project with write-once retention | Continuous versioning; copy daily | 35 days rolling for noncurrent versions and copies |
| BKP-03 | Deletion ledger (RET-011) | C2 | Part of the database; additionally exported as a small content-free file to the backup location | With BKP-01 | Kept longer than backups by design (ledger must outlive the backups it protects) |
| BKP-04 | Infrastructure definition and config | C1 | Git repository plus IaC; inventory document | Per change | Not applicable |
| BKP-05 | Secrets inventory and recovery information | C4 metadata | Password manager with emergency access (see DR-S05: shutdown and notices only, never data access; phase-2 conflict 16). Recovery secrets that open data are not part of the trusted person's package | On change | Not applicable |
| BKP-06 | Log store | C2 | Platform retention only; not restored as part of data recovery | See observability 7.1 | Per D-013 outcome |

Not backed up: quarantined uploads (RET-002), caches (RET-005), LLM prompts/completions (not stored, RET-006), ENV-TEST and ENV-STAGING.

## 4. Protection design

| ID | Requirement | SEC reference |
|----|-------------|---------------|
| OPS-110 | Backups are encrypted at rest with keys held outside the production account's day-to-day permissions (managed keys at T1). | SEC-REQ-015, 016 |
| OPS-111 | Backup location is a separate account or project with a separate credential and its own MFA-protected root identity. Before the third-party pilot this is a must-have; for the own/family stage a separate bucket with deny-delete policy and different keys is the minimum. | SEC-REQ-016, THR-012 |
| OPS-112 | Production credentials, including the CI deploy role and the IaC apply role, can write new backups but cannot delete, overwrite or shorten retention of existing ones. | SEC-REQ-016 acceptance criterion |
| OPS-113 | Backups are immutable or versioned with a retention lock for the full expiry window, so ransomware or an operator error cannot erase them within it. Retention-lock mode is chosen so that even the founder cannot shorten it casually (a deliberate friction); the trade-off with deletion duties is addressed in section 6. | THR-012 |
| OPS-114 | Deletion protection is on for the production database and bucket. | THR-012 |
| OPS-115 | Backup success, age and size are monitored (observability OPS-090); failure pages (PAGE-OPS). | SLO-006 |
| OPS-116 | Access to backups is limited to the founder's admin identity with hardware key; every restore is logged in the audit trail. | SEC-REQ-019 |
| OPS-117 | Backup location residency is decided together with production (PRIV-040 item 4). | LEGAL-Q-004 |

## 5. Restore testing

Restore is tested, not assumed (G-07: "restore tested once" before real third-party data; recurring thereafter).

| ID | Test | When | Pass criteria (proposal) |
|----|------|------|--------------------------|
| OPS-120 | Full restore into a quarantined restore target (isolated project, no public access, separate keys, destroyed after the test), never into staging or production. Uses synthetic data in the first test; after real data exists, the same procedure in the restore target is treated as a production-class store and destroyed within 24 hours. | Once before the first third-party pilot (T1 gate). Own/family stage: once if the founder keeps the tenant in ENV-PROD with backups on. | Database starts; migrations tell the same schema version; object count and total bytes match a recorded reference; sample synthetic documents open; time to complete recorded (feeds SLO-007). |
| OPS-121 | Point-in-time recovery to a chosen timestamp (if PITR exists) | Once before T1, then yearly | Data as of the chosen timestamp, nothing after |
| OPS-122 | Deletion-ledger replay: restore a backup that predates a recorded deletion and confirm that the replay removes the deleted objects before the restore target is made available | Once before T1 (needs code) | Canary document deleted before the backup date is absent after replay (PRIV-K03) |
| OPS-123 | Backup-credential isolation test: attempt deletion of a backup object using the production and CI roles | Once before T1, after any permission change | Attempt fails and is logged (acceptance criterion of SEC-REQ-016) |
| OPS-124 | Restore drill from only the written procedure by someone other than the author, or by the founder after six months | Annual (Later) | Procedure complete without improvisation |
| OPS-125 | Restore records are kept: date, backup identifier, steps, duration, result, issues | Every test | Dated record filed |

Quarterly after T1 (WA): re-run OPS-120 on a fresh backup. A backup that has not been restored in the last 90 days is "unverified".

## 6. Retention alignment and deletion

| ID | Requirement | Reference |
|----|-------------|-----------|
| OPS-130 | Backup expiry is configured to at most 35 days for database snapshots, object versions and copies. Configuration inspection is part of the monthly review. | RET-010, SEC-REQ-017 |
| OPS-131 | Deletion requests never edit backups. They remove data from primary stores (RET-014: within 30 days) and write to the deletion ledger; backups age out. | RET-010, RET-011 |
| OPS-132 | On every restore the deletion ledger is replayed before the restored environment serves any user. | PRIV-K03 |
| OPS-133 | The customer agreement and consent text state that deleted data may persist in backups for up to 35 days. | SEC-REQ-017 |
| OPS-134 | The retention lock (OPS-113) must not exceed the declared expiry window; a lock longer than 35 days contradicts RET-010. | RET-010 |
| OPS-135 | The deletion ledger and the logs that prove deletion are retained under the D-013 outcome and are not themselves deleted at 35 days. | RET-011, D-013 |

Flagged for counsel: (1) whether a 35-day backup window satisfies any erasure expectations (LEGAL-Q-008); (2) whether log and ledger retention must be longer (D-013; see observability.md 7.1); (3) whether the backup location must be in India (LEGAL-Q-004).

D-014 interaction: own/family real documents deleted after each test remain in backups for up to 35 days if the run took place in an environment with backups. See environment-strategy.md section 4 (OQ-ENV-1).

## 7. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| BKP-D01 | Two layers: managed snapshots plus a copy in a separate account. | WA | Managed snapshots alone share fate with the production account (THR-012). |
| BKP-D02 | 24-hour RPO target, not continuous. | HYP | Weekly workload; losing a day of confirmed work is recoverable by re-upload. |
| BKP-D03 | Restore only into a quarantined target. | WA | Prevents backups from becoming a route for production data into non-production (SEC-INV-014). |
| BKP-D04 | Retention lock equals expiry window. | WA | Protects against ransomware without extending retention beyond what is promised. |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-110..117 | Protection design | Configuration inspection; OPS-123 attempt denied | T1 |
| OPS-120..125 | Restore tests | Dated records; time recorded | T1 (G-07) |
| OPS-130..135 | Retention alignment | Config shows <= 35 days; canary deletion plus ledger replay passes | T1 |
| Own/family stage | Minimum | If the founder's tenant lives in ENV-PROD: backups on, encrypted, deny-delete, one restore tried with synthetic data; if local-only: no real data in any backup beyond the founder's encrypted disk backup, which is itself deleted per ENV-L06 | Before first own/family run |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| BKP-K01 | Backups exist but cannot be restored | OPS-120 and the 90-day freshness rule |
| BKP-K02 | Backups contain deleted data longer than promised | OPS-130, 134; customer notice OPS-133 |
| BKP-K03 | Attacker with production access deletes or encrypts backups | OPS-111..113 |
| BKP-K04 | Restore resurrects deleted data | OPS-122, OPS-132 |
| BKP-K05 | Backup store becomes an unprotected copy of C3/C4 data | Same encryption, MFA and monitoring as production |
| BKP-K06 | Founder is the only person who can restore | disaster-recovery.md DR-S05 emergency access |

## 10. Dependencies and cross-references

[disaster-recovery.md](disaster-recovery.md), [incident-runbooks.md](incident-runbooks.md) RB-006, [infrastructure-as-code.md](infrastructure-as-code.md), [observability.md](observability.md), [service-level-objectives.md](service-level-objectives.md), [cost-management.md](cost-management.md); [privacy-and-retention.md](../security/privacy-and-retention.md) RET-010/011/014; [security-principles.md](../security/security-principles.md) SEC-REQ-015/016/017; [threat-model.md](../security/threat-model.md) THR-012; A05 (data store ADR), A08 (deletion design, ledger schema).

## 11. Open questions

- OQ-BKP-1 Do the chosen managed services support write-once retention and cross-account copy at a price a student can pay (cost-management.md)?
- OQ-BKP-2 Does the founder prefer local-only own/family runs (no backup issue) or hosted runs?
- OQ-BKP-3 Counsel: 35 days acceptable? Required log/ledger durations?
- OQ-BKP-4 Does A08's deletion design make a content-free ledger replay possible in a single restore step?

## 12. Verification method

Dated restore-test records (OPS-125), configuration inspection of expiry and locks, deletion-canary-with-ledger-replay test, credential isolation test. None executed; all criteria are unmet until infrastructure exists.
