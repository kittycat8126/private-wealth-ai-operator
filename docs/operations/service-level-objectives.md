# Service Level Objectives

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. Every target below is a PROPOSAL derived from the product's need, not an industry benchmark and not a promise to customers. No measurements exist. Targets are revised after the first pilot weeks.

## 1. Purpose and scope

Set measurable reliability and integrity objectives for the MVP, based on the real need: a CA or family reviews uploaded documents and a weekly "due / new / changed / needs decision" page (mvp-scope; FOUNDER_CONTEXT). Usage is weekly, not real-time. Objectives therefore emphasise correctness, timeliness of the weekly summary and no data loss over high availability. Signals come from [observability.md](observability.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| SLO-A01 | Users upload in bursts around when notices arrive and review weekly. | HYP (no interviews yet) |
| SLO-A02 | A one-day delay in processing is tolerable if the due-date summary is complete and correct before the user's weekly review. | HYP |
| SLO-A03 | The founder cannot staff a 24x7 service (D-011). | AD |
| SLO-A04 | A formal error budget policy is too heavy for one person; objectives guide alerts and release freezes instead. | WA |

## 3. Objectives

| ID | Objective | Indicator | Target (proposal) | Window | Rationale | Alert link |
|----|-----------|-----------|-------------------|--------|-----------|------------|
| SLO-001 | Availability of login, upload and dashboard | Share of successful external synthetic checks every 5 minutes | At least 99% of checks succeed (about 7 hours of failed checks per 30 days) | Rolling 30 days | Weekly use; 99% avoids false precision. Raise only if pilots show harm. | Digest; page after 4 consecutive hours down |
| SLO-002 | Processing latency | Time from accepted upload to "ready for confirmation" or "needs attention" | 95% within 1 hour; 100% within 24 hours | Rolling 30 days | User reviews weekly; same-day is enough. Starting figures to be replaced with measured medians. | Digest; page if the oldest job is older than 24 h |
| SLO-003 | Weekly summary on time | Weekly summary generated for every active tenant by the scheduled time (default proposal: before the start of the Indian working day on the agreed weekday; time to be set with pilots) | 100% of weeks for all active tenants, or the user is notified of the delay before the deadline | Each week | The summary is the product's promise | Dead man's switch (OPS-104); page |
| SLO-004 | LLM extraction call reliability | Share of document extractions that finish without a provider error after retries | At least 98% | Rolling 30 days | Provider outages are outside control; retries and queue absorb them | Digest |
| SLO-005 | Integrity of presented values | Count of events where an unverified or failed-validation value was shown as confirmed or as "due" | 0 | Continuous | SEC-INV-008, SEC-REQ-009; a single event is an incident (RB-003) | Page via test or report |
| SLO-006 | Backup freshness | Age of the newest restorable point | At most 24 hours (RPO proposal, DR-O01); a restore test completed within the last 90 days | Continuous | backup-and-restore.md | Page |
| SLO-007 | Recovery time | Measured time from decision to restore to service resumption in the latest drill | At most 48 hours (RTO proposal, DR-O02) | Per drill | Set from need; replaced by measured values | Drill result |
| SLO-008 | Deletion completion | Share of deletion requests verified complete across primary stores within 30 days | 100% | Rolling | RET-014, SEC-INV-015 | Digest at day 21; page at day 28 |
| SLO-009 | Tenant isolation canary | Failures of scheduled cross-tenant canary | 0 | Continuous | SEC-INV-003 | Page |
| SLO-010 | Security signal handling | Time from PAGE-SEC to acknowledgement by the founder | Within 1 hour when awake; reported six-hour legal clock noted (to confirm with counsel) | Per incident | Honest about capacity | Process measure |
| SLO-011 | Log hygiene | Canary-string leaks into logs, traces, errors, CI output | 0 | Every release plus weekly | SEC-INV-010 | Block release |
| SLO-012 | Cost guardrail | Monthly spend vs budget | Within the soft cap; never beyond the hard cap | Calendar month | cost-management.md | Page at hard cap |

## 4. What is deliberately not an objective

- Sub-second latency, throughput at scale, multi-region availability: no evidence of need, high cost.
- A public uptime promise or customer SLA: needs counsel (LEGAL-Q-013) and measured history.
- Extraction accuracy (MVP-S2 in [mvp-scope.md](../product/mvp-scope.md)) is a product metric measured offline by A10/A16, not an operational SLO. SLO-005 only guards presentation integrity.

## 5. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| SLO-D01 | Few objectives, mostly about timeliness and integrity. | WA | One person can watch about a dozen indicators, not fifty. |
| SLO-D02 | Revisit all numbers after four pilot weeks of real measurements. | WA | No invented benchmarks. |
| SLO-D03 | Misses lead to action, not formal budgets: two consecutive SLO-001/002/003 misses freeze feature releases until fixed. | WA | Lightweight policy. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-300 | Every SLO has a defined indicator query or test and a dashboard panel | Panel shows data after a scripted run | T1 |
| OPS-301 | Monthly SLO review of 20 minutes recorded with misses and actions | Review note exists | T1 onward |
| OPS-302 | Targets labelled HYP until 4 weeks of data exist | Doc updated with measured values | Post-pilot |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| SLO-K01 | Targets guessed too tight or too loose | SLO-D02; labelled proposals |
| SLO-K02 | Targets leak into customer promises | DR-D02; counsel review of pilot terms |
| SLO-K03 | Indicators miss real harm (silent wrong summaries) | SLO-005, SLO-003 dead man's switch, user reports |

## 8. Dependencies and cross-references

[observability.md](observability.md), [disaster-recovery.md](disaster-recovery.md), [backup-and-restore.md](backup-and-restore.md), [cost-management.md](cost-management.md), [incident-runbooks.md](incident-runbooks.md); [mvp-scope.md](../product/mvp-scope.md); [security-principles.md](../security/security-principles.md); [privacy-and-retention.md](../security/privacy-and-retention.md) RET-014.

## 9. Open questions

- OQ-SLO-1 What weekly deadline matches how CA firms actually work (customer interviews)?
- OQ-SLO-2 Is 24-hour worst-case processing acceptable around capital-call due dates?
- OQ-SLO-3 Will pilot users want any status page or notification channel?

## 10. Verification method

Indicator queries run against telemetry; monthly review notes; drills for SLO-006/007; scripted failure injection on staging. No measurements yet.
