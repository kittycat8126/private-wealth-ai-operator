# Authorization Model, Approval Flows, Step-up and Break-glass

- **Status:** Draft
- **Owner:** A15 (Identity and Access Control Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-04 (Squad 2)

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OD) / Approved decision (AD). Approved decisions used: D-007 (upload only), D-008 (narrow MVP, human confirms every value), D-009 (CA firms first), D-014 (own/family documents in dev). Everything is **PROPOSED**; VF: no code exists, nothing is implemented, tested or reviewed. Limits and durations are Working assumptions to tune.

## 1. Purpose and scope

Defines who may do what, where the server enforces it, how workflow approvals (AP1 confirm extraction, AP2 release summary) differ from permission, which actions need step-up verification, how grants are created, expire and are revoked everywhere, and how the operator can reach customer content only through consent-gated break-glass.

Companion documents: authentication in [identity-and-access-control.md](identity-and-access-control.md); data separation in [tenant-isolation.md](tenant-isolation.md); events in [audit-logging.md](audit-logging.md); uploads in [secure-file-handling.md](secure-file-handling.md). A11 sources: [security-principles.md](security-principles.md) (SEC-INV-001, 002, 004, 007, 012; SEC-REQ-001, 003, 019, 023, 024), [threat-model.md](threat-model.md) (THR-002, THR-008, THR-009), [abuse-cases.md](abuse-cases.md) (ABUSE-001 to 004, 012, 014). Product sources: [mvp-scope.md](../product/mvp-scope.md), [out-of-scope.md](../product/out-of-scope.md), [personas-and-roles.md](../product/personas-and-roles.md).

Out of scope: payment, transfer, trade, filing, signing and any other consequential action (OOS-001 to OOS-005, SEC-INV-007). No such capability exists to be authorised.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AUTHZ-A01 | Tenant = one family workspace (SEC-DEC-005, WA). A CA firm is not a data tenant in the MVP. | WA |
| AUTHZ-A02 | The MVP has no email ingestion (D-007) and, per MVP-050 and MVP-D3, no emailed summary. Release (AP2) therefore means "make the summary visible in-app and downloadable to workspace members". Weekly email is Later and would add recipient controls (AUTHZ-058). | AD (D-007) plus WA |
| AUTHZ-A03 | Most pilots have one to three people per workspace. A tiny role set is enough; richer roles (EA with dates only, RM, property manager) are Later, as OOS-023 says. | HYP |
| AUTHZ-A04 | A CA may create a workspace on behalf of a family and be its Owner, with a recorded attestation of the family's authority (privacy doc s.5 item 3). The family then confirms. | WA |
| AUTHZ-A05 | The technology for policy checks (in-code module vs an external policy engine) is not chosen by A05. This document is technology-neutral. | OD (A05) |
| AUTHZ-A06 | PostgreSQL is the database (D-016, WA). Items that rely on row-level security are tagged **[A05-dep]**. | WA |

## 3. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| AUTHZ-D01 | Organisational role (what the person does, PERS-xxx) is a display label only. Access comes from a per-workspace grant. | WA (follows persona PD-01) | Title-based access fails for EAs, next-gen members and CAs. |
| AUTHZ-D02 | Three workspace roles: Owner, Member, Viewer. Delegates (external advisers such as a CA) are Members or Viewers with type "delegate", mandatory expiry and fewer powers. Delegates are never Owners. | WA | Matches SEC-REQ-023 and the threat-model roles (owner, member, delegate). |
| AUTHZ-D03 | The same person may confirm what they uploaded (AP1). Self-approval is forbidden for access changes (grants, operator access). | WA | AP1 is the review step D-008 requires; a solo user must be able to do it. Persona PR-002 is read as applying to access requests (conflict logged, section 14). |
| AUTHZ-D04 | Policy is a single in-code module with a declarative table of action to capability, called from every handler and every job. No external policy engine in the MVP. | WA, A05-dependent | Fewest moving parts for a solo founder; the table is also the source for the authorisation matrix test. |
| AUTHZ-D05 | No model output, document text, or job payload can create, change or approve a permission or approval. | AD-aligned (SEC-INV-004, MasterAgent s6) | The model advises; code decides. |
| AUTHZ-D06 | The operator has no standing content access. Content access requires a customer-approved, time-limited, logged break-glass grant. | WA, responds to ESC-001 | SEC-REQ-019. |

## 4. Principles (AUTHZ-001 to AUTHZ-009)

