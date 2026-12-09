# Level-2 spec: A6 Data and analytics

slug: azure-data-analytics
layer: azure
milestone: M5

description: Use when choosing the analytics platform, how Dataverse data reaches it, the reporting approach, or the catalogue and lineage approach, for a solution serving the UAE, the KSA or both.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A6-01 | Analytics platform | body | Fabric; Power BI alone; existing platform | D1 residency | none known; drafted at M5 |
| D-A6-02 | Dataverse data to analytics | body | Link to Fabric; Link to data lake; dataflows; direct query | D1 residency | none known; drafted at M5 |
| D-A6-03 | Reporting approach | body | in-app charts and dashboards; Power BI reports; embedded analytics | none known; drafted at M5 | none known; drafted at M5 |
| D-A6-04 | Catalogue and lineage | per-decision | Purview Data Map and catalogue; no catalogue; existing catalogue | D1 residency | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Reporting needs, audiences, latency | S2 requirements record | ask |
| Licence model | D-F2-01 | assume and label |
| Operational store, data model | D-P1-04, D-P2-01 | stop |
| App types | D-P1-02 | assume and label |
| Data classes, residency requirement | D-F6-01, D-F7-01 | stop |
| Region per country | D-F7-02 | stop |
| Existing estate | client | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: analytics data-flow table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Microsoft Fabric | https://learn.microsoft.com/en-us/fabric/get-started/microsoft-fabric-overview | microsoft | platform |
| Power BI | https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview | microsoft | reports |
| Power BI embedded analytics | https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedding | microsoft | embedding |
| Link to Microsoft Fabric | https://learn.microsoft.com/en-us/power-apps/maker/data-platform/azure-synapse-link-view-in-fabric | microsoft | Dataverse route |
| Synapse Link for Dataverse | https://learn.microsoft.com/en-us/power-apps/maker/data-platform/azure-synapse-link-synapse | microsoft | Dataverse route, naming |
| Purview Data Map | https://learn.microsoft.com/en-us/purview/data-map | microsoft | lineage |
| Purview Unified Catalog | https://learn.microsoft.com/en-us/purview/unified-catalog | microsoft | catalogue status |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Fabric and Power BI home region rule, capacity regions, Multi-Geo | residency | yes | Fabric region pages |
| Fabric features in UAE and KSA regions | volatile | no | Fabric region page |
| Where Link copies and dataflow outputs land | residency | yes | Link pages |
| Link to Fabric against Link to data lake: names, status | volatile | no | Link pages |
| Purview Data Map and Unified Catalog status, dates | volatile | no | Purview pages |
| Where catalogue metadata and lineage are held | residency | yes | to find |
| Copilot in Fabric processing location | residency | yes | Fabric Copilot page |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | F-PP-190 | unknown | unknown | unknown | Covers Copilot in Fabric only; rest open. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | No KSA row in that source; capacity availability open. |

## Scenario seeds
1. Operational reports on Dataverse data; the team holds Power BI licences; notes want every table copied to a lakehouse | decision: D-A6-02 | tier: Sonnet | condition: trade-off
2. One tenant serves both countries; notes assume the tenant home region equals the deployment country; the register words the home-region rule two ways | decision: D-A6-01 | tier: Opus | condition: residency-verdict
3. Notes name Purview Data Map and Synapse Link as an older pack does | decision: D-A6-04 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-data-analytics/D-A6-04.md | reference | D-A6-04 | new |
| references/azure-services/ cards: Fabric, Power BI, Purview | card | D-A6-01, -02, -04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A6-01 | F2, A9 | chosen, cost, residency |
| D-A6-02 | P2, F2 | chosen, residency |
| D-A6-03 | P1, F2 | chosen, cost |
| D-A6-04 | F6, A8 | chosen, residency |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product comparison
- Retires or trims old packs: none named in spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Purview Data Map status differs between inventory and register | research | D-A6-04 options |
| Fabric capacity regions for KSA | research | D1, D-A6-01 |
| D-A6-03 feeds P1, D-A6-04 feeds F6; both run earlier than step 4 | owner | step order |
