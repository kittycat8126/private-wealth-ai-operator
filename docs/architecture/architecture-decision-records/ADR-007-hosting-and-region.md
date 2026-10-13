# ADR-007: Hosting and Region

- **Status:** Proposed; to be verified (account, pricing, region services)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** **Partly challenges D-016** ("managed hosting"). Region follows D-002 (India first) and the open residency question (PRIV-040, LEGAL-Q-004/005).

## 1. Problem

Host the web, worker, sandbox, database and object store cheaply, with an India region if available, with backups under separate credentials (SEC-REQ-016), the network controls the architecture needs (no-network sandbox, LLM-only egress, no inbound SSH), and little operator effort.

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. AWS Mumbai (ap-south-1): managed Postgres (RDS), S3, secret store, key service, logs, plus one small VM running containers | RDS documentation lists Mumbai and Hyderabad regions (search result 2026-10-13). Full control of networking and containers. More concepts to learn. |
| B. A PaaS (examples: Render, Railway, Fly.io, Heroku-style) with managed Postgres | Fast to deploy; typically no per-container `network none`, limited egress allowlisting, India regions unverified; sandbox and SEC-INV-006 evidence are hard |
| C. Supabase (managed Postgres, storage, auth) | Pro plan is reported at about 25 US dollars per month per organisation (third-party sources, 2026; not verified on the vendor page); India region not confirmed in search; bundles auth and storage, which creates a tenancy model of its own and little control over compute |
| D. Serverless front end (for example Vercel) plus managed database | Poor fit for hostile PDF parsing, long jobs and sandboxing; region and egress unverified |
| E. Azure or Google Cloud India regions | Likely comparable to A; not evaluated; same VM-plus-managed-data pattern would apply |
| F. Indian cloud providers or a plain VPS with self-managed Postgres | Possibly cheaper and in India; names and controls not evaluated; self-managed database patching, backups and encryption fall on the founder |
| G. Founder laptop or home server | Rejected: THR-009, THR-012, SEC-REQ-031 |

## 3. Security implications

The decisive requirements are: sandbox with no network (SEC-INV-011), worker with egress only to the model (SEC-INV-006), web with no outbound, separate backup account (SEC-REQ-016), hardware-key console, audit of console actions, encryption with managed keys, India residency for stored data where possible. A gives all of these with documented controls (separate accounts, bucket versioning, managed keys, no inbound SSH via a session service); B/C/D make the first three hard to evidence; F makes backups and encryption the founder's job. Provider shared responsibility: the host secures its infrastructure; we secure configuration, OS, containers, IAM and data. A cloud account compromise is a top risk (AST-10): hardware key, no root use, billing and security alerts.

## 4. Operational complexity

A: medium to high at the start (account structure, IAM, network, container host), then steady. The VM needs OS updates, container image rebuilds and log shipping. B/C: low. F: high. The 10 h/week budget makes A's setup a real cost (estimate 15 to 30 hours, Hypothesis).

## 5. Cost (estimates, unverified; US dollars per month at pilot scale)

| Item | A (estimate) | Notes |
|------|--------------|-------|
| Small VM | roughly 10 to 30 | size depends on PDF rasterisation memory |
| Smallest managed Postgres with backups | roughly 15 to 50 | multi-AZ would roughly double it and is not proposed for pilot |
| Object storage, versioning, backup copy | roughly 1 to 10 | tens of GB |
| Logs, secret store, key service, alarms | roughly 5 to 20 | secret store and keys are charged per item |
| Total | roughly 40 to 120 | excludes the LLM and taxes; avoids NAT gateway and load balancer, which can each add a noticeable fixed cost |
| C (Supabase) | reported 25 plus usage | third-party sources only |

These are estimates; confirm on the provider's calculator before relying on them.

## 6. Reversibility

Medium. Containers, SQL and S3-style storage keep the stack portable; IAM and network configuration are provider-specific and must be rewritten. Region moves require data export and DNS changes. Data region is a one-way-ish door for contracts.

## 7. Selection and rationale

**Option A as working default**, with Mumbai as the primary region (Hyderabad as a secondary pairing is possible but not proposed for pilot; reported service breadth is lower there, unverified). One small VM with containers; managed Postgres in a private subnet; private S3 bucket; separate backup account; no NAT gateway or load balancer at pilot (reverse proxy on the VM; egress proxy on the VM for the worker). This **narrows D-016's "managed hosting"**: managed where it removes risk (database, storage, keys, secrets, backups, logs), but a VM we control for compute because the network isolation the invariants demand is not reliably available on a PaaS. Hosting is not a provider-neutral fact: it is a Proposed default that depends on the founder's cloud skills.

### Per plausible skills answer

| If the founder... | Then |
|-------------------|------|
| has used AWS or any major cloud and Linux/Docker | Option A as written |
| knows Docker and Linux but not cloud | Option A with a written step-by-step checklist; allow 30 hours to set up |
| knows only PaaS (Vercel, Render, Heroku) | Do **not** put third-party documents on a PaaS until egress and sandbox evidence exist; options: learn A; use a PaaS only for synthetic and own/family data during development (D-014) and move before the pilot; or consider a managed container service with strict network rules after verification |
| has no deployment experience | Keep development local until M4; budget a distinct setup phase; consider paid one-time help from a cloud engineer under the same security requirements |

## 8. Conditions to revisit

A customer or counsel requires India-only processing and A cannot meet it; price or credit change; the founder cannot operate the VM; uptime needs rise (ADR scalability triggers); a PaaS offers verified network isolation and India region; a managed container service meets the sandbox and egress needs; the LLM provider choice dictates a cloud (for example a hyperscaler-hosted model with in-region processing).

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR007-R1 | Region and service availability confirmed from the provider's current documentation before provisioning. | Dated record in the subprocessor register (PRIV-030). |
| ARCH-ADR007-R2 | Rules ARCH-DP-001..008 implemented. | Test report |
| ARCH-ADR007-R3 | Separate backup account with restricted deletion; restore tested. | Dated restore record (G-07) |
| ARCH-ADR007-R4 | Hardware-key MFA on the cloud console; billing and security alerts on. | Screenshot or checklist (G-02) |

## 10. Risks and mitigations

Founder time sink (RISK-009): checklist, cut order, stop rule. Misconfiguration (public bucket, open port): configuration inspection checklist and automated configuration checks. Region mismatch with LLM processing: record per PRIV-040.

## 11. Open questions

OQ-ADR007-01 Does the hosting provider offer a data processing agreement and what are its subprocessors? (PRIV-030 items 5, 6.) OQ-ADR007-02 Is Mumbai plus an optional Hyderabad copy acceptable for backups? OQ-ADR007-03 Billing method and student credits (do not depend on promotional credits for a production plan).

## 12. Dependencies and cross-references

[deployment-architecture.md](../deployment-architecture.md), [trust-boundaries.md](../trust-boundaries.md), ADR-004, ADR-006, ADR-008, [privacy-and-retention.md](../../security/privacy-and-retention.md) PRIV-040, [legal-parameters-by-stage.md](../../legal/legal-parameters-by-stage.md) Stage 2 step 5.

## 13. Verification method

Provider documentation check, configuration inspection, egress tests, restore test, cost check against the first invoice. Not done; no review has occurred.