| ID | Principle | A11 ref | Acceptance test |
|----|-----------|---------|-----------------|
| AUTHZ-001 | Deny by default. A request is allowed only if a rule explicitly allows it. A route or job with no policy declaration fails the CI build. | SEC-INV-001, SEC-REQ-001 | CI test enumerates all routes and job types; one with no declaration fails the build (planted test route). |
| AUTHZ-002 | Authentication, authorization and workflow approval are three separate evaluations in a fixed order (section 7). Passing one never implies another. | MasterAgent s6 | Unit tests: valid session with no grant is denied; grant with the wrong state is denied; approval state without grant is denied. |
| AUTHZ-003 | The server decides. The user interface may hide buttons, but every action is re-checked in the server, and the UI is never evidence of permission. | SEC-INV-001 | API tests call each action directly with a low-privilege session. |
| AUTHZ-004 | The tenant identity comes from the verified path and the live grant. It never comes from a client-supplied body, header or cookie field. | SEC-INV-002 | Tamper tests across path, query, body, header (TEN-T03). |
| AUTHZ-005 | Authorization is evaluated on the resource: the object's own workspace identifier must equal the active workspace. Knowing an identifier proves nothing (BOLA defence). | SEC-INV-001, THR-008 | ID-guessing tests (TEN-T03). |
| AUTHZ-006 | Permission is checked twice: at the route (does the role have this capability in this workspace) and in the use-case function (so a job or internal caller cannot skip the route). Data access is a third layer (TEN-010, TEN-011). | SEC-REQ-001, SEC-REQ-002 | Calling the use-case function directly with a wrong-workspace principal fails. |
| AUTHZ-007 | Mass-assignment defence: writable fields are allowlisted per action. Role, workspace, grant, owner and status fields are never writable from a general update request. | THR-008 | Request with extra `role`, `workspace_id`, `status` fields is rejected or ignored and logged. |
| AUTHZ-008 | Every allow and every deny of a sensitive action produces an audit event with the reason code (section AUD in [audit-logging.md](audit-logging.md)). | SEC-INV-009, SEC-REQ-012 | Event present for scripted allow and deny cases. |
| AUTHZ-009 | Service and job identities hold no capability to confirm, release, grant, export or delete on behalf of a person. | SEC-INV-004, SEC-INV-007 | Attempt by a worker context to call confirm/release is denied. |

## 5. Roles and capabilities

### 5.1 Principals and grants

A **grant** links one user to one workspace. Fields (conceptual): grant id, workspace, user, role (Owner, Member, Viewer), type (principal or delegate), created by, created at, expires at (required for delegates), revoked at, revoked by, version. A user may hold grants in many workspaces (identity doc, section 8). Organisational labels are stored on the user or grant for display only.

| ID | Rule | Acceptance test |
|----|------|-----------------|
| AUTHZ-010 | Capabilities are fixed by role; there are no per-user custom permissions in the MVP. | Table-driven test of role to capability. |
| AUTHZ-011 | Only an Owner can invite, create, change, extend or promote a grant. Members, Viewers, delegates, the operator and any job cannot. | Matrix test, rows A05 to A07. |
| AUTHZ-012 | A grant cannot be created or extended by its own grantee, and an Owner cannot increase their own authority beyond Owner. | Self-grant test returns denied and is logged. |
| AUTHZ-013 | A delegate type grant cannot have the Owner role, cannot invite, cannot delete the workspace, cannot change retention, and cannot approve operator access. | Matrix test. |
| AUTHZ-014 | A workspace Viewer can see confirmed values, the consolidated sheet and released summaries. Viewers cannot upload, edit, confirm, release, export or download originals. Viewer source-page images are derived renders (secure-file-handling doc, FILE-070). | Matrix test. |

### 5.2 Capabilities by role (summary of the decision table)

- **Owner:** everything inside the workspace, including grants, retention, workspace deletion, break-glass approval, audit view.
- **Member:** upload, view, correct, confirm (AP1), export, release (AP2), delete own uploads.
- **Viewer:** read confirmed outputs and released summaries only.
- **Operator:** none by default on content. System metadata and containment actions only; content by break-glass.

## 6. Decision table: every MVP action versus role

Legend: **Y** allowed; **N** denied; **own** only items the user uploaded; **-** not applicable. "Non-member" means an authenticated user without a live grant in this workspace (including a user who belongs to a different workspace); every cell for them is **N**, with the response indistinguishable from "not found" for resource lookups. SU-1 is step-up (section 8). Enforcement point codes ENF-1 to ENF-8 are defined in 6.1.

