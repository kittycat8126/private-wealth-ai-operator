# M1 application security review (R1)

| Field | Value |
|---|---|
| Status | Draft |
| Owner | R1 |
| Last-updated | 2026-10-13 |

Independent review. R1 did not write this code and did not read the authors' hand-back notes. Every result below was produced by running code on 2026-10-13 unless marked "suspected" or "not tested".

## 1. Scope

In scope: `apps/` (tenancy, audit, documents, extraction, web), `config/`, `tests/`, `manage.py`, and `extraction_core/` only where the web layer calls it (`run_extraction`, `gateway.check_allowed`). Out of scope: `llm_providers/` (R2), documentation wording. Intended properties were taken from `docs/security/security-principles.md` (SEC-INV, SEC-REQ), `tenant-isolation.md`, `authorization-and-approval-flows.md`, `audit-logging.md`, `secure-file-handling.md`, `docs/planning/milestone-1.md`, ADR-003 and ADR-010.

## 2. Method

- Read all application code (about 1,300 lines) end to end, then wrote throwaway pytest files (`tests/_review_tmp_*.py`) on top of the existing `tests/conftest.py` fixtures. All were deleted afterwards. The baseline suite (67 tests) passed before and after.
- Important harness note: the existing `world` fixture runs each test inside one outer transaction, so the transaction-local tenant setting (`set_config(..., true)`) never resets between simulated requests. For leakage, concurrency and session tests R1 used a committing variant (`transactional_db`, `SET ROLE wealthops_app`, ATOMIC_REQUESTS behaving as in production). Existing tests therefore cannot detect a setting that leaks between requests (see residual risks).
- Database checks ran as the real non-owner role `wealthops_app` (not superuser, no BYPASSRLS, member of no role). The dev DB (docker `wealthops-db`, port 5433, synthetic data) was read-only queried for grants and agreed with the test DB.
- PDF variants were hand-built (raw objects, xref streams, object streams, incremental updates) and fed to `check_pdf`; selected ones to the full upload route and the real text-worker subprocess.
- `.env` was never read or printed. The only `.env` interaction was an `os.path.isfile`/`os.access` check from a child process (F3).

## 3. What was tried and the result

Legend: HELD = attack failed; BROKE = control bypassed (see finding); NT = not tested.

### 3.1 Tenant isolation and authorization (focus 1, 2, 3)

| Attempt | Result |
|---|---|
| Full matrix: 8 principals (anon, other-tenant owner, Viewer, Member, Owner, two-workspace user, revoked member, expired delegate) x 4 URL targets (own, own workspace + foreign object ids, foreign workspace + own object ids, foreign) x 10 routes x 7 methods (GET POST PUT PATCH DELETE HEAD OPTIONS), about 2,200 requests | HELD. No 5xx, no 2xx/3xx where denial was required. Other tenant, unknown id, revoked and expired all return the same 404. Other-tenant doc id and random doc id return byte-identical 404 bodies (CSRF token normalised). |
| Foreign object ids in path and POST body: foreign field id under own workspace path for confirm, edit, bulk; bulk mixing own and foreign field ids; `workspace_id`/`workspace` in the upload body | HELD. 404, nothing changed (bulk is atomic: no own field confirmed when a foreign id is present); upload lands in the path workspace. |
| User who is Member of A and Viewer of B: reading B documents (403), reading B document via A path (404), A home shows only A rows, bulk with A+B ids (404, nothing confirmed) | HELD |
| Mass assignment on edit (`review_state`, `workspace_id`, `confirmed_by`, `id`, `field_key`, `flag_codes`) | HELD. Ignored. |
| Revoked membership with a live session: next request 404; un-revoke restores; role downgrade to Viewer effective on next request (403); delegate expiring mid-session effective at next request (404); inactive user with live session redirected to login; inactive user cannot log in; password-hash change invalidates the session | HELD (SEC-INV-012 satisfied for web sessions; no queued jobs exist) |
| Viewer: view documents/fields, confirm, edit, upload, audit | HELD. 403, denial audited. |
| Member reading the audit trail | HELD. 403. |
| Route declaration: every URL pattern has `declared_action` | HELD (login/logout are `public`, workspace list is `list_own_workspaces`) |
| Cross-tenant probing produces an audit row | BROKE. See F10. |

