# Audit Logging: Events, Fields, Tamper Resistance, Retention, Exclusions

- **Status:** Draft
- **Owner:** A15 (Identity and Access Control Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-04 (Squad 2)

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OD) / Approved decision (AD). Everything is **PROPOSED**. VF: no code exists; nothing is implemented, tested or reviewed. Retention periods are not decided here (section 8).

## 1. Purpose and scope

Defines the audit trail that lets the founder, the customer and a future reviewer answer "who did what to which workspace object, when, and was it allowed". It implements SEC-INV-009 (append-only trail), SEC-INV-010 (nothing sensitive in logs), SEC-REQ-012 (event list), SEC-REQ-014 (logging hygiene), SEC-REQ-019 (operator access visible to customers), G-08 and the transparency principle in A14's [privacy-and-retention.md](privacy-and-retention.md) s.5 item 7.

In scope: the security and workflow audit trail, the customer-visible access log, and the content rules for application logs. Out of scope: product analytics, performance monitoring (they follow the same exclusions list), SIEM tooling, and incident response procedure (A18/A11).

Related: [identity-and-access-control.md](identity-and-access-control.md), [authorization-and-approval-flows.md](authorization-and-approval-flows.md), [tenant-isolation.md](tenant-isolation.md), [secure-file-handling.md](secure-file-handling.md); A11's [security-principles.md](security-principles.md), [threat-model.md](threat-model.md); A14's [data-classification.md](data-classification.md) (DATA-028 logs are C2, C3 if payloads leak).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AUD-A01 | Pilot volume is small (a handful of workspaces, hundreds to low thousands of events a day). Storage and cost are not constraints; clarity and integrity are. | HYP |
| AUD-A02 | Audit records are identifiers and metadata, so they sit at class C2 (DATA-028) provided the exclusions in section 7 hold. | WA |
| AUD-A03 | The audit store location (same database vs separate service) is not chosen by A05. Options are given in section 6. | OD (A05) |
| AUD-A04 | Hosting is in India if available (D-016). Whether logs must stay in India is a counsel question (section 8). | OD |
| AUD-A05 | The founder cannot be fully prevented from altering logs while holding cloud-account root; the design aims at tamper evidence and external anchoring, not impossibility (see section 6.3). | VF-grounded (ASM-004) |

## 3. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| AUD-D01 | Audit is an application feature with its own insert-only store and role, separate from operational logs. | WA | Different retention, integrity and audience (SEC-INV-009). |
| AUD-D02 | Sensitive actions fail closed: if the audit event cannot be written, the action does not proceed. | WA | "No audit, no action" prevents silent gaps (grant change, export, delete, break-glass). |
| AUD-D03 | A hash chain over audit rows plus periodic external anchoring is built from the start. A11 lists tamper-evidence as T2 (SEC-REQ-012); doing it at T1 is stricter and cheap. | WA | Not a waiver of anything; it exceeds the A11 tier. |
| AUD-D04 | Customers (Owners) see their workspace's access log, including operator access. | WA | A14 transparency; SEC-REQ-019. |
| AUD-D05 | Log retention is a configuration value per log class; no value is chosen here. | OD for counsel (D-013) | Candidate periods conflict. |
| AUD-D06 | Allowlist-only logging: events are typed records with fixed fields; free-form message strings from request data are not accepted into audit or operational logs. | WA | Prevents content leaking by accident (SEC-REQ-014). |

## 4. Event catalogue

Each event has a stable identifier. "Sev" is a default severity for alerting (I information, W warning, H high). All events carry the common fields in section 5. Events marked **FC** are fail-closed (AUD-D02). Events marked **CV** appear in the customer-visible access log (AUD-060).

### 4.1 Authentication and account (actor: user or anonymous)

