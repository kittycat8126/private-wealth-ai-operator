# Integration Architecture

- **Status:** Draft (deferred in substance)
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision (D-007, D-008). **PROPOSED only; nothing built, tested or reviewed.**

## 1. Purpose and scope

The MVP has **no integrations** (D-005, D-007, D-008; OOS-010, OOS-013). This document therefore does not design any. It (a) records why, (b) lists the outbound dependencies the MVP does have, because those are the only network edges and must stay minimal, and (c) fixes the rules any future integration must meet before design starts.

## 2. Assumptions

ARCH-IN-A01 (Approved scope): documents enter only by a human upload. ARCH-IN-A02 (Working assumption): inbound webhooks do not exist in the MVP (no email provider, no scanner SaaS). ARCH-IN-A03 (Working assumption): account invites are delivered as one-time links by the founder through a channel outside the product, so the product sends no email (see section 4).

## 3. Deferred integrations: reopen conditions

| Deferred item | Reopen when (from bucket.md) | Architecture prerequisite when reopened |
|---------------|------------------------------|-----------------------------------------|
| Email forwarding / inbox ingestion (OOS-013) | MVP success criteria met and the inbound-email spoofing threat (THR-020) has a design | New threat model pass; per-tenant ingest address; sender allowlist; SPF/DKIM/DMARC evidence; quarantine; attachments through the existing intake pipeline unchanged (SEC-REQ-021). The intake pipeline C-05 already takes bytes plus metadata, so an email channel becomes a second producer, not a new pipeline. |
| Weekly summary by email (threat-model C-04) | Content policy decided | Outbound mail adapter, verified recipients, minimal content; adds a new outbound edge to TB5 |
| Bank / MF / PMS / AIF / account aggregator (OOS-010) | Pilots show upload is the blocker; security design; legal review (A14/A21 note the aggregator route is unreliable now) | Adapter per source behind an anti-corruption layer; credentials never stored in the app database (consent artefact or provider-held tokens); read-only scopes; own ADR |
| Email / calendar OAuth (OOS-013) | After forwarding design | Token vault, scope minimisation, revocation, webhook signature verification |
| Calendar reminders, accounting tools | Evidence for a specific workflow (OOS-021) | Own ADR |

## 4. Outbound dependency register (the only network edges in the MVP)

| ID | Dependency | Purpose | Direction / data | Boundary | Status |
|----|-----------|---------|------------------|----------|--------|
| ARCH-IN-001 | LLM provider (not selected) | Extraction | Out: masked text of one document; In: untrusted JSON | TB5 via worker egress proxy | Open decision (ADR-008) |
| ARCH-IN-002 | Cloud host services (database, object store, secrets, logs, backups) | Run the system | Out: all stored data | TB4/TB5 | Working default AWS Mumbai (ADR-007) |
| ARCH-IN-003 | Malware signature mirror | Keep the scanner current | In: signature files only | TB3b | Working assumption; scanner choice open (OQ-12 in threat model) |
| ARCH-IN-004 | Identity provider | Only if ADR-005 falls back to a managed IdP | Out: user identifiers, auth events | TB5 | Not in default design |
| ARCH-IN-005 | Package and container registries | Build time only | In | Build/CI, not runtime | Supply chain controls SEC-REQ-020 |
| ARCH-IN-006 | DNS and certificate authority | Reach and TLS | Standard | n/a | Standard |
| ARCH-IN-007 | Transactional email for invites or resets | None proposed in MVP | - | - | Avoided by ARCH-IN-A03; if reversed, becomes a new TB5 edge needing an ADR, SPF/DKIM and A14 diligence |

Each edge listed here must have an entry in the subprocessor register (PRIV-030) before real data flows through it.

## 5. Rules any future integration must meet (ARCH-IN-R)

| ID | Rule |
|----|------|
| ARCH-IN-R01 | Read-only by construction; no integration may carry a write, pay, sign or trade capability (OOS-001..007). |
| ARCH-IN-R02 | Each integration is an adapter module behind its own interface, with no direct access to repositories; it hands documents to C-05 or records to a defined domain interface, as an authenticated system principal limited to one tenant. |
| ARCH-IN-R03 | Inbound webhooks verify signatures and timestamps and are idempotent. |
| ARCH-IN-R04 | Third-party credentials live only in the managed secret store, scoped per tenant, revocable, never visible to the model. |
| ARCH-IN-R05 | A threat-model delta, a data-classification delta and a decision-log entry precede design (OOS-D2). |
| ARCH-IN-R06 | New outbound edges are added to section 4 and to the egress rules in deployment-architecture. |

## 6. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-IN-R10 | The running system makes no outbound calls beyond section 4. | Egress test and static search (ARCH-OV-002). |
| ARCH-IN-R11 | No integration code, OAuth client or provider credential exists in the repository. | Pre-release inspection. |

## 7. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-IN-K01 | Pressure from pilots to add email forwarding early (OOS-R1). | Sections 3 and 5; decision-log gate. |
| ARCH-IN-K02 | Invite links shared over an insecure channel. | One-time, short expiry, bound to the invited email identity and followed by MFA enrolment; A15 to specify. |

## 8. Dependencies and cross-references

[bucket.md](../../bucket.md), [out-of-scope.md](../product/out-of-scope.md), [threat-model.md](../security/threat-model.md), [privacy-and-retention.md](../security/privacy-and-retention.md), ADR-005, ADR-007, ADR-008. A08's `docs/integrations/` (not linked) should say "deferred" consistently.

## 9. Open questions

OQ-IN-01 Is founder-delivered invite and recovery acceptable for 3 families, and what is the reset flow when a user loses both password and MFA? (A15.) OQ-IN-02 Scanner product choice and its update path.

## 10. Verification method

Egress inventory versus section 4 at M5; repository inspection for integration code. Not performed. No review has occurred.
