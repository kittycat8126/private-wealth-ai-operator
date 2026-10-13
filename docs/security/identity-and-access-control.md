# Identity and Access Control: Authentication, Sessions, Recovery, Operator Identity

- **Status:** Draft
- **Owner:** A15 (Identity and Access Control Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-04 (Squad 2)

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OD) / Approved decision (AD). Approved decisions used here: D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015. D-016 is a Working assumption (baseline architecture), not approved. Everything below is **PROPOSED**. VF: the repository has no code, so nothing is implemented, tested or reviewed. Numeric limits (timeouts, counts) are Working assumptions for the founder to tune, not measured values.

## 1. Purpose and scope

Defines who a person is to the product (identity and authentication), how a login stays valid (sessions), how access is regained (recovery), and how the sole operator (the founder, THR-009) is identified. Authorisation, grants, approvals and break-glass are in [authorization-and-approval-flows.md](authorization-and-approval-flows.md). Tenant isolation is in [tenant-isolation.md](tenant-isolation.md), audit in [audit-logging.md](audit-logging.md), uploads in [secure-file-handling.md](secure-file-handling.md).

In scope: customer users (family members, staff, CAs), the operator identity, service identities, MFA, passwords and passkeys, sessions, invitations, recovery, credential-stuffing and phishing defences, and the CA "one login across families" model.
Out of scope: single sign-on with customer identity providers, API keys for customers, OAuth to mailboxes (all Later per [bucket.md](../../bucket.md) and OOS-013), billing identities (OOS-027).

Authoritative A11 sources: [security-principles.md](security-principles.md) (SEC-INV, SEC-REQ, gates G-01 to G-12), [threat-model.md](threat-model.md) (THR-003, THR-009, THR-015), [abuse-cases.md](abuse-cases.md) (ABUSE-003, 004, 012, 014). This document refines SEC-REQ-004, 005, 019, 023, 024 and 031; it does not waive any of them.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| IAM-A01 | Initial users are few (single-digit families at pilot), so alert review by one person is feasible. Source: THR ASM-T3. | HYP |
| IAM-A02 | The founder is the only operator and also a user of the product with his own and family documents (D-014). The founder therefore needs two distinct identities: a customer identity and an operator identity. | WA |
| IAM-A03 | Users reach the product from modern browsers on laptops and phones that support WebAuthn passkeys or can run an authenticator app. Not validated in interviews. | HYP |
| IAM-A04 | A CA (PERS-005) serves several families and needs one convenient login. Source: FOUNDER_CONTEXT, D-009. Real usage unvalidated. | HYP |
| IAM-A05 | Authentication is built on a maintained library or a managed identity service. A05 (architecture) has not yet decided which. Items that depend on this are tagged **[A05-dep]**. | OD (A05) |
| IAM-A06 | D-014 relaxes the data gate (D-010) for own/family documents. It does not relax security controls on any internet-reachable deployment holding real data. I read it this way; A11 and the founder should confirm. Purely local use on the founder's own machine has no remote login surface. | WA (needs A11 confirmation) |
| IAM-A07 | SMS is a weak second factor (SIM swap, interception). India has high OTP-by-SMS familiarity, so users may expect it. | HYP |