Actions follow the MVP requirements MVP-001 to MVP-051 in [mvp-scope.md](../product/mvp-scope.md).

| ID | Action | Owner | Member | Viewer | Operator | Non-member | Precondition / step-up | Enforcement point |
|----|--------|-------|--------|--------|----------|-----------|------------------------|-------------------|
| ACT-01 | Sign in, manage own MFA, sessions, recovery codes | Y | Y | Y | Y (operator identity) | Y (self only) | Factor changes require SU-1 | ENF-1 |
| ACT-02 | List my workspaces (names, role, expiry only) | Y | Y | Y | N | Y (own memberships) | None | ENF-1, ENF-3 |
| ACT-03 | Create a workspace | Y (any verified user) | Y | Y | N | Y | Becomes Owner; quota; attestation recorded (AUTHZ-044) | ENF-2, ENF-7 |
| ACT-04 | View workspace members and grants | Y | Y (names, roles) | N | N | N | None | ENF-2, ENF-3 |
| ACT-05 | Invite or create a grant | Y | N | N | N | N | SU-1; delegate needs expiry; not self | ENF-2, ENF-8 |
| ACT-06 | Change, extend or promote a grant | Y | N | N | N | N | SU-1 | ENF-2, ENF-8 |
| ACT-07 | Revoke a grant (not self-last-Owner) | Y | N | N | N | N | No step-up for revoking Members/Viewers/delegates, for speed; SU-1 to remove another Owner; always notifies | ENF-2, ENF-7 |
| ACT-08 | Upload PDF (D-007 upload only) | Y | Y | N | N | N | Passes secure-file pipeline; quota | ENF-2, ENF-5 (writes via broker) |
| ACT-09 | List documents (type, date, status, display name) | Y | Y | Y | N (metadata only via ACT-26) | N | Workspace match | ENF-2, ENF-3, ENF-4 |
| ACT-10 | View a source-page image of a document | Y | Y | Y | N (break-glass only) | N | Derived render only | ENF-2, ENF-5 |
| ACT-11 | Download the original file | Y | Y | N | N (break-glass: no download) | N | Logged; short-lived signed link (<= 5 min), bound to user and object | ENF-2, ENF-5 |
| ACT-12 | Run or re-run extraction | Y | Y | N | N | N | Document in accepted state; quota | ENF-2, ENF-6, ENF-7 |
| ACT-13 | View extracted values with provenance (unconfirmed included) | Y | Y | N | N | N | None | ENF-2, ENF-3 |
| ACT-14 | Edit or correct a value | Y | Y | N | N | N | Value not under a released summary lock (AUTHZ-052); history recorded (MVP-021) | ENF-2, ENF-7 |
| ACT-15 | **Confirm a value (AP1)** | Y | Y | N | N | N | Against current value version; confirmer holds the capability at commit time; service identities cannot (AUTHZ-009) | ENF-2, ENF-7 |
| ACT-16 | Reopen (unconfirm) a confirmed value | Y | Y | N | N | N | Invalidates dependent draft or release (AUTHZ-052) | ENF-2, ENF-7 |
| ACT-17 | View the consolidated sheet (confirmed values only) | Y | Y | Y | N | N | MVP-020: unconfirmed never shown | ENF-2, ENF-3 |
| ACT-18 | Export the sheet (download) | Y | Y | N | N | N | SU-1; rate limit; Owners notified | ENF-2, ENF-8 |
| ACT-19 | View or regenerate the summary draft | Y | Y | N | N | N | Built only from confirmed values | ENF-2, ENF-7 |
| ACT-20 | **Release the summary (AP2)** | Y | Y | N | N | N | Draft current; all included values confirmed; optional two-person rule (AUTHZ-051) | ENF-2, ENF-7 |
| ACT-21 | View a released summary | Y | Y | Y | N | N | Workspace match | ENF-2, ENF-3 |
| ACT-22 | Withdraw (recall) a released summary | Y | Y | N | N | N | Recorded; Viewers lose access | ENF-2, ENF-7 |
| ACT-23 | Delete a document and its derived data (MVP-041) | Y (any) | own | N | N | N | SU-1; deletion job cascades (A14 RET) | ENF-2, ENF-8, ENF-6 |
| ACT-24 | Delete the workspace | Y | N | N | N (runs job only on Owner instruction) | N | SU-1 plus 72-hour cooling-off and notices (AUTHZ-046) | ENF-2, ENF-8, ENF-7 |
| ACT-25 | View the workspace access and audit log (customer-visible) | Y | N | N | N | N | Shows grants, exports, operator access, denials | ENF-2, ENF-3 |
| ACT-26 | Operator: system and job metadata (IDs, statuses, error codes; no names, no values) | N | N | N | Y | N | Logged; operator session | ENF-1, ENF-2 |
| ACT-27 | Operator: request content access (break-glass) | N | N | N | Y (request only) | N | Needs Owner approval (AUTHZ-061) | ENF-2, ENF-7 |
| ACT-28 | Approve or deny a break-glass request | Y | N | N | N (cannot approve own) | N | SU-1 | ENF-2, ENF-8 |
| ACT-29 | Operator: view content via an approved break-glass grant | N | N | N | Y within scope and time | N | Read-only mediated viewer; no download or export; hardware key session | ENF-2, ENF-5, ENF-7 |
| ACT-30 | Operator: containment (disable LLM calls, disable uploads, revoke sessions, suspend workspace) | N | N | N | Y | N | Hardware key; logged; Owners notified (AUTHZ-066) | ENF-1, ENF-2 |
| ACT-31 | Change retention setting | Y | N | N | N | N | SU-1; value within A14 limits | ENF-2, ENF-8 |
| ACT-32 | View edit history of a value (MVP-021) | Y | Y | N | N | N | None | ENF-2, ENF-3 |
| ACT-33 | Change summary recipient, send email (Later; not in MVP) | Y | N | N | N | N | SU-1 plus 24-hour hold for a new recipient (ABUSE-012, OQ-15) | ENF-2, ENF-8 |

