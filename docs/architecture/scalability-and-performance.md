# Scalability and Performance

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **PROPOSED only. Nothing has been measured; every number below is a planning guess, not a benchmark.**

## 1. Purpose and scope

Sets realistic sizing for a pilot of a handful of tenants and tens of documents a week, the limits and quotas that protect cost and availability (THR-019), and the signals that should trigger re-architecture. It deliberately avoids designing for scale the product does not have.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| ARCH-SC-A01 | Pilot: up to 3 families (T1 scope limit), perhaps up to 10 tenants in the first year. | Working assumption (security-principles s.7.2; mvp-scope) |
| ARCH-SC-A02 | Volume: 10 to 100 documents per week in total, each at most a few dozen pages, uploaded in bursts around the weekly cycle. | Hypothesis |
| ARCH-SC-A03 | Users: under 30 named users. Concurrent users: under 5. | Hypothesis |
| ARCH-SC-A04 | The slowest step is the LLM call (seconds to a few minutes per document); everything else is small. | Hypothesis |

## 3. Sizing and limits (all proposals to tune)

| Item | Proposal | Reason |
|------|----------|--------|
| Compute | One small VM, one web process, one or two worker processes | Load is trivial; simplicity wins (ARCH-PR-008) |
| Database | Smallest managed Postgres tier; a few GB of rows at most | Rows are small; documents are in object storage |
| Object storage | Tens of GB at most (hundreds of PDFs of a few MB) | Cheap; versioning for 35 days doubles at worst |
| Upload limit | 25 MB, 100 pages per file; 1 file per request initially | Bound parser and LLM cost; zip/PDF bomb limits also apply (SEC-REQ-006) |
| Per-tenant quota | e.g. 50 documents per day and 500 pages per day; configurable | SEC-REQ-026; stops cost abuse |
| Global LLM spend cap | Daily and monthly cap with alert at a fraction; value set once provider pricing is known | SEC-REQ-026 |
| Sandbox limits | Per-file CPU time, memory, output size, page count; kill on exceed | SEC-INV-011 |
| Job concurrency | 1 to 2 workers; per-tenant concurrency 1 | Fairness and cost |
| Retry policy | Few retries with backoff; dead-letter with alert | Avoid runaway spend |
| Interactive latency target (Hypothesis) | Pages render in about 1 to 2 seconds; processing a document completes within minutes, shown as a status | Review is human-paced |
| Availability | Best effort in working weeks; RPO 24 h, RTO 1 working day | ARCH-DP-A03; A18 to confirm |

## 4. What does not need scaling work

Caching layers, read replicas, queue brokers, search clusters, autoscaling, multi-region and CDN for dynamic content are not needed and are not designed. The database-backed queue (ADR-006) handles this volume by orders of magnitude.

## 5. Performance risks that do matter

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-SC-K01 | PDF page rasterisation is CPU- and memory-heavy and can starve the web process on a small VM. | Run in the sandbox/worker, not web; limit pages; render on demand with a short-lived cache; separate cgroup limits. |
| ARCH-SC-K02 | A large or pathological PDF stalls a worker. | Hard time and memory limits; kill and flag. |
| ARCH-SC-K03 | Runaway LLM spend through retries or loops. | Retry cap, spend cap, per-tenant quota, kill switch. |
| ARCH-SC-K04 | RLS adds per-query overhead and missing indexes on `tenant_id`. | Index (tenant_id, ...) on every table; measure on synthetic data at M1; negligible expected at this volume (Hypothesis). |
| ARCH-SC-K05 | Log volume costs. | Allowlisted logging; retention set deliberately (ADR-009). |

## 6. Triggers to revisit the architecture (conditions, not plans)

| Trigger | Response to evaluate |
|---------|----------------------|
| More than about 20 tenants, or more than about 500 documents per week sustained | Larger instance, dedicated worker host, review quotas. Still a monolith. |
| A customer demands data isolation stronger than shared-schema RLS | Database-per-tenant for that customer (ADR-003 revisit). |
| Sandbox saturation or a security finding in the PDF stack | Separate sandbox host or managed isolation (ADR-006 revisit). |
| Uptime requirement above best effort (paid SLA) | Second instance, managed container service, health-checked failover (ADR-007 revisit). |
| Second developer joins | Re-assess module boundaries and CI; possibly extract the worker as a service |
| Email ingestion or integrations enabled | New threat model and capacity review (integration-architecture s.3) |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-SC-R01 | Quotas and caps exist and are enforced server-side. | Quota exceed test returns a controlled error; alert fires (SEC-REQ-026). |
| ARCH-SC-R02 | A synthetic batch of 100 documents processes without manual intervention and without exceeding resource limits. | Dated test report (Hypothesis that the limits are sufficient). |
| ARCH-SC-R03 | Limits are configuration values, not code constants. | Configuration inspection. |

## 8. Decisions and rationale

ARCH-SC-D01 (Proposed) Stay on a single small host until a trigger in section 6 fires. Rationale: the founder's 10 hours a week are the scarcest resource (D-011), and each added component costs more of them than the traffic ever will.

## 9. Dependencies and cross-references

[system-overview.md](system-overview.md), [deployment-architecture.md](deployment-architecture.md), ADR-006, ADR-007, [threat-model.md](../security/threat-model.md) (THR-019).

## 10. Open questions

OQ-SC-01 Real document sizes and page counts (measure on the founder's own and family documents, D-014). OQ-SC-02 Which LLM latency and cost profile applies once a provider is chosen. OQ-SC-03 Whether pilots upload in weekly bursts (affects queue depth) or continuously.

## 11. Verification method

Synthetic load run at M4 and M5, measurements recorded with date and hardware; quotas tested. Not performed. No review has occurred.
