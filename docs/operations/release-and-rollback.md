# Release and Rollback

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; nothing has been built, released or rolled back (VF). Tool names are options pending A05's ADRs.

## 1. Purpose and scope

A release and rollback process for a single operator at about 10 hours a week (D-011): small, boring, reversible changes, gated by CI ([ci-cd.md](ci-cd.md)) and verified by a short checklist. Covers application releases, database migrations, configuration and model/prompt changes. Incident-driven changes follow [incident-runbooks.md](incident-runbooks.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| REL-A01 | One deployable artifact (modular monolith with web and worker modes, D-016). | WA |
| REL-A02 | Users are few and use the app weekly, so a short maintenance window is acceptable if announced. | WA |
| REL-A03 | The host can keep previous artifacts and redeploy one by digest. | HYP |
| REL-A04 | Extraction behaviour is changed by model, prompt or schema changes, which are releases too and may regress accuracy. | WA (A10) |

## 3. Release types and cadence

| Type | Examples | Path | Cadence |
|------|---------|------|---------|
| R1 Standard | Features, fixes | Pull request, CI, staging, manual approval, production | At most weekly; avoid the day before the weekly summary run |
| R2 Dependency/security patch | Updated library, base image | Same, with priority | As needed, within a week for high findings (target, proposal) |
| R3 Schema migration | New table or column | Expand-and-contract in two releases | With R1 |
| R4 Model/prompt/schema (LLM) | New prompt or model version | Same pipeline plus golden-set accuracy gate (A10/A16) | Rare, treated like a risky release |
| R5 Configuration/flag | Kill switch, quota | Config change recorded in change log | Any time |
| R6 Hotfix | Active incident | Shortened path, section 7 | Emergency |

Release freeze: no R1 or R4 releases in the 48 hours before the weekly summary run, in exam weeks declared by the founder, and during any open SEV-1/SEV-2 incident. Paused mode (DR-S06) is the alternative to unattended operation.

## 4. Release process

1. Pull request with the self-review checklist (ci-cd.md OPS-021): secrets, dependencies, logging fields, authorisation policy declared on new routes, migration reviewed.
2. CI green (security tests per SEC-REQ-027). No bypass.
3. Merge to protected `main`; build once; record digest (OPS-053).
4. Automatic deploy to ENV-STAGING; run migration on staging first; smoke test with synthetic data covering: login with MFA, upload, extraction to confirmation, weekly summary generation, kill-switch toggle, log canary scan (OPS-081).
5. Check release readiness list: previous artifact retained, rollback steps read, backup newer than 24 h, no open SEV-1/SEV-2, not in freeze.
6. Manual approval of production deploy; announce maintenance to active tenants if a pause is expected.
7. Deploy by digest. Watch dashboards for 30 minutes: error rate, queue depth, LLM errors, login success.
8. Post-release check using production-safe probes only (health endpoint, synthetic tenant). No testing with real tenants' data.
9. Record in the release record: date, commit, digest, migration identifiers, checks, rollback readiness.

## 5. Rollback

| ID | Requirement |
|----|-------------|
| OPS-180 | The previous two production artifacts are kept and deployable by digest. |
| OPS-181 | Rollback of the application is "redeploy previous digest"; target time under 15 minutes (proposal, measured on staging). |
| OPS-182 | Migrations follow expand-and-contract: a release never removes or renames a column that the previous version needs; destructive changes happen at least one release later. Application rollback therefore never needs a database restore. |
| OPS-183 | If data is wrongly changed by a release, use DR-S02 (point-in-time recovery into a quarantined target and repair) rather than rolling the production database back wholesale, then replay the deletion ledger (OPS-132). |
| OPS-184 | Kill switches (KS-01..KS-09) and feature flags are the first response to a misbehaving feature; they do not require a deploy. |
| OPS-185 | LLM model/prompt rollback: prompt and model versions are pinned per release and recorded in extraction metadata (no content), so a rollback restores the earlier behaviour; documents extracted by a bad version are listed by version for re-extraction (RB-003). |
| OPS-186 | Rollback triggers (any one): login or upload failing for any tenant, authorisation test failing in production smoke test, queue depth growing without drain for 30 minutes, any cross-tenant canary failure (also RB-001), or a log canary hit. |
| OPS-187 | After any rollback the cause is written down within 24 hours and a fix goes through the normal pipeline. |

## 6. Migrations and data safety

- Each migration is replayed on an empty database in CI and on a copy of synthetic data in staging (OPS-062).
- Backup is verified fresh before any migration touching customer tables (backup-and-restore.md).
- Data-changing scripts run first on staging, are idempotent and logged by identifier; they never print row contents.
- Deletion logic changes are tested with the deletion canary (SEC-REQ-017) before release.

## 7. Hotfix and emergency path

If CI or the usual path is unavailable during a SEV-1: the founder may deploy a known prior artifact (rollback) manually with the production deploy credential from the password manager, then records the use in the incident log and rotates that credential after the incident (ci-cd.md OPS-036). A new, untested build is not deployed manually unless the only alternative is data exposure; in that case use KS-06 (pause) instead. This keeps the one tool that bypasses controls rare and visible.

## 8. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| REL-D01 | Weekly-at-most cadence with freeze rules. | WA | Matches founder capacity and weekly product rhythm. |
| REL-D02 | Expand-and-contract migrations so rollback never means restore. | WA | Restores are slow and risk resurrecting deleted data. |
| REL-D03 | LLM changes are releases with a regression gate. | WA | Wrong-extraction risk (THR-017). |
| REL-D04 | No automated progressive rollout (canary, blue-green) now. | HYP | Few tenants; kill switches suffice. Revisit at T2. |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-180..187 | Rollback ready | Rollback rehearsed on staging with timing; migration compatibility check passes; kill switches verified | T1 |
| OPS-190 | Release record per production deploy | Record exists for each deploy | T1 |
| OPS-191 | Release checklist and freeze rules published in the repository | Inspection | Before first production deploy |
| OPS-192 | Production smoke test uses a synthetic sentinel only | Test run on staging; no real data in the probe | T1 |

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| REL-K01 | Rushed release before a customer demo | Freeze rules; staging demos |
| REL-K02 | Destructive migration blocks rollback | OPS-182 |
| REL-K03 | LLM prompt change quietly lowers accuracy | R4 gate, version pinning, RB-003 |
| REL-K04 | Founder skips checklist when tired | Short list; CI enforces what can be enforced |
| REL-K05 | Manual emergency deploy bypasses controls | Section 7 limits and logs it |

## 11. Dependencies and cross-references

[ci-cd.md](ci-cd.md), [incident-runbooks.md](incident-runbooks.md), [backup-and-restore.md](backup-and-restore.md), [disaster-recovery.md](disaster-recovery.md), [environment-strategy.md](environment-strategy.md), [observability.md](observability.md); [security-principles.md](../security/security-principles.md) SEC-REQ-020, 025, 027; A05 (deployment ADR), A10 (model/prompt versioning), A16 (regression suites).

## 12. Open questions

- OQ-REL-1 Does the chosen host support deploy-by-digest and keep previous artifacts (A05)?
- OQ-REL-2 Should customers be warned about maintenance windows by email or in-app only (content policy, SEC-REQ-010)?
- OQ-REL-3 What release delay is acceptable for security patches given the founder's schedule?

## 13. Verification method

Staging rehearsal of release and rollback with timings, migration compatibility test, inspection of release records, kill-switch tests. None run.