| ID | Event | Extra fields (beyond common) | Sev | Notes |
|----|-------|------------------------------|-----|-------|
| AUD-E01 | Login succeeded | factors used, device label hash, new-device flag | I | Never the password or code |
| AUD-E02 | Login failed | failure reason class (credential, factor, throttled), account id if known | W on bursts | Unknown email logs a hash-less generic "unknown account" count, not the typed address |
| AUD-E03 | MFA factor enrolled, removed or used for recovery | factor type | H | Notice to user |
| AUD-E04 | Password changed or reset | method | H | Sessions revoked |
| AUD-E05 | Recovery started, hold applied, completed, cancelled | stage | H | 72-hour hold (IAM-031) |
| AUD-E06 | Session revoked or expired | reason (logout, admin, security) | I | |
| AUD-E07 | Email address changed or verified | old/new address hashes | H | Not the plain address |
| AUD-E08 | Throttle or lockout triggered | scope (account, IP, global) | W | |
| AUD-E09 | Step-up succeeded or failed | action type, age | I / W | **FC** for the gated action |

### 4.2 Authorization and grants

| ID | Event | Extra fields | Sev | Notes |
|----|-------|--------------|-----|-------|
| AUD-E10 | Access denied (route policy) | ACT id, reason code (no grant, role, expired, wrong workspace, state) | W | Rate-aggregated if bursty |
| AUD-E11 | Cross-workspace reference attempted | claimed workspace id, object id, route | H | THR-001 detection; always alert |
| AUD-E12 | Mass-assignment or forbidden-field attempt | field names (not values) | W | |
| AUD-E13 | Invite created, accepted, expired, voided | grant id, role, type, expiry | I | **CV** |
| AUD-E14 | Grant created, changed, extended, promoted, revoked, expired | grant id, role before/after, expiry before/after, actor | H | **FC**, **CV** |
| AUD-E15 | Ownership transferred; last-Owner rule refused | from, to | H | **FC**, **CV** |
| AUD-E16 | Access review prompt shown and result | grant ids | I | |

### 4.3 Documents and extraction

| ID | Event | Extra fields | Sev | Notes |
|----|-------|--------------|-----|-------|
| AUD-E20 | Upload received | document id, size, SHA-256 of bytes | I | No filename |
| AUD-E21 | File validation outcome | stage (type, structure, limits, scan), result, reason code | I / W | Reject reasons from FILE catalogue |
| AUD-E22 | Document accepted or quarantined or rejected | state, reason code | I | |
| AUD-E23 | Encrypted PDF detected; decryption attempted | attempt number, success flag | I | **Never the password** |
| AUD-E24 | Source page viewed | document id, page | I | **CV** |
| AUD-E25 | Original downloaded | document id | I | **CV**, alert on bursts |
| AUD-E26 | Extraction job started, completed, failed | job id, model id, input/output token counts, duration | I | No prompt or output content |
| AUD-E27 | Document deleted (and derived data purge result per store) | document id, store result list | H | **FC**, **CV**; deletion ledger link |
| AUD-E28 | Sandbox failure, timeout or limit hit | limit name | W | |

### 4.4 Workflow approvals

| ID | Event | Extra fields | Sev | Notes |
|----|-------|--------------|-----|-------|
| AUD-E30 | Value edited | value id, version before/after, editor | I | Values themselves live in the product's edit history (MVP-021), not here |
| AUD-E31 | **AP1** value confirmed or reopened | value id, version, method (single, bulk) | I | **CV** |
| AUD-E32 | Summary drafted, marked stale | summary id, content hash | I | |
| AUD-E33 | **AP2** summary released or withdrawn | summary id, content hash, releaser, two-person rule flag | H | **FC**, **CV** |

### 4.5 Export and workspace

| ID | Event | Extra fields | Sev | Notes |
|----|-------|--------------|-----|-------|
| AUD-E40 | Export requested, built, downloaded, expired, discarded (revoked) | export id, row count, step-up age | H | **FC** at request, **CV** |
| AUD-E41 | Workspace created | creator, attestation reference, authority contact id | I | **CV** |
| AUD-E42 | Workspace setting changed (retention, two-person rule) | setting, before/after | H | **FC**, **CV** |
| AUD-E43 | Workspace suspended or resumed | actor, reason code | H | **CV** |
| AUD-E44 | Workspace deletion requested, cancelled, executed | cooling-off end, ledger id | H | **FC**, **CV** |
| AUD-E45 | Quota exceeded | quota name | W | |

### 4.6 Operator and system

