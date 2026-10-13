# ADR-003: Database and Tenant-Isolation Mechanism

- **Status:** Proposed (security review by A11/A15 pending)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms D-016 and makes it specific. One-way-ish door (tenant model).

## 1. Problem

Store users, tenants, documents' metadata, candidate and confirmed values and audit events so that one family's data can never be returned to another, even if application code has a bug (THR-001, THR-008, SEC-REQ-002 requires database-level enforcement as a second layer). A CA user legitimately belongs to several tenants (SEC-REQ-023).

## 2. Candidates

| Option | Isolation mechanism |
|--------|---------------------|
| A. PostgreSQL, shared schema, `tenant_id` column everywhere, application-level scoping only | Code discipline |
| B. Option A plus PostgreSQL row-level security (RLS) with a non-owner application role | Code and database |
| C. Schema per tenant | Schema search path per request |
| D. Database (or instance) per tenant | Separate databases |
| E. Document store (for example MongoDB) | Application scoping |
| F. SQLite file per tenant | File per tenant |

## 3. Security implications

- A fails SEC-REQ-002 (no second layer).
- **B** gives fail-closed behaviour if the tenant context is missing: with a policy comparing `tenant_id` to a per-transaction setting, an unset setting yields no rows. Known pitfalls to design against: the table owner and any role with BYPASSRLS skip RLS (so the application connects as a plain role and migrations run as another); policies must be enabled and forced on each table; session-level settings leak across pooled connections (use transaction-scoped settings); views and functions can bypass RLS depending on definer settings; every new table needs a policy (a CI check lists tables without one). Composite foreign keys including `tenant_id` stop a child row pointing to another tenant's parent.
- C: search-path mistakes silently cross tenants; migrations multiply.
- D: strongest blast-radius isolation and easy per-tenant deletion and keys; but a CA user in several tenants needs several connections, migrations and backups multiply, and a solo operator carries N databases. Feasible for a handful of tenants, so it is the main alternative.
- E/F: less mature controls for relational integrity, constraints and RLS equivalents.

## 4. Operational complexity

A: low. **B: low to medium** (one extra policy per table, one role setup, tests as the application role). C: medium-high. D: high at N tenants. E/F: different tooling and skills.

## 5. Cost (estimates)

A/B/C: one small managed Postgres instance (see ADR-007; estimated low tens of dollars per month at the smallest tier, unverified). D: N small instances or N databases on one instance; cost is mainly operator time. Per-tenant encryption keys (T2) add key-management cost, not decided.

## 6. Reversibility

B to D later: possible per tenant via export/import because every row carries `tenant_id`; plan the schema so that a tenant's rows can be extracted by that key. Dropping tenant_id later is impossible, so including it everywhere now is the one-way part. Identifiers: UUIDs (unguessable, defence in depth only, SEC-REQ-003).

## 7. Selection and rationale

**Option B.** Shared schema, `tenant_id` on every tenant-owned table, composite foreign keys, RLS enabled and forced, policy `tenant_id = current tenant setting` with the setting applied per transaction by the repository layer from a `TenantScope` (component-design ARCH-CM-001/002), application role without ownership or BYPASSRLS, migrations under a separate role. Global tables (users, tenants, memberships, grants) live in a separate area queried only by the identity and policy modules through narrow functions. The audit table is INSERT-only for the application role (SEC-INV-009). A CA user's multi-tenant access is handled by selecting one active tenant per request after the policy module verifies membership; no query ever spans tenants (ARCH-CM-010). Reason: meets SEC-REQ-002 with the least operational weight for a solo founder at a handful of tenants.

## 8. Conditions to revisit

A customer or counsel demands physical separation; tenant count grows past what shared indexes serve; per-tenant encryption keys become a requirement (T2) and favour database-per-tenant; an independent review finds RLS gaps; a connection pooler that cannot carry transaction-scoped settings becomes necessary.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR003-R1 | Every tenant-owned table has `tenant_id`, an index starting with it, and RLS enabled and forced. | CI check lists tables lacking any of these; zero. |
| ARCH-ADR003-R2 | The application role is not the owner and lacks BYPASSRLS. | Role inspection; test that a raw query without tenant context returns nothing. |
| ARCH-ADR003-R3 | Two-tenant canary and user-in-two-tenants tests pass using the application role. | Dated CI run (gate G-01). |
| ARCH-ADR003-R4 | Audit store grants allow INSERT only to the application role. | Permission inspection; update/delete attempt fails (G-08). |
| ARCH-ADR003-R5 | Backups and deletion follow the inventory in data-flow s.6. | Restore + deletion tests (G-07). |

## 10. Risks and mitigations

RISK-001 (undiscovered isolation defect): independent review at T2, tests as above. Risk: developers run tests as the owner role and miss RLS bugs: CI database setup uses the application role. Risk: a background job forgets tenant context: job runner sets it from the job row; repository functions refuse to run without it.

## 11. Open questions

OQ-ADR003-01 Which column carries the data class (`synthetic`, `own_family`, `third_party`): tenant row (proposed). OQ-ADR003-02 Is per-tenant encryption at T1 demanded by any pilot? (A11 OQ; default no.) OQ-ADR003-03 A08 to confirm table design and soft-delete versus hard-delete (hard delete preferred for SEC-INV-015).

## 12. Dependencies and cross-references

[tenant-isolation](../../security/tenant-isolation.md) (A15, may not exist yet), [component-design.md](../component-design.md), ADR-010, [data-flow.md](../data-flow.md) s.6, [threat-model.md](../../security/threat-model.md) THR-001/008.

## 13. Verification method

Canary tests, role inspection, CI table check, A15 review, T2 independent review. None performed; no review has occurred.
