# Trust Boundaries

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **PROPOSED only; no code exists; nothing tested or reviewed.**

## 1. Purpose and scope

Maps the architecture onto A11's trust boundaries TB1..TB6 in [threat-model.md](../security/threat-model.md) s.6, lists what is validated at each crossing, and records where this architecture refines or departs from A11's diagram. The mapping of each SEC-INV to its enforcing component is in [component-design.md](component-design.md) s.7.

## 2. Assumptions

ARCH-A01..A05 apply. ARCH-TB-A01 (Working assumption): A11's boundary names stay authoritative; refinements here use sub-labels (TB2a, TB2b, TB3b) so A11 can accept or reject them.

## 3. Boundary diagram

```mermaid
flowchart LR
  subgraph TB1["TB1 Untrusted: internet, users, documents, attackers"]
    U["Users (family, CA)"]
    DOC["Uploaded PDFs (hostile data)"]
  end
  subgraph TB2a["TB2a Web process (trusted code, no outbound network)"]
    WEB["C-01/C-02 + C-03 identity + C-04 policy"]
    REVW["Review, records, weekly page, export, deletion"]
  end
  subgraph TB2b["TB2b Worker (trusted code, egress: LLM endpoint only)"]
    WRK["C-07 jobs, C-05 intake, C-09 masking, C-10 validators"]
    GW["C-11 LLM gateway"]
  end
  subgraph TB3["TB3 Sandbox: no network, no secrets, no DB, resource limited"]
    PARSE["C-08 PDF text + page images"]
  end
  subgraph TB3b["TB3b Scan zone: no DB, no secrets, signature updates only"]
    AV["Malware scanner"]
  end
  subgraph TB4["TB4 Data stores: tenant-scoped, encrypted"]
    DB[("Postgres + RLS")]
    OBJ[("Object store")]
    AUD[("Audit store, insert-only")]
    BAK[("Backups: separate account")]
  end
  subgraph TB5["TB5 Third parties"]
    LLM["LLM provider (TBD)"]
    HOSTP["Host / log provider"]
  end
  subgraph TB6["TB6 Operator plane"]
    OPS["Founder: console, CI, secrets"]
  end
  U -->|"TLS, MFA, session"| WEB
  DOC -->|"upload"| WEB
  WEB --> REVW
  WEB -->|"enqueue ids"| DB
  WRK -->|"bytes"| AV
  WRK -->|"bytes in, text+images out"| PARSE
  WRK --> GW -->|"one masked document"| LLM
  LLM -.->|"untrusted JSON"| GW
  WEB <--> DB
  WRK <--> DB
  WEB <--> OBJ
  WRK <--> OBJ
  WEB --> AUD
  WRK --> AUD
  DB --> BAK
  OBJ --> BAK
  OPS -.->|"consent-gated, audited"| DB
  OPS --> HOSTP
```

## 4. Differences from A11's diagram (accepted)

*Amended 2026-10-13 (phase-2 conflict 13): all four rows below are accepted and the threat-model diagram now matches (see [threat-model.md](../security/threat-model.md) s.6). Recorded by the amendment editor on behalf of A11; no independent review.*

| # | A11 diagram | This architecture | Reason |
|---|-------------|-------------------|--------|
| 1 | TB2 holds web, orchestrator, validator, summary, mail composer, inbound email handler | TB2 split into TB2a (web) and TB2b (worker) | Web needs no outbound route; worker needs only the model endpoint; separate blast radius and clean egress tests (SEC-INV-006) |
| 2 | Inbound email handler (ING) and outbound mail composer (MAIL) with EML provider | Not present | D-007 upload-only; MVP-D3 no email; bucket.md. Reopening either requires a new threat review |
| 3 | TB3 contains "file scan and parser" | Scanner moved to TB3b | Scanners need signature updates (network) and the parser must have none |
| 4 | Webhooks (EP-07) from email or scanner providers | None | No such providers in MVP; THR-010 shrinks to the LLM provider and host |
| 5 | Audit store inside TB4 | Same, plus an out-of-account copy (T2) | SEC-REQ-012 tamper evidence |
| 6 | LLM response to VAL then DB | LLM response to gateway, then validators in worker, then DB | Same trust treatment (untrusted JSON); gateway is the single entry |

## 5. Boundary crossings and what is checked

