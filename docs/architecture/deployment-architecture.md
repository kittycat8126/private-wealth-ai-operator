# Deployment Architecture

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **PROPOSED only; nothing is provisioned, tested or reviewed.** No provider price has been verified except where stated.

## 1. Purpose and scope

Describes where the pieces would run, the environments, network rules, backups, secrets, CI/CD and the personal-data development class allowed by D-014. Choice rationale is in ADR-007 (hosting), ADR-004 (storage), ADR-009 (observability). Operations runbooks are A18's (`docs/operations/`, not linked).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| ARCH-DP-A01 | Cloud account, billing method and domain name are available to the founder. | Open decision (OQ-ARCH-03) |
| ARCH-DP-A02 | AWS Mumbai (ap-south-1) is a working default; AWS RDS documentation lists Mumbai and Hyderabad regions (search result, 2026-10-13); S3, KMS and Secrets Manager in Mumbai are assumed, not checked. | Verified fact (RDS region listing, via search) / Working assumption (rest) |
| ARCH-DP-A03 | Uptime need is best-effort during working weeks; the product is used weekly. | Working assumption |

## 3. Deployment diagram (pilot)

```mermaid
flowchart TB
  subgraph Internet
    USR["Users (HTTPS)"]
    LLMX["LLM provider endpoint"]
    SIG["Signature mirror"]
  end
  subgraph ACC1["Production cloud account, India region"]
    subgraph VM["One small VM (hardened, no inbound SSH; console session manager)"]
      PRX["Reverse proxy + TLS + rate limit"]
      WEBC["web container (no outbound)"]
      WRKC["worker container"]
      EGR["egress proxy (domain allowlist: LLM endpoint)"]
      SBXC["sandbox container: network none, read-only, caps dropped"]
      SCNC["scan container"]
    end
    RDS[("Managed PostgreSQL, private subnet, encrypted")]
    S3[("Object store: private, encrypted, versioned")]
    LOGS["Managed logs + alarms"]
    SEC["Secret manager + key service"]
  end
  subgraph ACC2["Backup/audit-copy account (separate credentials)"]
    BK[("Snapshots, bucket copy, audit copy; immutable or restricted delete")]
  end
  USR --> PRX --> WEBC
  WEBC --> RDS
  WEBC --> S3
  WRKC --> RDS
  WRKC --> S3
  WRKC -->|"unix socket / stdin"| SBXC
  WRKC --> SCNC
  WRKC --> EGR --> LLMX
  SCNC -.-> SIG
  VM --> LOGS
  VM --> SEC
  RDS --> BK
  S3 --> BK
```

Deployable units at pilot: web, worker, sandbox runner, scan runner (a pre-built scanner image), database, object store. Five application-level units plus managed services: within ARCH-PR-008 if scan runner counts as part of the worker pod (open point, ARCH-DP-OQ2).

## 4. Environments

| Environment | Purpose | Data allowed | Where | Notes |
|-------------|---------|--------------|-------|-------|
| Local dev | Build and unit tests | Synthetic only | Founder laptop (disk encryption, SEC-REQ-031) | Compose file mirrors prod units; no production credentials |
| Personal-data dev ("D-014 class") | Test extraction accuracy on real documents of the founder and consenting family | Own/family documents per D-014 minimum hygiene: written consent, no Aadhaar, no full PAN uploaded, none in git or logs, provider retention recorded, local or encrypted storage only, delete everything after each test | Local machine only, separate encrypted directory and database not backed up to cloud; LLM calls only with provider terms recorded | Needs tenant data class `own_family`; deletion step scripted (C-17); conflicts with MVP-043/SEC-REQ-029 wording, see system-overview s.9 |
| Staging (optional) | Pre-release checks, canary and malicious-sample tests | Synthetic only | Same account, separate VM and database, torn down when idle | Cost control; may be skipped until M5 |
| Pilot production | Real pilot after gates G-01..G-12 and counsel answers | Tenants with data class `third_party` allowed only after gates | Production account | Separate secrets per environment (SEC-REQ-013) |

Tenant data class (`synthetic`, `own_family`, `third_party`) is a tenant attribute read by the LLM gateway and masking (ADR-008). It makes D-010/D-014 enforceable in code instead of by memory.

## 5. Network and egress rules (ARCH-DP-001..)

