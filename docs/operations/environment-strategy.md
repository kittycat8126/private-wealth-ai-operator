# Environment Strategy

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision (approved only: D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015). Everything here is PROPOSED. No code, environment or account exists (VF: [repository-assessment](../engineering/repository-assessment.md)). Nothing in this document has been tested or run. Tool and vendor names are options pending A05's ADRs, not choices.

## 1. Purpose and scope

Define the environments for the narrow MVP (D-008: capital calls plus one statement type, human confirms every value, upload-only per D-007), how data is kept apart between them, how secrets reach each one, and what a single founder at about 10 hours a week (D-011) can realistically operate. Baseline architecture is D-016 (WA): modular monolith, PostgreSQL, object storage, DB-backed job queue, one web app, a provider-agnostic LLM interface with masking. Related: [ci-cd.md](ci-cd.md), [infrastructure-as-code.md](infrastructure-as-code.md), [backup-and-restore.md](backup-and-restore.md), [cost-management.md](cost-management.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| ENV-A01 | One founder is developer, operator and sole admin, about 10 h/week, with exam periods (placements, GATE) that reduce that further. | AD (D-011) |
| ENV-A02 | Own and family real documents are allowed in development and testing under the D-014 hygiene list; third-party documents are not (D-010 still gates them). | AD (D-014, scope as interpreted by the orchestrator) |
| ENV-A03 | A managed host with an India region is available at acceptable cost; none is chosen. | WA (D-016) |
| ENV-A04 | The founder's laptop is the main developer device and is a high-value target (THR-009, SEC-REQ-031). | WA |
| ENV-A05 | The CI service is a hosted one that can run jobs without long-lived cloud keys. | HYP |

## 3. Environment definitions

| ENV | Purpose | Data allowed | Where it runs | Lifetime | Who can reach it |
|-----|---------|--------------|---------------|----------|------------------|
| ENV-LOCAL | Development and manual testing on the founder's machine | Synthetic fixtures by default. Own/family real documents only under D-014 hygiene (section 4). Never third-party documents. | Founder laptop; local database and local file store; no shared services | Long-lived, wipeable | Founder only |
| ENV-TEST | Automated tests in CI (unit, authorisation matrix, tenant canary, injection corpus, upload samples) | Synthetic only, generated or committed with a "SYNTHETIC" label | Ephemeral CI runner with throwaway database and storage | Per run, destroyed after | CI job |
| ENV-STAGING | Rehearse releases, migrations and restore tests; demo to a design partner with synthetic data | Synthetic only. Never a copy of production, never a restore of production data. | Smaller copy of production topology, own database, own bucket, own keys, own LLM key with a low spend cap | Can be created on demand and destroyed to save cost (OPS-003) | Founder; design partner only for synthetic demos |
| ENV-PROD | Real use: first the founder's own tenant, later pilot tenants | Real documents of consenting users only; third-party data only after gates G-01..G-12 and counsel answers (D-010) | Managed hosting, India region if available (D-016) | Long-lived | Founder with MFA and hardware key (SEC-REQ-004, 031); customers via the app |

Rationale (WA): four environments is the minimum that separates "real" from "everything else" (SEC-INV-014, SEC-REQ-029). ENV-TEST and ENV-STAGING may share a provider account with ENV-PROD only at the very first stage; before any third-party pilot they must be separate accounts/projects with separate credentials (OPS-002).

## 4. Local development with own/family real documents (D-014)

D-014 permits this before the gates. The environment strategy turns the hygiene list into checks:

| ID | D-014 hygiene item | Operational implementation (proposed) |
|----|--------------------|----------------------------------------|
| ENV-L01 | Written consent from each family member whose data appears | Consent record kept outside the repository (founder's private notes); the first real-document run does not start without it. |
| ENV-L02 | No Aadhaar or full PAN uploaded | Founder pre-check before upload; the masking layer (D-016) is also tested on synthetic Aadhaar/PAN-shaped strings. |
| ENV-L03 | No real documents in git or logs | Real documents live only in one folder outside the repository working tree, in an encrypted location; the repository ignore rules and a pre-commit secret/PDF-path check (ci-cd.md OPS-024) block accidental adds; log canary scan after each run (observability.md OPS-081). |
| ENV-L04 | LLM provider retention terms recorded | Provider register entry exists (SEC-REQ-018, G-09 content) before the first real call. Real documents sent to the provider leave the machine, so this is the largest residual in this mode. |
| ENV-L05 | Local or encrypted storage only | Full-disk encryption on the laptop (SEC-REQ-031); no cloud sync folder for the real-document directory; if ENV-PROD holds the founder's own tenant, its storage is encrypted at rest (SEC-REQ-015). |
| ENV-L06 | Delete-everything step after each test | A written checklist: remove files, local database rows, caches, temp files, shell history lines containing paths, and (if the run used ENV-PROD) the tenant's records and objects. Backups note below. |

Conflict flagged: D-014's "delete everything after each test" collides with a 35-day rolling backup (RET-010). If an own/family run is done in ENV-PROD with backups on, deleted real data persists in backups until expiry (OPS-004). Options: (a) do own/family runs only in ENV-LOCAL with no backups of that folder; (b) run in ENV-PROD and accept the 35-day expiry, with the family members told in the consent text. Recommendation (WA): option (a) until the backup process is tested, option (b) only after, with consent wording that mentions backup expiry. Open decision for the founder (OQ-ENV-1).

## 5. Data separation rules

| ID | Rule | SEC reference |
|----|------|---------------|
| OPS-001 | Real documents never in git, never in CI logs or artifacts, never in test fixtures, never in screenshots, issue trackers or support tickets. | SEC-INV-010, SEC-INV-014 |
| OPS-002 | Each environment has its own database, bucket, encryption keys, LLM API key, email key and secrets. No credential is valid in two environments. Before any third-party pilot, ENV-PROD sits in a separate account/project from the other environments. | SEC-REQ-013, SEC-REQ-029 |
| OPS-003 | ENV-STAGING is built only from migrations plus synthetic seed data. It is never populated from a production dump or restore. Restore tests of production backups run in a quarantined restore target (backup-and-restore.md OPS-120), not in staging, and are destroyed afterwards. | SEC-INV-014 |
| OPS-004 | Any environment that ever held real own/family data is treated as ENV-PROD for retention purposes (backup expiry applies). | RET-010, SEC-INV-015 |
| OPS-005 | Seed and fixture data is generated with invented names, invented account numbers, and PAN/Aadhaar-shaped strings in an invalid or clearly fake range, and carries a SYNTHETIC label (legal-parameters-by-stage low-cost step). A CI check rejects fixture files without the label (ci-cd.md OPS-025). | PRIV-R08, OQ-04 in security-principles |
| OPS-006 | Production access from the founder's laptop is by the app (as a user) or by time-boxed, logged operator access with consent (SEC-REQ-019). No bulk export of production data to a laptop. | SEC-REQ-019, SEC-REQ-029 |
| OPS-007 | LLM calls from ENV-LOCAL, TEST and STAGING use separate API keys with low spend caps; ENV-TEST uses a recorded or stubbed provider so CI never sends data out. | SEC-REQ-026 |

## 6. Secret injection

| ID | Requirement | Option set (pending A05 ADR) |
|----|-------------|------------------------------|
| OPS-008 | Secrets are injected at runtime from the host's secret store or protected environment configuration, never baked into images or committed files. | Host-native secret/config store (lowest effort); a dedicated secrets manager (later). |
| OPS-009 | CI to cloud authentication uses short-lived federated credentials where the platforms support it, not stored access keys. | OIDC federation (preferred); if unavailable, a scoped deploy key with expiry and a rotation date. |
| OPS-010 | Local development uses an untracked local environment file containing only ENV-LOCAL secrets (the local LLM key with spend cap, a local database password). It is excluded from version control and from backups that leave the machine. | Password manager as the source of record. |
| OPS-011 | Per-environment secret inventory exists: name, purpose, environment, owner, created date, rotation date. Stored in the password manager, not in git. | A short table is enough. |
| OPS-012 | Rotation procedure is written (RB-004 in [incident-runbooks.md](incident-runbooks.md)) and exercised once before the first third-party pilot. | SEC-REQ-013 |

## 7. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| ENV-D01 | Four environments, but ENV-STAGING is destroyable on demand. | WA | A permanent staging costs money and attention a student cannot afford; the destroy-and-recreate habit also exercises disaster recovery. |
| ENV-D02 | ENV-TEST and ENV-STAGING never hold real data of any kind. | WA | Simplest rule to verify. |
| ENV-D03 | Own/family real-document runs start local-only. | WA | Avoids the backup/delete conflict and reduces the places real data lives. |
| ENV-D04 | Separate accounts/projects for ENV-PROD before the third-party pilot, not before own/family runs. | WA | Account sprawl is overhead at stage zero; blast-radius separation matters once third-party data arrives. |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier | Implements |
|----|-------------|----------------------|------|-----------|
| OPS-001..007 | Data separation rules above | Inspection record listing each environment, its storage, keys and data source; fixture-label check green; no shared credential found | Own/family run: OPS-001, 005, 006(local part), 010; T1: all | SEC-REQ-029, SEC-INV-014 |
| OPS-008..012 | Secret injection and inventory | Secret scan clean; inventory exists; a planted test secret is caught; one rotation drill dated | T1 | SEC-REQ-013 |
| ENV-L01..L06 | D-014 hygiene implemented as a checklist | Dated checklist completed for each real-document session | Before first own/family run | D-014 |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ENV-K01 | Real family data leaks into git, logs or screenshots during development | OPS-001, OPS-005, ENV-L03, canary log scan |
| ENV-K02 | Laptop theft or malware exposes real documents and secrets (THR-009) | Disk encryption, hardware key, no cloud-synced real-document folder, SEC-REQ-031 checklist |
| ENV-K03 | Staging quietly becomes a production copy for debugging | OPS-003, restore target separate and short-lived |
| ENV-K04 | Founder skips the checklist when short of time | Keep the checklist to one page; make skipping visible (OPS-004 treats the environment as production) |
| ENV-K05 | LLM provider receives real own/family text with unverified terms | ENV-L04 gate; accept as D-014 residual; masking before every call (D-016) |

## 10. Dependencies and cross-references

- [ci-cd.md](ci-cd.md), [infrastructure-as-code.md](infrastructure-as-code.md), [observability.md](observability.md), [backup-and-restore.md](backup-and-restore.md), [release-and-rollback.md](release-and-rollback.md)
- [security-principles.md](../security/security-principles.md): SEC-INV-010, 014, 015; SEC-REQ-013, 015, 029, 031
- [privacy-and-retention.md](../security/privacy-and-retention.md): RET-010, PRIV-030
- [decision-log.md](../engineering/decision-log.md): D-010, D-014, D-016
- A05 ADRs (hosting, framework) decide the concrete platform; A16's synthetic fixtures feed ENV-TEST.

## 11. Open questions

- OQ-ENV-1 Local-only or ENV-PROD for the first own/family runs (section 4)?
- OQ-ENV-2 Which host and which India region, and does it offer separate projects cheaply (A05)?
- OQ-ENV-3 Is a design-partner demo on ENV-STAGING with synthetic data enough to teach the partner, or is a live sandbox needed?
- OQ-ENV-4 Does the founder keep a second device or a clean user profile for operator work (SEC-REQ-031)?

## 12. Verification method

Inspection of each environment's configuration against section 3 and section 5; fixture-label and secret-scan CI results; a canary-string scan of logs after a full workflow in each environment; a dated D-014 checklist per real-document session. No verification has occurred; all criteria are unmet until code and accounts exist.
