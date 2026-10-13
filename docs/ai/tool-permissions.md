# Tool Permissions

- **Status:** Draft
- **Owner:** A10
- **Last-updated:** 2026-10-13

## 1. Purpose and scope

States the MVP rule for model tool use and the conditions under which it may be reopened. In the MVP there are no tools, so this document is short by design.

## 2. MVP rule (Proposed; reflects SEC-INV-006 and SEC-DEC-001)

**The model has no tools.** No function calling, no web fetch, no code execution, no database access, no file read or write, no email or calendar, no connectors or MCP servers. The model receives text and returns schema JSON; that is the entire interface. Authorisation, tenant selection and recipient selection are never delegated to the model (SEC-INV-004; MasterAgent s6).

| ID | Rule | Enforcement (structural, not prompt) | Satisfies |
|----|------|--------------------------------------|-----------|
| AI-301 | Request to the provider contains no tool/function definitions. | Single wrapper builds requests; unit test asserts the field is absent; code review. | SEC-INV-006 |
| AI-302 | Worker network egress allows only the provider endpoint. | Egress allowlist (A05/A18); test that other hosts are unreachable. | SEC-REQ-008 |
| AI-303 | The worker has no credentials other than the provider key, and no access to the database beyond the job's tenant-scoped read and result write. | IAM inspection (A15). | SEC-INV-001/002 |
| AI-304 | Model output is parsed as data only; never executed, rendered as HTML, or used to build URLs, queries or file paths. | Schema validation; static check. | SEC-REQ-008, ABUSE-006 |
| AI-305 | No consequential action is performed or enabled by AI output: no payment, transfer, filing, signature, outbound message. | Code search for such capabilities; release gate. | SEC-INV-007, MVP-040 |

## 3. Reopen conditions

Any proposed tool (for example "draft an email to the CA", export, calendar reminder) requires, before design starts:

1. An entry in the decision log by the founder and a bucket.md reopen condition met.
2. A13 + A11 threat review for confused-deputy and exfiltration risk (THR-007 moves from Later to in-scope).
3. A per-tool permission record: purpose, parameters, allowed values, rate limit, the authenticated principal it acts for, which tenant data it can touch, and an approval step.
4. Policy engine outside the model that validates each request against identity, resource permission, action policy and workflow state (MasterAgent s6); the model proposes, code decides.
5. Human approval, audited, for any external or irreversible effect; drafts only, never auto-send (OOS-014).
6. Tests: unauthorised-invocation, parameter-tampering, cross-tenant, and injection tests for the tool path.

Actions in the permanent-boundary list (payments, trades, filings, signatures, permission changes by AI; OOS-001 to OOS-007) are not "reopen later" items.

## 4. Decisions and rationale

| ID | Decision | Label |
|----|----------|-------|
| AI-D41 | No tools in MVP. Rationale: extraction needs only text in, JSON out; removing tools removes the main injection amplifier. | Proposed; A13 review pending (SEC-DEC-001) |

## 5. Assumptions

Extraction quality does not need external lookups (for example IFSC directory checks). If a lookup is wanted, it is done by deterministic code with a static, versioned dataset, not a model tool. Working assumption.

## 6. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|-----------|
| AI-R41 | A library or SDK default enables a built-in tool (web search, code interpreter). | Explicit inspection of provider settings; test AI-301. |
| AI-R42 | Feature creep adds a "helpful" action. | Reopen conditions above; OOS list. |

## 7. Acceptance criteria

AI-301 to AI-305 are the acceptance criteria; each is verified by the named inspection or test. None performed.

## 8. Dependencies, open questions, verification

Dependencies: [security-principles.md](../security/security-principles.md), [threat-model.md](../security/threat-model.md), [out-of-scope.md](../product/out-of-scope.md), [ai-system-architecture.md](ai-system-architecture.md). Open question: does the chosen provider SDK expose any default-on server-side tools (OQ-AI-41)? Verification: configuration inspection plus egress test at the G-04 gate.
