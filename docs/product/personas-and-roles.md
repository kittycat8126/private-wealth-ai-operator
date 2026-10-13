# Personas and Roles

- **Status:** Draft
- **Owner:** A02 (Business Analyst and Workflow Specialist)
- **Last updated:** 2026-10-13

Label key: **VF** Verified fact / **WA** Working assumption / **HYP** Hypothesis requiring validation / **OD** Open decision / **AD** Approved decision.

## 1. Purpose and scope

Defines who the people around an Indian family office are (personas), separates the **organisational role** a person holds from the **resource-level access** they need, and records what each will and will not entrust to an AI system. The role/access split is an input for the security model.

Out of scope: pricing, ICP sizing (see `ideal-customer-profile.md`), threat analysis (see `../security/threat-model.md`), data classes (see `../security/data-classification.md`). Those files are owned by other agents and may not exist yet; links are forward references.

## 2. Evidence status (read first)

- **VF:** Zero customer interviews have been done and no code exists (`../engineering/repository-assessment.md`).
- **VF:** Only D-001 ([Company]) and D-002 (India first) are approved (`../engineering/decision-log.md`).
- **HYP:** Everything below about how Indian family offices operate is desk-level reasoning, not sourced and not interviewed. No statistic, quote or interview is cited because none exists. Each persona has a verification question in section 7.
- **HYP (shared D-004, D-005):** the initial customer is small/mid-size Indian family offices (about Rs 100-500 Cr) plus the CAs/wealth managers serving them; the MVP is read-only document reading. Neither is validated.

## 3. Organisational roles vs resource-level access

**Principle (WA, follows MasterAgent section 6):** a job title never grants access. Access is granted per resource and per action, deny by default, enforced server-side. Authentication, authorisation and workflow approval are three separate things.

### 3.1 Organisational roles (candidate catalogue, all HYP)

| ID | Organisational role | Typical employer | Notes |
|----|---------------------|------------------|-------|
| PERS-001 | Promoter / patriarch (or matriarch) | The family | Founding-generation owner |
| PERS-002 | Next-generation family member | The family | Own holdings or an active role |
| PERS-003 | Family-office head / CFO | Family office | Runs operations and reporting |
| PERS-004 | In-house accountant / finance executive | Family office or family business | Books, bank entries, payment preparation |
| PERS-005 | External chartered accountant (CA) | Independent CA firm | Tax, audit, ITR, TDS; also a candidate channel |
| PERS-006 | Wealth manager / relationship manager (RM) | Bank, wealth firm, distributor | Statements, product notices |
| PERS-007 | Executive / personal assistant (EA) | Family or family office | Scheduling, document chasing |
| PERS-008 | Property / estate manager | Family or outsourced | Rent, maintenance, vendors, utilities |
| PERS-009 | Legal counsel / company secretary | External firm | Trusts, agreements, filings |
| PERS-010 | [Company] staff (support, engineering) | [Company] | Not a customer; an access class |

Which roles exist in a given office is itself a hypothesis. A Rs 100 Cr family may have only PERS-001, PERS-002, PERS-004 and an external PERS-005. Small single-family offices, larger offices and multi-family service providers likely differ (HYP).

### 3.2 Resource-level access needs

Candidate resources (HYP; schema not decided): **tenant** (one family workspace; no organisation entity or CA-firm tenant in the MVP, D-018; *amended 2026-10-13, phase-2 conflict 3*), **family entity** (individual, HUF, company, trust, LLP), **institution account** (bank, demat, MF folio, PMS, AIF), **document**, **obligation** (a due item), **property**, **vendor/contract**, **summary/export**, **connector/mailbox**.

Candidate actions: view-metadata, view-content, upload, correct-extraction, confirm-extraction, create-obligation, mark-done, export, share-externally, approve, administer-access.

