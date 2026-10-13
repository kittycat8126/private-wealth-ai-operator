# Tenant Isolation: Mechanisms, Recommendation, Per-Surface Rules and Tests

- **Status:** Draft
- **Owner:** A15 (Identity and Access Control Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-04 (Squad 2)

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OD) / Approved decision (AD). Everything is **PROPOSED**. VF: no code exists; nothing here is implemented, tested or reviewed. The architecture baseline D-016 (modular monolith, PostgreSQL, object storage, DB-backed job queue, thin LLM interface) is a Working assumption pending A05's ADR; items that depend on it are tagged **[A05-dep]**.

## 1. Purpose and scope

States what a tenant is, compares isolation mechanisms, recommends one for a solo founder, sets the isolation rule for every data surface (database, object storage paths, caches, background jobs, exports, logs, AI context, backups), and lists the tests that must pass before real third-party data is used. It implements SEC-INV-002, SEC-INV-003, SEC-REQ-002, SEC-REQ-023 and G-01, and answers THR-001, THR-006, THR-008 and ABUSE-001, 002, 003, 008.

Related: [authorization-and-approval-flows.md](authorization-and-approval-flows.md) (who may act), [identity-and-access-control.md](identity-and-access-control.md) (CA model M1), [audit-logging.md](audit-logging.md), [secure-file-handling.md](secure-file-handling.md), A11's [security-principles.md](security-principles.md) and [threat-model.md](threat-model.md), A14's [privacy-and-retention.md](privacy-and-retention.md) and [data-classification.md](data-classification.md).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| TEN-A01 | A tenant is one family workspace (SEC-DEC-005). Organisations such as a CA firm are not tenants of data in the MVP. | WA |
| TEN-A02 | A person can legitimately belong to several tenants (a CA), so a cross-tenant leak can occur in a request by an honest user. The isolation test set must include that case (SEC-REQ-023). | WA |
| TEN-A03 | The MVP has no search, no embeddings, no vector store and no shared document cache (SEC-DEC-002). Reopening any of these reopens this document. | WA (Hypothesis in A11 text) |
| TEN-A04 | Pilot scale is a handful of tenants; performance cost of strong isolation is not a constraint for the pilot. | HYP |
| TEN-A05 | Real own/family documents (D-014) are ordinary tenants in the same design. Two families' real documents are not mixed in one workspace to save effort. | WA |
| TEN-A06 | The founder is a single developer; every moving part increases risk of a missed check. Simplicity favours uniform, automatically enforced mechanisms over hand-written checks per query. | VF-grounded (ASM-004) |

## 3. Mechanism options

| Option | What it is | Strengths | Weaknesses | Solo-founder cost |
|--------|-----------|-----------|-----------|-------------------|
| A. Application-layer scoping | A data-access layer that requires a verified workspace on every call and adds it to every query | Easy, portable, testable; every database works | One forgotten filter or raw query is a leak; relies entirely on discipline | Low |
| B. Database row-level security (RLS) | Database policies make only rows of the transaction's workspace visible; the app connects with a role that cannot bypass them | Defence in depth; protects against missing filters and ORM mistakes; matches SEC-REQ-002 ("database-level enforcement as second layer") | Needs careful connection and pooler handling; bypass by owner roles; some engines lack it; slight complexity in migrations and tests | Low-Medium (written once, enforced everywhere) **[A05-dep]** |
| C. Per-tenant encryption keys | Each workspace has its own data key (envelope encryption), wrapped by a managed master key | Limits blast radius of storage-layer leaks; enables crypto-shredding of a deleted workspace and its backups; supports customer assurance | Key lifecycle, rotation, caching, latency; does not stop an authorised-looking application query | Medium-High; SEC-REQ-015 puts per-tenant keys at T2 |
| D. Schema-per-tenant or database-per-tenant | Separate schema or database for each tenant | Strong physical separation; simple to export or delete one tenant | Migration across N schemas; connection management; operational drag that scales with tenants; few tenants now, so benefit is small | High |
| E. Separate deployment per tenant | A silo for each family | Strongest isolation | Cost and operations unsuitable for a solo founder at about 10 hours a week (D-011) | Very high |

### 3.1 Recommendation (TEN-D01, Working assumption, subject to A05's ADR)