### 3.2 Database and row-level security (focus 4)

| Attempt (as `wealthops_app`) | Result |
|---|---|
| FORCE RLS and exactly one `tenant_isolation` policy (USING + WITH CHECK) on documents, extraction runs, fields, audit | HELD |
| SELECT with no tenant setting on every tenant table | HELD. 0 rows. |
| SELECT with tenant A set, filtering for B rows, plus joins across tenant tables | HELD. 0 rows. |
| INSERT into B while A set; UPDATE moving a row A to B; audit INSERT for B | HELD. RLS violation error. |
| UPDATE of B rows from A context | HELD (0 rows touched) |
| DELETE and TRUNCATE on documents, runs, fields, audit; UPDATE/DELETE/TRUNCATE on audit; UPDATE/DELETE on extraction runs | HELD. permission denied. |
| ALTER TABLE, DROP POLICY, DISABLE RLS, CREATE TABLE in public | HELD. Not owner / no CREATE. |
| Role attributes: not superuser, not BYPASSRLS, no role memberships, no CREATE on schema or database; sequences: none granted (identity columns, so nothing needed) | HELD |
| Views / security-definer functions | None exist (pg_class, pg_proc checked). |
| Composite FKs reject cross-tenant references | HELD (existing tests plus the fixture build; not re-attacked beyond the INSERT checks above) |
| Setting leak between requests on one reused connection: after upload, GET, view raising 500 mid-request, 404 after authorize, cross-tenant denial | HELD. `current_setting` is empty after every request; a raw SELECT with no context then returns 0 rows on documents and audit. |
| Setting leak between threads: two threads, two connections, 15 alternating requests each | HELD. Each saw only its own tenant. |
| Pooling (PgBouncer transaction mode) | NT. Not deployed. Transaction-local `set_config` is the correct primitive. |
| App role can change the setting itself (`set_config('app.workspace_id', B, false)` then read B) | Behaves as designed but means RLS does not protect against SQL injection or code execution as the app role. Residual risk R1. |
| Global tables (membership, workspace, auth_user, session) writable by the app role | BROKE. See F4. |

### 3.3 Audit (focus 5)

| Attempt | Result |
|---|---|
| UPDATE, DELETE, TRUNCATE on audit as app role | HELD |
| Forge an audit row for own workspace via raw SQL | Succeeds (INSERT is granted); only reachable with SQL-level control. Residual risk R1. |
| Force audit write to fail during upload | HELD for the database (document row and audit row both roll back, HTTP 500) but the stored file stays on disk. See F7. |
| Denied actions audited (viewer upload, viewer confirm); upload rejection audited and committed | HELD |
| Audit rows and logs contain document content: canary filename, canary page text and canary edited value scanned in all audit columns and in captured log records | HELD. None found. Policy logger writes ids only. |
| Actions without an audit row | BROKE for reads and authentication, see F10. All state-changing actions in M1 did produce rows. |

### 3.4 Upload and PDF handling (focus 6)

