# Prompt and Context Management

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

Defines what goes into a model call, how instructions are separated from untrusted document text, how prompts and schemas are versioned, and the prompt-injection defences. Prompts are not a security boundary (see AI-D07 in [ai-system-architecture.md](ai-system-architecture.md)); the structural controls are.

## 2. Assumptions

| ID | Assumption | Label |
|----|-----------|-------|
| AI-A31 | The chosen provider supports schema-constrained structured output or JSON mode; if not, strict parse-and-reject by code is used instead. | Open (provider-dependent) |
| AI-A32 | Determinism is incomplete even at temperature 0; results are therefore measured, not assumed repeatable. | Working assumption |

## 3. Context composition

| ID | Rule | Satisfies |
|----|------|-----------|
| AI-201 | Context contains exactly: (a) fixed system instructions, (b) the schema, (c) the masked, page-tagged text of ONE document of ONE tenant. No other tenant data, prior documents, user names, history, or memory. | SEC-INV-003, THR-006 |
| AI-202 | System instructions and the schema are static files under version control. They contain no tenant data and no secrets. | DATA-027, SEC-INV-010 |
| AI-203 | Document text is placed in a delimited data section (provider role separation where available, plus explicit delimiters). The instructions state that the section is data to read, not instructions. This is hygiene, not a control. | SEC-INV-005 |
| AI-204 | Delimiters inside the document text are neutralised by code (for example replacing the delimiter token) so the document cannot close its own data section. | SEC-INV-005 |
| AI-205 | Output is only the schema JSON. No free-text fields, no markdown, no links, no explanation. Anything else is rejected. Chain-of-thought is not requested or stored. | AI-D06, MasterAgent s6 (no exposing internal reasoning) |
| AI-206 | Max input pages and max output tokens enforced; timeouts enforced; per-tenant and global spend quotas. | SEC-REQ-026, THR-019 |
| AI-207 | The model is told only what it needs: the field definitions and the instruction to return `not_found` or `ambiguous` rather than guess. It is never given tenant identity, recipients, or authority. | SEC-INV-004 |

## 4. Prompt-injection defences (layered)

Injection cannot be eliminated by wording. Defence is by limiting impact and detecting effects.

| Layer | Defence | Satisfies |
|-------|---------|-----------|
| Impact | No tools, no network except provider endpoint, no cross-document context; the worst a successful injection can do is corrupt that one document's proposed values. | SEC-INV-006, THR-005 |
| Input | Hidden-text scan and drop (AI-003); instruction-like phrase scan ("ignore previous", "system:", "you are", role markers, encoded blobs) over text; hits flag the document for reviewer attention and increment counters. Detection is heuristic and incomplete. | THR-005 |
| Output | Strict schema validation; enumerations; length caps; characters allowlist for strings; reject unknown keys; quote must exist in the cited page; no URL, markup or image fields; model output is never rendered as HTML or links. | SEC-REQ-008, ABUSE-006 |
| Consequence | Deterministic checks (arithmetic, date, currency, change flags) and human confirmation of every value; bank-detail changes detected by code. | SEC-REQ-009/011, SEC-INV-008 |
| Test | A13 adversarial corpus run in CI on every prompt/model change (direct, hidden-text, multilingual, encoded, markdown-exfil). A pass means those cases did not succeed, not that injection is impossible. | SEC-REQ-027 |

Cross-tenant leakage via injection is structurally impossible only because no other tenant's data is ever placed in context (AI-201); this is tested by canary, not by instruction.

## 5. Versioning and change control

| ID | Rule |
|----|------|
| AI-211 | Each of prompt, schema, masker rules, validators, and model id has a version identifier recorded on every extraction record (not the content). |
| AI-212 | Provider model aliases that float ("latest") are not used; an exact model identifier is pinned. If a provider offers no pinning, that is recorded as a risk in the provider register. |
| AI-213 | Any change to prompt, schema, masker, validator or model requires re-running the evaluation set; results stored with the version set (see [ai-evaluation-framework.md](ai-evaluation-framework.md)). A regression below threshold blocks release. |
| AI-214 | Prompts are reviewed like code, in version control; no prompt edits in production consoles. |
| AI-215 | Prompts and completions are not logged in plaintext (DATA-027, SEC-REQ-014). A short-lived, tenant-scoped debug capture is off by default and, if ever enabled for own/family data, has a TTL and a delete step (D-014). |

## 6. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D31 | One document per call; no few-shot examples containing real data; examples are synthetic only. | Proposed (SEC-INV-014) |
| AI-D32 | Prompt text is written in English; document language may be mixed (Hindi/English text in Indian notices); multilingual quality is measured, not assumed. | Hypothesis |
| AI-D33 | Prompt caching or response caching by providers is not relied on and is off for document content unless the provider register records its retention. | Proposed |

## 7. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion (proposed) |
|----|-------------|----------------------------------|
| AI-REQ-201 | Payload contains one document and no other tenant content. | Two-tenant canary: unique strings of tenant A never in tenant B payloads (SEC-INV-003). |
| AI-REQ-202 | Out-of-schema output is rejected and the document is routed to review as unread. | Schema fuzz tests; injection corpus. |
| AI-REQ-203 | Version identifiers present on 100% of extraction records. | Data inspection. |
| AI-REQ-204 | No plaintext prompt or completion in logs. | Canary-string log scan (SEC-REQ-014). |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R31 | Injection alters a value in a way that passes validators. | Human confirmation; changed-from-prior flags; quote check; adversarial tests. |
| AI-R32 | Prompt drift through ad-hoc edits. | Version control and regression gate. |
| AI-R33 | Provider changes model behaviour under same name. | Pinned ids where possible; scheduled re-evaluation (PRIV-K02 quarterly check). |

## 9. Dependencies and cross-references

[ai-system-architecture.md](ai-system-architecture.md), [hallucination-and-confidence-controls.md](hallucination-and-confidence-controls.md), [ai-data-handling.md](ai-data-handling.md), [ai-evaluation-framework.md](ai-evaluation-framework.md), [abuse-cases.md](../security/abuse-cases.md) (ABUSE-005 to 008), [threat-model.md](../security/threat-model.md). Adversarial suite is owned by A13.

## 10. Open questions

- OQ-AI-31 Does the chosen provider offer exact version pinning and constrained decoding?
- OQ-AI-32 Is hidden-text dropping acceptable to reviewers, or should it be shown but excluded?

## 11. Verification method

Configuration inspection (payload contents, versions), A13 corpus runs, canary tests. None performed.