Access dimensions that cut across job titles (WA for design; real need HYP):
1. **By entity:** a next-gen member sees their own entity, not the patriarch's.
2. **By institution/account:** an RM sees only their own institution's statements, if anything.
3. **By document class:** property staff see property documents, not portfolio statements.
4. **By time:** an external CA gets a bounded engagement window, then access lapses.
5. **By action:** viewing is not confirming is not approving; no one approves their own request.
6. **By tenant:** a CA serving 10+ families (FOUNDER_CONTEXT) is a member of many tenants; data must never mix. **Decided (D-018, model M1):** one identity per person with memberships in many family workspaces; every request pinned to one workspace; no cross-workspace view, search or export. *Amended 2026-10-13 (phase-2 conflicts 3, 4).*

### 3.3 Role-to-resource matrix (proposed starting point, HYP)

V=view, U=upload, C=confirm extraction, A=approve, X=share externally, G=grant access. "own" = only items they own or are assigned. Blank = none.

| Role | Entities | Portfolio statements | Capital calls and dues | Tax documents | Property and vendor | Staff coordination | Access admin |
|------|----------|----------------------|------------------------|---------------|---------------------|--------------------|--------------|
| PERS-001 Promoter | V all | V | V, A | V, A | V | V | G |
| PERS-002 Next-gen | V own (others by grant) | V own | V own, A own | V own | V own | | |
| PERS-003 Office head | V all | V, U, C | V, U, C, A (limits OD) | V, U, C | V, U | V, U | G (delegated, OD) |
| PERS-004 Accountant | V assigned | V, U, C | V, U, C | V, U | V assigned | | |
| PERS-005 External CA | V granted, time-boxed | V granted | V granted | V, U, receives X | | | |
| PERS-006 RM | | U own-institution only (whether any view: OD) | | | | | |
| PERS-007 EA | metadata | U | dates only (OD) | U (chasing) | V | V, U | |
| PERS-008 Property mgr | | | | | V, U own | V own | |
| PERS-010 [Company] staff | none by default; break-glass only, customer-approved and audited (OD) | | | | | | |

Each cell is a design proposal, not observed practice. Verification: section 7.

## 4. Persona cards

Everything in each card is **HYP** unless marked. No quotes are used.

### PERS-001 Promoter / patriarch
- **Goals:** know the overall position without reading statements; avoid surprises; keep control and privacy.
- **Current tools/workarounds:** asks the office head or CA verbally or on WhatsApp; occasional PDF or printed summaries; trusts a few long-serving people over any system.
- **Pain points:** inconsistent numbers across advisers; late discovery of dues; unease with outsiders seeing the full picture.
- **Will entrust to AI:** a read-only weekly summary delivered by trusted staff. **Will not:** any system that can move money; wide external sharing; third-party storage of identity documents without a trusted intermediary.
- **Must approve:** access for any new person or vendor; external sharing of the consolidated view; any payment (made outside [Company], which never executes payments).
- **[Company] interaction (WA):** low or none directly; consumes the summary via PERS-003. Whether this persona is ever a direct user is OD.

### PERS-002 Next-generation family member
- **Goals:** modernise reporting; a view of own assets; less dependence on legacy staff.
- **Current tools/workarounds:** personal spreadsheets, consumer investment apps, own demat/MF dashboards; may champion new software.
- **Pain points:** no consolidated picture; information siloed by generation or entity; limited authority to change process.
- **Will entrust:** upload and read-only consolidation of own accounts. **Will not:** let the patriarch's data be visible without consent; keep personal holdings visible to staff by default.
- **Must approve:** access to their own entity data; sharing with spouse, CA or sibling.
- **Buying role:** likely champion, not necessarily budget holder (see `ideal-customer-profile.md`).

### PERS-003 Family-office head / CFO
- **Goals:** one reliable view; never miss a call or due date; clean answers for family and CA; defensible records.
- **Current tools/workarounds:** Excel trackers, email folders, WhatsApp groups, calendar reminders, manual statement downloads, CA-prepared schedules.
- **Pain points:** manual weekly or monthly consolidation; capital calls and notices buried in email; reconciling formats; chasing documents; dependence on one spreadsheet or one person.
- **Will entrust:** reading and extraction with visible source references; drafts of reminders and summaries. **Will not:** autonomous messages to RMs or the CA without review; any action touching money; storing portal passwords in a third-party tool.
- **Must approve:** extracted amounts/dates before they become confirmed obligations (WA design); who gets access; what leaves the tenant.
- **Working primary user and owner of the weekly workflow.** The economic buyer may be PERS-001 or PERS-002 (OD).

