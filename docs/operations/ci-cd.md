# CI/CD and Build Integrity

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. Everything is PROPOSED; no repository, pipeline or code exists (VF). Tool names are options pending A05's ADRs. Nothing was run or tested. Where the A17 role (DevSecOps) is not a separate agent in Squad 2, this document carries those duties for the MVP.

## 1. Purpose and scope

Define a build, test and deploy pipeline a single founder can run at about 10 hours a week (D-011), with the minimum supply-chain and build-integrity controls from SEC-REQ-013, 020, 022 and 027, and the gates in SEC-REQ section 7 (G-06 especially). Release steps are in [release-and-rollback.md](release-and-rollback.md); environments in [environment-strategy.md](environment-strategy.md). A Git repository is not yet initialised (D-003 is an open decision); this document is conditional on that decision.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| CI-A01 | A hosted Git service with built-in CI is used; the repository is private. | WA |
| CI-A02 | One human (the founder) commits. Branch protection cannot require a second human reviewer. | VF (solo) / WA (tooling) |
| CI-A03 | Free or very low-cost CI tiers cover the MVP's build minutes. Not verified for any vendor. | HYP |
| CI-A04 | Dependencies are few (D-016: modular monolith, no extra queue service). | WA |

## 3. Pipeline outline

1. Developer push to a short-lived branch; pull request to `main` (even solo, so CI runs before merge).
2. CI on the pull request: install from lockfile, lint/type check, unit tests, security tests (authorisation matrix, two-tenant canary, injection corpus, upload samples, per SEC-REQ-027), secret scan, dependency audit, static analysis, IaC scan if IaC exists.
3. Merge to protected `main` only if required checks pass.
4. Build once on `main`; produce one immutable artifact (container image or bundle) tagged with the commit identifier; scan it; record its digest.
5. Deploy that same artifact to ENV-STAGING automatically; run smoke tests with synthetic data.
6. Promote the same artifact digest to ENV-PROD after a manual approval by the founder (protected environment). Never rebuild for production.
7. Post-deploy verification and rollback path: [release-and-rollback.md](release-and-rollback.md).

## 4. Repository and branch controls

| ID | Control | Priority | SEC reference |
|----|---------|----------|---------------|
| OPS-020 | `main` is protected: no direct pushes, no force pushes, no deletion; merge only through a pull request with required status checks green. | Must-have (before first line of production-bound code) | SEC-REQ-020, 027 |
| OPS-021 | Required reviews: not enforceable with one human. Compensate with a self-review checklist in the pull request template (diff checked for secrets, new dependency, new outbound call, logging of fields) and CI as the second reviewer. Mark clearly that this is not separation of duties (security-principles 7.4). | Must-have | THR-009 |
| OPS-022 | Founder's source-host account uses MFA with a hardware key; sessions and personal access tokens are limited, expiring and scoped. | Must-have | SEC-REQ-004, 031 |
| OPS-023 | Signed commits or signed tags for releases. | Later (nice-to-have; T2) | Build integrity |
| OPS-024 | Pre-commit hook plus CI check: secret patterns and files matching real-document patterns (PDF files outside the labelled fixture directory, files under the real-document folder name) block the commit. | Must-have before the first own/family real-document run | SEC-INV-010, D-014 |
| OPS-025 | CI check: every fixture file carries a SYNTHETIC label or manifest entry; unlabelled fixtures fail the build. | Must-have before fixtures exist | SEC-INV-014, OQ-04 |
| OPS-026 | Dependabot-style update pull requests are enabled but never auto-merged. | Must-have (alerts); auto-merge never for production dependencies | SEC-REQ-020 |

## 5. CI permissions and secrets

| ID | Control | Priority | SEC reference |
|----|---------|----------|---------------|
| OPS-030 | CI job token defaults to read-only; each job elevates only what it needs. | Must-have | SEC-REQ-020 |
| OPS-031 | Third-party CI actions/plugins are pinned to a full commit identifier, not a floating tag, and kept to a short list. | Must-have | SEC-REQ-020 ("pinned CI actions") |
| OPS-032 | Pull requests from forks and untrusted branches get no secrets. Since the repository is private and solo this is mostly a guard against future collaborators. | Must-have | SEC-REQ-013 |
| OPS-033 | Production deploy credentials exist only in the protected production environment and are released only to the deploy job after manual approval; prefer short-lived federated credentials (OPS-009) over stored keys. | Must-have by third-party pilot; stored scoped key acceptable for own/family stage with a rotation date | SEC-REQ-013 |
| OPS-034 | CI never receives real documents. ENV-TEST uses a stubbed or recorded LLM provider (OPS-007). CI logs are scanned by the same canary approach as application logs. | Must-have | SEC-INV-010, 014 |
| OPS-035 | CI build caches and artifacts contain no secrets and have short retention. | Must-have | SEC-REQ-013 |
| OPS-036 | A single deploy path exists. The founder's laptop cannot deploy to production directly except in an emergency procedure recorded in [release-and-rollback.md](release-and-rollback.md). | Must-have by third-party pilot | SEC-REQ-020 |

## 6. Scanning options and what a solo founder can run

All tools are options; selection follows A05's stack ADR. Effort is the founder's recurring attention, not setup time alone.

