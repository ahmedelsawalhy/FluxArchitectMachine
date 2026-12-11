Recommended option: a Service Bus queue between the business application and the finance system, because it keeps the order and retries while the finance system is down.

Rejected options:
- Direct calls: no retry while the finance system is down.
- Event Grid: ordering is not guaranteed.

Residency per country (stored, processed, logged, backup-or-dr, support-access):
- UAE: stored unknown, processed unknown, logged unknown, backup-or-dr unknown, support-access unknown; basis: the extract gives no UAE residency record.
- KSA: stored unknown, processed unknown, logged unknown, backup-or-dr unknown, support-access unknown; basis: the client's rule is not stated.

Benefit H; build effort M (assumption); time 4 to 6 weeks (assumption); run cost and licence cost unknown, as the extract gives no price. Direct calls, by comparison: benefit L, build effort S (assumption).

Facts used: F-AZ-001, Service Bus is current and fully managed, checked 2026-12-08.

Open questions:
- What is the KSA in-country rule for invoices? Owner: the client's data protection lead.
