# System Overview

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision (D-002, D-007, D-008, D-009, D-011, D-012, D-014, D-015). **All of this is PROPOSED. No code exists (Verified fact, see [repository-assessment](../engineering/repository-assessment.md)). Nothing has been tested or reviewed.**

## 1. Purpose and scope

Describes the whole proposed system at one level: who uses it, what it talks to, the major parts, the chosen shape, the build order, and what is deliberately not built. Details are in the sibling documents: [architecture-principles.md](architecture-principles.md), [component-design.md](component-design.md), [data-flow.md](data-flow.md), [trust-boundaries.md](trust-boundaries.md), [deployment-architecture.md](deployment-architecture.md), [integration-architecture.md](integration-architecture.md), [scalability-and-performance.md](scalability-and-performance.md), and the ADRs under [architecture-decision-records/](architecture-decision-records/README.md).

Product in one sentence (D-008): a CA or family user uploads PDFs (capital-call notices plus one statement type); an LLM extracts a fixed field set with a source-page pointer; a human confirms every value; the system then produces one consolidated sheet and a weekly "due" page. Read-only, upload-only (D-007), no integrations, no money movement.

## 2. Assumptions

See ARCH-A01..A05 in [architecture-principles.md](architecture-principles.md). Additionally:

| ID | Assumption | Label |
|----|-----------|-------|
| ARCH-OV-A01 | A tenant is one family workspace; a CA user holds membership in several tenants with explicit per-family grants (SEC-DEC-005, SEC-REQ-023). | Working assumption |
| ARCH-OV-A02 | The weekly page is delivered in the web app and as a downloadable sheet; no email is sent (MVP-050, MVP-D3). Squad 1 security docs still mention summary email; see section 9. | Approved scope (D-007/D-008 via mvp-scope) with doc conflict |
| ARCH-OV-A03 | PDFs have a text layer; no OCR service is part of the architecture. A PDF with no usable text is marked "not supported" (MVP-002, OOS-015). | Working assumption |

## 3. System context

```mermaid
flowchart LR
  subgraph People
    FU["Family user / assistant"]
    CA["CA or wealth-manager staff (delegate to several families)"]
    OP["Founder as operator (consent-gated)"]
  end
  SYS["The product: web app + worker + sandbox"]
  LLM["LLM provider (external, TBD, no tools)"]
  HOST["Cloud host: compute, database, object store, logs (India region if available)"]
  IDP["Identity: in-app auth (default) or managed IdP"]
  AVDB["Malware signature source"]
  FU -->|"HTTPS, MFA: upload, review, confirm, download"| SYS
  CA -->|"HTTPS, MFA, per-family grant"| SYS
  OP -.->|"console / break-glass, audited"| HOST
  SYS -->|"one masked document per call"| LLM
  SYS --- HOST
  SYS -.->|"only if managed IdP chosen (ADR-005)"| IDP
  SYS -.->|"signature updates only"| AVDB
```

Not in the picture on purpose: banks, mutual funds, PMS/AIF portals, email inboxes, account aggregators, payment systems, calendar, accounting tools (bucket.md). Documents arrive only by a human uploading a file.

## 4. Chosen shape (summary of ADRs)

| Area | Proposed choice | ADR | D-016 stance | Label |
|------|-----------------|-----|--------------|-------|
| Style | Modular monolith, one codebase, plus a separate worker and an isolated sandbox runner | ADR-001 | Confirmed, with sandbox carve-out | Proposed |
| Language / framework | Default Python with Django; alternatives per founder skill | ADR-002 | Resolves "open" | Open decision (founder skills) |
| Database / tenancy | PostgreSQL, shared schema, tenant_id on every table, row-level security as second layer | ADR-003 | Confirmed, with specific mechanism | Proposed |
| Object storage | S3-compatible private bucket, per-tenant key prefix, app-proxied downloads | ADR-004 | Confirmed, refined (no presigned links by default) | Proposed |
| Identity | In-framework auth, invite-only, mandatory MFA; managed IdP is the fallback | ADR-005 | Not covered by D-016; new | Open decision (A15 refines) |
| Jobs | PostgreSQL-backed queue; separate worker process | ADR-006 | Confirmed | Proposed |
| Hosting / region | AWS Mumbai (ap-south-1) working default; one small VM with containers plus managed Postgres and S3 | ADR-007 | **Challenged**: "managed hosting" narrowed to managed data services plus a VM we control, because PaaS cannot give the network isolation SEC-INV-006/011 need | Proposed, to verify |
| LLM interface | Thin provider-agnostic gateway; provider NOT selected | ADR-008 | Confirmed; adds grounding check and legal-gate flag | Open decision (provider) |
| Observability | Provider-native logs and metrics, structured, redacted; no third-party APM | ADR-009 | New | Proposed |
| Authorisation | One policy module; layered dependency rules | ADR-010 | New | Proposed |
| UI | Server-rendered pages; sandbox-rendered page images for source view; no public API | ADR-011 | New | Proposed |