### PERS-004 In-house accountant / finance executive
- **Goals:** accurate entries; payments prepared for approval; tidy trail for the CA.
- **Current tools/workarounds:** accounting software (for example Tally; to verify), Excel, bank portals, email attachments.
- **Pain points:** re-keying from PDFs; duplicate or missing statements; unclear which document is final.
- **Will entrust:** first-pass extraction they can correct. **Will not:** a tool that seems to replace them or sends figures onward unseen.
- **Must approve:** corrections to data they own; marking items reconciled. Payments are prepared here and authorised elsewhere, outside [Company].

### PERS-005 External CA
- **Goals:** complete, timely tax documents from clients; fewer follow-ups; defensible working papers.
- **Current tools/workarounds:** email and WhatsApp chasing; Excel checklists or practice-management tools; client portals where available.
- **Pain points:** clients deliver late and incomplete around filing season; many clients, many formats; professional liability for what is filed.
- **Will entrust:** document organisation, missing-item checklists, client reminders. **Will not:** AI-generated tax positions or filings without own review; client data mixed across clients.
- **Must approve:** any tax computation or filing (always human; [Company] never files, MasterAgent section 6).
- **Strategic note:** also a distribution channel serving many families (FOUNDER_CONTEXT). Dual role: user inside client tenants and possibly a customer in their own right (OD).

### PERS-006 Wealth manager / RM
- **Goals:** retain the client; service products; send statements and notices.
- **Current tools/workarounds:** firm CRM and reporting; emailed PDF statements; calls.
- **Pain points:** clients' own tracking is poor, causing repeated queries; capital calls arrive in many formats from different AIF/PMS managers.
- **Will entrust:** nothing by default; may sponsor [Company] if it reduces queries and does not expose the firm's book. **Will not:** let a third party see other clients' or firm commercial data; employer compliance rules may restrict tool use.
- **Must approve:** whether to refer [Company] (a business decision), not data access.
- **Note:** more a document source than a user. Incentive and channel-conflict questions are OD.

### PERS-007 Executive / personal assistant (EA)
- **Goals:** keep the principal's calendar and paperwork moving; chase documents; manage logistics.
- **Current tools/workarounds:** WhatsApp, email, calendar, phone, shared folders; often the person who forwards documents.
- **Pain points:** acts as a human inbox; unclear which dates matter; lacks authority to decide.
- **Will entrust:** uploads and date reminders. **Should not see (WA):** portfolio values. This role is a classic over-privileged-account and social-engineering target.
- **Must approve:** nothing financial; escalates to PERS-003.

### PERS-008 Property / estate manager
- **Goals:** properties maintained, rents collected, utilities and taxes paid on time, vendors managed.
- **Current tools/workarounds:** phone, WhatsApp, paper receipts, Excel, sometimes cash.
- **Pain points:** receipts as photos; recurring dues (property tax, society charges, insurance) tracked from memory; vendor disputes.
- **Will entrust:** uploading photos/receipts, maintenance task lists. **Will not:** reveal informal or cash practices; learn the family's wealth.
- **Must approve:** work orders above a limit go to PERS-003 or PERS-001 (limit OD).
- **MVP relevance (WA):** low; see `jobs-to-be-done.md` WF-004.

### PERS-009 Legal counsel / company secretary
Included for completeness (HYP). Provides trust deeds, agreements and filings; will not accept AI-drafted legal positions without review. Excluded from MVP; access only by time-boxed grant. Not detailed further until discovery shows demand.

### PERS-010 [Company] staff
Not a customer persona; the security model must treat them as an access class. **WA:** zero standing access to customer content; any support access is customer-approved, time-limited and audited. Exact mechanism is OD (security docs).

## 5. Decisions and rationale

