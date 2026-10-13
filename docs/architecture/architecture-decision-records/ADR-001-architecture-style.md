# ADR-001: Architecture Style (Modular Monolith)

- **Status:** Proposed (not founder-approved)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms D-016 (Working assumption) with one carve-out.

## 1. Problem

Choose how to cut the system into deployable parts for a solo builder at 10 hours a week (D-011) handling highly sensitive multi-tenant documents, with a file parser that must be isolated.

## 2. Candidates

| Option | Description |
|--------|-------------|
| A | Modular monolith: one codebase, one web process, one worker process, one database; a minimal isolated sandbox runner |
| B | Microservices (upload, parse, extract, review, summary as services with their own stores) |
| C | Serverless functions plus managed queues and storage (function per step) |
| D | Single process doing everything, including parsing in the web process |
| E | No-code/low-code platform |

## 3. Security implications

- A: one authorisation layer is practical (ADR-010); few network edges; sandbox gives parser isolation where it matters.
- B: every service-to-service call needs authentication, tenant propagation and its own authorisation; many more boundaries to test (SEC-INV-001/003); highest tenant-leak risk for a solo developer.
- C: per-function IAM and queues are strong in principle but spread authorisation and secrets across many units; network egress control and no-network sandboxing are provider-dependent and harder to verify.
- D: violates SEC-INV-011 (hostile files never in the main application context).
- E: tenant isolation, audit and masking would be controlled by the platform, not by us; unlikely to meet SEC-REQ-002/012; provider terms for document content unknown.

## 4. Operational complexity

A: low (2 app processes + 1 runner). B: high (service discovery, versioning, per-service deploys, distributed tracing). C: medium, with vendor-specific debugging and cold-start/time limits for PDF work. D: lowest, unacceptable security. E: lowest, but loss of control.

## 5. Cost (estimates)

A: fits one small VM and the smallest managed database (see ADR-007). B and C: probably similar or higher monthly cost for managed components, and much higher in founder hours (estimate: B multiplies setup and debugging effort several times; Hypothesis). Dollar figures not verified.

## 6. Reversibility

High for A to B later if module boundaries (ADR-010) hold: modules already communicate through interfaces; extraction of the worker or sandbox is the likely first split. B to A is costly. Two-way door.

## 7. Selection and rationale

**Option A.** It satisfies D-016 and MasterAgent s7 ("prefer a modular monolith unless actual requirements justify distributing services"). Carve-out: the PDF sandbox runner and malware scanner are separate isolated units because the security requirement is isolation (SEC-INV-011), not scale. The worker is a separate process from the web process so that web has no outbound route and the worker has only the LLM egress (trust-boundaries s.4).

## 8. Conditions to revisit

A second developer joins; sustained load beyond scalability triggers; a regulated customer requires a hard boundary; a security finding shows in-process module boundaries are not holding; a need for independent release of the sandbox.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR001-R1 | Deployable units at pilot do not exceed those in deployment-architecture s.3. | Unit list inspection |
| ARCH-ADR001-R2 | Modules follow ARCH-CM-001..010. | Fitness checks pass |

## 10. Risks and mitigations

Risk: monolith decays into a ball of mud. Mitigation: import-boundary checks. Risk: sandbox runner complexity (see ADR-006). Mitigation: spike with stop rule.

## 11. Open questions

None specific; OQ-ARCH-02 (complexity budget acceptance).

## 12. Dependencies and cross-references

[architecture-principles.md](../architecture-principles.md) s.4, [component-design.md](../component-design.md), ADR-006, ADR-010.

## 13. Verification method

Compare built deployment to the unit list; run fitness checks. Not done; no review has occurred.
