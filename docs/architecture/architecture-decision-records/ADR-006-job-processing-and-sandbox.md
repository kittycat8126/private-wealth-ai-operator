# ADR-006: Job Processing and File Sandbox

- **Status:** Proposed (A11/A12 review pending)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms D-016 (DB-backed queue) and adds the sandbox runner design.

## 1. Problem

Run scan, parse, mask, extract and validate steps asynchronously and reliably for tens of documents a week, with tenant context, retries, quotas and revocation checks, while parsing hostile PDFs in an isolated environment with no network, secrets or database (SEC-INV-011, SEC-REQ-006).

## 2. Candidates: queue

| Option | Notes |
|--------|-------|
| A. Queue table in PostgreSQL claimed with row locking and skip-locked semantics, via a small in-house loop or a Postgres-based library (examples: Procrastinate for Python, pg-boss for Node; maintenance state to check) | No new service; transactional with business data; tenant ID on the row |
| B. Redis plus a task library (Celery, BullMQ, RQ) | Extra service to secure and patch; Redis holds payloads and is a cross-tenant surface |
| C. Cloud queue (for example SQS) with workers | Managed and durable; IAM and another service; messages must carry only IDs |
| D. Synchronous processing in the request | Timeouts; web process exposed to parsers; rejected |
| E. Workflow engine (Temporal, Airflow) | Overkill |

## 3. Candidates: sandbox

| Option | Notes |
|--------|-------|
| S1. Long-lived sandbox container (`network none`, read-only, caps dropped, resource limits) reached by the worker over a unix socket on a shared volume; each file handled in a fresh subprocess with resource limits | No container-runtime socket in the worker; modest complexity |
| S2. Per-job ephemeral container launched by a small launcher (rootless container runtime) | Stronger per-file isolation; more moving parts |
| S3. In-process library with seccomp or namespace helper in the worker | Cheap; weaker (shares process space and often network) |
| S4. Managed isolation (microVM or function sandboxes) | Strong; vendor-specific, verification burden, cost |
| S5. Memory-safe pure-language PDF parser without a sandbox | Lower exploit risk but weaker extraction and still resource-bomb risk; not a substitute |
| S6. Mounting the container runtime socket into the worker to start containers | Rejected: equals root on the host |

## 4. Security implications

Queue payloads carry identifiers only (ARCH-DF-001); the worker re-authorises at job start (ARCH-CM-006) so revoked users' queued jobs die (SEC-INV-012); per-tenant concurrency and quotas (SEC-REQ-026). B adds a second place where tenant data may rest. Sandbox: S1/S2 meet "no network, no secrets, no DB, resource limited"; the sandbox returns text, page images and flags only, with output size caps; hidden-text and JavaScript flags go to review (THR-005). The malware scanner runs in a separate zone because it needs signature updates (trust-boundaries TB3b). Residual: kernel or runtime escape remains possible (A11 rates Low-Medium after controls).

## 5. Operational complexity

A: lowest (no service). C: low-medium. B: medium. Sandbox S1: medium (container setup, limits, health), S2: medium-high, S3: low, S4: medium-high.

## 6. Cost (estimates)

A: none beyond database. B: small instance or managed cache, low tens of dollars per month (unverified). C: pennies at this volume. Sandbox S1/S2: CPU and memory on the same VM; page rasterisation needs headroom (scalability ARCH-SC-K01).

## 7. Selection and rationale

**Queue A**: a Postgres-backed queue run by a separate worker process, using the stack's most maintained Postgres-queue library or about a hundred lines of in-house code with tests; decide in the M2 spike. **Sandbox S1** as the planned design with a **stop rule**: if S1 cannot be built and tested inside its budget (suggest 15 hours, Hypothesis), then do not process third-party documents until A11 accepts a documented alternative. S3 alone is not acceptable for third-party documents. The no-network property cannot be traded away because it is what limits parser exploits (THR-004). For synthetic and own/family documents (D-014) the founder may use a weaker interim only with A11's written acknowledgement; this is not a waiver of SEC-REQ-006 for G-03.

## 8. Conditions to revisit

Throughput beyond a single worker; a queue-related incident (stuck jobs, duplicate processing); a sandbox escape finding; adoption of managed isolation; moving to a managed container service (ADR-007) that offers different isolation primitives.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR006-R1 | Queue table has no document content columns; tenant_id on each row; RLS applies. | Schema inspection; canary test |
| ARCH-ADR006-R2 | Jobs are idempotent and survive worker crash without duplicate side effects. | Crash/retry test |
| ARCH-ADR006-R3 | Sandbox has no network, secrets or DB access; limits enforced. | Egress and configuration tests; malicious sample set (G-03) |
| ARCH-ADR006-R4 | A job for a revoked user or grant aborts. | Timed revocation test |
| ARCH-ADR006-R5 | Dead-letter and retry caps exist with an alert. | Fault-injection test |

## 10. Risks and mitigations

Sandbox complexity delays pilot (stop rule). Lost jobs: visible status per document, dead-letter alert. Poison documents: per-document attempt cap and NEEDS_MANUAL state.

## 11. Open questions

OQ-ADR006-01 Scanner choice (threat-model OQ-12): self-run open-source scanner versus none at T0? SEC-REQ-006 requires a scan at T1. OQ-ADR006-02 Tooling for text and page images (command-line tools versus libraries) chosen at the spike; license check (copyleft) per legal Stage 2.

## 12. Dependencies and cross-references

[trust-boundaries.md](../trust-boundaries.md), [deployment-architecture.md](../deployment-architecture.md) ARCH-DP-005..007, [secure-file-handling](../../security/secure-file-handling.md) (A15, may not exist yet), ADR-007.

## 13. Verification method

Malicious sample corpus, egress test, crash/retry test, revocation test. Not done; no review has occurred.
