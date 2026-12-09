# Level-2 spec: S5 Data and platform migration

slug: data-platform-migration
layer: delivery
milestone: M6

description: Use when planning a data or platform migration into Dataverse or Dynamics 365: choose the approach and tooling, set scope, cleansing and archive rules, define reconciliation, or route on-premises Customer Engagement to online.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S5-01 | Migration approach and tooling | body | big bang; phased; trickle; tools: dataflows, Data Factory, Fabric pipelines, custom code | D1 residency: option whose staging store fails D-F7-01 for a country | none known; drafted at M2 |
| D-S5-02 | Migration scope, cleansing, archive rules | body | migrate all; migrate subset and archive; leave in source read-only | D1 residency: archive location fails D-F7-01 for a country | none known; drafted at M2 |
| D-S5-03 | Reconciliation and validation method | body | row counts and checksums; sampling; business totals; full compare | none known; drafted at M2 | none known; drafted at M2 |
| D-S5-04 | Route from on-premises Customer Engagement to online | per-decision | rebuild online with data migration; upgrade then move; keep on-premises | D1 residency: target geography fails D-F7-01 for a country | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Volumes and downtime window | owner | ask |
| Current version and customisations | owner | ask |
| Data model | D-P2-01 | stop |
| Throughput approach | D-P2-06 | assume and label |
| Retention controls | D-F6-02 | ask |
| Acceptance criteria | D-S4-02 | assume and label |
| Environment set | D-P6-01 | stop |
| Residency requirement | D-F7-01 | ask, then label open |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: migration plan with reconciliation checklist (templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Dynamics 365 Customer Engagement (on-premises) | https://learn.microsoft.com/en-us/dynamics365/customerengagement/on-premises/overview | microsoft | source status |
| Dataverse | https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-intro | microsoft | target store |
| Azure Data Factory | https://learn.microsoft.com/en-us/azure/data-factory/introduction | microsoft | tooling |
| Fabric pipelines | https://learn.microsoft.com/en-us/fabric/data-factory/data-factory-overview | microsoft | tooling |
| Dataverse long term retention | https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-retention-overview | microsoft | archive option |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| On-premises Customer Engagement status | semi-stable | no | on-premises page |
| Migration tooling names and status | volatile | no | Data Factory pages |
| Dataverse request limits on load rates | volatile | no | to find |
| Long-term retention limits | volatile | no | retention page |
| Where a staging store holds and backs up migrated data | residency | yes | to find |
| Target Dataverse geography available per country | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | F-PP-029 | unknown | unknown | unknown | unknown | Target geography only; staging and archive stores have no verified record; D-F7-01 sets scope |
| ksa | unknown | unknown | unknown | unknown | unknown | No verified Dataverse record; open for research |

## Scenario seeds
1. Migration for a UAE and a KSA subsidiary through one shared staging store | decision: D-S5-01 | tier: Sonnet | condition: residency-verdict
2. Short downtime window, large volumes, duplicate-running cost against cutover risk | decision: D-S5-01 | tier: Sonnet | condition: trade-off
3. On-premises version and customisation list unknown, yet a route is wanted this week | decision: D-S5-04 | tier: Sonnet | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/data-platform-migration/migration-approaches.md | reference | D-S5-01 | new |
| references/data-platform-migration/reconciliation-methods.md | reference | D-S5-03 | new |
| references/data-platform-migration/D-S5-04.md | reference | D-S5-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S5-01 | S6, X1 | chosen, residency, time |
| D-S5-02 | S6, F2 | chosen, residency, run_cost |
| D-S5-03 | S4, S6 | chosen, depends_on |
| D-S5-04 | S6, X1 | chosen, residency, effort |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded drafting from sources
- Retires or trims old packs: migration packs (2 packs, spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| D-S5-03 reads D-S4-02 and feeds S4: which runs first? | owner | D-S5-03 inputs |
| D-S5-01 tooling overlaps D-A3-02 (Data Factory, Fabric pipelines): where is the line? | owner | D-S5-01 options |
| Residency records: staging stores; Dataverse processing, logs, backup | research | D1 rules, table |
| Rules; request limit page | M2 draft, research | rule_triggers |
