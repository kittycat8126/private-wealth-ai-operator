# Architecture Decision Records: Index and Process

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **All ADRs are PROPOSED. None is Approved by the founder. No code exists; nothing is tested or reviewed.**

## 1. Purpose and scope

Records each significant technology and structure choice for the narrow MVP: the problem, candidates, security implications, operational complexity, cost, reversibility, the selection and rationale, and the conditions that would reopen it. The baseline being evaluated is D-016 in the [decision log](../../engineering/decision-log.md). An ADR here can only be accepted by the founder; no ADR waives a security requirement.

## 2. Index

| ID | Title | D-016 element | Outcome | Status | Founder input needed |
|----|-------|---------------|---------|--------|----------------------|
| [ADR-001](ADR-001-architecture-style.md) | Architecture style | Modular monolith | Confirmed (with isolated sandbox runner) | Proposed | No |
| [ADR-002](ADR-002-language-and-framework.md) | Language and framework | Open | Default Python + Django; alternatives per skills | Proposed, Open decision | **Yes: skills** |
| [ADR-003](ADR-003-database-and-tenant-isolation.md) | Database and tenant isolation | PostgreSQL with tenant scoping | Confirmed; shared schema + row-level security | Proposed | No |
| [ADR-004](ADR-004-object-storage.md) | Object storage | Object storage | Confirmed; app-proxied downloads | Proposed | No |
| [ADR-005](ADR-005-identity-and-authentication.md) | Identity and authentication | Not covered | In-framework auth, invite-only, mandatory MFA | Proposed, Open decision (A15) | Yes: accept recovery model |
| [ADR-006](ADR-006-job-processing-and-sandbox.md) | Job processing and file sandbox | DB-backed queue | Confirmed; sandbox runner added | Proposed | No |
| [ADR-007](ADR-007-hosting-and-region.md) | Hosting and region | Managed hosting, India region, low cost | **Partly challenged**: managed data services plus a VM we control | Proposed, to verify | Yes: cloud account, skills |
| [ADR-008](ADR-008-llm-provider-interface.md) | LLM provider interface | Thin interface with masking | Confirmed and extended; provider NOT selected | Proposed, Open decision (provider) | Yes: provider choice after diligence (ESC-002) |
| [ADR-009](ADR-009-observability.md) | Observability | Not covered | Provider-native, redacted, no third-party APM | Proposed | No |
| [ADR-010](ADR-010-authorization-enforcement-and-module-boundaries.md) | Authorisation enforcement and module boundaries | Tenant scoping in data layer | New: one policy layer, layered dependency rules | Proposed | No |
| [ADR-011](ADR-011-server-rendered-ui-and-document-viewing.md) | Server-rendered UI, document viewing, no public API | One web application | Confirmed and refined | Proposed | No |

Evaluated and not given their own ADR (recorded here so nothing is silently skipped): **search** (not built; SEC-DEC-002, OOS-020), **separate queue service** (ADR-006), **frontend framework** (ADR-011: server-rendered, no SPA), **email delivery** (not built; integration-architecture s.3), **cache** (none; scalability s.4), **vector store** (not built).

## 3. Template (every ADR uses these sections)

1. Header (status, owner, date, labels) 2. Problem 3. Candidates 4. Security implications 5. Operational complexity 6. Cost (ranges, marked estimate; no unverified price stated as fact) 7. Reversibility 8. Selection and rationale 9. Conditions to revisit 10. Requirements and acceptance criteria 11. Risks and mitigations 12. Open questions 13. Dependencies and cross-references 14. Verification method.

## 4. Process

1. Draft by A05 as Proposed. 2. Security review by A11/A15 for security-affecting ADRs (003, 004, 005, 006, 007, 008, 010) before acceptance; none has happened. 3. Founder accepts, rejects or changes; the decision is copied to the decision log with an approved label. 4. A superseded ADR is kept and marked Superseded with a link to the successor. 5. Revisit conditions are checked at each stage gate (Stage 2 exit, Stage 3 entry).

## 5. Founder-skill dependency map

Four ADRs depend on OQ-ARCH-01 (founder languages and cloud skills): 002 directly, 007 (cloud and Linux comfort), 005 (auth library choice), 009 (tooling). Each states a recommendation per plausible answer.

## 6. Cost note

Cost ranges are estimates by the author, in US dollars per month unless stated, from general knowledge and a few search results (2026-10-13); provider price pages were not read. They exist to compare options, not to budget. Verify on the provider's price page and in the account's billing console before committing.

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR-R01 | Every dependency class in the system has an ADR or an explicit "not built" line. | Index in section 2 is complete. |
| ARCH-ADR-R02 | Accepted ADRs are mirrored in the decision log. | Decision-log entry per accepted ADR. |

## 8. Risks, dependencies, open questions, verification

Risk: ADRs become stale as A08/A10/A15 documents land (mitigation: revisit at Squad 2 integration). Dependencies: [architecture-principles.md](../architecture-principles.md), [system-overview.md](../system-overview.md). Open questions: OQ-ARCH-01..05 (see system-overview). Verification: index completeness check; security review records (none yet). No review has occurred.