## 3. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| IAM-D01 | One human has exactly one customer identity. Workspace access is a separate grant, never part of the identity or the session. | WA | Keeps authentication and authorization separate (MasterAgent s6); makes revocation a data change, not a token change. |
| IAM-D02 | Passkeys (WebAuthn) are the preferred credential for customers; a password plus TOTP is the fallback. SMS and email codes are not accepted as an MFA factor. | WA | Passkeys resist phishing (THR-003) and are origin-bound. Password plus TOTP covers users without passkey support. IAM-A07. |
| IAM-D03 | The operator identity requires two hardware FIDO2 security keys, with no TOTP fallback. | WA, task requirement | THR-009, SEC-REQ-031, AST-10. |
| IAM-D04 | Sessions are server-side and opaque. The session carries no role or workspace claim. Every request re-reads the live grant. | WA | Gives near-immediate revocation (SEC-INV-012) without token blacklists. |
| IAM-D05 | No "remember this device" bypass of MFA. | WA | Removes a stolen-cookie amplifier; passkey sign-in is quick enough that the bypass is not needed. |
| IAM-D06 | The CA model is M1: one identity, many workspace memberships, requests pinned to one workspace (section 8). | **OD** for the founder (escalated, ESC-A15-01) | See the options table in section 8. |
| IAM-D07 | No admin web UI in the MVP. Operator-plane work is a short list of runbook procedures and one break-glass surface that writes audit events. | WA | Smaller attack surface for a solo founder (YAGNI). Not building an admin panel removes a high-value target. |
| IAM-D08 | Account recovery never relies on email alone or on a support request alone. | WA | THR-015, ABUSE-012. |

## 4. Identity model

| ID | Identity type | Description | Authentication |
|----|---------------|-------------|----------------|
| IAM-001 | Customer user | One verified email, one human. Examples: PERS-002, PERS-003, PERS-004, PERS-005. | Passkey, or password plus TOTP; MFA mandatory (IAM-010) |
| IAM-002 | Operator | The founder acting as PERS-010 [Company] staff. Separate account, separate email address on a different domain from his customer login, separate browser profile (SEC-REQ-031). | Two hardware FIDO2 keys (IAM-011) |
| IAM-003 | Service identity | Database roles, object-storage credentials, job workers, scheduler, LLM caller. Never a human login. Role split is listed in section 10. | Managed secret store or protected environment configuration (SEC-REQ-013) **[A05-dep]** |
| IAM-004 | Organisational role label | A free-text display label such as "Accountant" or "CA". It never grants access (persona decision PD-01). | None; display only |

Rules: an identity is never shared between humans (MasterAgent s6, no broad shared accounts). A CA firm's staff each hold their own identity. A workspace has at least one Owner at all times (authorization doc, AUTHZ-040).

## 5. Requirements and acceptance criteria

Each acceptance criterion is proposed and has not been run. "Tier" uses A11's T0 to T2 scale.

### 5.1 Authentication and MFA

| ID | Requirement | A11 ref | Tier | Acceptance test (verifiable) |
|----|-------------|---------|------|------------------------------|
| IAM-010 | MFA is mandatory for every customer and operator account. A new account cannot reach any workspace, document or sheet until at least one second factor (or a passkey with user verification) is enrolled. | SEC-REQ-004, G-02 | T1 | Scripted login with password only returns no data and no workspace list; a route-by-route test with a half-authenticated session (first factor only) returns 401/403 on every non-enrolment route. |
| IAM-011 | Operator and founder accounts use hardware FIDO2 keys only. Two keys are registered (one carried, one stored securely). Applies to: operator identity, cloud console, source-code host, domain registrar, DNS, email provider for the product domain, password manager. | SEC-REQ-004, SEC-REQ-031, G-02 | T1 | Dated screenshot or export of each account's factor list shows hardware keys only and two enrolled; attempt to add TOTP to the operator identity is refused (test). |
| IAM-012 | Accepted second factors: passkey/WebAuthn (preferred), TOTP. Not accepted: SMS code, email code, security questions. | SEC-REQ-004 | T1 | Enrolment UI and API reject SMS and email-code factors; inspection of auth configuration. |
| IAM-013 | At enrolment each user gets a backup path: either a second registered factor or ten single-use recovery codes shown once and stored only as hashes. | SEC-REQ-004 | T1 | Codes are single use (second use fails); database inspection shows only hashes; display occurs once. |
| IAM-014 | If a password is used: minimum length 12, no composition rules, no forced periodic change, paste allowed, checked against a breached-password list and a common-password list at set and change, stored with a memory-hard password hash with parameters taken from current OWASP guidance at build time **[A05-dep]**. The breached-password check must not send the full password to a third party (use a range/k-anonymity style lookup or a local list). | SEC-REQ-005 | T1 | Known-breached password rejected; hash format inspection; network capture of the check shows no full password or full hash leaves the system. |
| IAM-015 | Authentication errors are uniform: login, reset and invite endpoints do not reveal whether an email has an account (same response and similar timing). | SEC-REQ-005, SEC-REQ-022 | T1 | Differential test on known vs unknown email shows identical status, body shape and a response-time difference within a tolerance set by A16. |

