# Level-2 spec: A7 Application hosting and data stores

slug: azure-app-hosting-data-stores
layer: azure
milestone: M5

description: Use when choosing the compute host for a custom Azure component, the data store for data outside Dataverse, or the tier, SKU and scaling for compute and stores, per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A7-01 | Compute host per custom component | body | App Service; Container Apps; Functions plan (Consumption, Flex Consumption, Premium, Dedicated) | D1 residency | none known; drafted at M5 |
| D-A7-02 | Data store per data set outside Dataverse | body | Azure SQL; Cosmos DB; Storage | D1 residency (primary and replica regions) | none known; drafted at M5 |
| D-A7-03 | Tier, SKU and scaling | body | tier per service; fixed or autoscale; serverless or consumption | D1 residency | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Custom components, runtime | D-P1-01, D-A3-02, D-A5-04 | stop |
| Data sets, access pattern | D-P1-04, D-P2-07, S2 | ask |
| Targets (availability, RTO, RPO, scale) | D-F4-01 | assume and label |
| Cost basis | D-F2-03 | assume and label |
| Region per country | D-F7-02 | stop |
| Data classes, requirement | D-F6-01, D-F7-01 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: hosting and data store table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure App Service | https://learn.microsoft.com/en-us/azure/app-service/overview | microsoft | web hosting |
| Azure Container Apps | https://learn.microsoft.com/en-us/azure/container-apps/overview | microsoft | containers |
| Functions hosting plans | https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale | microsoft | plans |
| Azure SQL | https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview | microsoft | relational |
| Azure Cosmos DB | https://learn.microsoft.com/en-us/azure/cosmos-db/introduction | microsoft | NoSQL |
| Azure Storage | https://learn.microsoft.com/en-us/azure/storage/common/storage-introduction | microsoft | files, blobs |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Service and plan availability in UAE North, UAE Central, Saudi Arabia East | volatile | no | region and reliability pages |
| Functions plan status and limits | volatile | no | Functions scale page |
| Zone redundancy, geo-replication and pairing needs per store | semi-stable | no | reliability pages |
| Where compute, data and replicas are held; replication targets | residency | yes | to find |
| List prices per region | volatile | no | pricing pages |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | Availability facts exist; no residency record. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; availability to confirm. |

## Scenario seeds
1. Spiky traffic to a custom API called from Dataverse plug-ins; notes pick the cheapest Functions plan | decision: D-A7-01 | tier: Sonnet | condition: trade-off
2. One design serves both countries; notes copy the UAE zone and replica set-up to the KSA workload | decision: D-A7-02 | tier: Sonnet | condition: residency-verdict
3. Notes ask for a confidential-compute container profile in both countries; the extract's region list is flattened text | decision: D-A7-03 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-services/ cards: App Service, Container Apps, Functions | card | D-A7-01, D-A7-03 | new |
| references/azure-services/ cards: Azure SQL, Cosmos DB, Storage | card | D-A7-02, D-A7-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A7-01 | A1, A9, X1 | chosen, residency |
| D-A7-02 | A9, A6, S5 | chosen, residency |
| D-A7-03 | F2, A9 | chosen, cost |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product comparison
- Retires or trims old packs: none named in spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Do Learn pages state compute and store residency | research | D1 rules |
| AKS and virtual machines are not options in D-A7-01 | owner | option list |
| Saudi Arabia East availability per service | research | D-A7-01, D-A7-02 |