The table is the source of truth for the authorisation matrix test (SEC-INV-001): every route and job type is mapped to an ACT id, and the test iterates role by own-or-other workspace.

### 6.1 Enforcement points (server side)

| Code | Enforcement point | What it enforces | Where it lives |
|------|------------------|------------------|----------------|
| ENF-1 | Authentication layer | Valid session; second factor completed; session not expired or revoked; operator identity type | HTTP middleware **[A05-dep]** |
| ENF-2 | Route policy check | Action (ACT id) declared for the route; live grant for the workspace in the path; role holds the capability; delegate not expired | Declared per route; CI fails if missing (AUTHZ-001) |
| ENF-3 | Tenant-bound repository | Every query takes a workspace id from the verified context; no query without it | Data access layer (TEN-010) |
| ENF-4 | Database row-level security | Rows visible only for the transaction's workspace; second layer under SEC-REQ-002 | PostgreSQL policy **[A05-dep]** (TEN-011) |
| ENF-5 | Object and file broker | Builds object paths from database records, never from client input; mints short-lived, user-bound links after ENF-2; mediated viewer | Storage service wrapper (TEN-020, FILE-070) |
| ENF-6 | Job executor | Reads workspace from the job record; re-checks workspace state and initiator's grant at start and before result delivery | Worker harness (TEN-040) |
| ENF-7 | Workflow state guard | Legal state transitions (AP1, AP2, workspace lifecycle); stale-version refusal; invalidation rules | Use-case layer |
| ENF-8 | Step-up guard | Fresh second-factor proof for the specific action (section 8) | Middleware after ENF-2 |

A request must pass ENF-1, ENF-2, then (if flagged) ENF-8, then ENF-7, with ENF-3/ENF-4 applying to every data touch. A failure at any step returns a generic error without leaking existence of resources in other workspaces.

## 7. Separation of authentication, authorization and approval

| Layer | Question | Answer source | Never confused with |
|-------|----------|---------------|--------------------|
| Authentication | Who is this, and are they strongly verified now? | Session, MFA, step-up proof | Role or ability |
| Authorization | May this person perform this action on this workspace and object now? | Live grant, role capability, expiry, workspace state | A person's job title; a workflow decision |
| Workflow approval | Has the required human decision for this object been recorded, in the right state? | AP1 and AP2 records, versioned | Permission (an approval record never grants access) |

Evaluation order for every protected action:

1. Authenticated and MFA-complete session (ENF-1).
2. Workspace from path; live non-expired, non-revoked grant; capability held (ENF-2).
3. Resource belongs to workspace (ENF-3/4).
4. Step-up proof where required (ENF-8).
5. Workflow state and version preconditions (ENF-7), for example "value is unconfirmed and current".
6. Execute, then audit with the outcome.

## 8. Step-up verification

