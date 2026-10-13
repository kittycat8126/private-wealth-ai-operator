# ADR-008: LLM Provider Interface (Provider NOT Selected)

- **Status:** Proposed; provider choice is an **Open decision**
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** Confirms D-016's thin provider-agnostic interface with masking; adds constraints. A10 owns prompts, evaluation and AI-specific design in `docs/ai/` (not linked, being written).

## 1. Problem

Use a language model to propose a fixed field set with page pointers from text-layer PDFs, without letting the model gain authority, tools, other tenants' data or unverified retention, while keeping the freedom to switch provider when terms, accuracy, region or price change.

## 2. Uncertainty (must stay visible)

Provider terms are unverified. A21's benchmark records one provider's public page saying API inputs and outputs are auto-deleted within 30 days with exceptions (zero-retention agreement, policy enforcement, legal), flagged content up to 2 years, and no statement of training use on that page ([industry-practice-benchmark.md](../../legal/industry-practice-benchmark.md), BENCH-009; page text only, not an account-level guarantee). A14 requires the PRIV-030 checklist (items 1 to 6 and 9 verified) before real C3 data goes to any provider, and A11's gate G-09 and SEC-INV-013 say the same. **No provider is selected here, no region claim is made, and no accuracy claim is made.**

## 3. Candidates (categories; named examples are not evaluated)

| Option | Notes |
|--------|-------|
| A. Direct API of a frontier model vendor (several exist) | Best accuracy likely; data leaves India (unverified); retention and training terms vary by tier |
| B. Model hosted by a hyperscaler (for example via the same cloud as ADR-007) | Possibly in-region processing and existing DPA; availability of the models and regions in India unverified |
| C. Open-weight model self-hosted | Data stays with us; needs GPU, operations and evaluation; accuracy on Indian financial PDFs unknown; likely too heavy for 10 h/week |
| D. Deterministic extraction with templates and rules for the one chosen statement type and a few capital-call formats, no model | No third party; high precision where templates exist; brittle across issuers; maintenance per format |
| E. Hybrid: deterministic first, model only for unmatched layouts, human confirms | Reduces calls and exposure; more code |

## 4. Interface contract (provider-agnostic; no code)

Inputs: list of pages as (page number, masked text), a schema identifier for the field set, a document-type hint, request limits (timeout, maximum output size, maximum retries). One document per call (SEC-REQ-008). No tool or function definitions. No other tenant's data, no conversation history, no system prompt containing tenant data (DATA-027).

Outputs (untrusted): per field a raw value, the page number, and the exact quoted source text, plus a self-reported confidence which is never displayed as certainty (THR-017). Plus provider metadata: provider name, model identifier and version, request ID, token counts, latency. Metadata is stored for reproducibility; prompts and completions are not stored in production (RET-006).

Gateway rules (component C-11):
1. Refuse the call unless the tenant's data class is permitted for the configured provider: `synthetic` always; `own_family` only when the provider's retention terms are recorded (D-014); `third_party` only after the register entry, gates G-01..G-12 and counsel answers (D-010).
2. Masking (C-09) precedes the call; failure of masking, detection doubt, or provider error routes to manual review with no call (DATA-047).
3. Validate output against the strict schema; **grounding check**: each quoted source text must be found on the cited page after normalisation; otherwise the field is FLAGGED.
4. Deterministic checks and fraud flags run on the validated values (component C-10).
5. Timeouts, retry cap, per-tenant quota, global spend cap, kill switch.
6. No logging of request or response bodies; log provider metadata only.
7. Endpoint is configuration; the worker's egress allowlist contains only that host.
8. Pin the model version; a model change is a deliberate, tested change with the evaluation set re-run (A10), not an automatic upgrade.

## 5. Security implications

