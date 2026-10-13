# Performance and Load Testing

- **Status:** Draft
- **Owner:** A16
- **Last updated:** 2026-10-13

Labels as in [testing-strategy.md](testing-strategy.md). All tests **PROPOSED, not run**. Numbers below are hypotheses for the founder to accept (OPEN), not measurements.

## 1. Purpose and scope

Show that the MVP is fast enough and cheap enough at the realistic pilot load, and that abuse (flooding, bombs, runaway spend) is contained (TEST-500 to TEST-599). The product is a weekly workflow for a few families, so throughput is small; the risks are latency of one slow LLM call, cost, a noisy neighbour and queue loss. Tool choice is deliberately left open (a small script is enough). Not in scope: capacity planning beyond the pilot, soak tests, multi-region (SKIP-07, SKIP-10); service objectives and monitoring belong to A18.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| PERF-A01 | Pilot profile: up to 3 tenants (families); a CA user may span them; tens of documents per week in total (planning figure 40 per tenant per week); average 6 pages | HYP (no pilot data; D-004 unvalidated) |
| PERF-A02 | Peak: one tenant uploads 30 documents in 10 minutes (a weekly batch) | HYP |
| PERF-A03 | Upload limits (size, pages) are set by A05/A11; planning values 20 MB and 50 pages | OPEN |
| PERF-A04 | LLM call latency dominates processing time; the provider is a managed external service | WA |
| PERF-A05 | Low-cost hosting tier (D-016) with limited CPU and memory | WA |
| PERF-A06 | Performance tests run in E-STG with synthetic documents and the fake provider, plus one live-provider sample for cost and latency (TEST-309) | WA |

## 3. Workload model

| Profile | Definition | Use |
|---------|-----------|-----|
| P1 pilot | 3 tenants, 40 documents each per week spread over 5 days, weekly summary viewed by each user several times | Baseline (TEST-500) |
| P2 weekly batch | One tenant uploads 30 documents in 10 minutes while the other two work normally | TEST-501, 504 |
| P3 headroom | P1 x 3 | Single check that nothing breaks at three times the plan |
| P4 abuse | One tenant uploads hundreds of large or hostile files; or exceeds spend | TEST-504, 505, 180 |

Anything above P3 is skipped until a reopen condition in SKIP-10 occurs.

## 4. Tests

| Test | Description | Pass proposal (HYP) | Lvl | Gate |
|------|-------------|--------------------|-----|------|
| TEST-500 | P1 for a compressed week (time-scaled): record error rate, lost jobs, duplicates, p50/p95 of each step | 0 lost, 0 duplicated jobs, 0 unexpected errors | A2 | QG-011 |
| TEST-501 | P2 batch: upload accepted and document ready latency | Upload accepted p95 under 5 s for 10 MB; ready (extracted, awaiting confirmation) p95 under 5 min with the fake provider at 5 s latency; queue drains | A2 | QG-011 |
| TEST-502 | Sheet and weekly page generation with 500 confirmed rows over 4 weeks for one tenant | p95 under 3 s; page load under 2 s | A2 | QG-011 |
| TEST-503 | Boundary files: at the size and page limits, and limit+1 | At limit processed within resource limits; limit+1 rejected cleanly | A2 | QG-011 |
| TEST-504 | Noisy neighbour: tenant A submits 100 large documents; tenant B submits 5 normal documents at the same time | B's documents ready within 2x the baseline p95; A throttled with a clear message; no tenant data mixed | A2 | QG-011 |
| TEST-505 | Runaway spend: fake provider reports high token use; per-tenant and global caps trigger a hard stop and an alert; processing resumes after reset | Stop before cap plus one document; alert received; other tenants unaffected | A2 | QG-011 |
| TEST-506 | Provider degraded: 429s and slow responses (30 s) then outage | Queue grows without loss; users see status; bounded retries with backoff; no retry storm; manual entry fallback available | A2 | QG-011 |
| TEST-507 | Monthly cost projection per tenant from TEST-309 numbers x P1 volume, plus hosting costs from A18 | Projection recorded; compared with the price hypothesis (OQ-M3) | M | Report |
| TEST-508 | Worker resource limits: memory and time ceilings kill a pathological page set (links to TEST-121, 123) without harming other jobs | Contained | A2 | QG-003 |
| TEST-509 | Data growth: tenant tables at 10x expected rows with tenant-scoped queries; check indexes are used and latency stays within TEST-502 | Within target | A2 | Report |

## 5. Abuse and cost tests

Abuse-oriented tests are the important ones for this product: TEST-123 (bombs and fairness), TEST-180 (quota exceed), TEST-504, TEST-505 and TEST-506 together cover ABUSE-009 and ABUSE-021 and SEC-REQ-026. A real attacker is cheaper than a real customer for LLM spend, so spend caps are tested before any third-party access (QG-S2), and the provider-side spend limit is inspected before the first own/family run (TEST-181).

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance |
|----|-------------|-----------|
| PERF-REQ-01 | Under P1 and P2, no document is lost or processed twice, and the page loads meet the proposals in section 4 | TEST-500, 501, 502 records |
| PERF-REQ-02 | One tenant cannot degrade another beyond 2x baseline | TEST-504 |
| PERF-REQ-03 | Spend caps stop processing before the cap is exceeded by more than one document | TEST-505 |
| PERF-REQ-04 | Cost per document and per tenant per month are measured before pricing is set | TEST-309, 507 |
| PERF-REQ-05 | Provider failure never produces a partial value | TEST-506, TEST-026 |

## 7. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| PERF-D01 | Test at 1x, a burst and 3x; skip higher | WA | Realistic for 3 pilots |
| PERF-D02 | Use the fake provider for load, one live sample for cost | WA | Cost and provider terms; no real documents |
| PERF-D03 | Do not choose a load tool until A05's ADRs; any scriptable HTTP client suffices | OPEN | Avoids over-specification |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| PERF-R01 | Staging differs from production hosting, so numbers mislead | Same tier and configuration; record the differences |
| PERF-R02 | Fake provider latency model hides real variance | One live sample (TEST-309) and wide timeouts |
| PERF-R03 | Targets are guesses | Replace with pilot telemetry after week 2; record in decision log |
| PERF-R04 | Load tests accidentally hit the live provider and cost money | Provider key absent in the load environment |

## 9. Dependencies and cross-references

[mvp-scope](../product/mvp-scope.md), [threat-model](../security/threat-model.md) (THR-019), [abuse-cases](../security/abuse-cases.md) (ABUSE-009, 021), [security-test-plan.md](security-test-plan.md), [ai-evaluation-tests.md](ai-evaluation-tests.md), [quality-gates.md](quality-gates.md); A18 operations documents (service objectives, cost estimates) and A05 architecture (limits, queue) by owner.

## 10. Open questions

- OQ-PERF-01 Upload size and page limits (A05, A11).
- OQ-PERF-02 Latency expectations from real users: does anyone wait for extraction, or is it overnight? (customer discovery; sets TEST-501)
- OQ-PERF-03 Monthly spend cap values per tenant and global (founder).

## 11. Verification method

Verified by dated run records with profile, environment, commit, measured percentiles and errors. The proposals in section 4 become pass lines only when the founder accepts them. Nothing has been run as of 2026-10-13.
