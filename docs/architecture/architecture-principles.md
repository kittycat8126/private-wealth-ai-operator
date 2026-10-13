# Architecture Principles

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. Approved decisions relied on: D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015. D-016 is a Working assumption that this squad evaluates. **Everything here is PROPOSED. No code exists, nothing has been built, tested or reviewed.**

## 1. Purpose and scope

States the rules every architecture and implementation choice for the narrow MVP (D-008) must satisfy, so that six parallel specification agents and one part-time builder do not drift into incompatible or over-built designs. Applies to all files in `docs/architecture/` and is the yardstick for the ADRs in [architecture-decision-records/README.md](architecture-decision-records/README.md). It does not waive any security requirement (SEC-INV, SEC-REQ, gates G-01..G-12 in [security-principles.md](../security/security-principles.md)).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| ARCH-A01 | One builder, about 10 hours a week, who is also the sole operator, support and admin. | Approved decision (D-011) and Verified fact (FOUNDER_CONTEXT.md) |
| ARCH-A02 | Load is a handful of tenants (families) and tens of documents a week. | Working assumption (mvp-scope: 3 pilots) |
| ARCH-A03 | The founder's language and framework skills are unknown. | Open decision (see ADR-002, OQ-ARCH-01) |
| ARCH-A04 | Documents are text-layer PDFs only; scans, images and other formats are out (OOS-015). | Approved scope (D-008) plus Working assumption on the text-layer part |
| ARCH-A05 | An external LLM provider will be used; none is selected and its terms are unverified. | Working assumption (ASM-003) |

## 3. Principles

| ID | Principle | What it means in practice | Source |
|----|-----------|---------------------------|--------|
| ARCH-PR-001 | **Boring technology** | Use mature, widely documented tools that a solo student can debug at night. A new technology needs a named requirement and an ADR. | MasterAgent s7 |
| ARCH-PR-002 | **One authorisation layer** | Every read, write, download, job and export passes one server-side policy module. No other module decides who may see what. See ADR-010. | SEC-INV-001, SEC-REQ-001 |
| ARCH-PR-003 | **Tenant context is mandatory, enforced twice** | Application code cannot reach tenant data without a scope object issued by the policy module, and the database refuses rows outside the tenant (row-level security). See ADR-003. | SEC-INV-002/003, SEC-REQ-002 |
| ARCH-PR-004 | **Absent beats disabled** | Capabilities the product must not have (payments, outbound email, tools for the model, integrations, embeddings) are not built, not merely switched off. A code search for them should find nothing. | SEC-INV-006/007, bucket.md |
| ARCH-PR-005 | **Untrusted by default** | Uploaded files are hostile; document text is data; model output is data; client-supplied tenant or object IDs are claims to be checked. | SEC-INV-005/011 |
| ARCH-PR-006 | **The model advises, code decides** | The LLM sits behind one gateway, has no tools, sees one masked document per call, and its output is schema-validated and grounded against the source page before anything is shown. | SEC-INV-004/005/006/008 |
| ARCH-PR-007 | **Humans confirm** | No extracted value reaches the sheet or the weekly page until a person confirms it. | D-008, MVP-020 |
| ARCH-PR-008 | **Few moving parts** | Complexity budget: at most five deployable units at pilot (web, worker, sandbox, database, object store) plus managed logging. Adding a sixth needs an ADR. | D-011, D-016 |
| ARCH-PR-009 | **Seams only where vendors may change** | Abstract the LLM provider and the object store (S3-style API). Do not abstract the database, framework or queue "in case". | D-016 |
| ARCH-PR-010 | **Every stored artefact has an owner, a tier, a tenant and a lifecycle** | No data store without an entry in the data-store inventory in [data-flow.md](data-flow.md) section 6. Derived data dies with its source. | SEC-INV-015, DATA-R01 |
| ARCH-PR-011 | **Fail closed, fall back to a human** | If scanning, masking, the provider or validation fails, the document goes to manual review with no provider call. | DATA-047 |
| ARCH-PR-012 | **Collect, keep and log less** | Logs carry identifiers and event types, never document values; caches have a TTL; no production prompt logging. | SEC-INV-010, RET-005/006 |
| ARCH-PR-013 | **Prefer reversible choices; mark one-way doors** | One-way doors: tenant model, data region, the identifier scheme, what is stored in audit. Two-way doors: framework version, queue library, host size. | ADR template |
| ARCH-PR-014 | **Operable in an hour a week** | Few alerts, written runbooks (A18), managed backups, no hand-patched servers where a managed service exists. | D-011, THR-009 |
| ARCH-PR-015 | **Architecture is testable** | Each rule has a fitness check that fails CI: import boundaries, route-policy declaration, tenant canary, no outbound HTTP outside the gateway. | SEC-REQ-027 |
| ARCH-PR-016 | **Honest maturity** | Docs distinguish proposed from verified. No claim of testing or review without a dated record. | MasterAgent s8 |

## 4. Modular monolith versus distributed: decision criteria

D-016 starts from a modular monolith. Principle ARCH-PR-008 and ADR-001 keep it. A split into separate services is justified only when one of these is true and measured:

1. Two parts need different security postures that cannot share a process or host (already true for the file sandbox, handled as an isolated worker, not a microservice).
2. A part needs independent scaling that one small host cannot give (not expected at tens of documents a week).
3. A second developer or team needs independent release cadence.
4. A regulated customer requires a boundary (OOS-031, deferred).

Without one of these, a network boundary adds attack surface, latency, deployment effort and failure modes, and costs founder hours the pilot cannot spare.

## 5. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Verification |
|----|-------------|----------------------|--------------|
| ARCH-R-001 | Every principle in section 3 is traceable to at least one ADR, component rule or fitness check. | Traceability table in [component-design.md](component-design.md) section 7 has no empty row. | Document inspection |
| ARCH-R-002 | New technology is added only with an ADR naming the requirement. | ADR index lists every dependency class (language, DB, queue, storage, IdP, host, LLM, logs). | Index inspection |
| ARCH-R-003 | Fitness checks listed in component-design section 6 exist in CI before the first real third-party document (gate G-01 and G-06 are related). | CI definition lists them; one deliberate violation fails the build. | CI run record (none exists yet) |

## 6. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-K-001 | Principles ignored under time pressure. | Fitness checks in CI; a short checklist in each ADR "conditions to revisit". |
| ARCH-K-002 | "Boring" stack not boring for this founder. | OQ-ARCH-01 and the per-answer recommendations in ADR-002. |
| ARCH-K-003 | Over-engineering in security design for a pilot of three families. | Tiering (T0/T1/T2) from SEC-REQ; build T1 items only; T2 items recorded as revisit conditions. |

## 7. Dependencies and cross-references

[system-overview.md](system-overview.md), [component-design.md](component-design.md), [trust-boundaries.md](trust-boundaries.md), [security-principles.md](../security/security-principles.md), [threat-model.md](../security/threat-model.md), [decision-log.md](../engineering/decision-log.md), [bucket.md](../../bucket.md).

## 8. Open questions

- OQ-ARCH-01 Founder's languages and frameworks (see ADR-002).
- OQ-ARCH-02 Does the founder accept the complexity budget in ARCH-PR-008, including a separate sandbox runner?

## 9. Verification method

Review each ADR against section 3; confirm fitness checks exist once code exists. No review has occurred. Changes to principles are logged in the decision log.