## 5. Challenges to D-016

| # | D-016 element | Verdict |
|---|---------------|---------|
| 1 | Modular monolith | Confirmed. Worker and sandbox are processes of the same codebase or a minimal runner, not services. |
| 2 | PostgreSQL with tenant scoping in the data layer | Confirmed and made specific: row-level security with a non-owner application role (SEC-REQ-002 asks for database-level enforcement). |
| 3 | Object storage | Confirmed. Refined: downloads are streamed by the app after authorisation instead of handing out presigned URLs. |
| 4 | DB-backed job queue | Confirmed. Condition: the queue holds identifiers only, never document text. |
| 5 | One web application | Confirmed. Server-rendered; no separate single-page app and no public API. |
| 6 | Thin LLM interface with masking | Confirmed, with additions: no tools, one document per call, schema validation, grounding check, tenant data-class gate. |
| 7 | Managed hosting, India region if available, low cost | **Partly challenged.** Managed Postgres, storage, backups and logs: yes. Compute: a plain VM with containers, not a PaaS, because we need a no-network sandbox and an egress allowlist for the LLM worker. Region: Mumbai exists on AWS (search result citing AWS RDS docs); other providers unverified. |
| 8 | Low-cost tiers | Confirmed, but two items are not optional cost cuts: backups in a separate account (SEC-REQ-016) and a hardware key for the console (SEC-REQ-031). |

## 6. Build order (technical roadmap, Hypothesis)

Hours are guesses for one person at 10 h/week and are not evidence. The earlier MVP-S7 figure of about 40 build hours is withdrawn; MVP-S7 is now stage-based and refers to this table and A16's testing estimates, all hypotheses (amended 2026-10-13, phase-2 conflict 6; D-021 staged build). The founder should decide whether to accept a longer build or to cut scope (for example, defer the weekly page until extraction and review work).

| Step | Content | Data allowed (D-014, D-010) | Rough effort (Hypothesis) |
|------|---------|------------------------------|---------------------------|
| M0 | Repo init with secret scan (D-003), local dev environment, CI skeleton, fitness checks | none | 10-15 h |
| M1 | Auth, tenants, memberships, policy module, RLS, two-tenant canary test | synthetic | 25-40 h |
| M2 | Upload, scan, sandbox parse, object store, page images | synthetic, then own/family with consent | 25-40 h |
| M3 | Masking, LLM gateway, extraction, grounding, review screen | synthetic, own/family | 30-50 h |
| M4 | Confirmed records, sheet export, weekly page, audit trail, deletion | synthetic, own/family | 20-35 h |
| M5 | T1 gates G-01..G-12 evidence, backups restore test, runbook, provider register | gate for third-party data | 25-45 h |

Third-party client documents stay blocked until M5 evidence and counsel's answers (D-010, D-012, STG-R05).

## 7. What is explicitly NOT built (from bucket.md and out-of-scope.md)