| ID | Event | Extra fields | Sev | Notes |
|----|-------|--------------|-----|-------|
| AUD-E50 | Operator authenticated | hardware key id hash | H | Every operator login |
| AUD-E51 | Operator metadata view | scope (system, workspace id, job ids) | I | **CV** when it concerns a workspace |
| AUD-E52 | Break-glass requested, approved, denied, lapsed | request id, document ids, purpose code, duration, approver | H | **FC**, **CV** |
| AUD-E53 | Break-glass content view | request id, document id, page | H | **CV**, one event per document view |
| AUD-E54 | Break-glass expired or revoked | request id, by whom | H | **CV** |
| AUD-E55 | Containment action (disable LLM, disable uploads, revoke sessions, suspend workspace, rotate secret) | action, scope | H | **CV** where workspace-scoped |
| AUD-E56 | Configuration or deployment change affecting security (auth settings, policy table, RLS migration, secret rotation) | change id, commit ref | H | |
| AUD-E57 | Backup restore performed; deletion ledger replayed | environment, ledger range | H | |
| AUD-E58 | Audit chain verification result (pass, break, anchor mismatch) | range, result | I / H | Break is high severity |
| AUD-E59 | Tenant mismatch detected in a job or query | job id, expected vs actual workspace | H | THR-001 |
| AUD-E60 | Provider-side access to storage or database outside the application (from cloud provider logs) | source, principal | H | Imported from provider logs (AUD-033) |

## 5. Fields

### 5.1 Common fields on every event (AUD-020)

| Field | Meaning | Notes |
|-------|---------|-------|
| event id | Random unique id | |
| schema version | Version of the event definition | |
| occurred at | UTC timestamp, set by the server, millisecond precision | Source: server clock (NTP-synchronised host) |
| sequence | Monotonic number within the chain | Supports gap detection |
| event type | ID from the catalogue | |
| actor type | user, operator, service (job), system, anonymous | |
| actor id | User, operator or service identity id | Not an email address |
| acting grant | Grant id used, when any | Shows which authority |
| session ref | Hash-derived short reference of the session, never the token | Supports revoke-all analysis |
| workspace id | The workspace affected, or empty before authentication | Supports TEN-060 |
| resource type and id | Document, value, summary, grant, export, workspace | |
| action | Verb | |
| outcome | allowed, denied, error | Denials carry a reason code |
| reason code | Fixed vocabulary | Never free text |
| request id and job id | Correlation identifiers across web, worker and LLM call | MasterAgent s6 |
| source address | IP address (and coarse region) | Personal data; retention is OD (AUD-A04, section 8) |
| client hint | Browser family and platform only | Not the full user agent |
| authentication context | Factors used, time since last step-up | |
| previous hash and row hash | Hash chain values | Section 6 |

### 5.2 Rules

- AUD-021: Fields come from fixed schemas. Unknown fields are dropped and counted (AUD-D06).
- AUD-022: Time order is by sequence, not timestamp. A sequence gap or time moving backwards raises AUD-E58.
- AUD-023: Reason codes and event types are defined in one list that the code and the tests both read, so a missing code fails a test.

## 6. Integrity and tamper resistance

