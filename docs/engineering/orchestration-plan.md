# Orchestration Plan

- **Status:** Draft
- **Owner:** Chief AI Orchestrator
- **Last updated:** 2026-10-13

## Phase 0: Repository discovery
- **Status:** Complete (orchestrator, no subagents needed). Evidence: `repository-assessment.md`.

## Phase 1 / Squad 1: Product and risk discovery
- **Objective:** Converge on one bounded, India-first MVP hypothesis with an initial threat model and a validation plan.
- **Dependencies:** `FOUNDER_CONTEXT.md`, `docs/engineering/decision-log.md`, `My instructions/MasterAgent.txt` sections 2, 3, 6.
- **Concurrency:** 5 agents in parallel (cap 6-8). Security participates from the start, per the operating model.
- **Exit gate:** all owned files exist with meaningful content; documents agree on ICP, MVP, and data sensitivity; every claim labelled (verified / assumption / hypothesis / open / approved); no invented evidence; handoff written.

| Task ID | Agent | Objective | Status |
|---------|-------|-----------|--------|
| T1-01 | A01 | Vision, problem statement, MVP scope, out-of-scope | Delivered and integrated (links checked); not independently reviewed |
| T1-02 | A02 | Personas, jobs-to-be-done, workflow assumptions | Delivered and integrated (links checked); not independently reviewed |
| T1-03 | A03 | India ICP, competitors, discovery plan, interview script | Delivered and integrated (links checked); not independently reviewed |
| T1-04 | A11 | Security principles, threat model, abuse cases | Delivered and integrated (links checked); not independently reviewed |
| T1-05 | A14 | Data classification, privacy and retention, India legal questions | Delivered and integrated (links checked); not independently reviewed |

## Phase 2 / Squad 2: Architecture and specification (narrow MVP only)
- **Objective:** Specify architecture, data, AI extraction, identity/tenancy, testing and operations for the D-008 MVP so a solo founder at ~10 h/week can build it.
- **Dependencies:** Phase 1 docs, `docs/legal/`, `bucket.md`, decisions D-007..D-016.
- **Concurrency:** 6 agents in parallel. Foundational choices follow baseline D-016; any deviation needs a recorded ADR by A05.
- **Exit gate:** owned files exist with meaningful content; documents agree on the stack, tenant model and data lifecycle; security requirements (A11 SEC-INV/SEC-REQ) trace to design; handoff written. Independent review is Phase 3 (A20).

| Task ID | Agent | Objective | Status |
|---------|-------|-----------|--------|
| T2-01 | A05 | System architecture, principles, components, data flow, trust boundaries, deployment, ADRs | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |
| T2-02 | A08 | Domain model, database design, data lifecycle and migrations, API standards and contracts, error handling, integration and provider risk | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |
| T2-03 | A10 | AI extraction system: architecture, provider evaluation, grounding, prompts, tool permissions, evaluation, confidence, human review, data handling, failure modes | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |
| T2-04 | A15 | Identity and access, tenant isolation, authorization and approval flows, audit logging, secure file handling | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |
| T2-05 | A16 | Testing strategy and all test plans, test data, quality gates | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |
| T2-06 | A18 | Environments, CI/CD, observability, backup/restore, incident runbooks, SLOs, cost, release/rollback | Delivered; links checked; open conflicts logged in phase-2 handoff; not independently reviewed |

## Status vocabulary
Proposed / In progress / Implemented / Tested / Independently reviewed / Approved for release.

## Not started
Squad 3 (UX and go-to-market docs), Phase 3 independent review (A20), implementation.
