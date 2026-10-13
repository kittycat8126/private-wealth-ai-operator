# ADR-009: Observability (Logs, Metrics, Alerts, Audit Separation)

- **Status:** Proposed
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Not covered by D-016. Runbooks and alert handling are A18's; audit-event design is A15's ([audit-logging](../../security/audit-logging.md), may not exist yet).

## 1. Problem

Know when the system is broken, abused or leaking, with one part-time operator, without turning logs, traces or error reports into a copy of customer data (SEC-INV-010, SEC-REQ-014, DATA-029), and keep operational logs, security logs and the audit trail distinct.

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. Provider-native logs, metrics and alarms in the India region (default: the host's managed log service), structured logs from the application, external uptime ping with no payloads | Minimal vendors; retention configurable; query tools basic |
| B. SaaS observability or error tracking (examples: Datadog, Sentry, Grafana Cloud, New Relic) | Better UX; additional processor receiving telemetry; stack traces and local variables can leak values; region and DPA to verify |
| C. Self-hosted stack (Prometheus, Grafana, Loki) | Control; operations burden |
| D. Print to files on the VM only | Free; no alerting, lost on host failure |

## 3. Security implications

Telemetry is an exfiltration channel. Rules: structured logs with an allowlist of fields (event type, identifiers, status, durations, counts); redaction layer in the platform module (C-18); request and response bodies, document text, PDF passwords, tokens, prompts and completions never logged; error reports scrubbed; no third-party error tracker at T1 unless scrubbing is proven by canary scan. B increases the number of subprocessors and the cross-border question. The audit trail (SEC-REQ-012) is a separate append-only store (INSERT-only role) with a copy outside the production account at T2; it records actor, action, resource ID, outcome and time. Operator and customer-facing audit visibility are A15's.

Log retention: A14's RET-008 says 90 days for operational logs but D-013 flags that DPDP Rules (reported one year) and CERT-In (reported 180 days, in India) may require more, pending counsel. **Architecture treats retention as a configuration value with a proposed default of 365 days for security and audit logs, kept in the India region, until counsel answers** (Working assumption, cost small at this volume). Operational debug logs without identifiers may be shorter.

## 4. Operational complexity

A: low. B: low after setup but another account and scrubbing review. C: high. D: low but inadequate.

## 5. Cost (estimates)

A: a few dollars per month at pilot volume (estimate, unverified); log retention is the main driver. B: free tiers exist for several vendors (unverified), paid plans per host or per GB. C: VM resources and time.

## 6. Reversibility

High: logs go to stdout as structured events; the sink is configuration. Two-way door.

## 7. Selection and rationale

**Option A.** Minimal signals: (1) uptime check on a login page; (2) alarms on: worker failure rate, dead-letter queue depth, sandbox timeouts, authentication failure spikes, authorisation denial spikes (cross-tenant attempts), LLM spend against cap, backup failure, disk and memory on the VM. Keep alerts to roughly eight to avoid fatigue (ARCH-PR-014). A weekly founder review of denied-authorisation and operator-access events is proposed (SEC-REQ-019 visibility). Correlation IDs on each request and job, never derived from content.

## 8. Conditions to revisit

Alert volume or debugging needs outgrow native tools; a customer requires a specific security-monitoring product; counsel sets a different retention or location; a second operator joins; scrubbing for a third-party error tracker is proven and the benefit is clear.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR009-R1 | Log canary scan after a full workflow finds no document values, PAN/account numbers, passwords or tokens. | Dated scan (G-06) |
| ARCH-ADR009-R2 | Alarms in 7 exist and fire in a test. | Alert test records |
| ARCH-ADR009-R3 | Log and audit retention are configuration values with the current setting recorded. | Configuration inspection |
| ARCH-ADR009-R4 | Logs and metrics stay in the chosen region. | Region inspection |

## 10. Risks and mitigations

Developers add debug prints with values: redaction layer, CI scan. Log costs grow: retention and sampling policy. Alert fatigue: small alert set.

## 11. Open questions

OQ-ADR009-01 Counsel's retention duration and location (LEGAL-Q-006/008; D-013). OQ-ADR009-02 Who receives alerts when the founder is unreachable during exams? (A18.)

## 12. Dependencies and cross-references

[security-principles.md](../../security/security-principles.md) SEC-REQ-012/014, [privacy-and-retention.md](../../security/privacy-and-retention.md) RET-008, [decision-log.md](../../engineering/decision-log.md) D-013, [component-design.md](../component-design.md) C-16/C-18, ADR-007.

## 13. Verification method

Canary scans, alert tests, configuration inspection. Not done; no review has occurred.