### 6.1 Requirements

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| AUD-030 | The application role has insert-only permission on audit storage. Update, delete and truncate are not granted to any application, worker, reporting or migration role. A database-level guard also rejects update and delete statements. | SEC-INV-009, SEC-REQ-012 | T1 | AUD-T02: attempts by each role to update, delete and truncate fail |
| AUD-031 | Each row stores the hash of the previous row and its own hash over its fields, per chain (one global chain; optionally one per workspace). The hash uses a keyed construction with the key held outside the audit store (secret store) so that someone with write access to the table alone cannot recompute it. **[A05-dep]** on key storage. | SEC-REQ-012 (tamper-evident at T2) | T1 (A15 proposal) | AUD-T03: modify a row in a test copy; the verification job reports the break |
| AUD-032 | A scheduled verification job recomputes the chain and compares the latest head hash and row count with the external anchor (AUD-033). Mismatch raises AUD-E58 high. | SEC-INV-009 | T1 | AUD-T04: tamper then run job; alert fires |
| AUD-033 | Anchoring: at least daily, the chain head hash, row count and time are written to storage in a separate account or provider project whose delete and overwrite rights are not held by the application role or the founder's day-to-day identity (write-once retention or object lock where offered). Provider-side access logs for the primary database and object store are exported to the same separate store and imported as AUD-E60. | SEC-REQ-012, SEC-REQ-016 | T1 | Inspection of anchor store permissions; attempt to delete an anchor using production credentials fails |
| AUD-034 | Optional stronger anchor (OD): a weekly digest of the chain head hash is included in the Owner notification so customers hold independent evidence; or a trusted timestamp service is used. | THR-009 | T2 candidate | Decision record |
| AUD-035 | Sensitive actions (marked **FC** in section 4) write the audit event in the same database transaction as the action; if that write fails the action is rolled back. For file and report access, the event is written before the signed link or bytes are issued. | SEC-REQ-012 | T1 | AUD-T05: make the audit store unavailable; each FC action fails closed |
| AUD-036 | Audit configuration cannot be disabled or reduced without an AUD-E56 event, and the audit role's grants are inspected in CI. | SEC-INV-009 | T1 | Role grants inspection |
| AUD-037 | Reading the audit trail is itself logged for operator identities (AUD-E51). The operator's day-to-day role has read access to a content-free metadata view only. | SEC-REQ-019 | T1 | Operator read produces an event |
| AUD-038 | Audit rows are included in backups (separate credentials, SEC-REQ-016). Restore does not replace the anchor store, so a restore that drops rows is detectable. | SEC-REQ-016 | T1 | Restore test followed by chain verification |

### 6.2 Storage options (A05 decides)

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| S1 | Insert-only table in the primary database (separate schema, separate role) plus external anchor | Simple, transactional with the action (AUD-035), cheap | Founder with database admin credentials can alter rows; relies on the anchor for evidence |
| S2 | Separate managed log or ledger service written by the app | Stronger separation; may offer immutability | Extra vendor and subprocessor (diligence, residency); not transactional with the action; more to run |
| S3 | S1 plus streaming copy to write-once storage in a separate account | Keeps transactionality and adds an independent copy | A little more setup |

Recommendation (WA): S3 (S1 with AUD-033 anchoring and a write-once copy), because it is the smallest design that gives transactional fail-closed writes and an independent evidence copy. Subject to A05's ADR and A14's subprocessor view.

### 6.3 Honest limit

If one person controls both the production account and the anchor account, that person can alter evidence undetected. AUD-033 therefore requires that the anchor account's destructive rights are not held by the day-to-day identity (separate hardware-keyed identity, break-glass style process), and AUD-034, an independent reviewer (SEC-REQ-028) and customer-held digests reduce the residual. This is part of the founder-as-operator risk escalated in ESC-001 and ESC-A15-02.

## 7. What is never logged

Applies to audit trail, application logs, traces, analytics, error reports, URLs, queue payloads, and support tickets (SEC-INV-010, SEC-REQ-014, DATA-003 C3/C4 rules).

| Never | Instead |
|-------|---------|
| Document content, extracted text, extracted values (amounts, dates, counterparties), summary text | Document id, value id, version number, content hash |
| PDF passwords, any password, passkey data, TOTP secrets, recovery codes | Event "decryption attempted", attempt number, success flag |
| Session tokens, signed URLs, invite tokens, API keys, secrets, cookies | Hash-derived reference, token id |
| Full PAN, Aadhaar number, account, folio and card numbers, UPI handles, bank details | None; if a reference is needed use a salted hash with a workspace-specific salt, or last 4 only where DATA-040 permits |
| Request and response bodies for document, password, grant and export routes | Route id, status, sizes |
| File names, document titles, workspace display names, user-entered notes | Ids and a content hash |
| Prompts and model completions | Model id, token counts, duration, schema-validation outcome (debug capture is opt-in, 7 days at most, synthetic data first, RET-006) |
| Email addresses in plain form where an id will do | User id; address hashes where equality is needed |
| Query strings on sensitive routes | Route template only |
| Stack traces that include argument values | Exception class, code location, correlation id |

Implementation notes (proposed, no code): events are typed records with allowlisted fields (AUD-D06); the logger drops unknown fields; exception handling scrubs arguments; a CI canary test plants known strings in file names, values and passwords, runs a full workflow, and scans all log outputs (TEN-T11, AUD-T07). IP address and coarse region are kept as security metadata; their retention and notice are an Open decision for A14 and counsel (personal data; section 8).