### 5.2 Sessions

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| IAM-020 | Session id: at least 128 bits from a cryptographically secure source, opaque, stored server-side (hashed at rest). Cookie: `__Host-` prefix, Secure, HttpOnly, SameSite=Lax, no Domain attribute, Path=/. Session never in a URL, log, or response body. All state-changing requests also require an anti-CSRF defence. | SEC-REQ-004, SEC-REQ-022 | T1 | Cookie flag inspection; CSRF attempt from another origin fails; canary scan of URLs and logs finds no session id. |
| IAM-021 | Idle timeout 30 minutes and absolute lifetime 12 hours for customers; operator sessions 10 minutes idle and 4 hours absolute. Values are Working assumptions. | SEC-REQ-004 | T1 | Time-travel test: request after idle or absolute expiry returns 401. |
| IAM-022 | The session id is regenerated at login, on MFA completion, on step-up, and on any role or grant change for that user. Fixation test must fail. | SEC-REQ-004 | T1 | Pre-login session id is rejected after login; session fixation test. |
| IAM-023 | All sessions of a user are invalidated on password change, MFA factor change, recovery, and user disablement. A user can list and revoke their own sessions (device name, first seen, last seen, coarse location). | SEC-REQ-004, SEC-REQ-024 | T1 | After each event, an old cookie returns 401 on the next request; list/revoke works. |
| IAM-024 | The session holds only the user id and authentication context (factors used, time of last full authentication, time of last step-up). Role and workspace permissions are read from the grant table on every request, with no cached grant. | SEC-INV-001, SEC-INV-012 | T1 | Revoke a grant while a session is active; the next request on that workspace is denied (timed test, target under 60 seconds; A11 limit is 5 minutes). |
| IAM-025 | Logout invalidates the server-side session. Closing the browser is not logout. | SEC-REQ-004 | T1 | Replay of the pre-logout cookie fails. |
| IAM-026 | No long-lived bearer tokens in the MVP (no API keys, no refresh tokens, no "magic login" links that create sessions). Single-purpose tokens (invite, email verify, step-up challenge, signed file link) are single use, bound to a user and purpose, hashed at rest, and short-lived (section 5.5). | SEC-REQ-003, SEC-REQ-024 | T1 | Token reuse test; purpose confusion test (invite token cannot reset a password). |

