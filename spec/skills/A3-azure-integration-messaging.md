# Level-2 spec: A3 Integration and messaging

slug: azure-integration-messaging
layer: azure
milestone: M2

description: Use when choosing integration style and service per interface, messaging service and tier, reliability patterns, Dataverse event routing to Azure, or notification services for email, SMS and voice, per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A3-01 | Integration style | body | synchronous API; messaging; events; batch or file | none known; drafted at M2 | none known; drafted at M2 |
| D-A3-02 | Integration service | body | Power Automate; Logic Apps Consumption; Logic Apps Standard; Functions; Data Factory; Fabric pipelines | D1 residency | none known; drafted at M2 |
| D-A3-03 | Messaging service and tier | body | Service Bus; Event Grid; Event Hubs | D1 residency; D2: private network required rules out the cheaper Service Bus tier (fact cited at M2) | Recommend the higher tier and show the extra cost; rest drafted at M2 |
| D-A3-04 | Reliability pattern | per-decision | retries; dead-lettering; idempotency; ordering | none known; drafted at M2 | none known; drafted at M2 |
| D-A3-05 | Dataverse events to Azure | per-decision | service endpoint; webhook; flow | none known; drafted at M2 | none known; drafted at M2 |
| D-A3-06 | Notification service | per-decision | Power Automate connectors; Azure Communication Services; third-party platform | D1 residency; no reach to required national numbers | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Interfaces, volumes, ordering | S2 | ask |
| Targets, team skills, connectivity | D-F4-01, D-F3-02, D-A1-03 | assume and label |
| Dataverse logic, apps, language | D-P2-04, D-P1-05, D-P1-07 | assume and label |
| Region per country | D-F7-02 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: interface table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure Service Bus | https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview | microsoft | tiers |
| Azure Event Grid | https://learn.microsoft.com/en-us/azure/event-grid/overview | microsoft | events |
| Azure Event Hubs | https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-about | microsoft | streaming |
| Azure Logic Apps | https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-overview | microsoft | workflows |
| Azure Functions | https://learn.microsoft.com/en-us/azure/azure-functions/functions-overview | microsoft | code |
| Azure Data Factory | https://learn.microsoft.com/en-us/azure/data-factory/introduction | microsoft | batch |
| Fabric Data Factory | https://learn.microsoft.com/en-us/fabric/data-factory/data-factory-overview | microsoft | pipelines |
| Azure Communication Services | https://learn.microsoft.com/en-us/azure/communication-services/overview | microsoft | email, SMS, voice |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Messaging tier features, limits, preview features | volatile | no | Service Bus, Event Grid pages |
| Data Factory status against Fabric Data Factory | volatile | no | both pages |
| Retiring Communication Services; reach to UAE and KSA numbers | volatile | no | ACS page, to find |
| Where messaging and integration services store, replicate and process data | residency | yes | to find |
| Where notification content and logs are held | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | No verified record. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE. |

## Scenario seeds
1. Ordered, reliable messages from Dataverse to an ERP over private networking; the notes plan Service Bus Standard tier with a private endpoint to save cost | decision: D-A3-03 | tier: Sonnet | condition: trade-off
2. SMS and email to citizens in both countries; content and logs stay in country; notes assume national number reach | decision: D-A3-06 | tier: Sonnet | condition: residency-verdict
3. Notes replace Azure Data Factory as retired, for a nightly file interface | decision: D-A3-02 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-integration-messaging/D-A3-04, -05, -06.md | reference | those decisions | new |
| references/azure-services/ cards: Service Bus, Event Grid, Event Hubs, Logic Apps, Functions, Data Factory, Communication Services | card | D-A3-02, -03, -06 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A3-01 | A4, A7, P4 | chosen |
| D-A3-02 | P4, A7, X1 | chosen, residency |
| D-A3-03 | A9, F2 | chosen, cost |
| D-A3-04 | A9, S4 | chosen |
| D-A3-05 | P2, A9 | chosen |
| D-A3-06 | P4, F2, A9 | chosen, cost |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet
- Retires or trims old packs: integration architecture pack

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Do Learn pages state messaging residency | research | D1 rules |
