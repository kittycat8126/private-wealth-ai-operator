# Phase 2 Handoff: Architecture and Specification (Squad 2)

- **Status:** Draft, awaiting founder review. Exit gate NOT passed: documents are not yet consistent (16 open conflicts below) and nothing is independently reviewed.
- **Owner:** Chief AI Orchestrator
- **Last updated:** 2026-10-13

## Phase objective
Specify architecture, data, AI extraction, identity and tenancy, testing and operations for the narrow MVP (D-007, D-008) so a solo founder at about 10 hours a week can build it.

## Agents actually used
Six subagents ran in parallel to completion; none were explicitly terminated.

| Agent | Delivered |
|-------|-----------|
| A05 Architect | `docs/architecture/` (8 design docs, README, 11 ADRs) |
| A08 Data and API | `docs/data/` (4), `docs/api/` (3), `docs/integrations/` (2) |
| A10 AI systems | `docs/ai/` (10) |
| A15 Identity and access | `docs/security/` identity-and-access-control, authorization-and-approval-flows, tenant-isolation, audit-logging, secure-file-handling |
| A16 Quality engineering | `docs/testing/` (8) |
| A18 Operations | `docs/operations/` (10) |

## Verified at integration (scripted checks)
- Whole documentation set: 85 markdown files, about 161,000 words.
- Every relative markdown link resolves (zero broken), including the three A05 links that pointed to A15 files before A15 finished.
- No file is under 2 KB.
- Not verified: contents were not read line by line by the orchestrator. No independent review has occurred. All provider, cost, legal and statute facts remain unverified secondary-source reports.

## What the design now says (all proposed)
Modular monolith plus a worker and a no-network sandbox; PostgreSQL with `tenant_id` and row-level security; tenant = family workspace; one policy module for authorization; server-rendered UI with no public API; app-proxied downloads; LLM only through a gateway with no tools, masking before every call, schema and grounding validation, a refusal gate on tenant data class (synthetic / own-family / third-party), and mandatory human confirmation; deterministic bank-detail change detection; no email in the product; hosting on managed data services plus a VM we control (default AWS Mumbai, unverified beyond RDS regions).

## Open conflicts between documents (none resolved; owners must amend)
| # | Conflict | Proposed resolution | Owner |
|---|----------|---------------------|-------|
| 1 | D-007 and MVP-050 say no email; SEC-REQ-010, G-11, ABUSE-012, threat model assume a weekly summary email | Follow D-007; G-11 closes as "no email in MVP" | A11 |
| 2 | MVP-043, SEC-INV-014, SEC-REQ-029/031 say synthetic data only; D-014 allows own/family real data | D-014 overrides for that data only; add a data-class concept | A01, A11 |
| 3 | Tenant = family (SEC-DEC-005, A05, A08, A15) vs a CA firm as owning organisation (A14 privacy doc, personas) | Tenant = family; no organisation entity in the MVP | A14, A02 |
| 4 | One user per workspace (MVP-A4, OOS-023) vs delegates and CA access (SEC-REQ-023) | Roles Owner/Member/Viewer plus time-boxed delegate | A01 |
| 5 | Bank-detail detection (SEC-REQ-011, G-05) needs payee, beneficiary account suffix, IFSC; mvp-scope field set lacks them | Add them to the field set | A01 |
| 6 | Build effort: A01 about 40 hours; A05 hypothesis 135-225 hours to the first security gates; A16 about 27 test hours before the first own/family run and about 85 before a pilot | Staged plan decided by the founder (see decision F) | A01, A05, A16 |
| 7 | A05 ADR-011 "no public API" vs A08's 17 REST endpoints | A08 relabels them internal server routes | A08 |
| 8 | RET-008 logs 90 days vs reported DPDP one year and CERT-In 180 days (D-013) | Retention is a config value, default 365 days until counsel answers | A14 |
| 9 | D-014 "delete everything after each test" vs 35-day backup expiry; "per run" vs "per session" | Local-only first runs, no hosted backups; founder defines "after each test" | Founder, A14 |
| 10 | A14 data flow says masked excerpts only; A10 sends the whole masked text | A14 confirms or A10 revises | A14, A10 |
| 11 | A11 ASM-003 allows LLM summary prose; A10 makes the sheet and summary LLM-free | Follow A10 | A11 |
| 12 | Ten T1-tier requirements (SEC-REQ-003, 005, 015, 020, 022, 024, 026, 027, 028, 029) sit in no gate G-01..G-12 | A16 placed them under QG-S2; A11 confirms | A11 |
| 13 | A05 changed trust boundaries (TB2a/TB2b, TB3b, removed email handlers) | A11 accepts or rejects each | A11 |
| 14 | OPS-087 synthetic sentinel tenant in production vs SEC-INV-014 | A11 confirms | A11 |
| 15 | MVP-S2 "100% of errors flagged or caught" depends on a human | Split flag recall (offline) from human catch rate (pilot) | A01 |
| 16 | Emergency shutdown package vs SEC-REQ-019/THR-009 | Grants shutdown and notices only, never data access | A11 |

