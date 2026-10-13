# Bucket: Things We Will Add Later

Everything deliberately left out of the first version. Founder decision 2026-10-13: first version is the narrow MVP, upload-only. Nothing here gets built until the "Reopen when" condition is met and a threat review is done for that surface. IDs point to `docs/product/out-of-scope.md`.

**First version (not in this bucket):** upload PDFs of capital-call notices plus one statement type, a human confirms every extracted value, then one sheet and a weekly "due / new / changed / needs decision" page. Read-only.

## Add next (most likely first)
| Item | Reopen when | Ref |
|------|-------------|-----|
| **Email forwarding / inbox ingestion** (founder-approved deferral) | MVP success criteria are met, and the inbound-email spoofing threat (THR in `docs/security/threat-model.md`) has a design | OOS-013 |
| Second document type, then full statement consolidation | PDF accuracy proven on the first type | OOS-016 |
| Weekly summary sent by email (instead of a dashboard link) | Content policy decided; minimal content only | threat-model C-04 |
| "Changed since last week" depth (needs 2+ confirmed cycles) | 2 weekly cycles of confirmed data exist | MVP scope |
| Draft messages for the user to send (never auto-send) | Draft-only design reviewed | OOS-014 |

## Product breadth
| Item | Reopen when | Ref |
|------|-------------|-----|
| Scanned or photographed documents, non-PDF formats | After PDF accuracy is proven | OOS-015 |
| Free-form chatbot / Q&A over documents, search, embeddings | Summaries prove insufficient; AI security design done (reopens cross-tenant and deletion risks) | OOS-020 |
| Tax-document checklists, property, vendor and staff workflows | Interview evidence for one specific workflow | OOS-021 |
| Multi-family advisor dashboard, cross-family reporting, client portals | Advisor channel proven; tenant-isolation design done | OOS-022 |
| Roles, approvals, delegated access for many family members | Larger offices validated as customers | OOS-023 |
| Portfolio analytics (XIRR, valuation, tax-lot accounting) | Probably never: competes with MProfit-class tools | OOS-024 |
| Mobile apps, offline mode, white-labelling, regional languages | After web pilot shows value | OOS-025 |
| Self-hosted / private-cloud deployment | A trust refusal in pilots (MVP-X3) | OOS-026 |
| Automated billing for our own subscription | Pricing validated; invoice manually until then | OOS-027 |

## Integrations (large attack surface)
| Item | Reopen when | Ref |
|------|-------------|-----|
| Bank / MF / PMS / AIF integrations, account aggregator | Pilots show upload is the blocker; security design; legal review | OOS-010 |
| Email / calendar OAuth connection | After forwarding design | OOS-013 |

## Markets and customers
| Item | Reopen when | Ref |
|------|-------------|-----|
| Large family offices, enterprise security reviews | After mid-size traction and certifications exist | OOS-031 |
| Markets outside India | After India is proven | OOS-030 |

## Parked startup ideas (from the first discovery chat)
- Longevity concierge and data layer for wealthy individuals.
- Deep-tech deal flow for young Indian wealth.

## Permanent boundaries (not "later": need separate legal and security assessment to change)
Payments or transfers, trades, tax filings, signing or legal commitments, permission changes by AI, investment/tax/legal advice, cross-border money movement. See OOS-001 to OOS-007.