### 5.3 Recovery

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| IAM-030 | Recovery path 1 (user still holds a recovery code or second factor): enter a recovery code or use the second factor, then enrol a replacement. All sessions are revoked and the user is notified on every verified channel. | SEC-REQ-004 | T1 | Recovery-code use revokes other sessions; notification email is produced; code cannot be reused. |
| IAM-031 | Recovery path 2 (all factors lost): self-service reset by email link only restores the ability to start a recovery. It then imposes a 72-hour hold, notifies the old and new contact, and notifies every Owner of every workspace the user belongs to. During the hold, existing sessions stay revoked and the account has no access. The hold can be cancelled by the legitimate user using any old factor. Working assumption of 72 hours. | SEC-REQ-004, THR-003, THR-015 | T1 | Test: reset by email alone gives no access for 72 hours; notifications sent; cancel works. |
| IAM-032 | Support (the founder) never grants access, resets a factor, or changes an email address on the basis of a message, call or "urgent" request alone. A support-assisted recovery is only a request that enters the same 72-hour hold plus out-of-band confirmation by an Owner of the workspace. | THR-015, ABUSE-012 | T1 | Social-engineering drill scripted by the founder or reviewer; the procedure leaves an audit event. |
| IAM-033 | Operator recovery: no recovery by email or SMS. Loss of one key is handled by the second key plus replacement. Loss of both keys follows a written, offline procedure: sealed recovery material for the cloud account, and a documented time delay. Never relies on the founder's mailbox alone. | SEC-REQ-031, THR-009 | T1 | Dated drill: simulate loss of one key and perform replacement; inspect that no account accepts SMS or email reset. |
| IAM-034 | Changing the account email requires step-up, verification of the new address, and a notice to the old address with a 72-hour window to cancel. Workspace Owners are not notified of a personal email change, but all of that user's active sessions are revoked. | SEC-REQ-004 | T1 | Change-email test shows step-up prompt, verification, notice, and session revocation. |

### 5.4 Credential stuffing and brute force

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| IAM-040 | Rate limits on login, MFA verify, password reset, invite acceptance, recovery, and email verification: per account, per source IP, per IP range, and global. Throttle with growing delays instead of a hard lockout so that an attacker cannot lock out a victim. | SEC-REQ-005 | T1 | Scripted credential-stuffing run against staging is throttled; legitimate user can still log in with MFA during a throttle on another IP. |
| IAM-041 | MFA makes a stolen password insufficient. Repeated MFA failures (default 5 in 10 minutes) step up throttling and send a security notification. | SEC-REQ-005, SEC-REQ-004 | T1 | Test with correct password and wrong second factor 6 times: throttled and notified. |
| IAM-042 | Alerts (to the founder, no content in the alert) on: bursts of failed logins, a successful login after many failures, login from a new device followed by an export, logins to many workspaces by one user in a short window. | SEC-REQ-005, THR-003 | T1 | Synthetic burst triggers each alert once; alert payload contains identifiers only. |
| IAM-043 | Breached-password check at set time only; the product never emails or displays a password. | SEC-REQ-005 | T1 | Inspection. |

### 5.5 Phishing defences

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| IAM-050 | Passkeys are origin-bound, so a look-alike site cannot capture them. Where passwords are used, onboarding states that the product will never ask for a password or code by email, chat, or phone. | THR-003 | T1 | Passkey assertion presented on a different origin fails (browser behaviour; verify the relying-party identifier is set to the production domain only). Wording present in onboarding copy. |
| IAM-051 | Product email (invites, notifications) is sent only from a domain with SPF, DKIM and DMARC aligned, and does not contain buttons that log the user in. Links go to the product's own domain, are single use, and carry no session. Email text names the sender organisation and the workspace being shared. | THR-003, THR-018 | T1 | DNS record inspection; sample mail headers show pass for SPF, DKIM and DMARC; link test shows no login created by a link alone. |
| IAM-052 | Invite tokens: single use, bound to the invited email, hashed at rest, expire in 72 hours. Accepting an invite requires completing MFA enrolment first. The workspace Owner is notified when the invite is accepted. | SEC-REQ-023, ABUSE-004 | T1 | Token reuse, token for a different email, expired token, and acceptance-without-MFA tests all fail. |
| IAM-053 | New-device and new-location notification to the user after every successful login from an unrecognised device. | THR-003 | T1 | Test: first login on a new browser profile triggers one notice. |
| IAM-054 | Security headers and strict CSP so that an injected script cannot read the page. The HttpOnly flag protects the session cookie. | SEC-REQ-022 | T1 | Header scan; CSP report with no unsafe-inline. |