## Top risks
1. **Scope vs time.** Even the optimistic reading is large for 10 hours a week. The largest risk to the project is not a security flaw but never finishing.
2. **Provider facts unverified.** No LLM provider can be chosen yet; every retention, training and region claim is open.
3. **Legal facts unverified.** Statutes and the CA-confidentiality point rest on secondary sources; counsel is needed before third-party data.
4. **Founder as sole operator with root access** (accepted residual risk, ESC-001, needs an external reviewer before T2).
5. **No customer evidence yet.** Zero interviews. The architecture may be built for a pain nobody has.

## Founder decisions required (ranked by what they block)
- **A. Skills:** languages, SQL, Docker, Linux, cloud, reliance on AI coding assistants. Blocks ADR-002, 005, 007 and 009. Default if unanswered: Python plus Django.
- **B. CA login model (ESC-A15-01):** M1 (one login, many family workspaces, every request pinned to one, no cross-family view), M2 (separate login per family), M3 (CA firm as parent tenant). A15 recommends M1.
- **C. Masking mandatory before any LLM call (ESC-002).** Designs assume yes.
- **D. First real runs local-only:** confirm; define "after each test" in D-014; approve cost caps (soft Rs 1,500 / hard Rs 3,000 a month for the own/family stage).
- **E. `git init` (D-003)** with a secret scan from the first commit.
- **F. Scope and effort:** choose the staged plan; recommended: build the upload, extract, confirm loop on own/family documents locally first, defer the weekly page, the hardened sandbox and third-party gates.
- **G. No product email:** invites and recovery as one-time links delivered by you.
- **H. Smaller choices:** deletion undo window (A08 built none), who owns a CA-created workspace, reject or store uploads with a full PAN, trusted shutdown person, night-time security alerts, four hardware keys before any internet-reachable real-data deployment, accept ESC-001.
- **I. Counsel:** one-hour call near the end of the build; pre-pilot questions per A21.

## Blockers and deferred
- Third-party documents blocked until gates G-01..G-12 and counsel answers (D-010).
- Provider selection blocked until the diligence checklist is verified from primary pages.
- Stage 0 interviews are independent of all the above and should start now.

## Required inputs for the next squad (Phase 3 independent review, then an amendment pass)
Founder decisions A-H. Phase 3 spawns A20 (independent reviewer) plus reviewers who did not author the documents under review: tenant isolation and authorization, AI prompt-injection and tool use, sensitive document handling, architecture consistency, MVP scope and customer assumptions. The amendment pass for the 16 conflicts should run first so reviewers do not review known contradictions.

## Exit-gate results
| Criterion | Result |
|-----------|--------|
| Owned files exist with meaningful content | Met (verified) |
| Links resolve | Met (verified) |
| Documents agree on stack, tenant model, data lifecycle | NOT met: 16 conflicts open |
| Security requirements trace to design | Largely: agents report SEC-INV/SEC-REQ mapping; not audited |
| Independent review | NOT done |
| Founder approval | Pending |
