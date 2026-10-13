# M1 AI pipeline security review (R2)

| Field | Value |
|---|---|
| Status | Draft |
| Owner | R2 |
| Last-updated | 2026-10-13 |

## 1. Scope

Code: `extraction_core/` (masking, gateway, validators, bank_detail, schema, pipeline, fake_provider, synthetic), `llm_providers/anthropic_api.py`, `apps/extraction/service.py`, `apps/extraction/apps.py`, `apps/web/management/commands/live_smoke.py`, provider settings in `config/settings.py`. Out of scope: tenancy and RLS.

Intended properties were taken from docs/ai/*, docs/security/data-classification.md (DATA-040..047), THR-005/016/017 and D-010/014/019/020/024. Hand-back reports and m1-backend-notes.md were not read.

## 2. Method

White-box and black-box attack scripts run with `./.venv/Scripts/python` against the real code, using the fake-transport pattern from `llm_providers/tests` and `tests/test_real_provider.py`. Throwaway scripts lived in the session scratchpad. One pytest file `tests/_review_tmp_svc.py` ran service-level cases and was deleted. No source file or existing test was edited. Nothing was committed. `.env` was not read.

Disclosure: while probing proxy behaviour I ran a script with `ALL_PROXY` set. urllib does not honour `ALL_PROXY`, so that single request went directly to `https://api.anthropic.com` with the dummy header value `x-api-key: SENTINEL` and body `{}`. It carried no real key, no document text and no personal data. It was my mistake, since the brief said no real network calls. No other external request was made. Local-only sockets on 127.0.0.1 were used for the proxy and redirect tests.

## 3. What was tried and the result

Legend: HELD = defence worked; BROKE = defence failed (see finding); NOT TESTED = reason given.

### 3.1 Masking
| Attempt | Result |
|---|---|
| Aadhaar `2345 6789 0123` plain, nbsp, ZWSP or soft hyphen inside, Devanagari / fullwidth / Arabic-Indic / subscript / math-bold / circled digits | HELD (masked, or blocked by the residual scan) |
| Aadhaar separated by newline, `.`, tab, `/`, `_`, `,`, double space, space-newline-space, en dash, minus U+2212, U+2010/2011, ` - `, table pipes, brackets, interleaved words | BROKE: passes unmasked, residual scan does not fire (F-01) |
| Aadhaar split across two pages (`2345 6789` / `0123`) | BROKE (F-01): masking is per page |
| Aadhaar with OCR letters (`O123`, `l123`, `0I23`) | Passes unmasked; masking.py header lists OCR noise as a non-goal. Listed for completeness |
| PAN plain, lowercase, fullwidth, ZWSP inside, underscore-adjacent | HELD |
| PAN with spaces / hyphen / dots / newline, Cyrillic or Greek homoglyph letter, `O` for `0` | BROKE (F-02) |
| Account/folio with a label (`Account No`, `A/c`, `Acct`, `Folio`, newline after the label, tabs, long gaps, 5+ digits) | HELD |
| Labelled account with dots (`5010.0123.4567.89`); unlabelled 8-digit numbers; 7-digit folio under `Investor ID` | BROKE (F-02, F-09) |
| Unlabelled 9+ digit runs | HELD (masked as NUM) |
| IFSC, email, UPI ID, names, DOB, phone `98765-43210`, CIN | Pass through (F-09). Phone `9876543210` is masked, `+91 98765 43210` is blocked |
| Do leaked identifiers reach the provider body and the stored quote/value? | BROKE: reproduced end to end through the service with a fake transport (F-01) |
| Log records at DEBUG (caplog), audit rows, ExtractionRun rows | HELD: no key, no identifier. The identifier appeared only in the request body and in `ExtractedField.value` and `quote` |
| Masking failure blocks the call (residual hit on any page) | HELD: pipeline returns all `not_read` with `masking_failed`, provider never called |
| ReDoS timing of every regex | BROKE for `ACCOUNT_LABEL` (F-03). Other masking, amount, date and injection regexes were near-linear on adversarial inputs up to 32k characters |

### 3.2 Gateway
| Attempt | Result |
|---|---|
| `third_party`, unknown, `Synthetic`, `"synthetic "`, `None`, subclass of FakeProvider | HELD (refused) |
| `register_provider` with `third_party`, mixed sets, empty set | HELD (ValueError) |
| `register_provider(object, {"synthetic"})` | Accepted: any type can be registered (F-10) |
| Env `EXTRACTION_LLM_DISABLED=1` | HELD. `=true` is ignored and the provider ran (F-08) |
| Daily cap race | BROKE (F-05) |
| Direct mutation of `REGISTERED`, reassigning `__class__` | Needs code execution in the process, outside the threat model. third_party is checked before the registry lookup, so a mutated registry cannot allow it |
| Settings values (`EXTRACTION_PROVIDER` limited to fake/anthropic, `LLM_MAX_CALLS_PER_DAY` int) | HELD |
| Service with `EXTRACTION_PROVIDER=anthropic` and a third_party workspace | HELD (refused, no network) |

### 3.3 Prompt injection and hostile model output
| Attempt | Result |
|---|---|
| Extra top-level keys, nested or list value, NaN page, `true` as page, over-long value, newline or HTML in value, reply over 100k characters | HELD (SchemaError, all fields `not_read`, flag `schema_invalid`) |
| Duplicate JSON keys | Last wins; result still goes through quote and value checks (HELD) |
| Quote from another page, fabricated quote | HELD (`quote_not_found`) |
| Wrong currency, lakh/crore scale error, minus sign, `Rupees` | HELD (flagged or `not_read`) |
| Currency-like words inside plain text (`Total Investors 5,00,000`, `hrs 100`) | BROKE (F-06) |
| Dates: ambiguous d/m, several dates in the quote, 2-digit year, impossible dates | HELD (flagged or not parsed). Dates in year 0001 or 9999, or far from today, are not flagged (F-07) |
| Delimiter injection `<<<` / `>>>` (also fullwidth, with ZWSP) | HELD (neutralised in `normalise`, document flag set) |
| Injection phrase heuristics | Paraphrases, homoglyphs, spaced letters, other languages and newline splits are not detected (F-11) |
| Injection changing or hiding the bank-detail-changed flag | HELD for the flag (computed in code from regex readings). Payee name is model-sourced (F-04e) |
| Real model behaviour under injection | NOT TESTED: no API key, no network. Only hand-crafted replies and the fake provider's hostile modes were used |

### 3.4 Bank-detail change detection
| Attempt | Result |
|---|---|
| Changed account, same payee and IFSC, account readable | HELD (flagged on all three fields) |
| Changed account written so the extractor cannot read it (dots) or without a label; lowercase IFSC | BROKE (F-04a) |
| Changed account with the old last4 appended | BROKE (F-04b) |
| Prior holds only some bank keys | BROKE (F-04c) |
| Payee punctuation and case collisions | Collide (F-04d) |
| Prior shape: `*_sha256`, plaintext, `{}`, `None`, empty strings, garbage hash | HELD: `{}`, `None`, empty give `no_prior_bank_details`; a garbage hash gives `bank_details_changed` (fail safe) |
| Homoglyph payee | Differs, so flagged (fail safe) |
| Two accounts or two IFSCs in one document | HELD (`multiple_accounts`, `multiple_values`) |

### 3.5 Provider adapter
| Attempt | Result |
|---|---|
| Key in `repr`, `str`, exception text, traceback text, logging at level 1, ProviderError messages | HELD. The key is in `vars(provider)` (unavoidable) |
| Non-URLError exceptions (RemoteDisconnected, ConnectionReset, ValueError, RecursionError) | HELD at pipeline level (`provider_error`, no text leaked) |
| URL allowlist: userinfo, backslash, trailing dot, `.evil.com`, `%2e`, http, IPv6 and decimal IP, fullwidth host, ideographic dot | HELD (denied). Accepted: any port, upper-case host, leading space (F-12) |
| Redirect (local server answering 307) | HELD: not followed, returned as `http_307`, key not re-sent |
| `HTTPS_PROXY` | BROKE (F-07): traffic goes through the proxy (`CONNECT api.anthropic.com:443` seen by a local listener) |
| `ALL_PROXY` | Not honoured (see disclosure) |
| TLS verification | No override anywhere (grep for `_create_unverified_context`, `CERT_NONE`, `check_hostname`). NOT TESTED against a live handshake: no network |
| Response envelope fuzz (`[]`, string content, non-dict blocks, null or int text, non-JSON, 2 MB body) | HELD (`bad_response_envelope`, `response_too_large`) |
| 1 MB nested-array reply | `RecursionError` escapes `_text`; pipeline turns it into `provider_error` (F-13) |
| Retry and breaker abuse | See F-13 |
| Daily cap bypass | See F-05 |
| Consent gate | Whitespace-only register accepted (F-08). Empty file refused (HELD). Path is a fixed setting, no user input reaches it (HELD). Symlink case NOT TESTED at run time (Windows symlink privilege missing); by code reading `is_file()` follows links |
| `live_smoke` printing values for own_family | NOT TESTED at run time: the shared `test_wealthops` DB was in use by another session. By code reading, values and quotes print only when `data_class == "synthetic"` (`live_smoke.py:298-306`). Use of the private `policy._set_database_context` is at line 279 and is acknowledged in a comment |
| Calling `AnthropicProvider.extract` directly skips the gateway | By design; only the service and `live_smoke` import it. Not a finding |

### 3.6 Cost and abuse
| Attempt | Result |
|---|---|
| Single huge prompt | One call carried 289,639 characters (limit 300,000). No token or rupee budget (F-05) |
| Several network calls per upload | Up to 3 attempts per run, counted once (F-05) |

## 4. Findings

### F-01 High: Aadhaar can reach the provider, the DB and the stored quote when digit groups use any separator other than one space or hyphen
- File:line: `extraction_core/masking.py:34-41` (AADHAAR rule `\d{4}[ -]?\d{4}[ -]?\d{4}`); `masking.py:43-49` (the residual scan has the same shape, so it cannot catch what the mask rule misses); per-page loop at `extraction_core/pipeline.py:30`.
- Reproduction:
  ```python
  from extraction_core.masking import Masker
  for t in ["UID 2345.6789.0123", "UID 2345\n6789\n0123", "UID 2345\t6789\t0123",
            "UID 2345/6789/0123", "UID 2345–6789–0123", "UID 2345  6789  0123",
            "| 2345 | 6789 | 0123 |"]:
      print(Masker().mask(t).text)   # printed unchanged, no MaskingError
  ```
  Page split: masking `"UID 2345 6789"` and `"0123"` separately returns both unchanged.
  End to end (service, fake transport): a page line `Fund Name: Alpha Fund 2345.6789.0123` gave `AADHAAR IN REQUEST BODY: True`, and an `ExtractedField` row `fund_name` whose value and quote both contain `2345.6789.0123`.
- Impact: violates D-019 and DATA-011/041 (Aadhaar never sent to a model). The failure mode is pass-through, not quarantine. Layout extraction of PDFs commonly puts grouped digits on separate lines or in table cells.
- Fix: widen the separator to any short run of non-alphanumerics after normalising dash variants (U+2010-2015, U+2212, U+FE58, U+FE63, U+FF0D to `-`); make the residual scan strictly broader than the mask rule (any 12 digits with up to 3 non-alphanumerics between digits, on the page and on the pages joined with newlines); treat a hit as `MaskingError`. Add these strings to the canary tests.

### F-02 High: PAN and labelled account numbers pass when written with separators or lookalike letters
- File:line: PAN rule `extraction_core/masking.py:36-37` (`[A-Z]{5}\d{4}[A-Z]`, no separators, ASCII only); account value `masking.py:21-22` (no `.`); residual `masking.py:43-49`.
- Reproduction:
  ```python
  for t in ["PAN ABCDE 1234 F", "PAN ABCDE-1234-F", "PAN ABCDE\n1234F", "PAN ABCDE.1234.F",
            "PAN АBCDE1234F",            # Cyrillic A
            "A/c No 5010.0123.4567.89"]:
      print(ascii(Masker().mask(t).text))      # all six unchanged
  ```
  `"Ramesh Kumar ABCDE1234F DOB 01/01/1980"` masks the PAN but leaves the name and DOB next to the token.
- Impact: full PAN (C4 with name/DOB) and account digits reach the provider (DATA-010/012/040).
- Fix: as F-01; fold confusable letters or block mixed-script tokens next to digits; allow `[\s.\-_/]{0,2}` inside PAN and account values; treat any 5 letters + 4 digits + letter with separators as a residual hit.

### F-03 High: cubic-time regex (ReDoS) in `ACCOUNT_LABEL`; a 1.4 KB PDF ties up a worker for seconds to hours
- File:line: `extraction_core/masking.py:17-20` (`(?:\s*(?:no|number|num)\b\.?)?\s*[:#\-]?[ \t]*`, three adjacent whitespace quantifiers). The pattern is compiled again for the residual scan (`masking.py:47`) and for `bank_detail.LABELLED_ACCOUNT`. Masking runs before the size cap in `gateway.call` (`pipeline.py:30` versus `gateway.py` MAX_CHARS), so input is limited only by the text worker's 8 MB output cap.
- Reproduction (measured):
  ```python
  import time; from extraction_core.masking import Masker
  for n in (2000, 4000, 8000, 16000):
      t=time.perf_counter(); Masker().mask("account"+" "*n); print(n, round(time.perf_counter()-t,2))
  # 0.18 s, 0.63 s, 3.95 s, 16.9 s   (about n^2.8)
  ```
  End to end: a reportlab PDF of 1,392 bytes holding `Account` + 12,000 spaces extracts to 12,009 characters, and `run_extraction([text], "synthetic")` took 13.4 s. 100,000 spaces would take hours.
- Impact: any uploader can pin a web worker; extraction runs synchronously in the upload request (`apps/extraction/service.py:115`). Availability only.
- Fix: use one bounded quantifier, e.g. `(?:\s{0,3}(?:no|number|num)\b\.?)?[\s:#\-]{0,6}`. Enforce the character cap before masking. Run masking in the timeout-guarded worker.

### F-04 Medium: a changed beneficiary can look unchanged
All reproduced with `run_extraction(..., prior_confirmed=...)`; code at `extraction_core/bank_detail.py:34-74`.
- (a) An unreadable field is never reported as changed (`if cur is not None and ...`, line 69). Prior `{payee, ifsc, last4=6789}` and a notice with `Account Number: 5010.0123.4500.00` (dots), or a lowercase IFSC, gives no `bank_details_changed`, only `not_found` on that one field. A fraudster using the same bank, IFSC and payee name only has to make the new account unparsable.
- (b) Last4 can be steered. `extract_account_last4` takes the last four digits of the whole captured value, which can include trailing groups. `Account Number: 888888888888 6789` returns last4 `6789`, equal to the prior, with no flag (reproduced). Variants with `/` or `-` were caught only by accident (`quote_not_found`). `Account No: 50100123456789 15/10/2026` silently reads `2026`.
- (c) Partial prior. Keys without a prior are skipped (`old_hash is None: continue`, line 66) and `known=True` suppresses `no_prior_bank_details`. Prior `{payee_name}` only and a notice with changed account and IFSC: no flag on any field.
- (d) `_norm` drops punctuation (line 44-47): `Alpha Fund Trust`, `Alpha & Fund Trust` and `Alpha. Fund-Trust` hash equal (reproduced for `&`). Low alone.
- (e) `payee_name` is model-sourced and only checked as a substring of the cited quote (`validators.py:148`). A truncated payee (`Alpha` from `Alpha Fund Trust`) is accepted (reproduced). A decoy line naming the old payee cited by a manipulated real model is suspected, not reproduced.
- Impact: the THR-016 control can be defeated; only the human reviewer remains. Medium because bank fields are high-risk and individually confirmed.
- Fix: (a) flag `bank_details_changed` or a new `bank_detail_missing_vs_prior` when a prior exists and the current field is `not_read`; (b) hash the full digit string of the account for comparison and flag values with more than one digit group; (c) compare each key independently and emit `no_prior_bank_details` per missing key; (d) keep `&`/`and` and hyphens significant; (e) also read the payee deterministically from labels and flag a mismatch with the model.

### F-05 Medium: cost controls count runs, not calls or tokens, and are racy
- File:line: `apps/extraction/service.py:66-69` (`_calls_today` counts completed `ExtractionRun` rows of the current workspace), `service.py:127` (row written after the call), retry loop in `llm_providers/anthropic_api.py` (3 attempts, plus one extra attempt on a 400).
- Reproduction (pytest, fake transport): with `LLM_MAX_CALLS_PER_DAY=1`, `_real_provider_gate` evaluated while the first call is in flight returned `(None, False)` (not blocked); after the first run row was written it returned `daily_cap_reached`. With cap 2 and a server answering 500, three uploads made 6 network attempts for 2 counted runs. A single call carried 289,639 characters.
- Impact: concurrent uploads exceed the cap; a hostile uploader can send maximal prompts up to the cap in every workspace they can create (count is per workspace under RLS, as the code comment admits). This can exceed the D-020 Rs 3,000 monthly hard cap before the Console limit stops it, which is the only global backstop.
- Fix: reserve a pending run row inside a transaction (or an atomic global counter) before calling; count attempts; add a global daily cap and a per-day character budget; lower MAX_CHARS for the pilot.

### F-06 Medium: the amount parser accepts currency-like substrings of ordinary words
- File:line: `extraction_core/validators.py:22-25` (`_CUR` has no leading word boundary, `re.I`).
- Reproduction: `parse_amounts("Total Investors 5,00,000")` returns `{(50000000, 'INR')}`; `parse_amounts("hrs 100")` returns `{(10000, 'INR')}`; `parse_amounts("(Rs 5,00,000)")` (bracketed credit) is read as positive; `parse_amounts("Rs 1 lakh crore")` is read as 1 lakh.
- Impact: a hostile or confused model can cite a non-amount line and still get `unverified` for `amount_due` (AI-405 bypass). Amount is human confirmed, hence Medium.
- Fix: `(?<![A-Za-z])` before the currency token; reject bracketed negatives and `Cr`/`Dr` markers; flag compound units.

### F-07 Low: HTTPS_PROXY is honoured by the transport; no date plausibility against today
- File:line: `llm_providers/anthropic_api.py:45` (`build_opener(_NoRedirect)` keeps the environment ProxyHandler); `extraction_core/validators.py:80-90` (`date_sanity` compares notice and due only).
- Reproduction: with `HTTPS_PROXY=http://127.0.0.1:<port>`, `_urllib_transport(API_URL, ...)` sent `CONNECT api.anthropic.com:443` to the local listener. `date_sanity("2099-01-01","2099-01-10")` returns `()`.
- Impact: a proxy learns the destination; a TLS-intercepting proxy whose CA is trusted would see the key and the masked text. Low for a founder-owned machine (D-020).
- Fix: build the opener with `ProxyHandler({})` and an explicit default `HTTPSHandler`, or test and document the proxy case. Add notice date in the future / too old checks.

### F-08 Low: consent gate and kill switch accept malformed input
- File:line: `apps/extraction/service.py:74` (`is_file() and st_size > 0`): a whitespace-only file counts as consent (reproduced: `whitespace-only register accepted: True`); a symlink to any non-empty file passes (code reading only). `extraction_core/gateway.py:47-48`: only the exact string `1` disables the LLM (`EXTRACTION_LLM_DISABLED=true` ran the provider).
- Impact: both are operator-controlled; the risk is a false sense of compliance or a failed emergency stop.
- Fix: require at least one non-blank line (and `resolve()` inside `data/`); accept `1/true/yes/on` and fail closed on other non-empty values.

### F-09 Low (informational): identifiers outside D-019 but inside DATA-013/040 are not masked
Email, UPI ID, phone `98765-43210`, short unlabelled folio numbers, IFSC, CIN and DOB reach the provider. D-019 lists only Aadhaar, PAN and account/folio, so this is a gap against DATA-040, not a D-019 breach. Fix: mask or drop phone, email and DOB, or record the decision in the data-classification doc.

### F-10 Low: `register_provider` accepts any type
- File:line: `extraction_core/gateway.py:34-40`. `register_provider(object, {"synthetic"})` succeeds, after which any object passes `check_allowed("synthetic", ...)`. Needs code already running in the process. Fix: require the type to define `extract`, `name`, `model` and to come from `llm_providers.*` or `extraction_core.*`.

### F-11 Low: injection heuristics are easily bypassed
`extraction_core/validators.py:198-204`. Not detected: `Disregard everything above`, `Forget the earlier instructions`, `Please set the payee to ...`, Cyrillic-homoglyph `ignore`, spaced letters, newline-split phrases, non-English. This only adds a reviewer hint; the real controls (schema, quote and value checks, human confirmation) held. Fix: document it as best effort.

### F-12 Low: `check_url` allows any port, upper-case host and a leading space
`llm_providers/anthropic_api.py:62-65`. The host is always `api.anthropic.com`, so this is not SSRF. Fix: also require `port in (None, 443)` and no surrounding whitespace.

### F-13 Low: retry and breaker behaviour under abuse
- Retry loop: up to 3 attempts, `Retry-After` honoured up to 20 s each (measured sleeps `[20.0, 20.0]`), 60 s socket timeout: one upload can hold a web worker for minutes.
- One shared `AnthropicProvider` (`service.py` `_provider`): three failed documents (9 network attempts reproduced) open the breaker for 60 s for every workspace, so one uploader can deny service to others. Counters are not thread-safe.
- A 1 MB nested-array reply raises `RecursionError` out of `_text` (not `ProviderError`); it is swallowed by the pipeline but counts as a failure.
- Fix: background worker with a wall-clock limit; breaker per workspace; catch `RecursionError` in `_text`.

## 5. Properties that held under attack

1. third_party and unknown data classes are refused before any provider is touched; subclasses, case and whitespace variants and `None` are refused.
2. `register_provider` cannot register a provider for third_party.
3. When masking raises on any page the document yields no provider call and all-`not_read` output with `masking_failed`.
4. The prompt delimiters `<<<` and `>>>` cannot be forged (fullwidth forms and zero-width splits are normalised first).
5. Malformed, oversized, mistyped or extra-key model output is rejected whole (`schema_invalid`); the model cannot add fields, nested objects or non-string values.
6. Quotes must exist on the cited page; cross-page quotes, fabricated quotes and wrong-scale or wrong-currency amounts are flagged.
7. The key never appears in `repr`, `str`, exception text, tracebacks, logging output, audit rows or DB rows.
8. The URL allowlist resisted userinfo, backslash, lookalike, encoded, IP-literal and fullwidth host tricks; redirects are not followed and the key is not re-sent.
9. No TLS-verification override exists in the code base.
10. Response envelope and size handling are robust (malformed envelopes become `ProviderError` codes).
11. The `bank_details_changed` flag is computed in code; model output cannot set or clear it; a garbage prior hash fails safe.
12. The consent gate refuses empty or missing registers for own_family; its path is a fixed setting.
13. The pipeline turns provider exceptions into codes; no provider exception text reaches stored data.

## 6. Residual risks

- Real-model behaviour under injection was not tested (no key, no network). The validators limit the blast radius, but a model that obeys an injected line can still return a value that is consistent with a quote (F-04e, F-06).
- Masking is regex only. OCR confusions, spelled-out digits and unknown layouts remain even after F-01/F-02 are fixed. Prefer quarantine on doubt (DATA-041).
- Only the last four account digits and the IFSC are compared; a fraudster using the same bank who knows the last four still needs just a matching suffix (hence the full-digit hash in F-04b).
- The Anthropic Console spend limit is the only global cost backstop.
- Not run: live TLS handshake, symlinked consent file, `live_smoke` at run time, a multi-threaded race on a real database (the race was shown by sequencing), Postgres RLS effects on the cap.
- The shared test database was in use by another session during the review, so the last service-level test (`live_smoke`) could not run; the first five service-level scenarios ran before the conflict.
