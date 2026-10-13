# ADR-011: Server-Rendered UI, Document Viewing, No Public API

- **Status:** Proposed
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms "one web application" (D-016); UX details are for Squad 3.

## 1. Problem

Provide upload, review beside the source page, a weekly page and a sheet download with the smallest attack surface, while never rendering a hostile PDF in the user's browser or the main application (SEC-INV-011) and still showing "value next to its source page" (MVP-011).

## 2. Candidates

| Option | Notes |
|--------|-------|
| A. Server-rendered pages with small progressive enhancement; source pages shown as images rasterised in the sandbox | No separate API; strict CSP possible; page images are C3 data with a short TTL |
| B. Single-page application plus a JSON API | Larger attack surface (API authorisation per endpoint, token handling, CORS); duplicated validation; bigger dependency tree |
| C. Embed the original PDF in the browser's viewer (for example a JavaScript PDF library) | Renders hostile content client-side; violates the intent of SEC-INV-011; active-content risks |
| D. Link to the original PDF for download only | Safe if served as attachment but poor review experience |

## 3. Security implications

A keeps authorisation in server use cases (ADR-010), allows a strict content security policy without inline scripts, and means the only file bytes a browser receives for review are images produced by the sandbox. Originals, if downloadable, are served as attachments with `nosniff` through the app (ADR-004). Spreadsheet export neutralises formula injection (C-15). B enlarges THR-008 exposure. C exposes users to PDF exploits and bypasses scanning guarantees.

## 4. Operational complexity

A: lowest (one deployable app). B: second toolchain and build. C: viewer library updates.

## 5. Cost

No licence cost. Page images need CPU for rasterisation and a little storage (ARCH-SC-K01); generate on demand with a 24-hour cache (RET-005, OQ-DF-01).

## 6. Reversibility

High: the use-case layer is independent of rendering; an API could be added later as another interface layer over the same services with the same policy module. Two-way door.

## 7. Selection and rationale

**Option A.** No public or third-party API in the MVP (supports "no integrations", OOS-010); any JSON endpoints are internal to the pages. This informs A08's `docs/api/` work: the MVP's "API" is the set of authenticated page and download routes, each with a declared action (ARCH-CM-005); a public API spec would be premature (conflict to resolve with A08 if they assume otherwise). Frontend framework evaluation: no SPA framework adopted; Squad 3 may still choose component styling that fits server rendering, with accessibility basics (MasterAgent s3).

## 8. Conditions to revisit

Interactive review needs that server rendering cannot meet (large tables, inline edits); mobile app or white-label (OOS-025); customers demand a public API (integration-architecture); performance of on-demand rasterisation.

## 9. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR011-R1 | No code path serves a PDF inline or loads a PDF in a browser viewer. | Route inspection; test with headers (attachment, nosniff). |
| ARCH-ADR011-R2 | Strict CSP and secure headers; no inline scripts. | Header scan (SEC-REQ-022) |
| ARCH-ADR011-R3 | Every review value displays its page image and page number. | UI test (MVP-011, SEC-INV-008) |
| ARCH-ADR011-R4 | Exported sheets neutralise leading =, +, -, @. | Test with seeded cells |

## 10. Risks and mitigations

Rasterisation load: limits and caching. Image-based leakage via caches or screenshots: TTL, no public URLs, authorised routes only. Users want search: deferred (OOS-020).

## 11. Open questions

OQ-ADR011-01 Do reviewers need the full document or only the cited page? OQ-ADR011-02 Is a sheet format with formulas needed, or only values (values-only is safer)?

## 12. Dependencies and cross-references

ADR-002, ADR-004, ADR-006, ADR-010, [mvp-scope.md](../../product/mvp-scope.md) MVP-011/020/030, [component-design.md](../component-design.md) C-01/C-08/C-15.

## 13. Verification method

Header and route inspection, UI tests, export injection test. Not done; no review has occurred.