| ID | Requirement | A11 ref | Acceptance test |
|----|-------------|---------|-----------------|
| AUTHZ-020 | Step-up (SU-1) means a fresh proof of a second factor (passkey with user verification, or TOTP) completed within the last 5 minutes, bound to the user, the action type and the session. A password alone is never step-up. Single use per action. | THR-003 | Expired proof and wrong-action proof are refused; reuse fails. |
| AUTHZ-021 | SU-1 is required for: export (ACT-18); grant create, change, extend or promote (ACT-05, ACT-06); removing another Owner; delete document (ACT-23, WA); delete workspace (ACT-24); retention change (ACT-31); approving break-glass (ACT-28); factor or email change (IAM-034); recipient change (ACT-33). | SEC-REQ-004, THR-003 | One test per listed action: without proof the request fails with a step-up challenge. |
| AUTHZ-022 | Revocation of a Member, Viewer or delegate grant does not require SU-1 (speed matters in a family dispute or departure) but is always audited and notified. | SEC-INV-012 | Revoke without proof succeeds and notifies Owners. |
| AUTHZ-023 | Operator containment actions need an operator hardware-key session, not the customer step-up. | SEC-REQ-031 | Test with a non-operator session fails. |

## 9. Workflow approvals: AP1 and AP2

### 9.1 AP1 Confirm extraction (D-008, MVP-020, SEC-INV-008)

```mermaid
stateDiagram-v2
  [*] --> Extracted: extraction job output (schema valid)
  Extracted --> Flagged: low confidence or missing (MVP-012)
  Extracted --> Unconfirmed
  Flagged --> Unconfirmed: human supplies or reviews
  Unconfirmed --> Confirmed: AP1 by Owner or Member
  Unconfirmed --> Unconfirmed: edit creates new version
  Confirmed --> Unconfirmed: edit or reopen (new version)
  Confirmed --> [*]: document deleted
```

| ID | Rule | A11 / product ref | Acceptance test |
|----|------|-------------------|-----------------|
| AUTHZ-050 | A value is confirmed only by an explicit action by a person holding the confirm capability at commit time, against a specific value version. The system, a job, an AI output, or a delegate with Viewer role cannot confirm. Confirmation records who, when, value version, and source reference (document, page). | SEC-INV-004, SEC-INV-008, MVP-020 | Confirm with stale version fails; confirm by worker context fails; model output with `confirmed: true` is ignored (schema test). |
| AUTHZ-053 | Bulk "confirm page" or "confirm document" actions, if the UX adds them, must still write one confirmation record per value and show each value to the user first (OD for A01 on UX). The server rejects a bulk confirm that includes values the user has not been served in the current session. | MVP-020, THR-017 | Bulk confirm of an unserved value is rejected. |
| AUTHZ-054 | An edit of a confirmed value always creates a new version in state Unconfirmed, records old and new, and invalidates any draft summary built on it. | MVP-021 | Edit test shows state change and invalidation. |

### 9.2 AP2 Release summary

```mermaid
stateDiagram-v2
  [*] --> Draft: generated from confirmed values only
  Draft --> Draft: regenerate
  Draft --> Released: AP2 by Owner or Member
  Draft --> Stale: any underlying value changes
  Stale --> Draft: regenerate
  Released --> Withdrawn: recall by Owner or Member
  Released --> Stale: underlying value reopened
```

| ID | Rule | A11 / product ref | Acceptance test |
|----|------|-------------------|-----------------|
| AUTHZ-051 | Release binds to the draft's content hash and the set of value versions it used. A workspace can turn on a two-person rule (the releaser must differ from the user who last edited or confirmed the values). Default is off for the pilot because most workspaces have one authorised user (OOS-023); recommended on when a workspace has two or more eligible people. OD. | SEC-INV-007, MVP-031 | With rule on, same-person release refused; with rule off, allowed. Hash mismatch refuses release. |
| AUTHZ-052 | If any value used in a draft or released summary is reopened or edited, the summary becomes Stale and is no longer visible to Viewers until regenerated and released again. | MVP-020, SEC-INV-008 | Reopen after release makes Viewer read fail. |
| AUTHZ-055 | A summary line may include only confirmed values; unconfirmed items appear only as "needs your decision" flags with no figures presented as fact. | SEC-INV-008, SEC-DEC-003 | Draft built from a mixed set contains no unconfirmed figure. |
| AUTHZ-056 | Release has no external side effect in the MVP: no email, no message, no payment (D-007, OOS-014). The summary wording says it is information only and to confirm with the user's adviser (OOS-R2). | SEC-INV-007 | Code search finds no outbound send path. |
| AUTHZ-057 | Release, withdraw, confirm and reopen events are audited with actor, value or summary id, versions, and outcome. | SEC-REQ-012 | Events present in scripted run. |
| AUTHZ-058 | Later (email): recipients are verified, tenant-owned addresses; adding one needs SU-1 and a 24-hour hold before the first send (ABUSE-012, OQ-15); content minimal per SEC-REQ-010. | SEC-REQ-010 | Applies only if the feature is enabled. |

