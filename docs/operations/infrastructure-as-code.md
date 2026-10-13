# Infrastructure as Code

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; no infrastructure or code exists (VF). Tool names are options pending A05's ADRs. Nothing was run.

## 1. Purpose and scope

Decide how much infrastructure-as-code (IaC) is justified for one founder at about 10 hours a week (D-011) running a small footprint (D-016): one web app, one job worker, PostgreSQL, one object bucket (plus a separate backup location), a secret store, DNS/TLS, and monitoring. The goal is not elegance. It is (1) reviewable security settings, (2) the ability to rebuild after a disaster ([disaster-recovery.md](disaster-recovery.md)), and (3) keeping staging and production from drifting.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| IAC-A01 | The total resource count is small (tens, not hundreds) in the first year. | WA |
| IAC-A02 | A managed platform with a console and a command-line client is used (A05 decides). | WA |
| IAC-A03 | IaC state files would themselves contain sensitive values (resource identifiers, sometimes secrets) and need protection. | VF (general property of common IaC tools; not tool-verified here) |
| IAC-A04 | Learning a new IaC tool consumes scarce hours. | WA |

## 3. Minimum now / later split

| ID | Item | Now (own/family stage) | Before third-party pilot | Later (T2 / growth) |
|----|------|------------------------|--------------------------|---------------------|
| OPS-060 | Resource inventory | A one-page written inventory of every cloud resource, account, region, owner, cost center (the founder), and the setting list that matters for security (public access blocked, encryption on, deletion protection, backup retention). Kept in the repository as a document with no secrets. | Same, reviewed at each change | Replaced by code as source of truth |
| OPS-061 | Application config | Environment variables and feature flags listed in the repository as names only (no values), with per-environment values in the secret/config store | Same | Same |
| OPS-062 | Database schema | Versioned migrations in the repository from day one (not IaC, but the same reproducibility idea) | Same, plus migration dry-run on ENV-STAGING | Same |
| OPS-063 | Security-critical settings as code | Not required if the platform's defaults are verified and the checklist (OPS-060) is signed | Required for: storage bucket access policy and versioning, backup location and its separate credentials, database public-access setting, IAM roles and CI deploy role, TLS policy, alert rules. Declared in code, scanned by the IaC scanner (ci-cd.md OPS-045), changed via pull request. | Entire environment |
| OPS-064 | Staging/production parity | Staging is built manually from the same checklist | Staging and production created from the same code with a small set of variables (size, name) | Same |
| OPS-065 | IaC state protection | n/a | State stored in an encrypted remote backend with versioning, access limited to the founder's admin identity; state never in git (it can contain secrets) | Separate state per environment; locking |
| OPS-066 | Drift detection | Monthly manual comparison of the inventory with the console (15 min) | Scheduled plan-only run that reports drift; no auto-apply | Automated alert |
| OPS-067 | Change process | Console change allowed but recorded in a change log line (date, what, why) | Console changes to IaC-managed resources are forbidden except in an incident, then reconciled within a week | Same |
| OPS-068 | Rebuild proof | Written recreate steps; not exercised | Recreate ENV-STAGING from code once and time it; this feeds the RTO estimate (SLO-007) | Annual rebuild drill |

Rationale: for a single operator, code that nobody else reads adds review value only when it is scanned by tools and when it makes disaster recovery faster. Those two benefits arrive with the third-party pilot, so full IaC is a Before-pilot item for security settings, and a Later item for everything else (WA).

## 4. Option space (no choice made)

| Option | Fit for one founder | Cost of ownership | Note |
|--------|--------------------|-------------------|------|
| Platform-native declarative config (the host's own config file) | High if the host supports it | Low | Reduces tool count; lock-in risk (D-016 portability aim). Depends on A05's host ADR. |
| General-purpose IaC tool (open-source HCL-style or general-language) | Medium | Medium: state, provider upgrades, learning curve | Scanner ecosystem is good. Use only for the security-critical subset first. |
| Cloud-vendor-native templates | Medium | Medium | Ties to the vendor. |
| Console only plus checklist | High now, weak later | Lowest now | Acceptable for the own/family stage only. |

## 5. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| IAC-D01 | Console plus a written checklist and migrations for the own/family stage. | WA | Smallest hours; the data at risk is the founder's own family's. |
| IAC-D02 | IaC for the security-critical subset before any third-party pilot. | WA | Makes SEC-REQ-015/016 settings reviewable and scannable; speeds rebuild. |
| IAC-D03 | No modules, wrappers or multi-account frameworks. | WA | One founder, tens of resources. |
| IAC-D04 | IaC state and any plan output are treated as C4-adjacent (secrets possible); never pasted into chats, tickets or CI logs. | WA | SEC-INV-010. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-060 | Inventory exists and is current | Inventory matches console on a dated review | Own/family run |
| OPS-062 | Migrations versioned and replayable on an empty database | Fresh database reaches current schema in CI | Before first deploy |
| OPS-063 | Security-critical settings declared and scanned | Scanner green; deliberate misconfiguration (public bucket) is caught in a test branch | T1 |
| OPS-065 | State protected | State backend is private, versioned; secret scan on repository finds no state | T1 if IaC used |
| OPS-068 | Rebuild time known | Dated record of staging rebuild time | T1 |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| IAC-K01 | IaC tooling consumes hours that should go to product validation | Subset-only scope; defer full IaC |
| IAC-K02 | Console drift silently disables encryption or opens a bucket | Monthly review; deletion and public-access protections; alerts on configuration changes where the platform offers them |
| IAC-K03 | State file leak | OPS-065; secret scan; never commit |
| IAC-K04 | Over-privileged IaC deploy role becomes an attack path (THR-012) | Separate role for IaC apply; no delete rights on the backup location (backup-and-restore.md OPS-112) |

## 8. Dependencies and cross-references

[environment-strategy.md](environment-strategy.md), [ci-cd.md](ci-cd.md), [backup-and-restore.md](backup-and-restore.md), [disaster-recovery.md](disaster-recovery.md); [security-principles.md](../security/security-principles.md) SEC-REQ-015, 016, 020; A05's hosting ADR; A15's [secure-file-handling.md](../security/secure-file-handling.md) for bucket policy requirements.

## 9. Open questions

- OQ-IAC-1 Which host, and does it have native declarative config (A05)?
- OQ-IAC-2 Does the founder already know an IaC tool, which would lower the cost materially?
- OQ-IAC-3 Is a second cloud account affordable for the backup location before the third-party pilot (cost-management.md)?

## 10. Verification method

Inspect the inventory against the console; run the IaC scanner on a deliberately misconfigured branch; time a staging rebuild; confirm state is not in git by a history secret scan. None has occurred.