| Attempt | Result |
|---|---|
| Not a PDF, empty, header only, null bytes, leading junk before `%PDF`, truncated | HELD. Rejected `not_pdf`; quarantine empty afterwards. |
| JavaScript: plain `/JS` + `/OpenAction`; hex-escaped (`/Open#41ction`, `/J#61vaScript`, `/J#53`); `/Laun#63h`; `/SubmitForm`; JS in an action `/Next` chain; JS in an object stream reachable from the catalog; hex-escaped OpenAction in an incremental update | HELD. All rejected `active_content`. |
| Embedded file: plain `/EmbeddedFile` | HELD (raw regex). Hex-escaped `/Type`, no `/Type`, or inside an object stream | BROKE. See F1. |
| `javascript:` URI action; unreachable JS in an object stream; hex-escaped JS in a superseded revision | Accepted. See F1 (low-impact variants). |
| Encrypted (empty user password; user+owner password) | HELD. Rejected `password_required`. |
| Page-count lie (`/Count 1` with 3,000 kids; `/Count 100000` with 1 kid); self-referential page tree | HELD. pypdf counts real pages: rejected `too_many_pages` / `not_pdf`; 1-page file accepted as 1. |
| Deeply nested arrays (200k) | HELD (`not_pdf`, 0.1 s). Nested dicts (20k) accepted in 0.6 s, no crash. |
| Decompression bomb in a content stream (1 GiB of zeros, 4.7 MB file) | HELD. pypdf refuses; worker returned empty text in 0.2 s. |
| Decompression bomb in an object stream (600 MB claimed, 2.7 MB file) parsed by `check_pdf` in a fresh process | HELD (rejected, 212 MB peak working set). See F5 for where this runs. |
| Filename attacks via upload: `<script>`, `"><img onerror>`, NUL byte, `../../etc/passwd`, `..\..\evil`, `C:\x\y`, CR/LF + `Set-Cookie`, `{{7*7}}`, `CON`, `nul`, `a:b`, `%2e%2e%2f`, 200 non-ASCII chars | HELD. Storage name is random hex; stored display name is the basename with control characters removed; all output auto-escaped. 14 files, all under `accepted/<workspace>/`. |
| Bidirectional-override characters in the display name | NT. Code strips only C0 controls (`upload.py:20`); terminal output hid the result. Suspected Low (display spoofing). |
| Concurrent uploads: 6 simultaneous uploads of the same filename | HELD. 6 docs, 6 audit rows, 6 files, no quarantine leftovers. |
| Two files in one `file` field | HELD (first used, one doc created per request). |
| Quarantine bypass: accepted file moved only after validation; rejected file unlinked | HELD |
| Another tenant reading files on disk | BROKE at OS level, see F8. Paths are per-workspace but there is no OS-level separation. |
| Malware scan (SEC-REQ-006) | Not implemented. Residual risk R4. |

### 3.5 Interim text-extraction subprocess (focus 7)