### 9.3 Not an approval

Approving a break-glass request (ACT-28) and approving a grant are access decisions, not workflow approvals. They use the same separation rules: no self-approval, a different principal from the requester, step-up required.

## 10. Grants: creation, expiry, revocation

| ID | Requirement | A11 ref | Acceptance test |
|----|-------------|---------|-----------------|
| AUTHZ-030 | Delegate grants must have an expiry. Default 90 days, maximum 365 days (WA; validate with CAs, HYP). Expiry is evaluated at request time with the server clock, with no cache. Warnings go to the Owner and delegate 14 days and 3 days before expiry. Renewal is a new Owner action with SU-1. | SEC-REQ-023, PR-003 | Request one second after expiry is denied; warning events produced. |
| AUTHZ-031 | Revoking a grant is immediate: the next request is denied (target under 60 seconds including any propagation; A11 limit 5 minutes). Revocation also takes the effects in section 11. | SEC-INV-012, SEC-REQ-024 | Timed revoke-then-access test. |
| AUTHZ-032 | Every grant event notifies all Owners and the grantee (identity doc, section 7). | THR-002, SEC-REQ-023 | Notification test. |
| AUTHZ-033 | Internal Member and Viewer grants may have no expiry but show "last used" and are included in an Owner access review prompt every 90 days (OD on frequency). | THR-002 | Prompt generated in time-travel test. |
| AUTHZ-034 | Invitation: the grantee accepts via a single-use token and completes MFA before the grant becomes active (IAM-052). A grant for an email with no account waits in "pending" and has no access. | ABUSE-004 | Pending grant yields no access. |
| AUTHZ-035 | Grants are scoped to one workspace. No wildcard, no "all workspaces", no inherited access from a firm (M3 is Later). | SEC-REQ-023 | Test: grant in workspace A gives no access to B. |

## 11. Revocation across sessions, tokens, signed links and jobs

| Surface | Mechanism | Time bound | Acceptance test |
|---------|-----------|------------|-----------------|
| Browser session | No grant cached in the session (IAM-024); next request reads the grant | Next request | Revoke, then request, denied |
| User globally disabled | All sessions for the user invalidated; step-up proofs void | Next request | After disable, old cookie fails |
| Signed file links | Lifetime <= 5 minutes, bound to user, workspace and object; ENF-5 re-checks the grant when the link is redeemed | <= 5 minutes | Link fails after revocation and after expiry |
| In-flight downloads and exports | Export build jobs cancelled on revoke; a download already streaming may finish (bounded by the 5-minute link life and file size) | <= 5 minutes | Cancel test for queued export |
| Queued jobs initiated by the user | Job records carry initiator and grant; ENF-6 re-checks at start and before result delivery; user-facing outputs (exports) are discarded if the grant is gone | At job start / delivery | Queue an export, revoke, run worker: output discarded and deleted |
| Extraction jobs | Run on behalf of the workspace, not the person; they continue unless the workspace is suspended or the document is deleted; results are visible only to current grantees | At job start | Revoke during extraction: revoked user cannot see results |
| Invites not yet accepted | Voided when the Owner revokes | Immediate | Token fails |
| Break-glass grants | Revoked by Owner, expiry, or operator end; operator mediated viewer closes | Next request | Owner revoke ends operator view |
| Connected integrations and OAuth tokens | None exist in the MVP (OOS-010, OOS-013). Rule for Later: every integration token is tied to a grant and revoked with it | n/a | Inventory shows none |

Overall target: 60 seconds for sessions and grants (A11 SEC-INV-012 allows 5 minutes), 5 minutes for signed links. These are proposals.

## 12. Workspace ownership and lifecycle

