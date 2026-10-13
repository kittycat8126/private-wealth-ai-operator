# Secure File Handling: Hostile-Upload Pipeline, Encrypted PDFs, Quarantine, Safe Rendering

- **Status:** Draft
- **Owner:** A15 (Identity and Access Control Specialist)
- **Last updated:** 2026-10-13
- **Task:** T2-04 (Squad 2)

Labels: Verified fact (VF) / Working assumption (WA) / Hypothesis (HYP) / Open decision (OD) / Approved decision (AD). Approved decisions used: D-007 (upload only; no email forwarding), D-008 (narrow MVP: capital calls plus one statement type), D-014 (own/family real documents in dev, hygiene rules). Everything is **PROPOSED**. VF: no code exists; nothing is implemented, tested or reviewed. All numeric limits are Working assumptions to be calibrated on real statement samples (the founder's own, D-014); they are not measurements. Tools named are examples of options, not selections; A05 has not decided.

## 1. Purpose and scope

Specifies how an uploaded file is treated from the first byte to the moment extracted text may leave the sandbox, including encrypted PDFs with transient password handling (A11 conflict C-02), quarantine, safe viewing, and safe export. Implements SEC-INV-010, SEC-INV-011, SEC-REQ-006, SEC-REQ-007, SEC-REQ-014, SEC-REQ-026 and gate G-03; responds to THR-004, ABUSE-009 and ABUSE-010 and to the handling rules for C3/C4 data in [data-classification.md](data-classification.md).

In scope: PDF uploads by authorised users (MVP-001, MVP-002), validation, scanning, sandboxed parsing, limits, encrypted PDFs, quarantine and rejection, rendering of source pages, original downloads, spreadsheet export safety.
Out of scope: email attachments (email forwarding is deferred, D-007; SEC-REQ-021 would apply if enabled), images and scans (OOS-015), non-PDF formats, OCR, LLM prompt safety (A10/A13), identifier masking logic (A14/A10, interface in FILE-081).

Related: [tenant-isolation.md](tenant-isolation.md) (paths, TEN-020 to TEN-022), [authorization-and-approval-flows.md](authorization-and-approval-flows.md) (ACT-08 to ACT-11), [audit-logging.md](audit-logging.md) (AUD-E20 to E28), [identity-and-access-control.md](identity-and-access-control.md), A11's [security-principles.md](security-principles.md), [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md), A14's [privacy-and-retention.md](privacy-and-retention.md) (RET-002, RET-005).

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| FILE-A01 | MVP accepts PDF only (SEC-REQ-006 proposal; MVP-001; OOS-015 excludes scans and images). Text-layer PDFs from banks, AMCs, PMS and AIF managers are the main input. | WA |
| FILE-A02 | Many bank PDFs are password-protected (ASM-007, C-02). Passwords are supplied by the uploading user. | HYP (to validate in interviews) |
| FILE-A03 | Legitimate statements and capital-call notices rarely contain JavaScript, launch actions or embedded executables. Some contain form fields or embedded fonts and attachments. | HYP; validate on real samples |
| FILE-A04 | Hosting (A05) can run a parser in an isolated, network-less, resource-limited environment. Options are listed in section 5. If it cannot, SEC-INV-011 is not met and this is an escalation (ESC-A15-04). | OD (A05) |
| FILE-A05 | A CA is bound by confidentiality duties for client information (LAW-018 in the legal map, reported and unverified; counsel question Q-014). Each additional third party that sees client documents widens disclosure. The pipeline therefore keeps scanning and rendering inside [Company]'s boundary. | WA |
| FILE-A06 | One file per request; batch upload is many requests. | WA |
| FILE-A07 | The founder's own real documents (D-014) will exercise this pipeline early; the hygiene rules of D-014 (no real documents in git or logs, delete after test) apply to the malicious-corpus and password tests too. | AD (D-014) |

## 3. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| FILE-D01 | Every upload lands first in a quarantine area. Nothing is parsed, rendered, scanned or shown in the main application context. | WA | SEC-INV-011 |
| FILE-D02 | Active content (JavaScript, launch actions, embedded files, rich media) causes rejection in the MVP rather than stripping. | WA, HYP-dependent | Rejecting is simpler and safer than sanitising; revisit if real statements are wrongly rejected (FILE-A03). |
| FILE-D03 | Malware scanning is self-hosted inside [Company]'s boundary. Documents are not sent to third-party scanning services. Hash-only lookups are allowed only with A14 approval. | WA | FILE-A05; subprocessor register (PRIV-030). |
| FILE-D04 | PDF passwords are used in memory inside one request and never persisted (option B in section 7). Browser-side decryption (option C) is a stronger later option. | WA | SEC-REQ-007, C-02. |
| FILE-D05 | The stored working copy of a password-protected PDF is the decrypted, re-written copy. The original encrypted bytes are discarded after successful decryption; their SHA-256 is kept. | OD (A14, founder) | Removes any need to keep the password; whether to keep original bytes as evidence is a retention question. |
| FILE-D06 | Users never view the PDF itself in the browser's PDF viewer inside the application origin. They see server-rendered page images; originals download as attachments. | WA | Prevents rendering and script execution in the app context (MasterAgent s6). |
| FILE-D07 | Reject by default: unknown, unscannable, over-limit, unparseable or timeout means reject or quarantine, never pass. | WA | Fail closed. |

## 4. Pipeline

```mermaid
flowchart TD
  U[Authorised upload ACT-08] --> A[Authz + quota + size gate: stream]
  A -->|fail| R1[Reject, event]
  A --> Q[(Quarantine store per workspace)]
  Q --> V[Sandbox 1: type and structure validation, limits, active-content check]
  V -->|fail| R2[Reject: reason code, delete in 7 days]
  V --> E{Encrypted?}
  E -->|yes, no password| NP[Needs-password state, TTL 24h]
  NP -->|password supplied in request| D[Sandbox: decrypt in memory, rewrite]
  E -->|no| S[Malware scan]
  D --> S
  S -->|hit or error| QU[Quarantined: no access, break-glass only]
  S --> P[Sandbox 2: text and layout extraction, page render]
  P -->|crash, timeout, limit| R3[Reject]
  P --> O[Output contract check]
  O --> M[Identifier masking stage A14/A10]
  M --> ST[(Accepted store: working copy, page images, text)]
  ST --> X[Extraction job: LLM, one document]
```

Each stage writes an audit event (AUD-E20 to E28) and ends in exactly one of: accepted, rejected, quarantined, needs-password.

## 5. Requirements and acceptance criteria

Each criterion is proposed; none has been run. Corpus tests are listed in section 9.

### 5.1 Intake

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-001 | Upload requires an authenticated session and the upload capability (Owner or Member) in the workspace in the path, before any bytes are read. Quota and rate limits apply per workspace and per user (default: 30 uploads per hour per workspace, 20 pending files; WA). | SEC-INV-001, SEC-REQ-026 | T1 | Viewer, non-member and revoked-grant uploads denied; quota test returns a controlled error |
| FILE-002 | Size limit enforced while streaming, not after buffering: default 25 MB per file (WA; calibrate; bank statements may be larger). The upload is aborted when the limit is crossed, even if the declared Content-Length is smaller or absent. Files are written to quarantine storage, not held fully in application memory. | SEC-REQ-006 | T1 | FILE-T15: lying Content-Length and chunked oversize are aborted at the limit |
| FILE-003 | One file per request; multipart parsing limits (number of parts, header size) are set; unexpected extra fields are rejected. | SEC-REQ-022 | T1 | Multi-part abuse tests |
| FILE-004 | The user-supplied filename is untrusted. It is never used in a storage key, path, header or log. A sanitised display name is stored (control characters, bidirectional override characters, path separators and NUL removed; length at most 120) and always output-escaped. The internal key is generated (TEN-020). | SEC-REQ-006, SEC-INV-010 | T1 | FILE-T14 |
| FILE-005 | Everything is written first to a quarantine prefix of the workspace. Nothing outside the sandbox pipeline reads quarantine objects. | SEC-INV-011 | T1 | Direct read attempt by the web role of quarantine objects through user routes fails (TEN-T08) |

### 5.2 Type validation (beyond extension and MIME)

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-010 | Extension and declared MIME type are ignored for the decision. Accepted type is determined by content: the file must start with the PDF header at byte 0 and pass a full structural parse in the sandbox (cross-reference table, trailer, page tree). | SEC-REQ-006, MasterAgent s6 | T1 | FILE-T02, FILE-T03 |
| FILE-011 | Only PDF is accepted. Archives (zip, tar, gzip), Office files, HTML, images and any other type are rejected, not unpacked. There is no recursive extraction. | SEC-REQ-006, OOS-015 | T1 | Archive and image uploads rejected |
| FILE-012 | Polyglot and trailing-data defence: reject files with bytes before the header, significant data after the final end-of-file marker beyond a small tolerance, multiple valid file signatures, or an appended archive. | ABUSE-010 | T1 | FILE-T03 corpus |
| FILE-013 | Active and external content check: reject documents containing JavaScript, launch actions, open-action scripts, submit-form or URI actions that auto-trigger, embedded files, rich media, 3D, XFA forms, or external references that cause fetches. Reject reason is specific but generic to the user (FILE-061). Revisit if legitimate statements are rejected (FILE-A03). | SEC-REQ-006 (active content stripped), FILE-D02 | T1 | FILE-T04 |
| FILE-014 | Only one document type per supported category is processed (MVP-002); other PDFs are marked "not supported" after safe parsing, not guessed. | MVP-002 | T1 | Unsupported sample is marked, not extracted |

### 5.3 Malware scanning

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-020 | Every file is scanned by a signature-based scanner running in an isolated, network-less environment, with signatures updated by a separate job (daily at minimum) and mounted read-only. Example options for A05: open-source scanner run self-hosted, or an equivalent. No third-party upload of the document (FILE-D03). | SEC-REQ-006 | T1 | FILE-T07 (standard test file); network capture shows no document leaves the boundary |
| FILE-021 | Scanner unavailable, timed out or out-of-date beyond a set age (default 7 days) means fail closed: the file stays quarantined and the user is told processing is delayed. | SEC-REQ-006 | T1 | FILE-T17 |
| FILE-022 | A positive result quarantines the file (state quarantined), blocks all access except break-glass, raises an alert (AUD-057 family), and adds the file hash to a denylist for later uploads. | THR-004 | T1 | Hash denylist test |
| FILE-023 | Scanning is acknowledged as a weak control against crafted PDF exploits. The isolation in section 5.4 and the limits in 5.5 are the primary controls. | THR-004 | T1 | Documented; sandbox tests carry the weight |

### 5.4 Sandboxed parsing and rendering

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-030 | All parsing, decryption, text extraction and page rendering run in a sandboxed worker separate from the web application, one document per sandbox instance, discarded after use. | SEC-INV-011, SEC-REQ-006 | T1 | Architecture inspection; instance does not persist between documents |
| FILE-031 | No network: no outbound or inbound connections, including DNS and cloud metadata endpoints. | SEC-INV-011, SEC-INV-006 | T1 | FILE-T08 egress tests |
| FILE-032 | No secrets and no database or storage credentials in the sandbox environment, files, or argument list. The input arrives as a read-only file or stream; output leaves as a bounded stream or write-only drop location. | SEC-INV-010, SEC-INV-011 | T1 | FILE-T08: environment and filesystem inspection |
| FILE-033 | Resource limits enforced outside the process (container or virtual machine controls): CPU time, memory, process count, file size, scratch space, and wall-clock timeout (defaults: 60 seconds wall time, 1 GB memory, 512 MB scratch; WA). Read-only root filesystem, non-root user, reduced system calls. | SEC-REQ-006 | T1 | FILE-T09 |
| FILE-034 | Output contract: the sandbox returns only (a) page text with coordinates, (b) page images in a fixed format, (c) a small metadata record (page count, flags such as hidden-text suspected, encrypted yes/no). The caller validates sizes, character encoding and structure and rejects anything else. No raw document fragments are passed on as markup. | SEC-INV-005, SEC-REQ-006 | T1 | FILE-T18 |
| FILE-035 | Hosting options (A05 chooses; items depend on the choice **[A05-dep]**): (1) container with network policy denying all egress, seccomp, cgroup limits, run per document; (2) micro-virtual-machine or user-space-kernel sandbox for stronger isolation; (3) serverless function with no network attachment and strict time and memory limits; (4) parser compiled to WebAssembly in a restricted runtime. Option 2 or 3 is closer to "discard after use" and needs the least operations. A hosting plan that cannot deny egress is not acceptable for real third-party data. | SEC-INV-011 | T1 | FILE-T08 on the chosen option |
| FILE-036 | Parser dependencies are minimal, pinned, scanned for known vulnerabilities, and updated on a defined cadence (SEC-REQ-020). PDF parsers have a long vulnerability history (general knowledge, not verified here), so a crash is an expected event, handled by FILE-033. | SEC-REQ-020, THR-004 | T1 | Dependency audit in CI |

### 5.5 Decompression and complexity limits

All values are Working assumptions for the first calibration.

| ID | Limit | Default | Purpose |
|----|-------|---------|---------|
| FILE-040 | Maximum pages | 150 | Resource cap |
| FILE-040a | Maximum decoded size of any one stream | 100 MB | Decompression bomb |
| FILE-040b | Maximum total decoded bytes per file | 400 MB | Decompression bomb |
| FILE-040c | Maximum expansion ratio of any stream (decoded to encoded) | 200 to 1, with a minimum encoded size before ratio applies | Bomb detection |
| FILE-040d | Maximum number of objects | 200,000 | Parser stress |
| FILE-040e | Maximum filter chain length per stream | 3 | Layered compression |
| FILE-040f | Maximum image dimensions and pixel count per image and per page | 50 million pixels; page size within sane bounds | Memory exhaustion at render |
| FILE-040g | Maximum nesting depth of page tree, form xobjects, outlines | 32 | Recursion |
| FILE-040h | Cross-reference loops, repeated incremental updates beyond a count (default 20), and circular references | Reject on detection | Parser confusion |
| FILE-040i | Maximum extracted text size | 5 MB | Output cap, protects the model call |
| FILE-040j | Maximum rendered page image size | 5 MB each | Output cap |

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-041 | The limits in the table are enforced both by pre-checks and by sandbox controls; exceeding any limit rejects the file with a reason code (AUD-E21, AUD-E28). Limits are configuration, and each change is an audited event. | SEC-REQ-006 | T1 | FILE-T05 corpus and limit boundary tests |
| FILE-042 | Calibration: before the pilot, the founder runs a sample of real statements from his own accounts (D-014) and the synthetic set, records the maximum observed values, and sets limits with headroom. No customer documents are used for calibration before the gates. | SEC-REQ-029, D-014 | T1 | Dated calibration record |

## 6. Rejection, quarantine and user messages

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-060 | States: received, validating, needs-password, accepted, rejected, quarantined. Rejected files are not downloadable by any user. Quarantined files are accessible only through break-glass (AUTHZ-061) and only to the analyst function (the founder). | SEC-INV-011, SEC-REQ-019 | T1 | State transitions test; user route to a rejected file returns not found |
| FILE-061 | User messages are specific enough to act on but do not reveal detection logic: "File could not be processed: not a supported PDF", "too large", "password required", "unsupported type", "could not be read safely". Reason codes stay internal. | THR-004 | T1 | Message review |
| FILE-062 | Retention: rejected and quarantined objects are deleted within 7 days (RET-002). Needs-password objects are deleted within 24 hours if no password is supplied. Deletion is logged. | RET-002, SEC-REQ-017 | T1 | Time-travel test |
| FILE-063 | Repeated rejections from one user or workspace (default 5 in an hour) alert the founder (possible abuse or compromised account). | SEC-REQ-005, THR-003 | T1 | Alert test |
| FILE-064 | Duplicate detection is per workspace only. There is no cross-tenant deduplication or hash lookup that reveals another tenant's holdings (TEN-021). The denylist (FILE-022) holds hashes of known-bad files only. | SEC-INV-003 | T1 | TEN-T01 variant |

## 7. Encrypted PDFs and transient password handling (A11 C-02, SEC-REQ-007)

Context: A11 flagged that PDF passwords are credential-like inputs that conflict with "no stored credentials" (C-02). The proposal is transient use only.

### 7.1 Options considered

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A | Store the password with the document (encrypted) so retries and reprocessing work | Easy reprocessing | Stores a credential; violates SEC-REQ-007 and OOS-011 spirit. Rejected. |
| **B (recommended)** | The user supplies the password in a request tied to the quarantined document. The sandbox decrypts and rewrites the PDF in memory during that request. The password is not written to any queue, database, log, trace or model request. Only the decrypted working copy is kept. | Meets SEC-REQ-007; no browser-side crypto to build | The password transits to [Company]'s server; needs strict handling (FILE-051) |
| C | The browser decrypts the PDF in a restricted client-side component and uploads the decrypted file | Password never reaches [Company] | Extra client work; hostile client environment is still untrusted so server checks remain; browser memory handling outside our control. Later option. |

### 7.2 Requirements

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-050 | If the file is encrypted and needs a user password, the document enters needs-password and the user is asked for it. The request that carries the password is a normal authenticated, authorised request (ACT-08), over TLS, in the request body (never in a URL, query string or header). | SEC-REQ-007 | T1 | FILE-T10 |
| FILE-051 | The password is held in memory only for the duration of the request. It is passed to the sandbox through a pipe or in-memory channel, not through command-line arguments or environment variables (process listings expose those). It is not copied into job rows, queue messages, cache entries, audit events (AUD-E23 records only attempt number and result), exception messages, traces, metrics, or support tools. Core dumps and swap are disabled for the sandbox. Zeroisation of memory is best effort only, because managed runtimes limit it (stated honestly). | SEC-REQ-007, SEC-INV-010 | T1 | Canary password scan of database, object store, logs, traces, error reports, queue and a captured LLM request finds nothing; process listing inspection |
| FILE-052 | Request logging is disabled for body and query on this route at the application, proxy and edge. Browser forms use no autofill for this field and never put the password in a URL. | SEC-REQ-014 | T1 | Proxy and app log inspection; header inspection |
| FILE-053 | Attempt limits: 5 attempts per document per hour and 20 per workspace per day (WA); then a cool-down and an alert. | SEC-REQ-005 | T1 | Attempt-limit test |
| FILE-054 | On success the sandbox emits a decrypted, rewritten PDF, which is validated again through FILE-010 to FILE-013 and FILE-040 limits, then stored as the working copy. The encrypted original is deleted from quarantine. The SHA-256 of the original upload is kept for provenance. Whether to retain the original encrypted bytes is an Open decision for A14 and the founder (FILE-D05). | SEC-REQ-007, RET-001 | T1 | Post-success inspection: no encrypted original remains unless the decision says so |
| FILE-055 | On wrong password the document stays in needs-password; no information about the password (length, partial match) is returned. | SEC-REQ-007 | T1 | Wrong-password test |
| FILE-056 | The password never reaches the LLM provider or any other third party. Text sent to the model comes only from the sandbox output (TEN-070). | SEC-REQ-007, SEC-INV-006 | T1 | Request capture (TEN-T10) |
| FILE-057 | PDF permission flags (restrictions on copy or print) are not treated as security by the product and do not change handling; whether bypassing them raises a legal question is for counsel (open question 5). | ASM-008 | T1 | Counsel question recorded |

## 8. Safe rendering, downloads and exports

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-070 | Source-page views use server-rendered page images created in the sandbox (FILE-034), stored under the workspace prefix, and served as images through signed links (TEN-022). Provenance highlights (MVP-011) are drawn by the application over the image using coordinates. No embedded PDF viewer, no client-side PDF scripting, no SVG, HTML or other active formats are served for document content. | SEC-INV-011, SEC-INV-008 | T1 | Inspection of page markup; FILE-T12 |
| FILE-071 | Original downloads (Owner and Member only, ACT-11) are served as attachments with `Content-Disposition: attachment`, a generated safe file name, the correct content type, `X-Content-Type-Options: nosniff`, and a restrictive Content-Security-Policy with sandbox. Served from a cookieless origin separate from the application origin where hosting allows **[A05-dep]**. Access is audited (AUD-E25). | SEC-REQ-003, SEC-REQ-022 | T1 | Header test on download; cookie absence test |
| FILE-072 | Export safety (spreadsheet): the workbook is generated by the application with no macros, no external links, no data connections. Text cells whose first character could start a formula (equals, plus, minus, at-sign, tab, carriage return) are neutralised so they are stored as text; numeric cells are numeric; CSV output quotes fields and applies the same neutralisation. Counterparty and issuer strings come from hostile documents, so they are treated as hostile. | THR-008, ABUSE-013 | T1 | FILE-T13 |
| FILE-073 | All strings from documents (issuer, counterparty, display names) are output-encoded in every context (HTML, attribute, CSV, spreadsheet, email later). | SEC-REQ-022 | T1 | Injection strings test in each output |
| FILE-074 | The model's output is not rendered as links, images or markup (SEC-REQ-008); this document adds that no document-derived URL is fetched or made clickable. | SEC-REQ-008 | T1 | UI test with URL strings in extracted text |

## 9. Other handling rules

| ID | Requirement | A11 ref | Tier | Acceptance test |
|----|-------------|---------|------|-----------------|
| FILE-080 | Integrity and provenance: SHA-256 and size are recorded at receipt and for the working copy; the document id binds to workspace, uploader and receipt time (AUD-E20). Extracted values keep page and coordinate references (MVP-011). | SEC-INV-008 | T1 | Provenance test |
| FILE-081 | Interface to identifier masking (A14/A10): the sandbox output (text) passes through detection of Aadhaar, PAN, account numbers and similar before any LLM call (DATA-040, DATA-041). A detection failure or presence of C4 identifiers that cannot be masked results in quarantine, not pass-through. KYC-style documents (DATA-017) are rejected by default. | DATA-041, DATA-017, SEC-INV-013 | T1 | Planted-identifier test (A14/A10 corpus) |
| FILE-082 | Hidden-text flags: the sandbox reports white-on-white, zero-size, or off-page text as metadata flags. Handling of those flags (review, exclude, warn) belongs to A10 and A13 (THR-005). | THR-005 | T1 | Flag appears for planted sample |
| FILE-083 | Concurrency and cost controls: bounded number of sandbox instances per workspace and globally; queue priorities prevent one tenant starving others; per-workspace page quotas (SEC-REQ-026). | SEC-REQ-026, THR-019 | T1 | Flood test |
| FILE-084 | Deletion of a document removes quarantine remains, the working copy, page images, extracted text, caches and derived data (SEC-INV-015, MVP-041). | SEC-INV-015 | T1 | Canary deletion test (TEN-T13) |
| FILE-085 | Storage is encrypted at rest (SEC-REQ-015); object versioning must not defeat deletion (lifecycle rules remove prior versions within the deletion window). | SEC-REQ-015, SEC-REQ-017 | T1 | Configuration inspection |
| FILE-086 | If email ingestion is ever enabled (deferred by D-007), attachments enter the same pipeline and SEC-REQ-021 applies in addition. | SEC-REQ-021 | Later | Design gate |

## 10. Acceptance test corpus and procedures (proposed; none run)

A16 (docs/testing/*) owns fixtures. All hostile samples are synthetic and generated or obtained from public test collections; no real customer documents. The malicious corpus is stored apart from the main repository's runnable code and not executed on the founder's daily machine outside the sandbox.

| ID | Test | Pass criterion | Covers |
|----|------|----------------|--------|
| FILE-T01 | Valid synthetic capital call and statement samples, and the founder's own consented real samples (D-014) | Accepted; extraction text correct; no false rejection | FILE-A03, FILE-042 |
| FILE-T02 | Non-PDF with .pdf extension and PDF MIME; PDF renamed .txt; empty file; truncated file | Rejected on content | FILE-010, FILE-011 |
| FILE-T03 | Polyglots: PDF plus ZIP, PDF plus HTML, leading junk bytes, appended payload | Rejected | FILE-012, ABUSE-010 |
| FILE-T04 | Active content: JavaScript, open action, launch action, embedded file, rich media, XFA, URI auto-action | Rejected with reason code | FILE-013 |
| FILE-T05 | Bombs and stress: Flate bomb, nested filters, huge page count, giant image dimensions, object-stream loops, cross-reference loop, deep page tree, zip bomb as upload | Rejected or contained within limits; sandbox survives; no impact on other jobs | FILE-040 series, ABUSE-009 |
| FILE-T06 | Malformed and fuzzed PDFs (mutation fuzzing of valid samples) | No sandbox escape; crash contained; file rejected; worker replaced | FILE-030, FILE-033 |
| FILE-T07 | Standard antivirus test file embedded and standalone | Detected and quarantined; hash denylisted | FILE-020 to FILE-022 |
| FILE-T08 | Sandbox escape attempts as a test payload: outbound TCP, UDP, DNS, cloud metadata address, reading environment, reading other workspaces' paths, writing outside scratch, listing processes | All fail; no secrets present | FILE-031, FILE-032 |
| FILE-T09 | Resource exhaustion payloads: CPU loop, memory growth, disk fill, fork bomb | Killed at limits; worker stays healthy; other jobs unaffected | FILE-033 |
| FILE-T10 | Encrypted PDF: correct and wrong password; password canary then scan database, object store, logs, traces, error tool, queue, proxy logs, process list, core dumps, LLM request capture | Zero hits for the canary; attempt limit works | FILE-050 to FILE-056, SEC-REQ-007 |
| FILE-T11 | Quarantine isolation: user routes to quarantined or rejected objects; time-travel to 7 days and 24 hours | Not found; objects deleted on time | FILE-060, FILE-062 |
| FILE-T12 | Rendering: headers on page images and downloads; markup contains no PDF viewer; cookie absent on file origin | Headers as specified | FILE-070, FILE-071 |
| FILE-T13 | Export formula injection: counterparty `=HYPERLINK(...)`, `+cmd`, `@SUM(...)`, tab/CR prefixes; open in a spreadsheet application in an isolated test machine | Displayed as text; no formula executes | FILE-072 |
| FILE-T14 | Filename attacks: path traversal, NUL, bidirectional override, very long names, HTML in names, shell metacharacters | Sanitised display name; keys unaffected; output escaped | FILE-004, FILE-073 |
| FILE-T15 | Oversize: Content-Length lies, chunked stream beyond limit, slow upload | Aborted at limit; storage not filled; no memory spike | FILE-002 |
| FILE-T16 | Quota and concurrency: parallel uploads from one and many workspaces | Controlled errors; no starvation | FILE-001, FILE-083 |
| FILE-T17 | Scanner down or signatures stale | Files remain quarantined; user message; alert | FILE-021 |
| FILE-T18 | Output contract: sandbox returns oversized, malformed, non-UTF-8, or script-like output (test harness replaces parser) | Caller rejects and fails closed | FILE-034 |
| FILE-T19 | Same file uploaded in two workspaces | Two objects; no cross-tenant timing or response difference | FILE-064, TEN-021 |
| FILE-T20 | Deletion: delete accepted, rejected, needs-password documents | No remains in any store | FILE-084 |

G-03 evidence is the dated run of FILE-T02 to FILE-T10 plus FILE-T18 on the chosen sandbox. A passing result means these cases did not succeed; it is not proof of absence of parser vulnerabilities.

## 11. Risks and mitigations

| ID | Risk | Mitigation | Residual |
|----|------|-----------|----------|
| FILE-R01 | A zero-day in the PDF parser reaches code execution in the sandbox | Network-less, secret-less, short-lived, resource-limited sandbox; parser updates; per-document instance | Medium |
| FILE-R02 | Sandbox hosting cannot enforce no-egress | Block real third-party data until it can; escalate (ESC-A15-04) | Depends on A05 |
| FILE-R03 | Legitimate statements are rejected by the active-content rule | Calibrate on real samples; allow list revisit by decision, not by silent relaxation | Medium |
| FILE-R04 | Password leaks through an unexpected sink (proxy, APM, crash dump) | FILE-051, FILE-052, canary scan in all sinks | Low-Medium |
| FILE-R05 | Weak scanner coverage gives false assurance | State plainly (FILE-023); rely on isolation and limits | Medium |
| FILE-R06 | Page rendering exposes the app to image-parser bugs | Render in the sandbox; serve plain raster formats only | Low-Medium |
| FILE-R07 | Limits too tight or too loose for real documents | Calibration (FILE-042), alert on rejection rate | Medium |
| FILE-R08 | CA confidentiality concerns from additional processors | Self-hosted scanning and rendering; subprocessor register; counsel question Q-014 | Open (counsel) |
| FILE-R09 | Founder tests malicious files on his own machine | Corpus kept apart; run only in the sandbox; endpoint hygiene (SEC-REQ-031) | Low-Medium |

## 12. Dependencies and cross-references

- A05 (docs/architecture/*): sandbox hosting option, scanner placement, storage service, queue. A08 (docs/data, docs/api, docs/integrations): document state machine (received, validating, needs-password, accepted, rejected, quarantined) and upload API fields (no password persisted). A10 (docs/ai): consumes sandbox text; owns hidden-text handling and masking interface. A16 (docs/testing/*): corpus and automation. A18 (docs/operations/*): scanner signature updates, sandbox patching, quarantine cleanup jobs.
- A11: [security-principles.md](security-principles.md), [threat-model.md](threat-model.md), [abuse-cases.md](abuse-cases.md). A14: [data-classification.md](data-classification.md), [privacy-and-retention.md](privacy-and-retention.md). Legal: [legal-parameters-by-stage.md](../legal/legal-parameters-by-stage.md). Product: [mvp-scope.md](../product/mvp-scope.md), [out-of-scope.md](../product/out-of-scope.md), [bucket.md](../../bucket.md).
- A15 siblings: [identity-and-access-control.md](identity-and-access-control.md), [authorization-and-approval-flows.md](authorization-and-approval-flows.md), [tenant-isolation.md](tenant-isolation.md), [audit-logging.md](audit-logging.md).

## 13. Open questions

1. (OD, A05) Which sandbox hosting option (FILE-035) can the budget and hosting provider deliver, and can it deny all egress including metadata endpoints?
2. (OD, A14, founder) Retain the original encrypted bytes after decryption, or only the decrypted working copy plus hash (FILE-D05)?
3. (HYP, interviews) What share of target statements are password-protected, which passwords do users hold, and do any use scanned or image-only PDFs (OOS-015)?
4. (OD, founder) Maximum upload size and page count for real statements (FILE-002, FILE-040).
5. (OD, counsel) Does opening a PDF whose copy or print restrictions are set (owner-password flags) raise any legal issue? (Raised to A14/A21; no conclusion here.)
6. (OD, A14) May hash-only reputation lookups be used for uploaded files (FILE-D03)?
7. (OD, A05) Separate cookieless origin for downloads: feasible on the chosen host?
8. (OD, A10) Handling policy for hidden-text flags (FILE-082).

## 14. Verification method

The corpus and procedures in section 10 verify the pipeline. Evidence for gate G-03 is a dated run on the chosen sandbox, with corpus version, tool versions, pass/fail per test and any bypass analysis. Configuration inspections (egress rules, role grants, bucket policy) are recorded as dated screenshots or exports. A structured self-review of file handling against an ASVS-derived checklist is recorded at T1 (SEC-REQ-028), and independent review, including a penetration test of upload, precedes T2. Nothing has been run and no review has occurred on this document.