### 5.6 Lifecycle, service identities and support

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| IAM-060 | A user can be disabled by any Owner for that workspace (removes grant, section AUTHZ-031) and globally by the operator for security reasons. Global disable revokes all sessions and cancels initiated exports and signed links. | SEC-INV-012, SEC-REQ-024 | T1 | Disable test with timing measurement. |
| IAM-061 | Deleting a user account removes personal data except audit events (which keep identifiers), per [privacy-and-retention.md](privacy-and-retention.md). The last Owner of a workspace cannot leave or be removed without transferring ownership or deleting the workspace. | SEC-REQ-017 | T1 | Attempt to remove the last Owner is rejected; audit event remains after user deletion. |
| IAM-062 | Service identities use least privilege: separate database roles for the web app, the job worker, migrations, and audit writing (insert only). The sandboxed file parser has no credentials at all. No human uses a service identity; no service identity is used for operator access. | SEC-INV-011, SEC-REQ-013 | T1 | Database role grants inspection; attempt by the parser sandbox to reach the secret store or database fails. |
| IAM-063 | Secrets are stored only in the managed secret store or protected environment configuration, are distinct per environment, rotated per a written procedure, and never in code, logs, or URLs. | SEC-INV-010, SEC-REQ-013 | T1 | Secret scan clean over history; planted secret caught; one rotation drill run and dated. |
| IAM-064 | Development and test: synthetic identities and fixtures by default. Real own/family documents (D-014) go only into a deployment where IAM-010 to IAM-026 hold, or into a local-only instance. Production credentials are not placed on the laptop beyond short-lived sessions. | SEC-REQ-029, SEC-INV-014, D-014 | T1 (applies to own/family data now) | Inspection of environment inventory: every internet-reachable environment with real data has MFA enforced. |

## 6. Operator identity and privileged access

This section covers authentication of the operator. The consent-gated, time-limited, logged break-glass flow, with customer visibility, is specified in [authorization-and-approval-flows.md](authorization-and-approval-flows.md) (AUTHZ-060 to AUTHZ-069). It responds to THR-009, ABUSE-014, SEC-REQ-019 and A11 ESC-001.

- The operator identity (IAM-002) has no standing permission to read document content. Its routine permissions are metadata about system health, job status and error codes, with no document names and no extracted values.
- Cloud-account root and database administrator credentials are a separate layer. Honest limit (VF about any one-person company): the founder owns the cloud account and can technically bypass any application control. The compensating controls are: hardware keys, no day-to-day use of root credentials, provider-side access logs sent to a store the application and normal operator role cannot edit, break-glass tooling as the only documented path to content, an audit trail visible to customers, and an independent reviewer before T2 (SEC-REQ-028, ESC-001). This residual risk is not eliminated; see section 9.
- Production data is never exported to the laptop (SEC-REQ-029, SEC-REQ-031). Debugging begins with a synthetic reproduction.
- Operator sessions are shorter (IAM-021) and every operator authentication event is audited (AUD catalogue, [audit-logging.md](audit-logging.md)).
- Contractors or additional staff are Later. Before any second operator exists, a role split between "infrastructure" and "customer support" and a re-run of the threat model are required.

## 7. Notifications for security events

| Event | Notified | Channel |
|-------|----------|---------|
| New device login | The user | Email |
| Factor added, removed, or recovery used | The user, on old and new contact | Email |
| Invite accepted; grant created, changed, revoked, or about to expire | All Owners of the workspace, and the grantee | Email and in-app |
| Export performed | All Owners of the workspace | In-app, plus email digest (OD on frequency) |
| Operator access requested, started, ended | All Owners | In-app and email |
| Workspace deletion requested | All Owners and the authority contact (AUTHZ-045) | Email |

Notification payloads carry identifiers and event type only, never document content (SEC-INV-010).

## 8. The CA single-login model (Open decision for the founder)