| ID | Requirement | Acceptance test |
|----|-------------|-----------------|
| AUTHZ-040 | Every workspace always has at least one Owner. The last Owner cannot leave, be revoked or be disabled without transferring ownership or deleting the workspace. | Attempt rejected. |
| AUTHZ-041 | Ownership transfer needs the receiving user's acceptance and SU-1 from the transferring Owner. | Transfer test. |
| AUTHZ-042 | Workspace states: active, suspended, pending-deletion, deleted. Suspended and pending-deletion workspaces deny content actions for everyone including the operator. | State matrix test. |
| AUTHZ-043 | If an Owner loses all factors, recovery follows IAM-031 and the operator cannot override. If the sole Owner is unavailable, break-glass cannot proceed (no approver); the case is handled by a documented process and counsel input (OD). | Drill. |
| AUTHZ-044 | A workspace created by a CA records an attestation that the CA holds the family's authority (privacy doc s.5 item 3) and names an authority contact (a family individual with a verified email) who receives security notices. Whether the authority contact is mandatory is an Open decision. | Workspace creation test shows attestation fields. |
| AUTHZ-045 | The authority contact receives grant, export-by-delegate, operator access and deletion notices (identity doc s.7). | Notification test. |
| AUTHZ-046 | Workspace deletion: SU-1, a 72-hour pending state during which access is blocked, notices to all Owners and the authority contact, cancellable by any Owner, then a deletion job per A14 (RET-014). A deletion ledger entry remains (RET-011). | Cooling-off cancel test; ledger present; canary deletion test across stores. |

## 13. Operator access: consent-gated, time-limited, logged break-glass

Responds to THR-009, ABUSE-014, SEC-REQ-019, A14's transparency principle (privacy doc s.5 item 7) and A11 ESC-001.

| ID | Requirement | A11 ref | Acceptance test |
|----|-------------|---------|-----------------|
| AUTHZ-060 | No standing content access: no operator role, query path or console view returns document text, names or extracted values. Support starts from metadata (ACT-26). | SEC-REQ-019, ABUSE-014 | Operator request for a content endpoint without a grant is denied and logged. |
| AUTHZ-061 | Break-glass flow: (1) operator files a request naming workspace, specific document ids, purpose code, and duration (default 60 minutes, maximum 4 hours); (2) all Owners (and the authority contact) are notified in-app and by email; (3) an Owner approves with SU-1 inside the app (no approval by replying to email, no approval link that grants itself); (4) a grant is created with read-only scope to the named documents only; (5) the operator uses a mediated viewer with no download, copy-export or bulk view; (6) the grant expires automatically or when an Owner revokes it; (7) Owners receive an end-of-access notice listing the documents viewed. A request lapses after 24 hours unanswered. | SEC-REQ-019 | End-to-end test of each step; access before approval denied; access after expiry denied; out-of-scope document denied. |
| AUTHZ-062 | The operator cannot approve their own request, and an operator who is also a customer user cannot approve using the customer identity (separate identities, IAM-002). | PR-002 | Self-approval test via both identities fails. |
| AUTHZ-063 | Every break-glass event (request, approval, denial, view of each document, expiry, revocation) appears in the customer-visible access log and in the audit trail. | SEC-REQ-012, privacy s.5.7 | Owner view lists the events. |
| AUTHZ-064 | Debugging policy: first reproduce with synthetic data; break-glass only if reproduction fails; no screenshots, local copies, or tickets containing content. | SEC-REQ-029, SEC-REQ-031 | Founder checklist (dated). |
| AUTHZ-065 | Support requests to change recipients, roles, factors or emails are not executed (IAM-032). | THR-015 | Drill. |
| AUTHZ-066 | Containment without consent is allowed for content-free actions only: disable LLM calls, disable uploads, revoke sessions, suspend a workspace, rotate secrets. Each is logged and Owners of affected workspaces are notified without unreasonable delay. | SEC-REQ-025 | Drill of each kill switch with audit and notice. |
| AUTHZ-067 | Deletion on a customer's written instruction or contract end is run by the operator as a job that touches no content; the instruction reference is recorded. | RET-001, RET-014 | Deletion job audit entry has an instruction reference. |
| AUTHZ-068 | Honest limit: the founder owns the cloud account, so technical access to storage exists outside the application. This document cannot remove that; it reduces it through hardware keys, provider-side access logs sent to a store outside the application's write path, a policy of no direct production reads, and external review before T2. Residual risk is escalated for founder acceptance (ESC-001, ESC-A15-02). | THR-009, RISK-004 | Quarterly self-review of provider access logs against break-glass records (dated), then external review. |

## 14. Conflicts and notes for Squad 1 and A11

