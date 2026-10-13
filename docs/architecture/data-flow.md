# Data Flow

- **Status:** Draft
- **Owner:** A05 (Principal Software Architect)
- **Last updated:** 2026-10-13

Labels: Verified fact / Working assumption / Hypothesis / Open decision / Approved decision. **PROPOSED only; no code exists; nothing tested or reviewed.**

## 1. Purpose and scope

Shows how a document moves from upload to confirmed value to weekly page and to deletion, which data exists where, and what happens on failure. Complements A14's data map in [privacy-and-retention.md](../security/privacy-and-retention.md) s.3 (which includes email forwarding and embeddings that the MVP does not build) and feeds A08's data model. Component IDs refer to [component-design.md](component-design.md).

## 2. Assumptions

ARCH-A01..A05 apply. ARCH-DF-A01 (Working assumption): a "document" is one PDF of at most a size and page limit set in configuration (proposal: 25 MB, 100 pages; values are placeholders to tune, see scalability doc).

## 3. Main flow (upload to confirmed value)

```mermaid
sequenceDiagram
  autonumber
  actor U as User (authenticated, MFA)
  participant W as Web (C-01/C-02/C-04)
  participant Q as Quarantine prefix (object store)
  participant S as Scan runner
  participant J as Job queue (DB)
  participant K as Worker (C-05/C-07)
  participant P as Sandbox (C-08)
  participant M as Masking (C-09)
  participant X as Extraction (C-10)
  participant G as LLM gateway (C-11)
  participant L as LLM provider
  participant D as DB (RLS)
  U->>W: Upload PDF (+ optional PDF password)
  W->>W: authorize(upload, tenant); size and type precheck
  W->>Q: store bytes under tenant/quarantine/uuid
  W->>D: document row state=RECEIVED; audit(upload)
  W->>J: enqueue(doc_id, tenant_id, user_id) identifiers only
  K->>J: claim job; re-authorize user and grant
  K->>S: scan bytes
  alt malware or invalid
    K->>D: state=REJECTED; delete quarantine object (<=7 days)
  else clean
    K->>P: bytes via local channel (+ password in memory only)
    P-->>K: per-page text, per-page images, flags
    K->>K: store originals and images under tenant prefix; state=PARSED
    K->>M: page text
    M-->>K: masked text + pseudonym map (map stays in tenant store)
    alt masking doubtful, no text layer, or unsupported type
      K->>D: state=NEEDS_MANUAL
    else ok
      K->>X: masked pages
      X->>G: one document, schema id
      G->>L: HTTPS request (no tools)
      L-->>G: JSON candidate fields
      G-->>X: untrusted output
      X->>X: schema check, grounding check, deterministic checks, fraud flags
      X->>D: candidate values state=UNCONFIRMED, flags, provenance
    end
  end
  U->>W: Open review screen
  W->>D: read candidates (scope)
  W-->>U: value + server-rendered page image
  U->>W: Confirm / edit
  W->>D: value state=CONFIRMED; edit history; audit
```

## 4. Weekly page and export flow

```mermaid
flowchart LR
  CONF[("Confirmed records only")] --> SUMB["C-14 build due / new / changed / needs decision"]
  CONF --> EXPB["C-15 build sheet (formula-safe)"]
  SUMB --> PAGE["Web page for authorised user"]
  EXPB --> DL["Download after re-authentication; audit entry"]
  PAGE --> LINK["Each line links to source doc + page image"]
```

"Changed" is computed against the previous confirmed week and is meaningful from week 2 (MVP-R6). There is no email step.

## 5. Document and value states

Document: RECEIVED, SCANNING, REJECTED, PARSED, NEEDS_MANUAL, EXTRACTED, IN_REVIEW, COMPLETE, DELETING, DELETED.
Value: UNCONFIRMED, FLAGGED, CONFIRMED, CORRECTED (edit of a confirmed value creates a new version; history retained, MVP-021).
Rule: only CONFIRMED and CORRECTED values leave the review module (ARCH-CM-007).

## 6. Data-store inventory (input to DATA-R01; fields are A08's)

