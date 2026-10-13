# Component Design

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **PROPOSED only. No code exists; nothing is tested or reviewed.** Component names are logical modules, independent of the language chosen in ADR-002.

## 1. Purpose and scope

Defines the modules of the modular monolith, their responsibilities, the dependency rules that force authorisation through one layer, the interfaces between them, and which component enforces each security invariant. Field-level data model is A08's; AI prompt and evaluation design is A10's; identity and tenant-isolation detail is A15's ([identity-and-access-control](../security/identity-and-access-control.md), [tenant-isolation](../security/tenant-isolation.md), [authorization-and-approval-flows](../security/authorization-and-approval-flows.md), [audit-logging](../security/audit-logging.md), [secure-file-handling](../security/secure-file-handling.md); these may not exist yet).

## 2. Assumptions

ARCH-A01..A05 and ARCH-OV-A01..A03 apply. Additionally: ARCH-CM-A01 (Working assumption) the web process and worker process share one codebase and one database; the sandbox runner is a separate minimal program with no database access.

## 3. Component diagram

```mermaid
flowchart TB
  subgraph WEB["Web process (no outbound network)"]
    UI["C-01 Interface layer: pages, forms, downloads"]
    IDN["C-03 Identity: login, MFA, sessions"]
    POL["C-04 Policy: authorise + issue TenantScope"]
    APP["Application services (use cases)"]
    REV["C-12 Review"]
    REC["C-13 Records"]
    SUM["C-14 Weekly page"]
    EXP["C-15 Export"]
    DEL["C-17 Retention / deletion"]
  end
  subgraph WRK["Worker process (egress: LLM endpoint only)"]
    JOB["C-07 Job runner"]
    INT["C-05 Intake pipeline"]
    MSK["C-09 Masking"]
    EXT["C-10 Extraction + validators"]
    GW["C-11 LLM gateway"]
  end
  subgraph SBX["Sandbox runner (no network, no secrets, no DB)"]
    PRS["C-08 PDF text + page image"]
  end
  subgraph SCN["Scan runner (signature updates only)"]
    AV["Malware scan"]
  end
  REPO["L3 Repositories (need TenantScope)"]
  DB[("PostgreSQL + RLS")]
  OBJ[("Object store")]
  AUD[("Audit store C-16")]
  PLAT["C-18 Platform: config, secrets, redacted logging, quotas, kill switches"]
  UI --> IDN
  UI --> APP
  APP --> POL
  APP --> REV & REC & SUM & EXP & DEL
  APP --> INT
  JOB --> INT --> AV
  INT --> PRS
  INT --> MSK --> EXT --> GW
  GW -->|"HTTPS"| EXTLLM["LLM provider (external)"]
  APP & JOB --> REPO --> DB
  INT --> OBJ
  APP --> OBJ
  APP & JOB --> AUD
  POL -.-> REPO
```

## 4. Components