Email forwarding or inbox ingestion; any bank, MF, PMS, AIF or account-aggregator integration; email or calendar OAuth; weekly summary by email; draft or sent messages; scanned or photographed documents and non-PDF formats; chatbot, Q&A, search, embeddings or vector stores; tax, property, vendor and staff workflows; multi-family advisor dashboard and client portals; role hierarchies beyond owner, member, delegate; portfolio analytics; mobile apps, offline, white-label, regional languages; self-hosted or private-cloud deployment; automated billing; markets outside India. Permanent boundaries: payments or transfers, trades, tax filings, signing, permission changes by AI, advice, cross-border money movement (OOS-001..007). Architecture consequence: no module, library, credential or network route exists for any of these (ARCH-PR-004).

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-OV-001 | The system context in section 3 is complete: any outbound network dependency is listed in [integration-architecture.md](integration-architecture.md) section 4. | Every egress rule in deployment-architecture maps to a row there. |
| ARCH-OV-002 | No component outside the LLM gateway, platform logging and signature updater makes outbound requests. | Static search plus network-egress test (SEC-INV-006). |
| ARCH-OV-003 | The not-built list stays true. | Pre-release inspection of the code for payment, outbound-mail, OAuth, search and embedding capability (SEC-INV-007; out-of-scope s8). |

## 9. Conflicts with Squad 1 documents (for the orchestrator)

1. [security-principles.md](../security/security-principles.md) s.1 and SEC-REQ-010/G-11 describe a summary email; mvp-scope MVP-050/MVP-D3 and D-007 say no email in MVP. Architecture follows mvp-scope (no mail component). G-11 can be closed as "no email in MVP".
2. [mvp-scope.md](../product/mvp-scope.md) MVP-043 and SEC-REQ-029 say only synthetic data in dev/test; D-014 allows the founder's and family's real documents locally. Architecture adds a "personal-data dev" class (deployment-architecture s.4).
3. mvp-scope MVP-A4 and OOS-023 ("one authorised user per workspace") versus SEC-REQ-023 and ASM-005 (CA with several tenants). Architecture supports memberships (user to many tenants) with roles owner, member, delegate and nothing richer.
4. [privacy-and-retention.md](../security/privacy-and-retention.md) s.5 models a CA firm as an owner organisation over family workspaces; SEC-DEC-005 says tenant = family. Architecture models tenant = family and has no organisation entity in MVP. *Amended 2026-10-13 (phase-2 conflict 3): privacy-and-retention s.5, personas, domain-model and database-design now state tenant = family workspace with no organisation entity.*
5. RET-008 (90 days operational logs) versus D-013. Architecture makes log retention a configuration value and proposes a longer default until counsel answers (ADR-009).
6. privacy-and-retention s.3 diagram includes forwarded email and embeddings; the MVP architecture has neither.

## 10. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-OV-K01 | Build effort exceeds founder capacity (RISK-009). | Staged milestones, cut order in section 6, MVP-X8 stop rule. |
| ARCH-OV-K02 | Single VM is a single point of failure. | Acceptable for weekly cadence (scalability doc); restore drill; RPO/RTO proposals. |
| ARCH-OV-K03 | Provider terms block real data (THR-014). | Provider gateway with kill switch; manual-entry fallback; no provider selected until register entry (G-09). |

## 11. Dependencies and cross-references

[decision-log](../engineering/decision-log.md), [mvp-scope](../product/mvp-scope.md), [out-of-scope](../product/out-of-scope.md), [threat-model](../security/threat-model.md), [security-principles](../security/security-principles.md), [data-classification](../security/data-classification.md), [privacy-and-retention](../security/privacy-and-retention.md), [legal-parameters-by-stage](../legal/legal-parameters-by-stage.md), [bucket.md](../../bucket.md). Parallel Squad 2 work (not linked, not yet available): A08 data model and API specs, A10 AI design, A15 identity and tenant-isolation designs, A16 test strategy, A18 operations.

## 12. Open questions

OQ-ARCH-01 founder skills; OQ-ARCH-03 is a hosting account owner and billing method available to the founder (card, student status)? OQ-ARCH-04 which statement type (OQ-M1) since it drives extraction fields; OQ-ARCH-05 is a managed Postgres in an India region acceptable cost-wise (see ADR-007)?

## 13. Verification method

Compare the built system to sections 3, 4 and 7 at M5: context diagram versus actual egress rules; ADR choices versus repository; not-built inspection. None done. No review has occurred.