| ID | Crossing | Direction | Validated / enforced at the crossing | Related threat / requirement |
|----|----------|-----------|--------------------------------------|------------------------------|
| ARCH-TB-001 | TB1 to TB2a: HTTP requests | In | TLS; session + MFA; CSRF; input validation; rate limit; C-04 authorise; tenant from server-side context; output encoding; strict CSP | THR-001/003/008, SEC-REQ-001/004/005/022 |
| ARCH-TB-002 | TB1 to TB2a: file upload | In | Allowlist type, magic bytes, size/page limits, quarantine prefix; file treated as hostile; never rendered in TB2a | THR-004, SEC-REQ-006 |
| ARCH-TB-003 | TB2a to TB4 (DB) | Both | Application role (not owner, no BYPASSRLS); tenant context per transaction; parameterised queries; composite FKs | THR-001/008, SEC-REQ-002 |
| ARCH-TB-004 | TB2a/TB2b to TB4 (object store) | Both | Tenant-prefixed keys through C-06; IAM role scoped to the bucket; no public access; no presigned URLs by default | SEC-REQ-003 |
| ARCH-TB-005 | TB2b to TB3b (scan) | Out then back | Bytes in, verdict out; scanner has no DB or secrets | SEC-REQ-006 |
| ARCH-TB-006 | TB2b to TB3 (sandbox) | Out then back | Bytes in over a local channel; only text, page images and flags returned; size cap on output; sandbox has no network, secrets or DB; password in memory only | SEC-INV-011, SEC-REQ-007 |
| ARCH-TB-007 | TB2b to TB5 (LLM) | Out | Masked text of one document; no tools; allowlisted endpoint only; timeouts; spend cap; kill switch; provider/data-class gate; no payload logging | SEC-INV-004/005/006/013, SEC-REQ-008/018, DATA-R02 |
| ARCH-TB-008 | TB5 (LLM) to TB2b | In | Treated as untrusted: schema validation, grounding check, deterministic checks; never rendered as links/images/HTML; never used as authority | THR-005/017, SEC-INV-004/005 |
| ARCH-TB-009 | TB6 to TB4 / TB2 | In | No standing access; consent-gated, time-boxed break-glass; hardware-key console login; every action audited and visible to customer | THR-009, SEC-REQ-019/031 |
| ARCH-TB-010 | TB4 to Backups | Out | Encrypted; written under a different account/credential; production credentials cannot delete backups | THR-012, SEC-REQ-016 |
| ARCH-TB-011 | TB2/TB4 to logs (host log service) | Out | Allowlisted fields; redaction; no bodies; no document values | SEC-INV-010, SEC-REQ-014 |
| ARCH-TB-012 | CI/CD and dependencies to TB2 | In | Lockfiles, pinned CI actions, secret scan, dependency audit, manual deploy approval | THR-011, SEC-REQ-013/020 |

## 6. Rules that must hold

1. The sandbox (TB3) has no route to TB4, TB5 or the secret store (A11 boundary rule retained).
2. TB2a (web) has no outbound internet route at all; any future need (for example a managed IdP, ADR-005) is an explicit, reviewed exception.
3. Only TB2b can reach TB5, and only to the endpoint configured in the gateway.
4. Operator access (TB6) never bypasses C-04 for tenant data; break-glass is itself a policy decision with consent state.
5. Nothing inside a document or model output crosses into TB2 as an instruction.

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-TB-R01 | Rules 1 to 3 in section 6 are demonstrated by tests from inside each runtime. | Dated egress test report (gate G-03/G-04 evidence). |
| ARCH-TB-R02 | Every crossing in section 5 has a named control in code or configuration. | Walkthrough at M5 with evidence links. |
| ARCH-TB-R03 | A11 reviews section 4 differences. | Accepted 2026-10-13 (phase-2 conflict 13); independent review still pending. |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-TB-K01 | Egress restriction by domain is hard on cloud security groups (they filter by address, not name). | Egress proxy with domain allowlist on the host (ADR-007); residual documented if only address-level filtering is achieved. |
| ARCH-TB-K02 | Sandbox escape from a native PDF library. | Isolation (no network, no secrets, no DB), unprivileged user, seccomp, resource limits, patched libraries; high residual stays Low-Medium per A11. |
| ARCH-TB-K03 | Operator plane is the weakest boundary (RISK-004). | Consent gating, audit, hardware key, external reviewer at T2 (ESC-001). |

## 9. Dependencies and cross-references

[threat-model.md](../security/threat-model.md), [security-principles.md](../security/security-principles.md), [component-design.md](component-design.md), [deployment-architecture.md](deployment-architecture.md), ADR-006, ADR-007, ADR-008.

## 10. Open questions

OQ-TB-01 (closed 2026-10-13, accepted; phase-2 conflict 13) Does A11 accept the TB2a/TB2b/TB3b refinement? OQ-TB-02 Is address-level egress filtering plus a proxy sufficient evidence for SEC-INV-006, or does A11 require FQDN-level proof?

## 11. Verification method

Network and permission tests per ARCH-TB-R01; A11 review of section 4. Not performed. No review has occurred.