| ID | Component | Responsibility | May depend on | Must NOT |
|----|-----------|----------------|---------------|----------|
| C-01 | Interface layer | Routes, forms, templates, download endpoints, headers (CSP, CSRF). Thin: parse, call one application service, render. | C-03, application services | Touch repositories, the object store or the DB directly; render uploaded PDFs; contain business rules |
| C-02 | Application services | One function per use case ("upload document", "confirm value", "build weekly page"). First statement of each is `policy.authorize(principal, action, resource)`. Open a DB transaction with tenant context. | C-04, domain modules, repositories, C-16 | Be called without a principal; accept a tenant ID from the caller as authority |
| C-03 | Identity | Login, password handling, mandatory MFA, session create/rotate/revoke, invite acceptance, rate limits. Produces an authenticated principal (user ID, session ID, assurance level). See ADR-005. | Platform, user tables | Decide authorisation |
| C-04 | Policy | Single decision point: `authorize(principal, action, resource) -> Decision`; deny by default. Resolves memberships and grants, the active tenant, role, expiry, revocation, and issues the only constructor of `TenantScope`. Also used by the worker for job re-authorisation. | Membership/grant tables via its own narrow repository | Import extraction, LLM or any model-derived value; read document content |
| C-05 | Intake pipeline | Validate type (magic bytes), size, page count; stage to quarantine prefix; call scan; call sandbox; promote or reject; create the document record. Handles user-supplied PDF password transiently (memory only). | C-08, scan runner, object store, repositories | Persist or log the password; trust the filename or MIME |
| C-06 | Object store adapter | Put/get/delete bytes by tenant-prefixed key; encryption settings; no URL generation by default (ADR-004). | Storage SDK | Be called without a TenantScope |
| C-07 | Job runner | DB-backed queue: enqueue (identifiers only), claim with row locking, retry with backoff, dead-letter, per-tenant quotas. Job row carries tenant ID; the worker sets tenant context from it and re-checks user/grant validity (SEC-INV-012). | Repositories, C-04 | Carry document text in payloads |
| C-08 | Sandbox runner | Input: PDF bytes. Output: per-page text and per-page page images, plus flags (hidden text, JavaScript present, encryption, no text layer). Hard limits on CPU, memory, time, pages, output size. Separate container/process; no network, no secrets, no DB; read-only root filesystem. | Nothing | Reach network, DB, object store or secrets |
| C-09 | Masking | Detect and mask PAN, Aadhaar-like numbers, account/folio numbers, DOB, phone, email, address before any model call (DATA-040..043); reversible pseudonym map kept in the tenant store, never sent out. Detection doubt means quarantine for manual review (DATA-047). | None external | Call any external service |
| C-10 | Extraction + validators | Build the one-document request; call C-11; validate schema; **grounding check** (each value's quoted source text must occur on the cited page); deterministic checks (date validity, currency, lakh/crore, totals, account suffix); fraud flags (beneficiary/IFSC/UPI/payee change vs history, SEC-REQ-011); write candidate values with state "unconfirmed". | C-09, C-11, repositories | Write confirmed values; change recipients, roles or tenants; use model output as a lookup key |
| C-11 | LLM gateway | The only module with outbound network to a model. Provider-agnostic interface; no tool definitions; timeouts, size caps, spend caps; records provider/model/version and request ID; kill switch; refuses unless the tenant's data class is permitted for the configured provider (see ADR-008). | Platform | Log payloads; accept more than one document per call |
| C-12 | Review | Show candidate value beside the page image; confirm or edit; records who, when, old/new (MVP-021); sets state "confirmed". Only a human principal can confirm. | C-04, repositories, C-16 | Auto-confirm; accept confirmation from a job/system principal |
| C-13 | Records | Confirmed values and the consolidated data; invariants: unconfirmed never returned to summary or export; provenance (document, page) required. | Repositories | Expose unconfirmed rows to C-14/C-15 |
| C-14 | Weekly page | Computes due/new/changed/needs-decision from confirmed records only; every line links to source; footer wording (OOS-R2). | C-13 | Read raw text or candidate values |
| C-15 | Export | Builds the downloadable sheet from confirmed records; neutralises spreadsheet formula injection (cells beginning with =, +, -, @ and tab/CR) ; audit entry per export; re-authentication for export (THR-003). | C-13 | Attach originals; send anything outbound |
| C-16 | Audit | Append-only writer for the SEC-REQ-012 event list; identifiers only. Database role for the app has INSERT only. | Audit store | Store content, secrets, PDF passwords |
| C-17 | Retention and deletion | Deletion orchestrator across every store in the inventory ([data-flow.md](data-flow.md) s.6), deletion ledger, TTL purges, restore re-delete. | Repositories, C-06, C-16 | Skip a store; edit backups |
| C-18 | Platform | Configuration, secret loading from the managed secret store, redacting structured logger (allowlisted fields), quotas and spend counters, kill switches (disable uploads, disable LLM, revoke all sessions), feature flags. | - | Log bodies or values |
| C-19 | Operator access | Time-boxed, tenant-consented break-glass access to a tenant's content for debugging; every use audited and visible to the customer (SEC-REQ-019). Default state: no access. | C-04, C-16 | Offer standing access |

A "Django admin"-style generic data browser, if the framework provides one, is not enabled in production (it would bypass C-04); operator tooling is C-19 only.

## 5. Layering and dependency rules

Layers (a module may only call downward):

```
L0  Interface (C-01)               -- HTTP only; renders; no data access
L1  Application services (C-02)    -- authorise first, then orchestrate
L2  Domain modules (C-05, C-09..C-15, C-17)  -- business rules; no HTTP, no raw SQL
L3  Repositories + storage adapter (C-06)    -- the ONLY code that touches the DB driver or storage SDK; every function requires a TenantScope
L4  Postgres (RLS), object store, audit store
```

| ID | Rule | Why |
|----|------|-----|
| ARCH-CM-001 | `TenantScope` can be created only by C-04 (from an authenticated principal's active tenant and a successful authorize) or by the job runner from a job record after re-authorisation. No other constructor exists. | SEC-INV-002: tenant never from the client |
| ARCH-CM-002 | Every repository and storage function takes a `TenantScope` as its first argument and sets database tenant context for the transaction (RLS). A function without it fails the import-boundary test. | SEC-INV-001/003, SEC-REQ-002 |
| ARCH-CM-003 | L0 may not import L2/L3. L2 may not import L0/L1. Only L3 imports the DB driver or storage SDK. Only C-11 imports an HTTP client for model calls; only the updater imports HTTP for signatures. | Single enforcement layer; SEC-INV-006 |
| ARCH-CM-004 | C-04 imports nothing from C-10/C-11/C-09 and no model-derived data enters any authorisation, tenant or recipient decision. | SEC-INV-004 |
| ARCH-CM-005 | Every route is registered with a declared action and resource type; a route without one fails CI (SEC-REQ-001). Routes that deliberately bypass (login, health) are on an explicit allowlist in code review. | SEC-INV-001 |
| ARCH-CM-006 | Background jobs run as a system principal that can only act on the job's own tenant and documents, can never mark a value "confirmed", and re-checks that the initiating user/grant is still valid when the job starts. | SEC-INV-012 |
| ARCH-CM-007 | C-13/C-14/C-15 read only rows with state "confirmed"; enforced by a database view or query constraint, not by caller discipline. | SEC-INV-008 |
| ARCH-CM-008 | C-08 receives bytes and returns text/images only; it is built and deployed as an independent unit with no shared secrets. | SEC-INV-011 |
| ARCH-CM-009 | No module other than C-18 reads environment secrets; secrets are never passed in job payloads or logs. | SEC-INV-010 |
| ARCH-CM-010 | Cross-tenant operations do not exist. A CA's "all my families" view, if ever added, is a loop over single-tenant calls, never a merged query (SEC-REQ-023). | SEC-INV-003 |

## 6. Architecture fitness checks (proposed, to be written with the code)

1. Import-boundary test for ARCH-CM-002/003/004 (Python: an import-linter-style contract; TypeScript: dependency-cruiser-style rules; tool names are examples and not yet evaluated).
2. Route-policy test: enumerate routes, fail if any lacks an action declaration (ARCH-CM-005).
3. Two-tenant canary plus a user-in-two-tenants test, run against the real database with the application role (not the owner role).
4. Static search: no HTTP client import outside C-11 and the updater; no payment/mail/OAuth libraries.
5. Log canary scan after a full workflow (SEC-REQ-014).
6. Egress test: web cannot reach the internet; worker reaches only the model endpoint; sandbox reaches nothing.

## 7. Traceability: security invariants to enforcing components

| SEC-INV | Enforcing component(s) and mechanism | Second layer / verification hook |
|---------|--------------------------------------|----------------------------------|
| SEC-INV-001 authorise every request, job, export | C-04 Policy called first in every C-02 use case; route registry (ARCH-CM-005); job runner re-authorises (ARCH-CM-006) | Route-policy test; authorisation matrix test |
| SEC-INV-002 tenant from session or job record | C-04 issues TenantScope from server-side active tenant (validated against memberships); C-07 from job row | Repositories reject calls without TenantScope; RLS context; tamper tests |
| SEC-INV-003 isolation across DB, files, indexes, caches, queues, exports, logs, AI context | L3 repositories + Postgres RLS; C-06 tenant-prefixed keys; no cache of document content (any cache is keyed by tenant and has a TTL); C-11 one-document payload; no index or vector store exists | Canary test across DB, storage, logs, LLM request capture |
| SEC-INV-004 LLM never authority | C-04 isolated from C-10/C-11 (ARCH-CM-004); C-12 requires human principal | Import test; injection tests (A13/A10) |
| SEC-INV-005 documents untrusted; strict schema | C-10 separates instructions and data, validates schema, grounding check; C-11 enforces output caps | Adversarial corpus; schema rejection tests |
| SEC-INV-006 no tools, no egress beyond model | C-11 (no tool parameters); deployment egress rules (ADR-007); web has no outbound | Config inspection; egress test |
| SEC-INV-007 no consequential action | Absence: no payment, mail, OAuth or filing modules (ARCH-PR-004); C-14 wording | Release inspection; static search |
| SEC-INV-008 provenance and verification state | C-10 (grounding, page ref), C-12 (state change by human), C-13 + ARCH-CM-007 (only confirmed rows) | UI/API tests: every summary line links to source |
| SEC-INV-009 append-only audit | C-16; app DB role INSERT-only; copy to separate account (T2 tamper-evidence) | Permission inspection; tamper attempt |
| SEC-INV-010 no secrets/content in logs, repo, URLs | C-18 redacting logger and secret loader; ARCH-CM-009; C-05 never persists PDF password | Secret scan; canary log scan |
| SEC-INV-011 hostile files sandboxed | C-08 isolated runner; scan runner; C-01 never renders PDFs (page images only, ADR-011) | Malicious sample set; sandbox config inspection |
| SEC-INV-012 revocation | C-03 server-side sessions checked per request; C-04 grant expiry/revocation read per request; no long-lived tokens or presigned URLs; C-07 re-check at job start | Timed revocation test (<= 5 min) |
| SEC-INV-013 provider terms before data | C-11 refuses to send data of a tenant whose data class is not permitted for the configured provider; permit flag set only after the provider register entry exists (G-09) | Config inspection; attempt with unpermitted class fails |
| SEC-INV-014 no production data in dev/test | Deployment: separate environments and accounts; C-18 environment flag; CI fixture check (see deployment-architecture s.4 for the D-014 personal-data class) | Environment inspection |
| SEC-INV-015 complete deletion | C-17 over the store inventory; ledger; restore re-delete; TTL for caches and page images | Canary deletion test; backup expiry config |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-CM-R01 | Rules ARCH-CM-001..010 are enforced by automated checks in CI. | Each rule has a check; a deliberate violation fails CI. |
| ARCH-CM-R02 | Component count stays within ARCH-PR-008. | Deployable-unit list in deployment-architecture matches. |
| ARCH-CM-R03 | The table in section 7 is kept in sync with security-principles when SEC-INV changes. | Review at each SEC-INV edit. |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-CM-K01 | A developer (or an AI assistant) bypasses L3 with a raw query. | Import-boundary test; RLS still blocks rows outside the tenant. |
| ARCH-CM-K02 | RLS misconfigured (owner role, BYPASSRLS). | Test as the application role; ADR-003 conditions. |
| ARCH-CM-K03 | Sandbox runner design is harder than expected. | ADR-006 spike with a stop rule: if not achievable in budget, document residual risk for A11 and do not process third-party documents. |
| ARCH-CM-K04 | Grounding check rejects valid values (formatting differences). | Normalisation rules; flagged items go to human review, never silently dropped. |

## 10. Dependencies and cross-references

[architecture-principles.md](architecture-principles.md), [trust-boundaries.md](trust-boundaries.md), [data-flow.md](data-flow.md), ADR-001, 003, 006, 008, 010, 011 in [architecture-decision-records/](architecture-decision-records/README.md), [security-principles.md](../security/security-principles.md).

## 11. Open questions

OQ-CM-01 Active-tenant handling for a CA user: one tenant per session with an explicit switch, or tenant in the URL path checked against memberships? (A15 to decide; both satisfy ARCH-CM-001 if the server verifies.) OQ-CM-02 Is the masking pseudonym map stored per document or per tenant? (A08/A14.) OQ-CM-03 Exact normalisation for the grounding check (A10).

## 12. Verification method

Fitness checks in section 6 once code exists; code review of module imports; none done. No review has occurred.
