# ADR-004: Object Storage

- **Status:** Proposed
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms D-016 and refines the download model.

## 1. Problem

Store original PDFs, page images and quarantined uploads with tenant isolation, encryption, versioned backups, controlled deletion, and downloads that are authorised, short-lived and user-bound (SEC-REQ-003), in India if available.

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. S3-compatible object store from the chosen cloud (default AWS S3 in Mumbai, see ADR-007) | Encryption, versioning, lifecycle rules, bucket policies, IAM; region choice |
| B. Another S3-compatible service (for example Cloudflare R2, Backblaze B2, MinIO self-hosted) | Cheaper egress or self control; India residency and controls unverified for managed ones; MinIO adds operations |
| C. Store PDFs in PostgreSQL (large objects or bytea) | One system, transactional deletion, simple backups; bloats the database, larger blast radius, backup size, sandbox/streaming awkward |
| D. Local disk on the VM | Simplest; no durability or versioned off-host backup without extra work; ties data to one host |
| E. Google Drive or similar | Not a storage service for this; sharing model and terms inappropriate |

## 3. Security implications

Storage must be private (no public access), encrypted at rest with provider-managed keys at T1 (SEC-REQ-015), tenant-prefixed keys through one adapter (C-06), IAM role scoped to the bucket. **Downloads:** presigned URLs are bearer links valid until expiry and can be forwarded, logged by proxies, or cached; SEC-REQ-003 and SEC-INV-012 want user-bound links and fast revocation. At tens of documents a week, streaming through the application after an authorisation check is cheap and keeps one authorisation layer, a fresh audit entry per access, and instant revocation. So: no presigned URLs by default; uploads also pass through the app (so scanning precedes storage in the permanent prefix). Files returned as attachments with `nosniff`; the browser never renders original PDFs (ADR-011). Versioning enables backup and ransomware recovery but keeps deleted objects until non-current versions expire; the expiry must not exceed the 35-day window (RET-010).

## 4. Operational complexity

A: low (managed). B managed: low but a second vendor/account and unverified terms. MinIO: medium (self-operated, patching). C: low to start, medium later. D: low but fragile.

## 5. Cost (estimates)

Tens of GB at pilot: object storage likely single-digit dollars per month on A or B (estimate, prices not checked); versioning and a backup copy roughly double that. Request and data-transfer charges negligible at this volume. C adds to database size and hence to the managed database tier.

## 6. Reversibility

High: access is behind the adapter C-06 using a standard S3-style API; keys are tenant-prefixed so bucket-to-bucket migration is a copy. Two-way door.

## 7. Selection and rationale

**Option A** in the same cloud account and region as the database (ADR-007): private bucket, server-side encryption with provider-managed keys, versioning with lifecycle expiry of non-current versions within the backup window, a separate quarantine prefix with a 7-day lifecycle (RET-002), a copy to the separate backup account (SEC-REQ-016), and app-proxied upload and download. Reason: fewest vendors, strongest controls, standard API for future migration.

## 8. Conditions to revisit

Region or cost problem with the chosen cloud; need for large files or streaming volume that makes proxying costly; per-tenant keys (T2) requiring separate buckets or key policies; customer demand for customer-held keys (OQ-13 in the threat model).

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR004-R1 | Bucket has public access blocked, encryption on, versioning on, lifecycle rules for quarantine and non-current versions. | Configuration inspection |
| ARCH-ADR004-R2 | All object keys begin with the tenant ID and are created only via C-06. | Static check; canary test |
| ARCH-ADR004-R3 | No component generates presigned URLs unless a later ADR allows it. | Static search |
| ARCH-ADR004-R4 | Deletion removes all versions of the object. | Canary deletion test (SEC-REQ-017) |

## 10. Risks and mitigations

Ransomware or destructive delete (THR-012): versioning plus backup account with restricted delete. Orphaned objects after failed jobs: periodic orphan scan (THR-013 detection).

## 11. Open questions

OQ-ADR004-01 Do users need to download originals (data-flow OQ-DF-02)? OQ-ADR004-02 Page images kept or regenerated (OQ-DF-01).

## 12. Dependencies and cross-references

ADR-007, ADR-011, [data-flow.md](../data-flow.md), [secure-file-handling](../../security/secure-file-handling.md) (A15, may not exist yet), [privacy-and-retention.md](../../security/privacy-and-retention.md) RET-001/002/010.

## 13. Verification method

Configuration inspection, canary download and deletion tests, restore test. Not done; no review has occurred.