| Attempt | Result |
|---|---|
| Environment passed to the child | HELD. Only `SYSTEMROOT`. No `.env` secrets, no DB credentials in the child environment (checked by spying on `subprocess.run` and by printing the child's `os.environ` keys). |
| Memory cap on this OS (Windows job object) | HELD. A child that applies `_cap_memory(512 MiB)` and then allocates 900 MiB gets `MemoryError`. |
| Timeout kill | HELD. `timeout=0.4` raised `TextExtractionFailed("timeout")` after 0.42 s. |
| Zombie processes | HELD (no leftover `text_worker.py` process after the kill; the counting command lists itself, baseline and after were both 1). |
| Network block | BROKE. See F3. |
| Filesystem access of the child | BROKE. See F3. |
| CPU/process-count limits, kill-on-close, per-tenant isolation | Not implemented (only memory). Part of F3. |
| `third_party` data kept away from the interim worker | BROKE. See F2. |

### 3.6 Web layer (focus 8)

| Attempt | Result |
|---|---|
| CSRF: POST without token to upload, confirm-selected, confirm, edit, logout, login (with `enforce_csrf_checks`) | HELD. 403 on all. |
| XSS: `<script>`/`<img onerror>`/`<svg onload>` in filename, extracted value, quote, edited value, due_date edit | HELD. Always escaped; no `|safe`/`mark_safe` in templates. |
| Open redirect via `next`: `//evil.com`, `https://evil.com/`, `/\evil.com`, `javascript:`, `///evil.com`, `http:evil.com`, `\\evil.com` | HELD. All redirect to `/`. |
| Session fixation: attacker-chosen `sessionid` cookie before login | HELD. A new key is issued. |
| Cookie flags | HttpOnly and SameSite=Lax present on session; `Secure` absent on session and CSRF cookies. See F6. |
| Headers: CSP (`default-src 'self'; frame-ancestors 'none'; form-action 'self'`), `X-Frame-Options: DENY`, nosniff, Referrer-Policy same-origin, COOP same-origin, `Cache-Control: no-store` for authenticated pages; present on 404/403 and unknown-URL responses too | HELD. No HSTS (F6). |
| Error pages: 404/403 bodies contain no identifiers; bad UUID in path is 404; invalid Host header 400; `X-Forwarded-Host` ignored | HELD |
| Django admin | Not installed. HELD. |
| DEBUG: defaults to off. `manage.py check --deploy` reports W018 (DEBUG is on) under the current local `.env`, plus W004, W008, W012, W016 | See F6. |
| Password validators and brute force | BROKE. See F7 (no throttling, minimal validators, logins not audited, F10). |
| Clickjacking | HELD (X-Frame-Options and CSP frame-ancestors) |

### 3.7 Optimistic concurrency and bulk confirm (focus 9)

| Attempt | Result |
|---|---|
| Bulk-confirm crafted POST containing amount, bank, flagged due date, not-read field | HELD. Refused, nothing changed. |
| Bulk with one allowed + one high-risk field | HELD. Atomic, nothing confirmed. |
| Duplicate ids in bulk; non-UUID id; empty selection | HELD (idempotent / 404 / message) |
| Confirm a not-read field | HELD. Refused. |
| Stale version replay (v7, v1 after v2) | HELD. Rejected with a message; state unchanged. |
| Garbage versions: empty, `abc`, `-1`, 11-digit, 12-digit, 5,000 digits, `1.5` | HELD. No 500; nothing changed. (`" 1"` and Arabic-Indic `"١"` parse as 1: harmless.) |
| Two simultaneous confirms of the same version (two threads, two users) | HELD. Exactly one wins (field v2), one audit row. |
| Mass assignment | HELD (see 3.1) |
| Edit of a confirmed field; field of a different document; field via a non-existent document id | BROKE / deviates. See F8 (edit of confirmed field becomes "edited", weak validation) and F9 (field not bound to URL document). |

### 3.8 Bypass of policy module or TenantScope (focus 10)

Read of every import of models: `Membership`/`Workspace` are queried only in `policy.py` (plus the management commands). `Document`, `ExtractedField`, `AuditEvent` are queried only through functions that take a `TenantScope`, always filter by `scope.workspace_id` and are backed by RLS. `TenantScope` cannot be constructed outside `policy.py` (`__post_init__` mint check; not attacked beyond reading). Result: HELD. One partial exception: `extraction/service.py:_calls_today` and `_prior_confirmed` rely on RLS/the scope filter only for tenant bounds (fine) and `Document.objects.filter(...).update` in `_fail` filters by workspace (fine).

## 4. Findings

Counts: Critical 0, High 0, Medium 7 (F1, F2, F3, F4, F5, F7, F8), Low 6 (F6, F9, F10, F11, F12, F13). No finding allows one tenant to read or change another tenant's data through the web layer.

### F1 (Medium) PDF active/embedded-content filter bypassed by hex-escaped names, missing keys and object streams

- Where: `apps/documents/pdf_checks.py:20-23` (`_RAW_ACTIVE`, `_ACTIVE_KEYS`) and `:43-64` (`_has_active_content` matches dictionary keys only, from `/Root` only).
- Reproduction (hand-built file, uses `check_pdf`):
  ```python
  # page /Annots [5 0 R]; 5 = FileAttachment annot, /FS 6 0 R; 6 = Filespec with /EF << /F 7 0 R >>
  # 7 = "<< /Type /Embedded#46ile /Length 4 >> stream MZ.. endstream"
  check_pdf(path)   # -> PdfInfo(page_count=1): ACCEPTED
  ```
  Three accepted variants: (a) `/Type /Embedded#46ile` (raw regex defeated by the escape; traversal checks keys, not the `/Type` value); (b) the `/EF` stream with no `/Type` at all; (c) the whole attachment in an object stream (raw regex cannot see compressed objects). `/EF` is not in `_ACTIVE_KEYS`; only `/EmbeddedFile(s)` are, as keys. Also accepted: a `/URI javascript:` link action, JS that is unreachable from `/Root` (object stream orphan), and hex-escaped JS left in a superseded incremental revision. Detected correctly: all hex-escaped JS/OpenAction/Launch variants and JS inside a reachable object stream.
- Impact: an attacker with Member rights stores a PDF carrying an executable attachment that the control claims to reject (M1-AC-10, SEC-REQ-006). Today nothing opens, serves or renders the file, so impact is limited to a bypassed control and hostile content kept in the store; it becomes real when download/preview (ADR-011) arrives.
- Fix: add `/EF`, `/FS` with `/EF`, `/Filespec` and `/FileAttachment` subtype to the key and value checks; compare name values as well as keys (`/Type`, `/Subtype`, `/S`); scan every object in the xref (all revisions) rather than only objects reachable from `/Root`; treat any file with more than one revision, object streams carrying unknown types, or `/URI` with a non-http(s) scheme as rejected until a content-disarm step exists.

### F2 (Medium) `third_party` workspaces are processed by the interim worker the code says must not handle them

- Where: `apps/documents/text_worker.py:4-6` ("must NOT be used for third_party data") vs `apps/extraction/service.py:110-111` (`extract_pages` called for every data class; no check) and `apps/web/views.py:69`.
- Reproduction: create a `third_party` workspace with an Owner, POST a PDF to `/w/<id>/upload/` with `extract_pages` spied: the call is made, document status `extracted`.
- Impact: the single-process, non-network-isolated parser (F3) is applied to the most sensitive data class. The AI gateway still refuses `third_party` (held), so the LLM path is safe; this is only the parser.
- Fix: in `run_extraction_for_document`, refuse (`extraction_refused`, reason `sandbox_not_available`) when `scope.data_class == "third_party"` until ADR-006's sandbox exists; add a test.

### F3 (Medium, acknowledged interim) Text worker is not a security boundary

- Where: `apps/documents/text_worker.py:53-58` (in-process monkeypatch of `socket`), `apps/documents/text_extract.py:21-27` (`cwd=settings.BASE_DIR`, no filesystem restriction, memory limit only).
- Reproduction (child started with the same flags, env and cwd as production):
  ```python
  socket.socket = refuse                       # what _block_network does
  import _socket; s = _socket.socket(); s.connect(("127.0.0.1", 5433))   # SUCCEEDS (Postgres port)
  os.path.isfile(".env") and os.access(".env", os.R_OK)                   # True (content not read)
  ```
- Impact: if a pypdf parsing bug gives code execution inside the worker, the attacker can reach the database port, read `.env` (DB passwords, API key) and every tenant's files. Environment inheritance itself is clean (held).
- Fix: before the pilot, run the worker in a container/microVM with no network, read-only filesystem, one document mounted; short term, set `cwd` to an empty temp dir, pass the PDF over stdin so no path is needed, add `JOB_OBJECT_LIMIT_ACTIVE_PROCESS` = 1 and `KILL_ON_JOB_CLOSE`, and run it as a separate low-privilege OS user.

### F4 (Medium) The application database role can rewrite authorization data and identities

- Where: `apps/tenancy/migrations/0002_grants.py:10-11` and `apps/web/migrations/0001_django_table_grants.py:15-23` via `apps/tenancy/rls.py:39-44` (default `SELECT, INSERT, UPDATE, DELETE`).
- Reproduction (as `wealthops_app`, no tenant setting): `INSERT INTO tenancy_membership(user_id, workspace_id, role, is_delegate, created_at) VALUES (<viewer>, <workspace B>, 'owner', false, now())` succeeds; so do `UPDATE tenancy_membership SET role='owner'`, `UPDATE auth_user SET is_superuser=true`, `SELECT password FROM auth_user` (all users' hashes), `DELETE FROM django_session`, and `DELETE`/`UPDATE` on `tenancy_workspace`. Also `SELECT` on all memberships and workspaces across tenants.
- Impact: any SQL injection or code execution as the app role defeats tenant isolation completely, which is the very case RLS is supposed to bound (ADR-003). The web code never needs to write memberships or workspaces (only `policy.py` reads them; management commands run as owner).
- Fix: grant `SELECT` only on `tenancy_membership` and `tenancy_workspace`; on `auth_user` grant `SELECT` plus `UPDATE (last_login, password)` column privileges only; remove `INSERT/DELETE` on auth tables unless a signup flow exists; keep session read/write but not mass access. Run provisioning commands as the owner role (they already can).

### F5 (Medium) PDF parsing for validation runs inside the web process, with no sandbox or timeout

- Where: `apps/documents/pdf_checks.py:67-92` called from `apps/documents/upload.py:57`; SEC-INV-011 requires hostile files to be parsed only in the sandboxed worker, never in the main application context.
- Reproduction: `check_pdf` imports and runs `pypdf.PdfReader` and walks up to 200,000 objects in the request thread holding the DB connection and credentials. Hostile inputs tried stayed bounded (nested dicts 0.6 s; decompression bomb peak 212 MB), so no resource exhaustion was reproduced; pypdf's own limits did the work.
- Impact: any pypdf parsing vulnerability executes in the web process with DB credentials, not in the (already weak) worker. Also a long-running validation blocks a request thread.
- Fix: move validation into the same worker (or its successor sandbox) and return only `{page_count, flags}`; enforce a wall-clock timeout on it.

### F6 (Medium for any non-local deployment, Low today) Transport and deployment hardening absent

- Where: `config/settings.py:26-27,110-114`. No `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`, `SECURE_SSL_REDIRECT`; `DEBUG` is driven by an env variable; no production settings profile.
- Reproduction: `./.venv/Scripts/python manage.py check --deploy` prints security.W004, W008, W012, W016 and W018 (DEBUG on in the current local environment); login response cookies show `secure: ''` for both `sessionid` and `csrftoken`.
- Impact: session theft on plain HTTP; with DEBUG on, Django's debug pages disclose settings and queries. Acceptable for localhost-only M1; a gate for the first hosted use.
- Fix: a `settings_prod.py` that sets all four flags, forces `DEBUG = False` (ignore the env), and fails startup if `ALLOWED_HOSTS` contains localhost.

### F7 (Medium) Authentication is not rate-limited and password validation is minimal (two related defects)

- Where: `config/settings.py:98-100` (only `MinimumLengthValidator`, 8 characters); `apps/web/urls.py:10` (stock `LoginView`, no throttle, no lockout, failures not audited).
- Reproduction: 30 consecutive wrong-password POSTs to `/login/` all return 200 and the 31st correct attempt returns 302 (success). `validate_password` accepts `password`, `12345678`, `aaaaaaaa` and a password equal to the username plus digits.
- Impact: online password guessing against accounts that guard financial data; no detection (no audit rows for any login event, see F10).
- Fix: add `CommonPasswordValidator`, `NumericPasswordValidator`, `UserAttributeSimilarityValidator`; add per-account and per-IP throttling (for example django-axes or a small counter table) and write `auth.login_failed` audit events; MFA is already planned (ADR-005).

### F8 (Medium) High-risk fields accept unvalidated edits, and an edit counts as a confirmation

- Where: `apps/extraction/service.py:24` (`_PAISE = r"^\d{1,15}$"` uses Unicode `\d`), `:228-232` (only `amount` keys validated), `:84-92` (`_prior_confirmed` treats `EDITED` as confirmed), `:221-232` (`edit_field` sets `EDITED` even when the field was `CONFIRMED`).
- Reproduction (Member session, via the edit route): `amount_due` value `١٢٣٤` (Arabic-Indic digits) is stored; `due_date` accepts `not a date`, `2026-13-45` and `<script>alert(1)</script>`; `beneficiary_account_last4` accepts a 22-digit string (a full account number is stored in a field described as last-4); editing an already `confirmed` amount yields state `edited` and bumps the version with no re-confirmation step.
- Impact: due dates, amounts and bank details are exactly the fields AUTHZ-054 and A10 protect. Garbage or non-ASCII values become the "prior confirmed" baseline used for change detection (M1-AC-07), and a full account number can be stored in a column the data classification treats as masked. The edit is performed by an authorised human, so this is an integrity/validation gap, not a bypass of authorization; but AUTHZ-054 requires an edited confirmed value to return to Unconfirmed.
- Fix: validate per field type server-side (`re.ASCII` or `str.isascii()` plus `isdecimal` for money, `datetime.date.fromisoformat` for dates, `^\d{4}$` for last4, IFSC regex); do not count `EDITED` as confirmed in `_prior_confirmed` unless a separate confirm follows, or document that an edit is a confirmation and record old/new hashes in the audit row (AUTHZ-054 asks for old and new).

### F9 (Low) Fields are not bound to the document in the URL; stale-version protection absent for bulk confirm (latent)

- Where: `apps/web/views.py:105-115` and `apps/extraction/service.py:174-178` (`_get` filters by workspace only), `:217-218` (`confirm_many` commits with `f.version`, the version just read, not the version the user saw).
- Reproduction: POST `/w/A/documents/<doc1>/fields/<field of doc2>/confirm/` with the field's version: 302 and the doc2 field becomes `confirmed`. The same succeeds with a random, non-existent document id in the path.
- Impact: same-tenant only; the field's audit row carries its own id, so traceability is intact; the page the user was looking at is not what was confirmed. The bulk version issue is latent today (the form sends no versions and edits move fields out of `unverified`), but becomes live as soon as re-extraction or reopen exists (AUTHZ-050 wants confirmation against a specific version).
- Fix: `_get(scope, field_id, document_id)` filters on both; require `version` per selected field in bulk and use it in the conditional update.

### F10 (Low) Audit coverage gaps against SEC-REQ-012

- Where: `apps/web/views.py` (no `audit.record` in `document_detail`, `audit_trail`, `workspace_*`), `apps/web/urls.py:10-11` (login/logout un-audited), `apps/tenancy/policy.py:97-99` (NotFound only logs a line).
- Reproduction: one scripted session (upload, view document, edit, failed login, owner opens audit page, logout) produced only `document.upload`, `extraction.run`, `field.edit`.
- Impact: no record of who viewed a document (AUD-060), of logins or failed logins, or of cross-tenant guessing (enumeration burst detection AUD-051 impossible). M1 scope text only demands state-changing events (M1-AC-09), so this is Low for M1 and a gate for the pilot.
- Fix: add `document.view`, `audit.view`, `auth.login`, `auth.login_failed`, `auth.logout` events (Django signals `user_logged_in`, `user_login_failed`, `user_logged_out`); for NotFound, write a workspace-less security log line or a nullable-workspace audit table.

### F11 (Low) Failure after file acceptance leaves an orphan file and no trace

- Where: `apps/documents/upload.py:63-66` (file moved to `accepted/` before the DB commit), `apps/web/views.py:69` (extraction runs in the same transaction), `apps/extraction/service.py:118-121` (unexpected exceptions re-raised).
- Reproduction: make `_default_runner` raise `RuntimeError` (or make `audit.record` raise): the request returns 500, 0 documents, 0 audit rows, and the PDF remains at `accepted/<workspace>/<random>.pdf`. Repeating consumes disk with files nothing references or can delete (SEC-INV-015).
- Impact: untracked data at rest without audit, retention or deletion handling; limited trigger (needs a provider/audit fault).
- Fix: register the file move with `transaction.on_commit`-style cleanup (write to quarantine, move on commit; on rollback delete), or a janitor that reconciles `accepted/` against `documents_document`.

### F12 (Low) No OS-level separation between tenants' files, or of the consent register

- Where: `config/settings.py:117-119`, `apps/documents/upload.py:24-25`.
- Reproduction: `icacls data` shows `NT AUTHORITY\Authenticated Users:(I)(M)` inherited on the data folder that holds `accepted/<workspace>/` files and `data/consent_register.txt`; any local account can read or modify all tenants' documents and create the file that opens the real-provider gate (`service.py:74`).
- Impact: local-only today. In hosting, every tenant's files are one OS identity away from each other (ADR-004 object storage with per-tenant prefixes and IAM is the planned answer).
- Fix: store under a directory ACL'd to the service account only; use object storage per ADR-004 for the pilot; make the consent register tamper-evident (hash recorded in the audit trail).

### F13 (Low, suspected) Synchronous extraction in the upload request enables slow-request abuse

- Where: `apps/web/views.py:69`, `apps/extraction/service.py:111`, `config/settings.py:122` (30 s per worker, no per-user or per-tenant concurrency or rate limit). Not load-tested; suspected from reading and from the 0.4 s timeout test.
- Impact: a Member can hold request threads and DB connections (one open transaction each) for up to 30 s per upload; also the daily LLM cap counts per workspace under RLS (`service.py:66-69`, acknowledged in a comment), so a global spend bound relies on the provider console.
- Fix: queue extraction (ADR-006), add per-user upload throttling.

## 5. Properties that held under attack

1. Server-side tenant derivation: no path, query or body value selects the tenant; cross-tenant ids in every position gave the same 404 as unknown ids.
2. Deny by default: every route declares an action; Viewer, revoked, expired-delegate, inactive and anonymous principals were refused on every method, including HEAD/OPTIONS/PUT/PATCH/DELETE (no 500s).
3. Immediate revocation and role change (next request), session invalidation on password change.
4. FORCE RLS plus policies on all four tenant tables; zero rows with no setting; no cross-tenant read or write for SELECT, INSERT, UPDATE, DELETE, including joins; audit has no UPDATE, DELETE or TRUNCATE; app role is not owner, superuser or BYPASSRLS; no views or functions to abuse.
5. Request-scoped tenant setting never leaked across requests (success, 404, 500, cross-tenant denial) or across threads.
6. Audit rows and logs carried no document content (canary scan), and denied and rejected actions were audited.
7. One-at-a-time confirmation of high-risk fields: bulk refusal, atomic bulk, optimistic version conflicts, garbage versions, simultaneous confirms (exactly one winner), mass assignment.
8. CSRF on every state-changing route including login/logout, output escaping everywhere (XSS), open-redirect-safe login, session-fixation-safe login, security headers on all responses, Host validation.
9. Upload: content-based type check, random storage names, filename never in a path, JS/Launch/OpenAction detection including hex-escaped and object-stream forms, encrypted files rejected, page-count lies and structural abuse rejected, concurrent uploads safe, quarantine cleaned.
10. Worker: clean environment (no secrets), enforced memory cap on Windows, timeout kill without leftovers, decompression bombs bounded.
11. Gateway refuses `third_party` data to any provider (code read; the parser issue is F2).

## 6. Residual risks

- R1: RLS is a guard against missing `WHERE` clauses, not against SQL injection or code execution as the app role (the role may set `app.workspace_id` itself, insert audit rows and, per F4, edit memberships). Needs F4 plus parameterised-only data access review in later milestones.
- R2: Existing tests use one outer transaction (`db` fixture), so they cannot detect a tenant setting that persists past a request. A committing-connection test should be added permanently.
- R3: Interim parser (F2, F3, F5) is the weakest component; real PDFs in `own_family` workspaces already pass through it.
- R4: No malware scanning (SEC-REQ-006), no content-disarm step; attachment filter bypass (F1).
- R5: Single OS identity, single process (F12); no pooling, multi-process or HTTPS behaviour tested.
- R6: Not tested: PgBouncer/transaction pooling; real HTTPS behaviour of cookies; browser enforcement of CSP; the real Anthropic provider path (R2's scope); Windows job-object CPU, handle or child-process limits (not implemented); load and denial-of-service behaviour (F13 suspected only); timing side channels in login or 404/403 responses; bidirectional-override characters in filenames; migrations run as owner against a fresh database other than the test DB (dev DB grants were read and matched).
- R7: Django `SECRET_KEY` and DB passwords live in a local `.env`; R1 did not read it (by instruction), so its permissions and contents are unreviewed.
- R8: Housekeeping: `git status` before this review already showed `docs/business/outreach-stage0.md` as untracked; it is not R1's.

## 7. Cleanup

All `tests/_review_tmp_*.py` files and their `.pyc` were deleted. The baseline suite was re-run afterwards (67 passed). `git status` shows `docs/engineering/agent-reviews/` (this file and R2's review) plus two changes that are not R1's: untracked `docs/business/outreach-stage0.md` (present before R1 started) and a modified `extraction_core/masking.py` (appeared during the review from another actor; R1 edited no source file).