| Ref | Item | Note |
|-----|------|------|
| C-A15-01 | personas PR-002 "No one can approve their own request" vs D-008 AP1 | I read PR-002 as applying to access requests and grants. AP1 must allow the uploader to confirm, since in many workspaces there is only one authorised person. Proposed: optional two-person rule for AP2 (AUTHZ-051). |
| C-A15-02 | personas s.3.3 lists roles (EA with dates only, RM upload-only, property manager) vs three roles here | Out of the MVP (OOS-023). EA and RM have no equivalent; they can be Viewer or not granted. |
| C-A15-03 | OOS-023 "one authorised user per workspace" vs SEC-REQ-023 delegates and CA multi-family | Three roles plus delegate type are the minimum for SEC-REQ-023. |
| C-A15-04 | personas s.3.2 and privacy doc call a CA firm a tenant or owner organisation; SEC-DEC-005 says tenant = family | I follow SEC-DEC-005 (workspace = family). A CA firm is not a data tenant in the MVP. |
| C-A15-05 | mvp-scope MVP-050 no email vs SEC-REQ-010 and SEC-DEC-004 weekly email | Release (AP2) is in-app; email controls are specified for Later (AUTHZ-058). |
| C-A15-06 | MVP-043 "no real client data in development" vs D-014 | D-014 (approved) governs for own/family data. The IAM-064 rule applies controls anyway. |

## 15. Risks and mitigations

| ID | Risk | Mitigation | Residual |
|----|------|-----------|----------|
| AUTHZ-R01 | A route is added without a policy and ships | AUTHZ-001 CI check; deny-by-default framework | Low-Medium |
| AUTHZ-R02 | Stale grants after a departure or family dispute | Expiry, 90-day review prompt, instant revoke, notices | Medium |
| AUTHZ-R03 | AP1 degrades into rubber-stamping (everyone clicks confirm) | Per-value records, source view, server-side bulk limit (AUTHZ-053), correction-rate monitoring (A01 metric) | Medium; human factor |
| AUTHZ-R04 | Break-glass becomes friction and the founder bypasses it | Metadata-first support, synthetic reproduction, honest limit in AUTHZ-068, external review | Medium-High |
| AUTHZ-R05 | Single Owner unreachable blocks all break-glass | Documented process; counsel input | Low-Medium |
| AUTHZ-R06 | Delegate expiry causes missed filing deadlines for a CA | Warnings at 14 and 3 days; renewal in one step | Low |
| AUTHZ-R07 | Insufficient Viewer separation exposes values the Owner wanted hidden | Viewer sees confirmed outputs only; document class scoping Later | Medium |

## 16. Dependencies and cross-references

- A05 (docs/architecture/*): policy mechanism, session store, database RLS capability, hosting. A08 (docs/data, docs/api, docs/integrations): data model must carry grant, version, state and ledger fields; every API route must map to an ACT id. A10 (docs/ai): AI components must be unable to call confirm, release or grant (AUTHZ-009). A16 (docs/testing): authorisation matrix and revocation timing tests. A18 (docs/operations): break-glass runbook, kill-switch drills.
- A11: [security-principles.md](security-principles.md), [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md). A14: [privacy-and-retention.md](privacy-and-retention.md), [data-classification.md](data-classification.md).
- A15 siblings: [identity-and-access-control.md](identity-and-access-control.md), [tenant-isolation.md](tenant-isolation.md), [audit-logging.md](audit-logging.md), [secure-file-handling.md](secure-file-handling.md).

## 17. Open questions

1. (OD, founder) Two-person release (AUTHZ-051): on by default? Per workspace? Not before interviews.
2. (OD, A01) UX for bulk confirmation and the rule in AUTHZ-053.
3. (OD, founder, A14) Is an authority contact mandatory for a CA-created workspace (AUTHZ-044)? Can a pilot run where the family never logs in?
4. (HYP) Is 90 days the right default delegate expiry; should a CA engagement be tied to a financial year?
5. (OD, founder) Should downloads of originals (ACT-11) require SU-1? Proposed no, logged and alerted.
6. (OD, A14, counsel) What notice duties exist to individuals whose data a break-glass view touches?
7. (OD, A05) Policy mechanism and RLS support.
8. (OD, founder) Frequency of the Owner access review prompt (AUTHZ-033) and of export digest emails.

## 18. Verification method

Each AUTHZ requirement carries a test above; none has been run. Proposed automation (A16): (1) authorisation matrix generated from the decision table in section 6; (2) state machine tests for AP1 and AP2; (3) revocation timing harness across the surfaces in section 11; (4) break-glass end-to-end script; (5) route-enumeration CI check. The structured self-review against an ASVS-derived access control checklist is recorded by the founder (SEC-REQ-028) and an independent review precedes T2. No review has occurred on this document.
