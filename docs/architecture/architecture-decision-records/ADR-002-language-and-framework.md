# ADR-002: Language and Framework

- **Status:** Proposed; **Open decision** pending the founder's skills (OQ-ARCH-01)
- **Owner:** A05
- **Last updated:** 2026-10-13
- **Label:** D-016 left this open for A05.

## 1. Problem

Pick a backend language and web framework that a solo student can build, secure and maintain at 10 hours a week, with strong defaults for sessions, CSRF, output encoding and parameterised queries, and good PDF/text tooling. Frontend is server-rendered (ADR-011), so this is effectively the whole stack.

## 2. The unknown: the founder's skill set (OQ-ARCH-01)

Nothing in FOUNDER_CONTEXT.md states which languages the founder has shipped working software in. The founder is a student preparing for placements and GATE, which suggests familiarity with at least one of C/C++, Java or Python for coursework (Hypothesis, not evidence). **Question for the founder:** In which language(s) have you written and run a web application or a script that others used, and how many hours of experience (rough)? Do you plan to rely on AI coding assistants for most code? Do you know SQL and Linux basics?

## 3. Candidates

| Option | Notes |
|--------|-------|
| A. Python + Django | Batteries included: ORM with parameterised queries, auth, sessions, CSRF, template autoescaping, migrations, forms. Mature MFA add-ons exist (see ADR-005). Strong PDF and data tooling. Server-rendered by default. |
| B. Python + FastAPI (or Flask) | Lighter, flexible; auth, sessions, CSRF, admin and migrations are assembled by hand, so more security-critical glue code to write. |
| C. TypeScript on Node with a full-stack framework (for example Next.js) | One language end to end; large ecosystem; heavy dependency tree (supply chain, SEC-REQ-020); framework-level authorisation placement (middleware) has had publicly reported bypass vulnerabilities (general knowledge, not re-verified); App-Router style mixes server and client code, making the "single authorisation layer" rule harder. |
| D. TypeScript on Node with a conventional server framework and server-side templates | Fewer moving parts than C; still assemble auth/CSRF pieces. |
| E. Java/Kotlin + Spring Boot | Mature security framework; heavier build and memory; slower to iterate for a solo student unless already fluent. |
| F. C#/ASP.NET Core | Good defaults; same caveat as E. |
| G. Go | Small binaries, stdlib quality; fewest batteries (sessions, CSRF, templates, migrations all assembled); good only if already proficient. |
| H. Low-code/no-code | Rejected for the core: see ADR-001 option E. (Fine for Stage 1 manual work, which needs no product code.) |

Language-neutral point: PDF text and page images are produced in the sandbox by a command-line tool or library in a separate runner (ADR-006), so the web language need not be the best PDF language. Memory-unsafe native PDF libraries exist in every ecosystem, which is why the sandbox exists.

## 4. Security implications

Choose the framework where secure behaviour is the default and least hand-written: A > E/F > D > B > C > G for a beginner (Working assumption). AI-assisted code generation tends to reproduce common framework patterns well and bespoke security glue poorly (Hypothesis), which favours a convention-heavy framework. The single-authorisation-layer design (ADR-010) must be expressible in the chosen framework; it is in all of A to G.

Specific cautions for the default: disable or never deploy the generic admin site in production (it would bypass the policy layer); pin and update dependencies; use the framework's current long-term-support release at build time (not verified here).

## 5. Operational complexity

A: low to medium; one runtime, one process model, migrations built in. B/D/G: medium (assemble). C: medium to high (build tooling, bundling, runtime versions). E/F: medium to high (build, memory, deployment).

## 6. Cost (estimates)

Languages and frameworks are free; differences are founder hours and hosting memory. Estimated learning cost if the founder must learn the default from scratch: 15 to 40 hours (Hypothesis) before productive building, which is 1.5 to 4 weeks at 10 hours a week and is not inside MVP-S7's 40-hour budget.

## 7. Reversibility

Low to medium: rewriting a web app in another language is a rewrite. The data model (SQL), object layout and sandbox runner contract are portable. Decide before M1; changing after M2 is costly. This is a one-way-ish door (ARCH-PR-013).

## 8. Selection and rationale: recommendation per plausible answer

| If the founder says... | Recommendation | Why |
|------------------------|---------------|-----|
| Comfortable in Python | **Python + Django** (default) | Fewest security-critical parts to hand-write; fastest path. |
| Comfortable in JavaScript/TypeScript, not Python | **TypeScript + a conventional server framework with server-side templates (option D)**; avoid putting authorisation in framework middleware; one policy module per ADR-010. Option C only if already fluent and willing to keep all data access on the server | Fluency beats ideal; keep the architecture identical. |
| Java or Kotlin | **Spring Boot** with Spring Security for authentication only; authorisation still through the policy module | Fluency; accept heavier operations. |
| C# | **ASP.NET Core** | Same logic. |
| Go | **Go** only if comfortable with sessions/CSRF/templates; otherwise Django | Many hand-built security parts. |
| Only C/C++ (competitive programming, GATE style) or only beginner Python | **Python + Django**; budget 15 to 40 hours to learn it; algorithmic skills transfer | A batteries-included framework is the safest first web stack. |
| No programming beyond tutorials | **Python + Django**, extend the timeline, and consider whether a part-time contract developer (with the same security requirements) is needed; this changes cost and the operator-access threat model (THR-009) | Honest effort estimate; do not use low-code for the core. |
| Heavy reliance on AI coding assistants | **Python + Django** | Convention-heavy frameworks reduce unsafe bespoke code; fitness checks in CI (component-design s.6) catch drift. |

**Default if no answer is given:** Python (current stable at build time) + Django + PostgreSQL, server-rendered templates with minimal JavaScript. Label: Proposed default, not a fact about the founder.

## 9. Conditions to revisit

The founder's skills answer differs from the default; a mandatory dependency is not available in the language; a recurring security defect class traces to the framework; a second developer joins with a different stack.

## 10. Requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| ARCH-ADR002-R1 | The chosen stack supports every rule in ARCH-CM-001..010 with an automated check. | Fitness checks exist in that language before M2 ends. |
| ARCH-ADR002-R2 | Dependency count and licences recorded; copyleft avoided in the shipped service until counsel reviews (STG Stage 2 step 3). | Dependency list with licences. |
| ARCH-ADR002-R3 | The stack's security defaults are on: CSRF, secure cookies, autoescaping, parameterised queries. | Configuration inspection and DAST baseline (SEC-REQ-022). |

## 11. Risks and mitigations

Skill gap delays the build (RISK-009): choose by fluency, cut scope per system-overview s.6. Framework vulnerabilities: update policy, dependency audit in CI.

## 12. Open questions

OQ-ARCH-01 (above). OQ-ADR002-02 Will the founder keep this repo private and use hosted AI coding tools on it? (Hygiene: no real documents or secrets in prompts or the repo, D-014.)

## 13. Dependencies and cross-references

ADR-001, ADR-005, ADR-006, ADR-010, ADR-011; [security-principles.md](../../security/security-principles.md) SEC-REQ-020/022; D-011 in the [decision log](../../engineering/decision-log.md).

## 14. Verification method

Founder answers the skills question; spike: a "hello tenant" page with login, one RLS-protected table and the two-tenant canary test within the budget stated in system-overview s.6 (M1). Not done; no review has occurred.
