---
name: azure-integration-messaging
description: Use when a Power Platform or Dynamics 365 solution must exchange data or events with Azure and you must choose the integration service or the messaging service and tier.
---

<!-- Specimen of a source skill (spec/skeleton). It holds two complete decisions of A3, D-A3-02 and D-A3-03; the released A3 also owns D-A3-01, D-A3-04 and D-A3-05. Metadata is in skill.meta.yml. F-AZ-002 and F-AZ-003 are illustrative. -->

# Integration and messaging

Load `common/library-common.md` first if this task has not loaded it. This body adds only what is specific to A3.

## Inputs

| Input | Used for | If missing |
|---|---|---|
| Integration style per interface (D-A3-01) | Both decisions | Stop. Take D-A3-01 first. |
| Delivery model (D-F3-02): who builds and runs the interface | D-A3-02 S3 | Ask. |
| Connectivity per system reached (D-A1-03) | D-A3-02 D2, S4 | Ask. |
| Message purpose: business record to process, or notice of a change | D-A3-03 S1, S3, S4 | Ask; stop if still unclear. |
| Ordering, once-only processing, transactions | D-A3-03 D2 | Assume "needed" for financial, case or order records; label it. |
| Consumers, and whether each must receive every message | D-A3-03 S3, options | Ask. |
| Replay from a point in time | D-A3-03 S2 | Assume "not needed" and label it. |
| Volume and peak rate | D-A3-02 S4, D-A3-03 S2, run cost | Assume a range from the requirement; label it. |
| Logic beyond mapping and routing | D-A3-02 S2 | Ask. |
| Classification, countries in scope, requirement and region per country | Residency check, D1 | Stop; take them from F7. |
| Contract prices | Run and licence cost | Register list prices, else unknown. Never estimate. |

## Decisions

### D-A3-02 Choose the integration service per interface

Run once per interface whose style (D-A3-01) is synchronous API, batch or file, or a workflow between systems.

**Disqualify (apply all, in order)**

- **D1.** Residency: an option with `meets_requirement: no` for a country, judged on that country's facets in scope, is out
  for that country (library-common, section 2).
- **D2.** If D-A1-03 requires private connectivity to a system, an option whose service card fact shows it cannot reach a
  private endpoint is out. With no such fact, keep the option and raise an open question.

**Select (first match wins)**

- **S1.** The interface moves data in bulk on a schedule (style batch or file): **Data Factory pipeline**, or a **Fabric
  pipeline** if the team's data platform is already Fabric.
- **S2.** The interface needs logic beyond mapping and routing: **Functions**.
- **S3.** The interface starts from a Dataverse or Microsoft 365 event and D-F3-02 gives it to makers in the business:
  **Power Automate cloud flow**.
- **S4.** Volume is low or bursty and no system needs private connectivity: **Logic Apps Consumption**.
- **Default.** **Logic Apps Standard**: it suits steady volume, private connectivity and source-controlled deployment.

**Options**

| Option | Fit criteria | Disqualifiers |
|---|---|---|
| Power Automate cloud flow | Maker-owned; Dataverse or Microsoft 365 trigger; connectors exist | D1; D2 |
| Logic Apps Consumption | Low or bursty volume; public endpoints; pay per run | D1; D2 |
| Logic Apps Standard | Steady volume; private connectivity; deployed from source control | D1; D2 |
| Functions | Custom logic, transformation or protocol | D1; D2 |
| Data Factory or Fabric pipeline | Scheduled bulk copy or transformation | D1; D2 |

Load `azure-services/logic-apps.md` when a Logic Apps option is chosen.

### D-A3-03 Choose the messaging service and tier

Run once per interface whose style (D-A3-01) is messaging or events.

**Disqualify (apply all, in order)**

- **D1.** Residency: as D1 of D-A3-02.
- **D2.** If records must be processed in order, an option whose delivery fact says order is not guaranteed is out for that
  record traffic: Event Grid, {{F:F-AZ-003}}. An option with no ordering fact stays, with an open question.

**Select (first match wins)**

- **S1.** The interface carries both business records and notices: **Event Grid for notices plus Service Bus for records**.
  Appraise it against Service Bus alone: is the benefit worth running two services?
- **S2.** Events form a high-volume stream (telemetry, activity logs) and consumers must replay from a point in time:
  **Event Hubs**.
- **S3.** Messages carry business records: **Service Bus**, a queue for one consumer, a topic with subscriptions for several.
- **S4.** Messages are notices, each consumer fetches the details it needs, and order does not matter: **Event Grid**.
- **Default.** **Service Bus queue**: it holds each message until a consumer settles it.

**Tier.** Pick the lowest tier whose card facts meet every stated need (private endpoints, message size, an in-country
geo-replication target, throughput isolation). A need with no card fact is an open question; never move up a tier on a
guess. Service Bus status is {{F:F-AZ-001}}.

**Options**

| Option | Fit criteria | Disqualifiers |
|---|---|---|
| Service Bus queue | One consumer; records processed once and in order; dead-letter handling | D1 |
| Service Bus topic | Several consumers each need every record; filtering per consumer | D1 |
| Event Grid topic | Notices to many subscribers; push delivery; order not needed | D1; D2 |
| Event Hubs | High-volume stream; replay from a time offset; many readers | D1; D2 once it has an ordering fact |
| Event Grid plus Service Bus | Both records and notices on one interface | D1 for either service |

Load `messaging-comparison.md` only when the team proposes another service (for example Storage queues). Load
`azure-services/service-bus.md` when Service Bus is chosen.

## Residency check

Follow library-common, section 2. Residency facts per option:

- Service Bus: {{F:F-AZ-002}}. Controlling settings: namespace region, geo-replication secondary region.
- Every other option: no residency fact yet. Every facet is `unknown`, with one open question per option.
- Power Automate: check flow run history (logged) and connector traffic (processed) separately.
- Event Grid plus Service Bus takes the worse verdict of the two, per country.

## Appraisal

Follow library-common, section 4. Benefit drivers: no lost or duplicated records, ordering, fan-out, replay, operational
load, fit with the team that runs it. Usual critical path: network review, one host per country. No list price is
registered yet: write `unknown (OQ-n)` naming the price, region and unit.

## Output

1. One decision record per decision per interface.
2. The **integration design note**, per interface:
   - service and tier chosen, and the rule that fired;
   - entities and their names (workflows, functions, pipelines, queues, topics, subscriptions, event hubs);
   - message contract: schema, size, correlation ID, fields carrying classified data;
   - placement per country: region, replication setting, log destination;
   - identity: managed identity per producer and consumer, no shared keys;
   - failure handling: retries, dead-letter or undelivered events, who replays them;
   - monitoring: alerts, and where logs are held per country.

## Done check

Common done check, then:

- [ ] Each interface has a record for each decision that applies to its style.
- [ ] A messaging choice names its tier; each tier need has a card fact or an open question.
- [ ] The note's placement matches the region each verdict assumed.

## Escalate when

Common escalations, and when:

- an interface needs a transaction across Dataverse and an Azure service;
- private connectivity is required and no surviving option has a fact showing it.

## Capability switch

Follow library-common, section 5. Always re-verify F-AZ-002.