Question from [personas-and-roles.md](../product/personas-and-roles.md) section 3.2 and OQ 2: does a CA log in once across many families, or separately per family? D-009 makes CA firms the first segment, so this decision is core. SEC-DEC-005 (Working assumption) already sets tenant = family workspace, with the CA as a delegate holding per-family grants. SEC-REQ-023 requires explicit, expiring, revocable per-family grants with no merging of data across families.

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| **M1 (recommended)** | One identity per human; many workspace memberships; every request is pinned to exactly one workspace; no cross-family view, list, search, summary, or export in the MVP. | One MFA enrolment and one passkey; no password sprawl; matches how a CA actually works; preserves SEC-DEC-005; consistent with MVP-A4 and OOS-022 (no multi-family dashboard). | One compromised CA identity exposes every family granted to it (ABUSE-003). Needs compensating controls below. |
| M2 | Same human holds a separate login per family. | Blast radius per family is the identity. | A CA with 10+ families would manage 10+ logins and MFA enrolments; likely leads to password reuse and note-taking; poorer security in practice; adoption friction (HYP). |
| M3 | A CA firm is a top-level tenant containing family workspaces; firm admins see all. | Matches firm structure and staff turnover. | Two-level tenancy; contradicts SEC-DEC-005; the firm admin becomes a skeleton key (ABUSE-003); needs OOS-022 and OOS-023 reopened. Later. |

M1 compensating controls (proposed):

| ID | Control | A11 ref | Acceptance test |
|----|---------|---------|-----------------|
| IAM-070 | Every API path and every page identifies one workspace (for example `/w/{workspace_id}/...`). No endpoint returns data from more than one workspace. The only cross-workspace read is "my workspaces", returning workspace display names, roles and expiry dates (C2) and nothing else. | SEC-INV-002, SEC-INV-003, SEC-REQ-023 | Two-workspace user test (also in TEN doc): zero foreign records in lists, search, sheets, summaries, exports, logs, caches, and LLM requests. |
| IAM-071 | The workspace is taken from the path and verified against the user's live grant. A client-supplied tenant field in a body or header is ignored and flagged. | SEC-INV-002 | Tampered tenant fields rejected; deny events logged. |
| IAM-072 | Switching workspace is an explicit navigation. The UI shows the workspace name and family on every screen (to reduce human mix-ups, a risk named in ABUSE-003). Documents uploaded are tagged to the active workspace only; no "upload to several families" option. | MVP-001, THR-001 | UI review and upload test. |
| IAM-073 | Delegate grants are per workspace, carry a mandatory expiry (AUTHZ-030), and notify the family Owner. | SEC-REQ-023 | Grant tests in authorization doc. |
| IAM-074 | Alert if one identity opens more than a threshold of distinct workspaces in a window (default 5 in 10 minutes), or exports from several workspaces consecutively. | THR-003 | Synthetic test triggers alert. |
| IAM-075 | A delegate cannot grant or invite others, delete the workspace, or change recipients. Only Owners (AUTHZ-011). | SEC-REQ-023 | Authorisation matrix test. |
| IAM-076 | Passkey or hardware factor is strongly encouraged for delegates who hold 3 or more workspaces; making it mandatory is an Open decision (OD) because it may block adoption. | THR-003 | Decision record. |

Residual risk of M1: a phished CA (without a passkey) still exposes every granted family. Mitigations reduce probability and speed of detection, not impact. This is escalated as ESC-A15-01.

## 9. Risks and mitigations