| Store | Contents | Tier (A14) | Tenant key | Lifetime | Deletion path |
|-------|----------|-----------|-----------|----------|---------------|
| Object store: originals | Uploaded PDFs | C3 (min) | key prefix tenant/ | While tenant active; delete on request (RET-001) | C-17 deletes object and versions |
| Object store: quarantine prefix | Unscanned or rejected uploads | C3 | prefix | <= 7 days (RET-002) | Lifecycle rule + C-17 |
| Object store: page images | Rasterised pages for review | C3 | prefix | Cache with TTL <= 24 h, regenerated on demand (RET-005), or kept with source (Open decision OQ-DF-01) | TTL + C-17 |
| DB: documents, pages text | Extracted page text (masked and/or original) | C3 | tenant_id + RLS | With source (RET-003) | C-17 |
| DB: candidate and confirmed values | Fields with provenance, flags, edit history | C3 | tenant_id + RLS | With source | C-17 |
| DB: pseudonym map | Token to real identifier mapping | C3/C4-adjacent | tenant_id + RLS | With document | C-17 |
| DB: users, memberships, grants, sessions | Identity and authorisation | C2 (credentials C4-class handling) | global users; memberships per tenant | While account exists; sessions short | Account deletion procedure |
| DB: job queue | Job ids, states, attempts (no content) | C2 | tenant_id | Completed jobs <= 30 days (proposal) | Purge job |
| Audit store | Event, actor, resource ID, outcome, time (no content) | C2 | tenant_id | Per RET-008/D-013 (config) | Retention job only |
| Deletion ledger | Object IDs, time, requester | C2 | tenant_id | Kept for restore re-delete (RET-011) | Expires with backups window plus margin |
| Logs and metrics | Event types, IDs, counts | C2 max | tenant_id label where useful | Config (D-013) | Provider retention setting |
| Backups | Encrypted DB snapshots, versioned bucket copy | Highest of contents | n/a (whole) | <= 35 days (RET-010) | Expiry; restore re-applies ledger |
| LLM provider side | Prompts/completions as retained by provider | C3 | n/a | UNVERIFIED (PRIV-030) | Provider mechanism, if any |
| Memory only | PDF password; sandbox working files | C4 | n/a | Seconds; tmpfs | Process exit |

No search index, vector store, shared cache or email store exists (SEC-DEC-002; bucket.md).

## 7. Failure paths

| Failure | Behaviour | Requirement |
|---------|-----------|-------------|
| Not a PDF / too big / too many pages | Rejected at upload with clear message | MVP-001 |
| Malware flag or sandbox crash/timeout | REJECTED or NEEDS_MANUAL; quarantine purge; counter increments | SEC-REQ-006 |
| No text layer | "Not supported" status (no OCR) | MVP-002, OOS-015 |
| Masking doubt (possible Aadhaar/KYC) | Quarantine; no provider call | DATA-041, DATA-047 |
| Provider down, timeout, or kill switch on | Document stays EXTRACTED-PENDING; user can enter values manually with page view; retry later | MasterAgent s6 fallback |
| Schema or grounding check fails | Field FLAGGED, never silently filled | MVP-012 |
| Spend/quota exceeded | Controlled error; alert | SEC-REQ-026 |
| Job retried after revocation | Job aborts at start re-check | SEC-INV-012 |
| Deletion request | State DELETING; C-17 runs per store; ledger entry; confirmation | RET-014 |
| Restore from backup | Ledger re-applied before service opens | RET-011 |

## 8. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-DF-001 | Job payloads and queue rows contain identifiers only. | Inspection of queue schema; canary text never appears in queue tables. |
| ARCH-DF-002 | The PDF password never reaches DB, logs, queue or provider. | Canary password test (SEC-REQ-007). |
| ARCH-DF-003 | The provider receives masked text of exactly one document. | Captured-request test with PAN/Aadhaar/account canaries (DATA-R02). |
| ARCH-DF-004 | Every store in section 6 has a deletion test. | Canary deletion test across all rows (SEC-REQ-017). |
| ARCH-DF-005 | Unconfirmed values never appear in weekly page or sheet. | Test with seeded unconfirmed values (MVP-020). |

## 9. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| ARCH-DF-K01 | Masking removes info the model needs (OQ-08). | Experiment on synthetic data; pseudonymisation with server-side re-hydration; fall back to manual. |
| ARCH-DF-K02 | Page images and text copies multiply stores that deletion must cover. | Single inventory; TTL on images. |
| ARCH-DF-K03 | Password-protected PDFs force credential-like handling (ASM-007). | Memory-only handling; if too costly, ask the user to upload an unprotected copy. |

## 10. Dependencies and cross-references

[component-design.md](component-design.md), [trust-boundaries.md](trust-boundaries.md), [data-classification.md](../security/data-classification.md), [privacy-and-retention.md](../security/privacy-and-retention.md), ADR-004, ADR-006, ADR-008. A08's data model files (not linked, being written).

## 11. Open questions

OQ-DF-01 Keep rasterised page images with the source or regenerate on demand? (Cost of CPU vs extra stored copies; leaning on-demand with a 24 h cache.) OQ-DF-02 Is the original PDF ever returned to the user (download), or only page images and the sheet? If yes, serve as attachment with `nosniff` through the app. OQ-DF-03 Store masked or unmasked page text? (Masked reduces exposure; unmasked is needed for reconciliation; A08/A14.)

## 12. Verification method

Walk the sequence against the built system with a canary document; run the deletion and log scans. None done. No review has occurred.