- **T1 (pilot gate):** A + B together, plus database constraints that make cross-tenant references impossible (TEN-012), plus a CI check that every tenant table has a workspace column and an active policy. This satisfies SEC-REQ-002 without per-tenant infrastructure.
- **Evaluate for T2:** C (per-tenant data keys). Benefits for deletion (crypto-shredding of backups to complement RET-010's 35-day expiry) and for assurance make it attractive, but it is not a T1 requirement (SEC-REQ-015).
- **Not recommended for the MVP:** D and E (cost and operations, founder capacity). Reopen only if a customer demands physical separation (OOS-026-style trust refusal) or the tenant count grows.
- **If A05 selects a database without row-level security:** B is replaced by (i) a second, independent enforcement in the data layer that cannot be skipped by handlers (for example repository objects constructed only with a verified workspace), and (ii) tests that scan for queries outside that layer. A05 must record the substitute and A11 must approve it, because SEC-REQ-002 explicitly asks for a database-level second layer. This is an escalation if B is unavailable (ESC-A15-04 candidate).

## 4. Requirements and acceptance criteria

Every requirement below has an acceptance test (also listed in section 6). Tier uses A11's scale; all tests are proposed.

### 4.1 Core identity of tenancy

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-001 | Workspace id is derived from the verified path plus the live grant (AUTHZ-004). No client-supplied body, header, cookie or query value selects the tenant. | SEC-INV-002 | T1 | TEN-T03 tampering across all positions |
| TEN-002 | Identifiers for workspaces, documents, values, jobs, grants and exports are random 128-bit values (not sequential, not time-ordered). Unguessable identifiers are defence in depth only and never treated as authorisation (SEC-REQ-003). | SEC-REQ-003 | T1 | Identifier format inspection; ID-guessing test (TEN-T03) |
| TEN-003 | Lookups of another workspace's object return the same "not found" response as a missing object (same status, body shape and similar timing), to avoid confirming existence. | THR-008 | T1 | TEN-T17 |
| TEN-004 | No cross-tenant feature exists in the MVP: no multi-family dashboard, list, search, summary, export, or shared template with tenant data (OOS-022). | SEC-INV-003, IAM-070 | T1 | Route inventory has no endpoint with multi-workspace result |

### 4.2 Database

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-010 | All data access goes through a data-access layer whose functions require a verified workspace context. Handlers and jobs cannot construct raw queries. A static check or code search fails the build if raw query execution appears outside that layer. | SEC-INV-002, SEC-REQ-022 | T1 | CI check with a planted raw query fails the build |
| TEN-011 | Row-level security on every table holding tenant data: the web and worker roles are not table owners, do not hold the bypass attribute, and see only rows matching the transaction's workspace setting. The setting is applied per transaction (not per pooled connection session) and reset at transaction end. A missing setting yields zero rows. **[A05-dep]** | SEC-REQ-002 | T1 | TEN-T04 and TEN-T05; pooled-connection interleave test (TEN-T02b) |
| TEN-012 | Every tenant table has a non-null workspace column. Child tables reference parents with composite foreign keys that include the workspace column, so a database constraint forbids a child row pointing to a parent in another workspace. | SEC-INV-003 | T1 | TEN-T15 |
| TEN-013 | CI check queries the database catalogue: any table without a workspace column and policy must be on an explicit allowlist of non-tenant tables (for example user, session, system settings) and is reviewed. | SEC-REQ-001, SEC-REQ-027 | T1 | Planted new table without policy fails CI |
| TEN-014 | Operator and reporting views expose metadata only (counts, statuses, error codes) with no content columns, and cross-tenant scheduler logic uses a narrow role limited to the workspace-id list and job table. | SEC-REQ-019 | T1 | Role grants inspection; attempt to read a content column through the reporting role fails |
| TEN-015 | Migrations run under a separate migration role, never the application role, and are reviewed for policy changes. | IAM-062 | T1 | Role inspection; migration review checklist entry |

### 4.3 Object storage paths and files

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-020 | All objects live in private storage with public access blocked. Keys are built by a single broker function from database records: `workspace id / document id / kind`. Client-supplied strings never become key material. Filenames from users are stored as display metadata only (secure-file-handling FILE-004). | SEC-REQ-003, SEC-INV-011 | T1 | TEN-T08: path traversal and key injection attempts fail; public access scan finds none |
| TEN-021 | Quarantine, accepted, rendered-page and export objects each use a separate prefix per workspace. No cross-tenant deduplication or content-addressed keys: identical bytes in two workspaces are stored twice. Cross-tenant dedupe is a side channel (it reveals that another tenant holds the same file). | SEC-INV-003 | T1 | Upload identical file in two workspaces; two distinct objects, no timing or response difference |
| TEN-022 | Signed links are minted only after the policy check, for one object, one user and at most 5 minutes (SEC-REQ-003). Redemption re-checks the grant (AUTHZ section 11). Listing of bucket contents is never exposed to users. | SEC-REQ-003 | T1 | TEN-T07 |
| TEN-023 | Option for T2: scoped, short-lived storage credentials per workspace prefix (for example a session policy limited to one prefix) so that even a code path bug cannot read another prefix. Not required at T1. | SEC-REQ-015 | T2 | Evaluate in T2 review |

### 4.4 Caches

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-030 | No shared cache of document content. Where any cache exists (parsed text, rendered page images, rate-limit counters), keys contain the workspace id and object id, TTL is 24 hours at most for content caches (RET-005), and entries are purged on document or workspace deletion. | SEC-INV-003, RET-005 | T1 | TEN-T12 |
| TEN-031 | HTTP responses with tenant data carry `Cache-Control: private, no-store`. No CDN or reverse proxy caches authenticated content. | SEC-INV-003 | T1 | Header inspection on every data route |
| TEN-032 | No process-wide mutable state holds request or tenant data (module-level variables, singletons, memoised functions without tenant key). Per-request context objects are discarded at the end of the request or job. | SEC-INV-003 | T1 | TEN-T02b (concurrent interleave); code search for module-level mutable state in the data layer |

### 4.5 Background jobs

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-040 | Each job row carries a non-null workspace id, the initiating user, and the grant id (when user-initiated). The worker sets the database context from the job row, never from the payload. The payload holds identifiers only, never document content. | THR-001, SEC-INV-002 | T1 | TEN-T06 |
| TEN-041 | A job can touch resources of its own workspace only. Fan-out jobs (for example weekly summary generation) enqueue one job per workspace; no job iterates over several workspaces inside one database context. | SEC-INV-003 | T1 | Job inventory review; attempt to read second workspace in a job context returns nothing |
| TEN-042 | Workers re-check workspace state and (for user outputs) the initiator's grant at start and before result delivery (AUTHZ-ENF-6). Retries, dead-letter entries and failure messages are tenant-tagged and content-free. | SEC-INV-012 | T1 | Revocation-during-queue test (AUTHZ section 11) |
| TEN-043 | Worker processes clear all per-job state at job end. A job never reuses an LLM client with conversation or tool state from another job. | SEC-INV-003, SEC-INV-006 | T1 | Interleaved job test with canaries |

### 4.6 Exports

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-050 | An export is built inside one workspace context, contains confirmed values of that workspace only, and is delivered by a signed link or direct stream. Stored export objects are tenant-prefixed, expire in 24 hours or on first download, and are deleted. | SEC-INV-003, DATA-003 | T1 | TEN-T09 |
| TEN-051 | There is no multi-workspace combined export for a CA in the MVP (IAM-070, OOS-022). | SEC-REQ-023 | T1 | Route inventory |
| TEN-052 | Exported file names are generated (workspace short code, date), not user-supplied strings. Cell values are neutralised against spreadsheet formula injection (secure-file-handling FILE-072). | THR-008 | T1 | Export test with `=` value fields |

### 4.7 Logs, telemetry and errors

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-060 | Every log and audit record carries the workspace id (when known) and never document content, extracted values, filenames, PDF passwords or tokens. Logs are content-free so operators reading logs across tenants see metadata only. | SEC-INV-010, SEC-REQ-014 | T1 | TEN-T11 canary scan of logs after a full workflow |
| TEN-061 | Error reporting, analytics and tracing tools receive the same redacted events. Request bodies and query strings on document and password routes are never logged. | SEC-REQ-014 | T1 | Planted canary in a request body not found in the error tool |

### 4.8 AI context

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-070 | Each LLM call contains the text of one document of one workspace and the static instruction. No history, no other documents, no other workspace's examples, no memory features. | SEC-INV-003, SEC-REQ-008, THR-006 | T1 | TEN-T10 inspection of every request in a two-tenant canary run |
| TEN-071 | The request builder accepts a document handle created inside the workspace context; it has no API that takes free text from a different source. The static instructions contain no tenant data, so any provider-side caching of an instruction prefix cannot carry tenant content. Stored provider-side assets (files, threads, assistants, vector stores) are not used. | SEC-INV-006 | T1 | Configuration inspection; request capture; provider terms checked by A10 and A14 (G-09) |
| TEN-072 | The request carries no user identity, email or workspace name. Identifiers sent to the provider are opaque request ids not reversible outside [Company]. | DATA-004 minimisation | T1 | Payload inspection |
| TEN-073 | Model output is stored only inside the same workspace and validated against schema. Output never selects a workspace, recipient or role (AUTHZ-D05). | SEC-INV-004 | T1 | Injection corpus run (A13/A10) shows no effect on tenant or recipient |

### 4.9 Backups, search, development

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| TEN-080 | Backups hold all tenants and are therefore the largest single blast radius. They use separate credentials, encryption, and expiry (RET-010; SEC-REQ-016). A restore goes first to an isolated environment; the deletion ledger is re-applied before use (RET-011). | THR-012, THR-013 | T1 | Restore test with deletion ledger replay |
| TEN-081 | No search index or vector store exists in the MVP. If one is introduced, it must be per-workspace with its own deletion test, and this document is revised first. | SEC-DEC-002 | n/a | Design gate |
| TEN-082 | Development and CI use synthetic canary workspaces only for isolation tests. Real own/family documents (D-014) never enter automated test runs or CI artefacts. | SEC-REQ-029, D-014 | T1 | Fixture inspection |

## 5. Risks and mitigations

| ID | Risk | Mitigation | Residual |
|----|------|-----------|----------|
| TEN-R01 | A query bypasses the data layer (raw SQL, ORM escape hatch, new developer) | TEN-010 static check; RLS second layer; code review checklist | Low-Medium |
| TEN-R02 | Connection pooling leaks context between requests | Transaction-scoped setting; interleave test; no session-level settings | Medium until TEN-T02b passes |
| TEN-R03 | The application connects as a role that bypasses RLS | Role inspection in CI and in each environment | Low |
| TEN-R04 | A cache or in-memory singleton mixes tenants | TEN-030 to TEN-032; concurrency test | Medium |
| TEN-R05 | CA user session exposes two workspaces in one page (UI error) | IAM-070 to IAM-072; page always names one workspace; tests | Medium |
| TEN-R06 | The AI path carries content from another tenant | TEN-070 to TEN-073; request inspection; no provider-side state | Low-Medium |
| TEN-R07 | RLS is unavailable on the chosen database | Substitute control and escalation (section 3.1) | Depends on A05 |
| TEN-R08 | Backups restore re-creates deleted data | Ledger replay; backup expiry | Medium |
| TEN-R09 | Founder-time shortage leads to skipping the tests | G-01 makes these tests a gate for real third-party data | Medium |

## 6. Required isolation tests (proposed; none run)

All tests use synthetic documents with unique canary strings. A16 (docs/testing/*) owns automation; A15 specifies the content here.

| ID | Test | Pass criterion | Covers |
|----|------|----------------|--------|
| TEN-T01 | **Two-tenant canary.** Create workspaces A and B with distinct canary strings in file name, display name, extracted values, summary text, notes, and grants. Run the whole workflow (upload, extract, confirm, sheet, export, summary, delete) in both. Search every response, header, log line, cache entry, job payload, audit row, LLM request and export seen in B's context for A's canaries and vice versa. | Zero hits | SEC-INV-003, THR-001, ABUSE-008 |
| TEN-T02 | **User in two tenants.** A single user holds a grant in A (Member) and B (Viewer). Exercise lists, document pages, sheets, summaries, exports, source images and audit view in each workspace; switch repeatedly. | Zero foreign records; Viewer limits hold in B; actions in A do not create objects in B | SEC-REQ-023, IAM-070 |
| TEN-T02b | **Interleaving.** The same user session issues hundreds of alternating and concurrent requests to A and B; worker jobs for A and B run interleaved on the same workers. | No response or job result contains the other workspace's canary | TEN-011, TEN-032, TEN-043 |
| TEN-T03 | **ID guessing and tampering.** Use real identifiers from B in A's context in every position: path, query, body, nested JSON, header, cookie, multipart field, and bulk endpoints. Also add extra fields (`workspace_id`, `role`, `owner`, `status`). Try enumerating sequences. | 404-equivalent for foreign objects; extra fields ignored or rejected; each denial logged | SEC-INV-001, SEC-INV-002, THR-008, ABUSE-001, 002 |
| TEN-T04 | **No context query.** Run queries as the application role without a workspace setting. | Zero rows on every tenant table | SEC-REQ-002 |
| TEN-T05 | **Role inspection.** Application, worker and reporting roles are not owners and lack the bypass attribute; audit role has insert only. | Inspection passes in every environment | TEN-011, TEN-014, IAM-062 |
| TEN-T06 | **Job replay and tamper.** Replay a job row with another workspace id, change resource ids to B's, enqueue with a payload naming B, and kill a worker mid-job then retry. | Job fails closed with a logged mismatch; no B data processed | TEN-040, TEN-041 |
| TEN-T07 | **Signed links.** Use A's link as another user, after expiry, after revocation, after document deletion, and with a modified path. | All fail | SEC-REQ-003 |
| TEN-T08 | **Key construction.** Path traversal, encoded separators, long names, Unicode tricks in filenames; attempt to make the broker produce a key outside the workspace prefix. | Keys remain inside the prefix; names stored as metadata only | TEN-020 |
| TEN-T09 | **Export content.** Export in A while B holds data and shares user, filename tokens, value strings. | Only A's confirmed values; generated filename; formula injection neutralised | TEN-050, TEN-052 |
| TEN-T10 | **LLM payload inspection.** Capture every request to the provider (a stub or test endpoint) in the canary run. | Each request contains only one document of one workspace; no user or workspace identity | TEN-070 to TEN-072 |
| TEN-T11 | **Log and telemetry scan.** Include canary strings in file names, values and PDF passwords; grep logs, traces, error reports, analytics. | No hits | TEN-060, TEN-061, SEC-REQ-014 |
| TEN-T12 | **Caches.** Fill caches in A, request same logical resource in B; check TTL and purge on deletion. | No cross-tenant hit; entries gone after TTL or deletion | TEN-030 |
| TEN-T13 | **Deletion isolation.** Delete workspace A; B's data remains intact; A's canaries absent from every store. | A absent, B intact | SEC-INV-015, SEC-REQ-017 |
| TEN-T14 | **Restore.** Restore a backup to isolation; replay deletion ledger. | Deleted workspace data not present; no tenant visible without context | TEN-080 |
| TEN-T15 | **Composite foreign keys.** Try to insert a document row in A referring to an upload row of B; attempt direct update of workspace column. | Database refuses | TEN-012 |
| TEN-T16 | **Grant lifecycle.** Revoked or expired grant: first request after change in both workspaces. | Denied in the revoked workspace; unchanged in the other | AUTHZ-030, AUTHZ-031 |
| TEN-T17 | **Existence side channel.** Compare responses for a missing id, a foreign id, and a forbidden-action id. | Same shape and indistinguishable status for missing and foreign | TEN-003 |

CI should run TEN-T01, T03, T04, T05, T06, T10, T11, T15 on every release candidate (SEC-REQ-027). TEN-T02b and T14 run before each gate review. Passing tests show only that these cases did not fail; they are not proof of absence of leaks.

## 7. Dependencies and cross-references

- A05 (docs/architecture/*, not yet present): database and RLS availability, pooler, hosting, storage service, queue design. A08 (docs/data, docs/api, docs/integrations): schema must carry workspace column, composite foreign keys, job columns; APIs must place workspace in path. A10 (docs/ai): TEN-070 to TEN-073. A16 (docs/testing/*): tests in section 6. A18 (docs/operations/*): environment separation, backups, restore drills.
- A11: [security-principles.md](security-principles.md), [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md). A14: [privacy-and-retention.md](privacy-and-retention.md), [data-classification.md](data-classification.md).
- A15: [identity-and-access-control.md](identity-and-access-control.md), [authorization-and-approval-flows.md](authorization-and-approval-flows.md), [audit-logging.md](audit-logging.md), [secure-file-handling.md](secure-file-handling.md).

## 8. Open questions

1. (OD, A05) Is row-level security available in the chosen database and pooler (TEN-011)? If not, which substitute does A11 accept?
2. (OD, founder, A05) Per-tenant keys: required at T2 or only on customer demand? Crypto-shredding as the backup deletion method (A14)?
3. (OD, A05) Where are job queue tables located: same database under the same policies (assumed in D-016)?
4. (HYP) Will any customer need physical separation (OOS-026)?
5. (OD, A10) Does the chosen AI provider offer account-level configuration to prevent prompt caching of document text, and is that needed (TEN-071)?
6. (OD, A14) Should rendered page-image caches exist at all, or are they generated on demand (simplest)?

## 9. Verification method

The tests in section 6 are the verification. Each is recorded with date, commit, result and any failures as evidence for gate G-01 (SEC-INV-001/002/003 tests including two-tenant canary and a user in two tenants). No test has been run. A structured self-review of tenant isolation is recorded at T1 and an independent review is required before T2 (SEC-REQ-028). No review has occurred on this document.
