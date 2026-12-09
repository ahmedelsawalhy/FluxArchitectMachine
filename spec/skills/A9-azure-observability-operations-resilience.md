# Level-2 spec: A9 Observability, operations and resilience

slug: azure-observability-operations-resilience
layer: azure
milestone: M5

description: Use when choosing monitoring and telemetry, the resilience and disaster-recovery strategy, backup and restore per data store, or service level objectives and alerts, with in-country limits for the UAE and KSA.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A9-01 | Monitoring and telemetry design | body | Azure Monitor; Application Insights; central or per-workload workspace; agent monitoring | D1 residency (workspace region) | none known; drafted at M5 |
| D-A9-02 | Resilience and DR strategy | body | zones in region; secondary region; Dataverse and Power Platform DR options; accept no DR | D1 residency (a secondary outside the country is a backup-or-dr exit) | none known; drafted at M5 |
| D-A9-03 | Backup and restore per data store | body | store-native backup; Azure Backup; Dataverse backup and restore; rebuild from source | D1 residency (where copies are held) | none known; drafted at M5 |
| D-A9-04 | SLOs, alert rules, health model | per-decision | SLO per user journey; per-component alerts; health model | none known; drafted at M5 | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| RTO, RPO, availability, performance targets | D-F4-01 | stop |
| Region per country | D-F7-02 | stop |
| Data classes, retention rules | D-F6-01, D-F6-02 | assume and label |
| Components and data stores | step records, D-A7-02 | stop |
| Support model | D-F3-03 | assume and label |
| Residency requirement | D-F7-01 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: resilience and recovery table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure Monitor | https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/overview | microsoft | telemetry |
| Application Insights | https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview | microsoft | APM |
| Log Analytics workspace | https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-workspace-overview | microsoft | workspace region |
| Availability zones | https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview | microsoft | zones |
| Power Platform and Dataverse backup, DR | to find | microsoft | Dataverse DR |
| Azure Backup, Site Recovery | to find | microsoft | backup, failover |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Workspace replication regions for UAE and KSA | volatile | no | Monitor replication page |
| Zones and region pairs: UAE North, UAE Central, Saudi Arabia East | semi-stable | no | reliability pages |
| Where logs, backups and replicas are held; support access | residency | yes | Monitor pages, to find |
| Dataverse and Power Platform backup, DR options, locations | residency | yes | to find |
| Service SLAs for compared options | volatile | no | SLA pages, to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | F-AZ-293 | F-AZ-293 | unknown | F-AZ-293 | unknown | F-AZ-293 holds only with workspace replication on and a UAE secondary (Qatar Central is possible); it covers Azure Monitor Logs only; Dataverse DR open. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | Workspace replication for KSA open. |

## Scenario seeds
1. A KSA workload needs a secondary region; notes use the UAE pair for DR | decision: D-A9-02 | tier: Sonnet | condition: residency-verdict
2. Dataverse and Azure SQL data need one backup design; the client weighs cost against a tight RPO | decision: D-A9-03 | tier: Sonnet | condition: trade-off
3. The brief gives no RTO or RPO; notes assume a high availability figure | decision: D-A9-02 | tier: Haiku | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-observability-operations-resilience/D-A9-04.md | reference | D-A9-04 | new |
| references/azure-services/ cards: Azure Monitor, Application Insights | card | D-A9-01 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A9-01 | S6, F2 | chosen, cost, residency |
| D-A9-02 | F2, S6 | chosen, cost, residency |
| D-A9-03 | S5, S6 | chosen, residency |
| D-A9-04 | S6 | chosen |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product comparison
- Retires or trims old packs: operations, resilience and cost pack; backup and restore content

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Dataverse DR and Azure Backup pages missing from inventory | research | D-A9-02, -03 |
| Does telemetry carry personal data by default | research | D1, D-A9-01 |
| Which backup tooling beyond store-native to compare | M5 draft | D-A9-03 options |
