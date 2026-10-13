# ADR-010: Authorisation Enforcement and Module Boundaries

- **Status:** Proposed (A11/A15 review pending)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** New. Extends D-016's "tenant scoping enforced in the data layer". Detailed policy model is A15's ([authorization-and-approval-flows](../../security/authorization-and-approval-flows.md), may not exist yet).

## 1. Problem

Make "authorisation is enforced in one server-side layer" (SEC-INV-001, SEC-REQ-001) true by construction in a codebase written by one person, possibly with AI assistance, so that a forgotten check is hard to write and easy to detect.

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. Per-handler checks written by hand | Simple; the most common cause of broken access control (THR-008) |
| B. Framework middleware that authorises by URL pattern | Central but coarse; resource-level (object) checks missed; middleware bypass bugs have been reported in some frameworks (general knowledge, not verified) |
| C. One policy module called first in each application service, a scope object (`TenantScope`) required by all data access, row-level security as second layer, route registry with declared actions, CI fitness checks | Defence in depth; some boilerplate |
| D. External policy engine (for example OPA or a hosted authorisation service) | Powerful; extra service and language to run and secure; overkill for three roles |
| E. Rely on the database alone (RLS) | Covers tenant, not role or resource-level rules, workflow state or step-up |

## 3. Security implications

C turns the invariants into compile-time or CI-time facts: no repository call without a scope; no scope without a policy decision; no route without an action. D adds an availability and configuration risk. A and B leave BOLA/IDOR exposure. Authorisation inputs are limited to authenticated principal, active tenant (verified against memberships), role and grant (with expiry and revocation), the resource's tenant and type, action and workflow state (for example "value is confirmable only by a human principal"). Model output is never an input (SEC-INV-004).

## 4. Operational complexity

C: low to medium: one module of perhaps a few hundred lines, a small action matrix, and tests. Needs discipline when adding routes.

## 5. Cost

No licence cost; founder hours to write the matrix and tests (estimate 10 to 20 hours inside M1, Hypothesis).

## 6. Reversibility

High while the module boundary stays clean; swapping the decision logic for an external engine later changes one module. Two-way door.

## 7. Selection and rationale

**Option C**, defined in component-design ARCH-CM-001..010:

- Principal is produced only by identity (C-03). Decision is produced only by policy (C-04). `TenantScope` is created only from a positive decision (or by the job runner from a job record after re-authorisation).
- Application services call `authorize` before any other work; repositories require `TenantScope` and set database tenant context (ADR-003).
- Roles for MVP: owner, member, delegate with per-family grant, scope and expiry (SEC-REQ-023); nothing richer (OOS-023). Default deny. Separate concerns: authentication (ADR-005), authorisation (this ADR), workflow approval (human confirm in review; no consequential actions exist).
- A single list of actions (for example upload document, view document, view page, confirm value, edit value, build weekly page, export sheet, delete document, manage member, grant delegate, operator break-glass) with a role-by-action matrix tested for own and other tenants (SEC-INV-001 verification).
- Operator access is an action with consent state (C-19), not a bypass.
- The generic framework admin interface is disabled in production.

## 8. Conditions to revisit

Roles beyond owner/member/delegate (OOS-023 reopened); multi-family advisor dashboards (OOS-022); integrations needing machine principals (integration-architecture); a finding that the central layer has a bypass; need for fine-grained field-level policy.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR010-R1 | A route without a declared action fails CI. | Deliberate violation test |
| ARCH-ADR010-R2 | Repository functions without `TenantScope` fail the import-boundary check. | Deliberate violation test |
| ARCH-ADR010-R3 | Action-by-role matrix test across own and other tenants passes. | Dated CI run (G-01) |
| ARCH-ADR010-R4 | Policy module imports nothing from extraction, masking or gateway modules. | Import-boundary check |
| ARCH-ADR010-R5 | Revocation takes effect within 5 minutes on sessions and queued jobs. | Timed test |

## 10. Risks and mitigations

A developer or assistant adds a raw query path: import checks plus RLS. Overly broad delegate grants: expiry and owner notification (SEC-REQ-023). Policy complexity creep: roles fixed until a decision-log entry.

## 11. Open questions

OQ-CM-01 (active-tenant handling). OQ-ADR010-02 Should delegate roles be per-tenant only (proposed) or allow firm-level grouping later? (A15; privacy doc's firm model.)

## 12. Dependencies and cross-references

[component-design.md](../component-design.md), ADR-003, ADR-005, [security-principles.md](../../security/security-principles.md), [threat-model.md](../../security/threat-model.md) THR-001/002/008.

## 13. Verification method

Authorisation matrix tests, fitness checks, A15 review, independent review at T2 (SEC-REQ-028). Not done; no review has occurred.