| ID | Control | Option examples (unverified for fit) | Recurring effort | Priority |
|----|---------|---------------------------------------|------------------|----------|
| OPS-040 | Secret scanning of working tree and history, with push protection where the host offers it | Host-native secret scanning; open-source scanners run in CI and pre-commit | Low: fix hits | Must-have (G-06; SEC-REQ-013) |
| OPS-041 | Dependency vulnerability alerts and audit of lockfile | Host dependency alerts; ecosystem audit command; open vulnerability-database scanner | Low-medium: triage weekly | Must-have (SEC-REQ-020) |
| OPS-042 | Lockfiles committed; installs fail if lockfile and manifest disagree; minimal dependencies; new dependency reviewed against a short checklist (maintainer, last release, licence, install scripts) | Ecosystem frozen/locked install modes | Low | Must-have |
| OPS-043 | Static analysis for the language (security-focused rules) | Host code-scanning; open-source rule engines | Medium: false positives | Must-have baseline ruleset, "zero unresolved high" per SEC-REQ-022 |
| OPS-044 | Container image or base-image scan | Open-source image scanners | Low | Must-have if containers are used; the base image is small and pinned by digest |
| OPS-045 | IaC and configuration scan | Open-source IaC scanners | Low once IaC exists | Later; becomes must-have when IaC exists for security settings ([infrastructure-as-code.md](infrastructure-as-code.md)) |
| OPS-046 | Dynamic scan (DAST) against ENV-STAGING with synthetic data | Open-source web scanners | Medium | Later; baseline once before third-party pilot (SEC-REQ-022) |
| OPS-047 | Software bill of materials generated per build | Build-tool plugins | Low | Later (nice-to-have; T2) |
| OPS-048 | Build provenance attestation and artifact signature verification at deploy | Host or build-tool attestation features | Medium | Later (T2) |
| OPS-049 | License scan | Open-source license checkers | Low | Later |

What the founder realistically does: pick the host's built-in features for 040, 041, 043 first because they need no maintenance; add scanners for containers and IaC only when those exist. Weekly 30-minute dependency and alert triage block (fits within 10 h/week; WA). Anything that produces more than a handful of findings per week is tuned or dropped rather than ignored.

## 7. Build integrity minimums (from A11 SEC-REQ)

| ID | Minimum | SEC reference | Priority |
|----|---------|---------------|----------|
| OPS-050 | Build from a clean checkout in CI, not from the laptop; production artifact built once and promoted by digest. | SEC-REQ-020 | Must-have by third-party pilot |
| OPS-051 | Lockfiles, pinned base image and pinned CI actions. | SEC-REQ-020 | Must-have |
| OPS-052 | Security tests run on every release candidate and a failing test blocks the release. | SEC-REQ-027 | Must-have |
| OPS-053 | Release record: commit, artifact digest, test run, approver, date. | SEC-REQ-025/027 | Must-have by third-party pilot |
| OPS-054 | No install scripts or build steps that download and run unpinned remote code; no `latest` tags in production. | SEC-REQ-020 | Must-have |

## 8. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| CI-D01 | Use the hosting platform's built-in features first; add tools only when a gap is shown. | WA | Fewer accounts and less glue code for one person. |
| CI-D02 | Pull requests even when solo. | WA | Runs CI before merge, leaves a record, enables protected `main`. |
| CI-D03 | Manual approval for production deploy; automatic for staging. | WA | One click is cheap and makes the founder consciously start each production change. |
| CI-D04 | Defer SBOM, signing and provenance to T2. | HYP | High effort for one person; the first threat is secrets and dependencies, not nation-state build tampering. Revisit if a customer or counsel asks. |

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-020..026 | Repository controls | Settings screenshot or export shows protections; a direct push to `main` is refused (test); unlabelled fixture fails CI | T1 (OPS-024/025 before own/family run) |
| OPS-030..036 | CI permissions | Workflow files inspected; a pull request from a fork-like branch cannot read a planted secret; deploy credential unavailable without approval | T1 |
| OPS-040..044 | Scanning | A planted test secret and a planted known-vulnerable dependency are caught; scan green on full history (G-06) | T1 |
| OPS-050..054 | Build integrity | Release record exists; production runs the digest that passed staging | T1 |

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| CI-K01 | Compromised dependency or CI action runs in the pipeline | Pinning, few dependencies, read-only token, no secrets in PR builds, production credentials only after approval |
| CI-K02 | Alert fatigue; scanners ignored | Weekly triage cap; tune or drop noisy tools; track unresolved highs |
| CI-K03 | Hosted CI outage blocks an emergency fix | Documented emergency path in release-and-rollback; prior artifacts retained for rollback |
| CI-K04 | Solo self-approval hides mistakes | Checklist plus automated checks; external review before T2 (SEC-REQ-028) |
| CI-K05 | Repository credential theft gives attacker deploy path | OPS-022 hardware key, OPS-033 approval gate, deploy token scope |

## 11. Dependencies and cross-references

[environment-strategy.md](environment-strategy.md), [infrastructure-as-code.md](infrastructure-as-code.md), [release-and-rollback.md](release-and-rollback.md), [incident-runbooks.md](incident-runbooks.md) (RB-004 secret leak); [security-principles.md](../security/security-principles.md) (SEC-REQ-013, 020, 022, 027; G-06); [threat-model.md](../security/threat-model.md) (THR-011, THR-009); A05 (stack and host), A16 (test suites and synthetic fixtures); D-003 (repository initialisation).

## 12. Open questions

- OQ-CI-1 Which Git host (depends on D-003 and A05)?
- OQ-CI-2 Is the free CI tier enough, and are its logs retained longer than we want (OPS-035)?
- OQ-CI-3 Will counsel or a pilot customer require an SBOM or signed builds earlier than T2?
- OQ-CI-4 Does the founder want an external friend or mentor as a read-only second reviewer, accepting that this person must not see customer data?

## 13. Verification method

Review of repository and workflow settings against this document; planted-secret and planted-vulnerability tests; a CI run record showing blocked merge on failing checks; an inspection that production runs a digest recorded in the release record. None has occurred.
