# Observability: Logs, Metrics, Traces and Alerts

- **Status:** Draft
- **Owner:** A18 (Site Reliability, DevSecOps and Observability Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-06

Labels: VF = Verified fact, WA = Working assumption, HYP = Hypothesis, OD = Open decision, AD = Approved decision. PROPOSED only; no code or monitoring exists (VF). Tool names are options pending A05's ADRs. Nothing was run.

## 1. Purpose and scope

Specify telemetry that lets one founder know the service is healthy, the pipeline is producing correct and timely output, and security-relevant events are visible, without ever capturing document content, tokens or unnecessary identifiers (SEC-INV-010, SEC-REQ-014). Out of scope: the security audit trail design, owned by A15 in [audit-logging.md](../security/audit-logging.md); this document keeps operational telemetry separate from it and states the boundary (section 3).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| OBS-A01 | There is one on-call person, the founder, who is also a student and cannot respond at all hours. | AD (D-011) / VF |
| OBS-A02 | Usage is weekly and batch-like; real-time monitoring is not a product need (FOUNDER_CONTEXT: weekly summary). | WA |
| OBS-A03 | Any hosted monitoring or error-tracking tool is a subprocessor that must pass the PRIV-030 diligence before receiving data from ENV-PROD, and residency of telemetry is a counsel question (PRIV-040). | WA |
| OBS-A04 | Free tiers of monitoring tools suffice for the pilot. Not verified. | HYP |

## 3. Telemetry classes and boundary with the audit trail

| Class | Purpose | Retention proposal | Content rule |
|-------|---------|-------------------|--------------|
| Operational logs (app, worker, platform) | Debug and health | OD, see 8.3; proposal 30 days hot, remainder per D-013 resolution | Allowlisted fields only (section 4) |
| Metrics | Trend and alert | 13 months of aggregates (WA; aggregates carry no identifiers) | Counters and timings, no free text |
| Traces (optional, later) | Latency analysis | 7 days | Span names and timings only; no attributes carrying content |
| Error reports | Fix defects | 30 days | Scrubbed messages, no request bodies, no variable dumps |
| Security audit trail | Evidence of who did what | Per A15 and counsel (RET-008, D-013) | Owned by A15; append-only; identifiers not content |
| LLM call telemetry | Cost and reliability | Same as operational logs | Model name, token counts, latency, status code, schema-valid flag; no prompt, no response text (RET-006) |

## 4. Never-capture list and log allowlist

| ID | Rule | SEC reference |
|----|------|---------------|
| OPS-070 | Logs are structured and every field must be on an allowlist. A field not on the list is dropped, not logged. | SEC-REQ-014 |
| OPS-071 | Allowlisted fields (proposal): timestamp (synchronised clock), environment, service, version, request/job correlation identifier, opaque tenant identifier, opaque document identifier, route name (not full URL with query), HTTP status, duration, job type, job state, retry count, error class, provider status code, token counts, byte and page counts, queue depth, rule/check identifiers. | SEC-REQ-014 |
| OPS-072 | Never captured, in any environment that can hold real data: document text or images, extracted values and summaries, file names and document titles, PDF passwords, session tokens, API keys, cookies, Authorization headers, full URLs with query strings, request or response bodies, email addresses, names, PAN, Aadhaar, account or folio numbers, LLM prompts and completions, IP addresses beyond what the audit trail needs (A15 decides). | SEC-INV-010, RET-006 |
| OPS-073 | Identifier minimisation: opaque internal identifiers only; never email or name as a log key. The mapping from opaque identifier to person lives only in the application database. | Principle 6 |
| OPS-074 | Error handling returns generic messages to users and logs error class plus correlation identifier; stack traces must not include local variable values. | SEC-REQ-022 |
| OPS-075 | URLs and signed download links never logged with their signature or token. | SEC-REQ-003 |
| OPS-076 | Platform and CDN access logs are configured to the same allowlist (query strings off) or kept off. | SEC-INV-010 |
| OPS-077 | Telemetry from ENV-LOCAL/TEST/STAGING uses separate projects or workspaces from ENV-PROD. | OPS-002 |

## 5. Core signals (what to measure)

| ID | Signal | Type | Why | Alert class |
|----|--------|------|-----|-------------|
| OPS-080 | Dashboard and upload endpoint availability, via an external synthetic check | Metric | SLO-001 | See 6 |
| OPS-081 | Log canary scan: after each release and weekly, a seeded unique string sent through a synthetic workflow must not appear in any log, trace or error report | Test | SEC-INV-010, SEC-REQ-014 | Block release |
| OPS-082 | Job queue depth, oldest-job age, failure count per job type | Metric | SLO-002 | Digest; page if stuck > threshold |
| OPS-083 | Document pipeline outcome counts: received, rejected by upload checks, extracted, schema-invalid, awaiting human confirmation, confirmed | Counters | SLO-002, SLO-005 | Digest |
| OPS-084 | Weekly summary run: scheduled, started, completed, number of tenants processed, failures | Metric | SLO-003 | Page if it did not complete by deadline |
| OPS-085 | LLM calls: count, error rate, latency, tokens, estimated spend per day per environment | Metric | SLO-004, cost guardrail | Page at hard cap, digest otherwise |
| OPS-086 | Authorisation denials, failed logins, MFA failures, session revocations, signed-link failures (counts, no identity beyond opaque identifier) | Counter | SEC-REQ-005, 012 | Page on burst |
| OPS-087 | Cross-tenant canary: scheduled test with two synthetic tenants on ENV-STAGING only; no sentinel tenant in ENV-PROD (SEC-INV-014). *Amended 2026-10-13 (phase-2 conflict 14).* Any cross-read is a failure | Test | SEC-INV-003 | Page immediately |
| OPS-088 | Database: connections, storage growth, replication or backup status, long queries | Metric | SLO-006 | Digest; page on backup failure |
| OPS-089 | Object storage: object count, total bytes, deletion events, policy changes | Metric | THR-012 | Page on policy change or mass delete |
| OPS-090 | Backup job success and age of newest restorable point | Metric | SLO-006, backup-and-restore.md | Page if older than threshold |
| OPS-091 | Deletion verification: scheduled job checks that requests older than the SLA have completed across stores (RET-014) | Metric | SLO-008 | Digest; page if overdue |
| OPS-092 | Certificate expiry and domain expiry | Metric | Availability | Digest at 30 days; page at 7 days |
| OPS-093 | Spend: provider and LLM billing against the budget guardrail | Metric | cost-management.md | Page at hard cap |
| OPS-094 | Dependency and image vulnerability findings count | Metric | ci-cd.md | Weekly digest |

Tracing is Later: with a modular monolith (D-016) correlation identifiers in structured logs are sufficient (WA).

## 6. Alerting a single on-call founder can bear

Principles: alert only on conditions that need a human action; every page has a runbook link; avoid duplicate alerts; weekly usage means most issues can wait for the next morning.

| Class | Meaning | Delivery | Response expectation (proposal, not a commitment) |
|-------|---------|----------|---------------------------------------------------|
| PAGE-SEC | Possible data exposure or compromise: cross-tenant canary failure, impossible-travel or burst of failed logins, operator-account login anomaly, secret-scanner hit on a deployed secret, storage policy change, mass deletion | Phone push or SMS to the founder, one channel, repeated until acknowledged | Acknowledge within 1 hour when awake; start RB-001/RB-002/RB-004/RB-006 triage. Quiet hours do not apply to PAGE-SEC except sleep (OPS-100 notes the CERT-In clock). |
| PAGE-OPS | Service-affecting: weekly summary missed, backups older than threshold, LLM hard spend cap reached, queue stuck, sustained outage | Phone push | Same business day |
| DIGEST | Everything else: error rates, vulnerability counts, cost trend, certificate expiry within 30 days, deletion SLA warnings | One email or chat message per day, plus a weekly review slot (30 minutes) | Next review |
| NONE | Informational | Dashboard only | n/a |

| ID | Requirement | SEC reference |
|----|-------------|---------------|
| OPS-100 | Alert routing is documented, and the founder tests the PAGE path monthly. The CERT-In six-hour reporting clock (reported, unverified, counsel to confirm) starts when the founder becomes aware, so an unacknowledged PAGE-SEC at night is a legal-clock risk (OQ-OBS-2). | SEC-REQ-025 |
| OPS-101 | At most 3 distinct PAGE rules active at launch of the own/family stage; add rules only when an incident shows the need (alert budget). | Solo-founder reality |
| OPS-102 | Maintenance and exam mode: the founder can set a time-boxed "reduced attention" state; in that state the product is placed in read-only or paused mode rather than left unobserved (see disaster-recovery.md DR-S06). | THR-009 |
| OPS-103 | An external uptime check from a separate provider than the host, covering login page and a health endpoint that returns no data. | SLO-001 |
| OPS-104 | A "dead man's switch": the weekly summary job sends a heartbeat to the external monitor; absence pages PAGE-OPS. | SLO-003 |
| OPS-105 | The monitoring account has MFA and hardware key, and its tokens are in the secret inventory. | SEC-REQ-004, 013 |

## 7. Decisions and rationale

| ID | Decision (proposed) | Label | Rationale |
|----|---------------------|-------|-----------|
| OBS-D01 | Correlation identifiers, structured logs, metrics and a daily digest; no tracing initially. | WA | Smallest useful set for a monolith. |
| OBS-D02 | Allowlist, not blocklist, for log fields. | WA | Redaction by pattern fails on unknown formats; allowlist fails safe. |
| OBS-D03 | Error-tracking vendors receive only scrubbed events, or are not used in ENV-PROD until PRIV-030 diligence is done. | WA | Third-party telemetry is a common leakage path (PRIV-040 item 4). |
| OBS-D04 | Security alerts page; most operational alerts digest. | WA | One person, weekly workload. |

### 7.1 Open decision: log retention conflict (D-013) flagged for counsel

| Source | Reported duration | Status |
|--------|------------------|--------|
| A14 RET-008 (operational logs) | Configuration value, default 365 days for security and audit logs pending counsel (amended 2026-10-13, phase-2 conflict 8) | Working assumption, labelled open |
| CERT-In Directions of 28 April 2022 (reported via A21/LAW-014) | 180 days rolling, ICT logs, possibly in India; incident reporting within 6 hours | Reported, unverified against the official text |
| DPDP Rules 2025 (reported, A21/D-013) | One year for certain logs | Reported, unverified; processor duties not confirmed |

A18's working proposal until counsel answers (LEGAL-Q-006, LEGAL-Q-008): because logs here carry no content and only opaque identifiers, retaining security-relevant logs (authentication, authorisation, access, admin and configuration events, platform audit logs) for at least 180 days is low in privacy cost, and extending to one year costs little; high-volume debug logs stay at 30 days. This is not a legal conclusion. Counsel decides applicability, durations and location. Until then, design the log store so that retention is a configuration value, and do not delete security logs sooner than 180 days. RET-008 and A21's note should be reconciled by A14/A21; A18 does not edit those files.

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Tier |
|----|-------------|----------------------|------|
| OPS-070..077 | Content-free telemetry | Canary-string scan of logs, traces, error reports and CI logs after a full synthetic workflow finds nothing; a field outside the allowlist is dropped (unit test) | Own/family run (local log scan); T1 (all) |
| OPS-080..094 | Core signals exist | Each signal observable on a dashboard after a scripted workflow | T1 |
| OPS-100..105 | Alerting works for one person | Monthly test page received; a simulated stuck queue produces the expected class; alert count within budget | T1 |
| OPS-087 | Cross-tenant canary scheduled | Planted cross-read in a test build fires PAGE-SEC | T1 (G-01 support) |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| OBS-K01 | A developer adds a debug log with content | Allowlist drop; canary scan blocks release; code review checklist |
| OBS-K02 | Monitoring vendor receives personal data | OBS-D03; diligence; scrubbing; separate projects |
| OBS-K03 | Alert fatigue or missed page during exams | Alert budget; reduced-attention mode; weekly digest |
| OBS-K04 | Logs too short for regulatory or forensic need | Security logs kept at least 180 days pending counsel; retention is configuration |
| OBS-K05 | Logs too long create a new data store to protect | Content-free rule; access limited to the founder; deletion at end of configured period |
| OBS-K06 | Clock drift weakens evidence | Synchronised time source on all hosts (CERT-In reportedly requires NTP sync; to confirm) |

## 10. Dependencies and cross-references

[service-level-objectives.md](service-level-objectives.md), [incident-runbooks.md](incident-runbooks.md), [backup-and-restore.md](backup-and-restore.md), [cost-management.md](cost-management.md); [audit-logging.md](../security/audit-logging.md) (A15); [security-principles.md](../security/security-principles.md) SEC-REQ-012, 014, 025, 026; [privacy-and-retention.md](../security/privacy-and-retention.md) RET-006, RET-008; [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md) and [constitutional-and-statutory-map.md](../legal/constitutional-and-statutory-map.md) (LAW-014); [decision-log.md](../engineering/decision-log.md) D-013.

## 11. Open questions

- OQ-OBS-1 Which monitoring and error tools, and are they hosted in India (A05, counsel)?
- OQ-OBS-2 How does a solo founder meet a reported six-hour reporting clock when asleep or in an exam? Counsel to confirm whether the clock and applicability exist at all.
- OQ-OBS-3 Is IP address logging needed for the audit trail, and is it personal data here (A15, counsel)?
- OQ-OBS-4 (closed 2026-10-13, phase-2 conflict 14) A sentinel tenant in ENV-PROD is forbidden to stay consistent with SEC-INV-014; the canary runs in staging. Reopen only with an explicit SEC-INV-014 amendment.

## 12. Verification method

Canary scan, allowlist unit test, scripted workflow to populate dashboards, monthly test page, simulated failures for each PAGE rule. Not yet executed.
