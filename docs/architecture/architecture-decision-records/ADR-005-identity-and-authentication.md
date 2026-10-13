# ADR-005: Identity Provider and Authentication Approach

- **Status:** Proposed; **Open decision**. A15 owns the detailed identity design ([identity-and-access-control](../../security/identity-and-access-control.md), may not exist yet) and may refine or overturn this.
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Not covered by D-016.

## 1. Problem

Authenticate a few dozen named users (family members, assistants, CA staff) and the operator with mandatory MFA (SEC-REQ-004), secure sessions, rate limiting and lockout (SEC-REQ-005), breached-password checks, fast revocation (SEC-INV-012), and re-authentication for exports and sensitive changes. Authentication is separate from authorisation: authorisation stays in the policy module whatever is chosen (ADR-010).

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. Framework-native authentication plus a maintained MFA add-on (TOTP and passkeys/WebAuthn), invite-only accounts, server-side sessions | All user data in our database; fewest external parties; we own configuration and bugs |
| B. Managed identity service with hosted login (examples: Amazon Cognito, Auth0, Clerk, Firebase Auth, Supabase Auth; none evaluated) | Offloads password storage, MFA, reset flows; adds a processor for identity data (C2), token validation code, region and pricing questions; sends emails (invites/resets) from the vendor |
| C. Self-hosted identity server (for example Keycloak) | Full features, no third-party processor; heavy to operate and patch for one person |
| D. Passwordless email links only | Email account becomes the weak point; email deliverability and phishing; weak against targeted fraud (ACT-02) |
| E. Social login (Google and others) | Convenient; ties access to personal accounts and policies outside our control; MFA depends on the social provider; odd for a CA confidentiality product |

## 3. Security implications

A: risk of mis-implementation is reduced by using a mature library, not custom crypto; we must test MFA bypass and session fixation ourselves (SEC-REQ-004 tests). No public sign-up: accounts exist only by invitation from an owner or the founder, which removes mass registration and much stuffing value. Passwords hashed with the framework's current recommended algorithm; breached-password check required (SEC-REQ-005); recovery codes issued at MFA enrolment. Operator account: phishing-resistant hardware key (SEC-REQ-004/031). B: stronger default controls and attack telemetry, but account takeover of the IdP tenant, vendor outage, token-validation mistakes (audience, issuer, expiry) and extra cross-border data flow are new risks; web would need an outbound route to the IdP (ARCH-TB rule 2 exception). C: operations risk. D/E: weaker against the threats in THR-003.

## 4. Operational complexity

A: low to medium, mostly initial setup and testing. B: low operations after integration; medium integration; ongoing vendor management and DPA checks (PRIV-030). C: high. D: low but poor security.

## 5. Cost (estimates)

A: no licence cost. B: free tiers exist at small scale from several vendors (not verified); paid tiers per active user may apply later; check price pages. C: hosting cost plus operator time.

## 6. Reversibility

Medium: users and credentials migration between A and B needs password re-enrolment (hashes may not be portable) and MFA re-enrolment; with few users this is a manual exercise. Keep user identity keyed by an internal UUID, never by IdP subject only, to keep the door open. Two-way door at pilot scale.

## 7. Selection and rationale

**Option A (default)**: framework-native authentication with an actively maintained MFA add-on, invite-only, server-side sessions with idle and absolute timeouts and per-request revocation check, rate limiting, breached-password check, mandatory TOTP or passkey for all users and hardware key for the operator, step-up re-authentication for export, delegate and recipient changes. Reason: smallest number of third parties for a product whose pitch is privacy; fewest outbound edges; few users make flows simple. **Fallback to B** if the founder cannot complete the MFA/session test suite within budget, or if A15 or a security reviewer judges hand-integrated MFA riskier than a vendor's. The choice of add-on depends on ADR-002 and its maintenance state must be checked at build time.

Invites and recovery without product email (integration-architecture ARCH-IN-A03): the founder delivers a one-time invite link out of band; password reset and lost-MFA recovery are founder-assisted with out-of-band verification, recorded in the audit trail, never available on mere request (THR-015). This is an Open decision for A15 (OQ-IN-01).

## 8. Conditions to revisit

More than a few dozen users or enterprise customers who require SSO; a vulnerability or maintenance stall in the MFA library; a failed MFA/session test that the founder cannot fix; product email becomes available and self-service reset is wanted; counsel or customers object to credentials in our database.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR005-R1 | No access without MFA for any role. | Login without MFA impossible (G-02). |
| ARCH-ADR005-R2 | Sessions are server-side, rotate on login, expire idle and absolute, and are revocable within the target time. | Session fixation, reuse-after-logout and timed revocation tests. |
| ARCH-ADR005-R3 | No self-registration endpoint exists. | Route inventory. |
| ARCH-ADR005-R4 | Authorisation does not depend on IdP claims beyond user identity. | Code inspection; policy module tests. |

## 10. Risks and mitigations

Credential database theft: strong hashing, MFA, no reuse (breach check). MFA fatigue (RISK-002): prefer passkeys/TOTP over push; step-up for sensitive actions. Founder lock-out: documented break-glass with a second recovery factor kept offline.

## 11. Open questions

OQ-ADR005-01 TOTP only, or passkeys for all users? (A15.) OQ-ADR005-02 Recovery model (above). OQ-ADR005-03 Will CA staff use shared accounts? Must be forbidden (MasterAgent s6).

## 12. Dependencies and cross-references

ADR-002, ADR-010, [security-principles.md](../../security/security-principles.md) SEC-REQ-004/005/024, [threat-model.md](../../security/threat-model.md) THR-003/015, [integration-architecture.md](../integration-architecture.md).

## 13. Verification method

Authentication test suite and ASVS-derived self-review (SEC-REQ-028) once code exists; A15 review. Not done; no review has occurred.