| ID | Decision | Label | Rationale |
|----|----------|-------|-----------|
| PD-01 | Model organisational role and resource access separately. | WA | Title-based access fails for EAs, next-gen members and CAs. |
| PD-02 | PERS-003 is the working primary user persona for discovery. | HYP | Most likely owner of consolidation work; verify in interviews. |
| PD-03 | [Company] staff have no default content access. | WA | Least privilege; privacy by default (MasterAgent section 3). |
| PD-04 | No persona uses [Company] to execute a financial action. | WA (consistent with shared D-005) | Product boundary. |
| PD-05 | Track economic buyer, user and champion separately. | OD | Not known. |

## 6. Requirements and acceptance criteria (persona-derived, input to later PRD)

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| PR-001 | Access is granted per entity and resource class, not job title. | A user with a role but no entity grant is denied every read of that entity's documents in an authorisation test. |
| PR-002 | No one can approve their own request. | A self-approval attempt is rejected and logged. |
| PR-003 | External CA and EA access is time-boxed and revocable. | After expiry or revocation, the next request on a previously valid session is denied. |
| PR-004 | A multi-tenant user (for example a CA) never sees cross-tenant data in lists, search, summaries or exports. | A cross-tenant test suite returns zero foreign records. |
| PR-005 | Extracted figures show a source reference and stay unconfirmed until a permitted human confirms. | The UI/API distinguishes extracted from confirmed; summaries flag unconfirmed items. |

## 7. Verification method (hypothesis to question or test)

| Hypothesis | Interview question or test |
|------------|----------------------------|
| PERS-003 runs the weekly consolidation (PD-02) | "Walk me through last week: who opened which statements and where did the numbers end up?" |
| The role catalogue exists in target offices | "Who, by role, touches money, documents or reminders in your office, and who is outside the family?" |
| Next-gen is champion, not buyer | "Who decided to buy the last tool, who paid, who objected?" |
| Patriarch is rarely a direct user | "Who reads the summary, and in what form (paper, WhatsApp, PDF)?" |
| EA forwards documents and should not see values | "Who forwards documents to you? What do they see today?" |
| Family privacy between members | "Is any family member's holding hidden from others or from staff?" |
| Matrix cells in 3.3 | Show the matrix to 3 to 5 office heads and CAs and ask them to correct each cell. |
| RM/CA tool-use restrictions | "Does your employer or practice policy limit sending client data to third-party tools?" |
| Entrust boundaries | "Which of these would you let a tool do without checking: read, summarise, remind, draft an email, anything else?" |

## 8. Risks and mitigations

| ID | Risk | Mitigation |
|----|------|------------|
| R-P1 | Personas are wrong because they come from desk reasoning. | Treat as hypotheses; revise after the first 10 interviews; keep this file versioned. |
| R-P2 | Over-broad EA or office-head access becomes the leak path. | Resource-level grants, deny by default, audit, time boxes. |
| R-P3 | CA as multi-tenant user causes cross-family mixing. | PR-004; explicit tenancy decision by security/architecture agents. |
| R-P4 | Someone impersonates the patriarch to change access or request action. | Access and approval changes need out-of-band verification (design in security docs). |
| R-P5 | Designing for the wrong buyer. | PD-05; track buyer, user and champion separately. |

## 9. Dependencies and cross-references

- `jobs-to-be-done.md` (A02) for jobs, workflows and approval points.
- `vision.md`, `problem-statement.md`, `mvp-scope.md` (A01); `ideal-customer-profile.md`, `customer-discovery.md` (A03); `../security/threat-model.md` (A11); `../security/data-classification.md` (A14).
- `../engineering/decision-log.md`, `../engineering/repository-assessment.md`.

## 10. Open questions

1. Who is the economic buyer: patriarch, next-gen, office head, or the CA/wealth manager? (OD)
2. Does a CA log in once across many families or per-family? (OD, security)
3. Is any direct patriarch use expected? (OD)
4. Should RMs be users at all or only a document source? (OD)
5. Which roles may confirm, approve and administer access, and with what monetary limits? (OD)
6. Do employer or practice rules restrict RMs and CAs from using third-party tools? (HYP)
7. How do HUFs, trusts and companies map to "family entity"? (HYP; needs legal/tax input)
