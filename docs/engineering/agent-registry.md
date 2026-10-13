# Agent Registry

- **Status:** Draft
- **Owner:** Chief AI Orchestrator
- **Last updated:** 2026-10-13

Pool is defined in `My instructions/MultiAgentOrganization.txt` (A01-A20). Only agents actually spawned are marked Active. Spawned agents run to completion and are not explicitly terminated by the orchestrator; phase boundaries are enforced through handoff files.

## Squad 1: Phase 1 (Product and risk discovery)

| ID | Role | Responsibilities (this phase) | Output files (sole owner) | Security restrictions | Reviewed by | Status |
|----|------|------------------------------|---------------------------|-----------------------|-------------|--------|
| A01 | Principal Product Strategist | Vision, problem, MVP boundary, out-of-scope | `docs/product/vision.md`, `problem-statement.md`, `mvp-scope.md`, `out-of-scope.md` | No real data | A20 (Phase 3) | Delivered; not independently reviewed |
| A02 | Business Analyst / Workflow | Personas, jobs-to-be-done, user journeys, workflow assumptions | `docs/product/personas-and-roles.md`, `jobs-to-be-done.md` | Label domain claims as hypotheses | A20 (Phase 3) | Delivered; not independently reviewed |
| A03 | Market and Customer Discovery | ICP (India), competitors, interview script, validation plan, stop/pivot criteria | `docs/product/ideal-customer-profile.md`, `competitive-analysis.md`, `customer-discovery.md`, `docs/business/customer-interview-script.md` | No invented demand, stats, or competitor features | A20 (Phase 3) | Delivered; not independently reviewed |
| A11 | Principal Security Architect | Initial threat model, abuse cases, security principles | `docs/security/security-principles.md`, `threat-model.md`, `abuse-cases.md` | Cannot self-approve high-risk exceptions | A20 (Phase 3) | Delivered; not independently reviewed |
| A14 | Privacy and Data Governance | Data classification, India privacy questions for counsel | `docs/security/data-classification.md`, `docs/security/privacy-and-retention.md` | No legal conclusions or compliance claims | A20 (Phase 3) | Delivered; not independently reviewed |

## Added specialist (founder request D-012)

| ID | Role | Responsibilities | Output files (sole owner) | Restrictions | Status |
|----|------|------------------|---------------------------|--------------|--------|
| A21 | Legal and Regulatory Research (India) | Constitution and statute map, legal parameters per product stage, benchmark of how existing Indian companies operate | `docs/legal/legal-parameters-by-stage.md`, `constitutional-and-statutory-map.md`, `industry-practice-benchmark.md` | Research only. No legal advice, no compliance claims. Primary sources preferred | Delivered; not independently reviewed. Most statute entries are secondary-source only |

## Squad 2: Phase 2 (Architecture and specification)

| ID | Role | Output files (sole owner) | Status |
|----|------|---------------------------|--------|
| A05 | Principal Software Architect | `docs/architecture/*` (system-overview, architecture-principles, component-design, data-flow, trust-boundaries, deployment-architecture, ADR README and ADRs) | Delivered; not independently reviewed |
| A08 | Database, Data and API Specialist | `docs/data/*`, `docs/api/*`, `docs/integrations/*` | Delivered; not independently reviewed |
| A10 | AI and Retrieval Systems Architect | `docs/ai/*` | Delivered; not independently reviewed |
| A15 | Identity and Access Control Specialist | `docs/security/identity-and-access-control.md`, `tenant-isolation.md`, `authorization-and-approval-flows.md`, `audit-logging.md`, `secure-file-handling.md` | Delivered; not independently reviewed |
| A16 | Quality Engineering Specialist | `docs/testing/*` | Delivered; not independently reviewed |
| A18 | SRE, DevSecOps and Observability Specialist | `docs/operations/*` | Delivered; not independently reviewed |

Not yet spawned: A04, A07, A09, A12-A13, A17, A19-A20. Phase 3 will spawn A20 as independent reviewer.