| ID | Rule |
|----|------|
| ARCH-DP-001 | Only ports 80/443 inbound to the proxy; no inbound SSH; admin through the cloud provider's session service with hardware-key MFA. |
| ARCH-DP-002 | Database and object store reachable only from the VM's private network and IAM role; no public endpoints. |
| ARCH-DP-003 | Web container: no outbound route. |
| ARCH-DP-004 | Worker container: outbound only via the egress proxy, which allows the configured LLM endpoint host(s) and nothing else. Address-level firewall rules on the host back this up. |
| ARCH-DP-005 | Sandbox container: `network none`, read-only root, no capabilities, no new privileges, memory/CPU/pids/time limits, tmpfs scratch, no mounted secrets; communicates with the worker only over a local channel. |
| ARCH-DP-006 | Scan runner: no DB or secrets; outbound only to the signature mirror. |
| ARCH-DP-007 | The container runtime socket is never mounted into any container. |
| ARCH-DP-008 | TLS 1.2+ everywhere including to the database and provider (SEC-REQ-015). |

## 6. Backups, recovery, secrets

| Item | Proposal | Requirement |
|------|----------|-------------|
| DB backups | Managed automated backups with point-in-time recovery, retention at most 35 days (RET-010); snapshot copies to the backup account | SEC-REQ-016 |
| Object backups | Versioning in the primary bucket with non-current versions expiring within the RET-010 window; replication or copy to the backup account | SEC-REQ-016, RET-010 |
| Restore | Restore into a scratch environment; re-apply the deletion ledger before opening (RET-011); one dated restore test before the pilot | G-07 |
| RPO / RTO | Proposed RPO 24 h or better, RTO 1 working day (Working assumption; A18 to confirm) | - |
| Secrets | Managed secret store; distinct per environment; rotation runbook; none in repo, image layers, logs or job payloads | SEC-REQ-013 |
| Keys | Provider-managed keys for DB, bucket and backups at T1; per-tenant keys evaluated at T2 (a `key_id` column is reserved if cheap) | SEC-REQ-015 |
| Kill switches | Flags: disable uploads, disable LLM calls, revoke all sessions; operable without a deploy | SEC-REQ-025 |
| Founder account | Hardware security key on the cloud console, no day-to-day root use | SEC-REQ-004/031 |

## 7. CI/CD

Source repository with secret scanning from the first commit (D-003 must be decided first). CI runs: unit tests, fitness checks (component-design s.6), dependency audit, secret scan, container build with pinned base images. Deploy is a manual approval step by the founder. Pinned CI actions and lockfiles (SEC-REQ-020). Infrastructure is recorded either as small infrastructure-as-code or as a dated configuration checklist; the choice depends on founder skill (OQ-ARCH-01) and is a two-way door.

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-DP-R01 | Rules ARCH-DP-001..008 hold. | Egress/permission test report; configuration inspection. |
| ARCH-DP-R02 | Backups live under separate credentials; restore tested. | Dated restore record; attempt to delete backups with production credentials fails. |
| ARCH-DP-R03 | Environment separation (SEC-REQ-029) including the personal-data dev class. | Inspection; no real data in git or logs (scan). |
| ARCH-DP-R04 | Data and logs reside in the chosen India region unless a recorded exception exists (provider call excepted and recorded). | Region inspection; PRIV-040 decision record. |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-DP-K01 | Self-managed VM patching burden. | Automatic OS updates, immutable rebuilds from images, minimal packages; reconsider managed container service if burden is high. |
| ARCH-DP-K02 | Single VM failure. | Restore drill; accept downtime for weekly cadence; revisit at ADR-007 conditions. |
| ARCH-DP-K03 | Cost creep (NAT, load balancer, logs). | Avoid NAT gateway and load balancer at pilot (proxy on the VM); budget alarm. |
| ARCH-DP-K04 | Founder lacks cloud skills. | See ADR-007 matrix; consider a simpler managed option plus documented residual risk. |

## 10. Dependencies and cross-references

[system-overview.md](system-overview.md), [trust-boundaries.md](trust-boundaries.md), ADR-003, 004, 006, 007, 009, [security-principles.md](../security/security-principles.md), [privacy-and-retention.md](../security/privacy-and-retention.md).

## 11. Open questions

ARCH-DP-OQ1 VM versus a managed container service (see ADR-007 conditions). ARCH-DP-OQ2 Does the scan runner count as its own unit? ARCH-DP-OQ3 Is a staging environment worth its cost before M5? ARCH-DP-OQ4 Domain name and email sender for account invites (no product email exists, but invite and password-reset mail does; this is the one outbound mail flow and needs a provider decision, see integration-architecture s.4).

## 12. Verification method

Configuration inspection, egress tests, restore test, canary tests once something exists. None performed. No review has occurred.