## 8. Retention (open for counsel)

**Status: Open decision. No retention period is decided here.** A21 flagged and the orchestrator logged as D-013 that A14's RET-008 sets operational logs at 90 days, while the DPDP Rules are reported to need one year and the CERT-In Directions of April 2022 are reported to need ICT logs kept 180 days (rolling, within India). All of these are secondary-source reports not verified against primary text ([privacy-and-retention.md](privacy-and-retention.md) s.8; [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md)). RET-008 itself leaves audit-log duration open and mentions 180 days as unverified. Treat 90 days as likely too short until counsel answers (D-013).

| Item | What I do | What I do not do |
|------|-----------|------------------|
| Design | Retention is a per-class configuration value (audit trail, customer-visible access log, operational logs, anchors, deletion ledger). Changing it produces AUD-E56. | Choose a value |
| Sizing | Plan capacity for the longest candidate (one year or more) so that a counsel answer needs no redesign. Sizing is not a decision. | Treat sizing as approval of one year |
| Classes for counsel | (1) Security/audit events (section 4); (2) operational application logs; (3) customer-visible access log; (4) operator-access records (RET-013); (5) IP addresses within each; (6) deletion ledger (RET-011). Ask for each: minimum, maximum, location (India only?), and treatment on user or workspace deletion. | Decide which class falls under which law |
| Interaction with deletion | Audit events keep identifiers, not content, so a workspace deletion leaves a content-free trail (deletion ledger, RET-011). Whether pseudonymous identifiers in retained logs satisfy erasure requests is a counsel question. | Delete audit evidence on request without an answer |
| Residency | Audit storage and anchors should be in India if the hosting is (AUD-A04); whether this is required is for counsel (LEGAL-Q-006). | |

Proposed question to add to the LEGAL-Q set for counsel (A14/A21 own that list): "For each log class above, what minimum and maximum retention applies to [Company] as a processor or fiduciary, where must the logs be stored, and may IP addresses be kept for that period?"

## 9. Customer-visible access log

| ID | Requirement | Ref | Acceptance test |
|----|-------------|-----|-----------------|
| AUD-060 | Owners of a workspace can view events marked **CV** for that workspace: grants and invites, document views and downloads (who, when), exports, confirmations and releases, deletions, workspace changes, and every operator event. Owners do not see other users' IP addresses, failed logins or events of other workspaces. | SEC-REQ-019, privacy s.5.7 | Owner view lists events; foreign workspace events absent (TEN-T01) |
| AUD-061 | Members and Viewers see only their own activity. | AUTHZ-ACT-25 | Matrix test |
| AUD-062 | The log view is generated from the audit store with workspace scoping (ENF-3/4), not from a separate copy. | TEN-010 | Inspection |

## 10. Detection rules (initial, for the founder's alerts)

| ID | Rule | Source events | Response |
|----|------|---------------|----------|
| AUD-050 | Any cross-workspace reference or tenant mismatch | AUD-E11, E59 | Investigate immediately; consider suspend |
| AUD-051 | Burst of denials from one actor (default 20 in 5 minutes) | AUD-E10 | Review; possible enumeration |
| AUD-052 | New device login followed within 30 minutes by export or burst of downloads | AUD-E01, E25, E40 | Contact user out of band; revoke sessions |
| AUD-053 | One identity touching many workspaces in a short window | AUD-E01, E24, E40 | Review (IAM-074) |
| AUD-054 | Any operator event outside an approved break-glass window | AUD-E51, E53, E60 | High severity |
| AUD-055 | Audit chain break or anchor mismatch | AUD-E58 | Treat as incident; preserve evidence |
| AUD-056 | MFA removed or recovery completed, followed by grant or export | AUD-E03, E05, E14, E40 | Review |
| AUD-057 | Sandbox failures or limit hits above baseline | AUD-E28 | Possible hostile upload campaign |

Alert payloads carry identifiers and event types only.

## 11. Acceptance tests (proposed; none run)