| ID | Risk | Mitigation | Residual |
|----|------|-----------|----------|
| IAM-R01 | Phishing of a CA TOTP user, replaying the session | Passkey preferred, short sessions, step-up on export, new-device notices, alerts (IAM-020 to IAM-053) | Medium |
| IAM-R02 | Recovery flow becomes the weakest path | 72-hour hold, multi-party notice, no support override (IAM-031, IAM-032) | Low-Medium |
| IAM-R03 | Founder root access bypasses application controls | Hardware keys, provider logs to separate sink, break-glass as only documented path, reviewer before T2 | Medium-High, accepted by founder in ESC-001 or not |
| IAM-R04 | Friction (short idle timeout, mandatory MFA) causes pilots to refuse | Passkeys; measure in pilot; do not weaken MFA, tune timeouts only | Low |
| IAM-R05 | Build-your-own authentication has bugs | Use a maintained library or managed service **[A05-dep]**; ASVS-derived self-review checklist (SEC-REQ-028) | Medium |
| IAM-R06 | Email account of a user is compromised, so invites, notices, and recovery all flow to the attacker | Email is never a sufficient factor (IAM-012, IAM-031); notices to prior address; Owner notified | Medium |
| IAM-R07 | Hardware keys lost by a solo founder | Two keys, offline recovery procedure (IAM-033), drill | Low-Medium |

## 10. Service identity map (summary)

| Identity | May do | May not do |
|----------|--------|-----------|
| Web app database role | Read/write tenant-scoped rows under row-level security (TEN-011) | Bypass row-level security; alter schema; update or delete audit rows |
| Migration role | Schema change at deploy time only | Be used by running app or by humans day to day |
| Job worker role | Read jobs, read/write rows for the workspace on the job record | Read other workspaces' rows (same enforcement) |
| Audit writer role | Insert audit rows | Update or delete audit rows |
| File sandbox | Read one input file, write one bounded output | Network, secrets, database, object listing |
| LLM caller | Send one document's text to the provider endpoint | Any other egress |

Exact mapping depends on A05's database and hosting choice **[A05-dep]**.

## 11. Dependencies and cross-references

- A05 (architecture, docs/architecture/*, not yet present): authentication library or service, hosting, secret store, database engine. A05 is asked to record the choice in an ADR. D-016 baseline: modular monolith, PostgreSQL, DB-backed queue, managed hosting.
- A08 (docs/data, docs/api): the user, session, grant, invite and recovery data model and API shapes must carry the fields in this document (hashed tokens, expiry columns).
- A11: [security-principles.md](security-principles.md), [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md).
- A14: [data-classification.md](data-classification.md), [privacy-and-retention.md](privacy-and-retention.md) (consent model s.5; transparency of staff access s.5.7).
- Other A15 docs: [authorization-and-approval-flows.md](authorization-and-approval-flows.md), [tenant-isolation.md](tenant-isolation.md), [audit-logging.md](audit-logging.md), [secure-file-handling.md](secure-file-handling.md).
- A16 (docs/testing/*) is expected to turn the acceptance tests into automated tests; A18 (docs/operations/*) to hold the operator drills (key loss, rotation, kill switches).

## 12. Open questions

1. (OD, founder) M1, M2 or M3 for the CA model; is a passkey or hardware factor mandatory for delegates with 3 or more families (IAM-076)?
2. (OD, A05) Build authentication on a library or buy a managed identity service; where are passkeys and TOTP implemented?
3. (HYP, interviews) Do target users have passkey-capable devices? Do CA firms already use shared logins today (a culture risk)?
4. (OD, founder) Are 30 minutes idle and 12 hours absolute acceptable to pilots?
5. (OD, A14 and counsel) Is IP address and device name stored in the session list personal data needing separate notice and retention?
6. (OD, A11) Confirm the D-014 reading in IAM-A06.
7. (OD, founder) Cost and procurement of four hardware keys (two for the founder, spare pair) before any real-data internet deployment.

## 13. Verification method

Each IAM requirement has an acceptance test in section 5. None has been executed because no code exists. Planned order: A16 converts IAM-010, IAM-020, IAM-024, IAM-031, IAM-040 and IAM-052 into automated tests for the T1 gate (G-02, G-08). The operator drills (IAM-011, IAM-033, IAM-063) are manual, dated, and recorded by the founder. An independent reviewer (SEC-REQ-028) checks authentication before T2. No review has occurred on this document, and no claim of compliance with OWASP ASVS or any standard is made.