Interface keeps the model out of authorisation, tenant selection and recipients (SEC-INV-004); no tools removes THR-007 for MVP; masked single-document input limits THR-006/014 exposure; grounding check mitigates hallucinated values and some injection effects (THR-005/017) but does not eliminate them; human confirmation remains the main control. Cross-border transfer and retention are legal and contractual questions (LEGAL-Q-004), not solved by the interface. Residual: provider-side retention and subprocessors (RISK-006, ESC-002).

## 6. Operational complexity

Interface plus one adapter: low. Switching providers: change the adapter, rerun the evaluation, update the register and egress allowlist. C: high. D/E: medium code, ongoing format maintenance.

## 7. Cost (estimates)

Volume is small: tens of documents a week of a few to a few dozen text pages (ARCH-SC-A02). Token cost for A/B is expected to be small next to hosting, but the figure depends on the provider's current price list, which was not checked (Hypothesis). C: GPU hosting would likely dominate cost. Cost control relies on caps (SEC-REQ-026), not on estimates.

## 8. Selection and rationale

Select **the interface and the gateway rules now**; select **no provider**. Selection criteria, in order: (1) PRIV-030 checklist items 1 to 6 and 9 verifiable from current terms and account settings, with zero or shortest retention and training exclusion available at our tier; (2) processing region and whether India processing can be pinned or masked-excerpt transfer is acceptable to counsel; (3) extraction accuracy on the synthetic and own/family evaluation sets for the chosen document types (A10 measures against MVP-S2); (4) DPA available covering Indian law and our role; (5) price and rate limits at our volume; (6) exit and portability. Evaluate option D/E (deterministic first) as a way to reduce model dependence once the statement type is chosen (OQ-M1).

During development (Stage 2) synthetic data may go to any provider whose terms the founder has recorded; own/family real documents under D-014 minimum hygiene; third-party documents wait for the gates.

## 9. Conditions to revisit

Provider terms or region change; accuracy below MVP-S2 (MVP-X4: narrow to one type or human-in-the-loop service); counsel advises against cross-border transfer (then B, C or D/E); price change; a provider incident.

## 10. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR008-R1 | Gateway refuses calls for tenants whose data class is not permitted. | Test: third_party tenant call fails before gate flag. |
| ARCH-ADR008-R2 | Provider requests carry no PAN/Aadhaar/account canaries and no second document. | Captured-request test (DATA-R02, ARCH-DF-003). |
| ARCH-ADR008-R3 | No tool definitions in any request. | Config inspection (G-04). |
| ARCH-ADR008-R4 | Grounding check implemented and tested with seeded hallucinations. | Test report |
| ARCH-ADR008-R5 | Provider register entry exists (items 1 to 6, 9) before real data. | Register with dates (G-09). |
| ARCH-ADR008-R6 | Kill switch disables calls without a deploy. | Operational test (SEC-REQ-025) |

## 11. Risks and mitigations

THR-005, 006, 014, 016, 017, 019; mitigations as above and in A11's threat model. Risk: masking breaks extraction (OQ-08): test on synthetic data, use reversible pseudonyms (DATA-043). Risk: model drift: pinned versions and regression set.

## 12. Open questions

OQ-ADR008-01 Provider and region (founder, after diligence; ESC-002). OQ-ADR008-02 Mask-before-send (accuracy cost) versus raw text under contract (ESC-002). OQ-ADR008-03 Does A10 want a second independent extraction pass for disagreement detection (cost)? OQ-ADR008-04 Is template-first extraction acceptable to the product given format variety?

## 13. Dependencies and cross-references

[privacy-and-retention.md](../../security/privacy-and-retention.md) PRIV-030, [data-classification.md](../../security/data-classification.md) DATA-040..047, [security-principles.md](../../security/security-principles.md) SEC-INV-004..006/013, SEC-REQ-008/018, [threat-model.md](../../security/threat-model.md) THR-005/014/017, [component-design.md](../component-design.md), ADR-007.

## 14. Verification method

Captured-request and canary tests, evaluation-set report from A10, register review, gateway refusal test. Not done; no review has occurred.