| ID | Test | Covers |
|----|------|--------|
| AUD-T01 | **Coverage.** Script every action in the authorization decision table (ACT-01 to ACT-33), both allowed and denied. Each produces the expected catalogue events with all common fields. | SEC-REQ-012, G-08 |
| AUD-T02 | **Immutability.** Using each non-owner role, attempt update, delete, truncate and drop on audit storage. | SEC-INV-009, AUD-030 |
| AUD-T03 | **Tamper evidence.** In a copy, alter, delete and reorder rows. | AUD-031 |
| AUD-T04 | **Anchor check.** Alter the primary and run verification; remove an anchor using production credentials. | AUD-032, AUD-033 |
| AUD-T05 | **Fail closed.** Make audit writes fail during export, grant change, deletion, release and break-glass approval. | AUD-035 |
| AUD-T06 | **Customer visibility.** Perform operator break-glass on workspace A; Owner of A sees events; Owner of B sees none. | AUD-060, SEC-REQ-019 |
| AUD-T07 | **Content exclusion.** Plant canary strings in file names, values, PDF password, request bodies and tokens; run full workflow with an induced exception; scan audit, logs, traces, analytics, error tool. | SEC-INV-010, AUD-D06 |
| AUD-T08 | **Operator reads.** Operator reads the audit metadata view and attempts to read content fields. | AUD-037 |
| AUD-T09 | **Config change.** Change retention and audit settings; confirm AUD-E56 and Owner-visible record. | AUD-036 |
| AUD-T10 | **Restore.** Restore backup, verify chain against anchor, detect deliberately removed rows. | AUD-038 |

## 12. Risks and mitigations

| ID | Risk | Mitigation | Residual |
|----|------|-----------|----------|
| AUD-R01 | Founder with root alters the trail | Hash chain, external anchor with separate destructive rights, customer digests, reviewer before T2 | Medium |
| AUD-R02 | Audit becomes a data leak (content slips in) | Allowlisted typed events; canary scan; code review checklist | Low-Medium |
| AUD-R03 | Retention too short for a legal duty | Retention as configuration; counsel question; capacity sized for longest candidate | Open |
| AUD-R04 | Alert fatigue for a solo operator | Few rules (section 10); aggregate noisy denials; weekly review | Medium |
| AUD-R05 | Fail-closed audit takes the product down when the store has trouble | Monitor the store; kill switch documented; limit FC to the listed events | Low-Medium |
| AUD-R06 | IP addresses and device info raise privacy issues | Minimise (coarse region, browser family), A14 and counsel on retention | Low-Medium |
| AUD-R07 | Provider-side logs unavailable for the chosen host | Treat as an A05 selection criterion | Depends on A05 |

## 13. Dependencies and cross-references

- A05 (docs/architecture/*): audit storage option, secret storage for the chain key, time source, region. A08 (docs/data, docs/api): audit event schema fields, API for the Owner access log. A10 (docs/ai): model-call metadata fields. A16 (docs/testing/*): AUD-T01 to T10. A18 (docs/operations/*): alert routing, weekly review, anchor store administration.
- A11: [security-principles.md](security-principles.md), [threat-model.md](threat-model.md). A14: [privacy-and-retention.md](privacy-and-retention.md), [data-classification.md](data-classification.md). A21: [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md). Decisions: [decision-log.md](../engineering/decision-log.md) (D-013, D-014).

## 14. Open questions

1. (OD, counsel via A14/A21) Retention periods and location per log class; treatment of IP addresses; erasure interaction (section 8).
2. (OD, A05) Storage option S1, S2 or S3; where the chain key lives; provider log export availability.
3. (OD, founder) Include chain-head digests in Owner notifications (AUD-034)?
4. (OD, A14) May the customer-visible log show the operator's name or only "[Company] staff"? Proposed: "[Company] staff" with a stable pseudonym.
5. (OD, founder) Alert channel and weekly review time budget given about 10 hours a week (D-011).
6. (HYP) Do customers want exportable access logs? Not in MVP.

## 15. Verification method

The ten tests in section 11 are the verification, run by A16 automation and the founder's manual drills (anchor permission inspection, restore verification). Evidence is dated and linked from the gate G-08 record. Nothing has been run and no review has occurred on this document. Independent review precedes T2.
