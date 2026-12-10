# Level-2 spec: F2 Cost, licensing and capacity

slug: cost-licensing-capacity
layer: foundations
milestone: M3

description: Use when choosing licence models, capacity entitlements, the cost basis, FinOps controls or a cost-optimised configuration for Power Platform, Dynamics 365 and Azure solutions, including regional price differences for the UAE and KSA.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F2-01 | Licence model per population and component | body | per user; per app; pay-as-you-go; Copilot Credits; existing Microsoft 365 entitlements | none known; drafted at M2 | none known; drafted at M2 |
| D-F2-02 | Capacity entitlements to buy | per-decision | Dataverse storage; credit packs; Power BI or Fabric; request add-ons | none known; drafted at M2 | none known; drafted at M2 |
| D-F2-03 | Cost basis for appraisal | body | list or contract price; currency; region; term; commitments | none known; drafted at M2 | Take prices for the region each country deploys to |
| D-F2-04 | FinOps controls | per-decision | Azure budgets and tags; Power Platform billing policies; report-only | none known; drafted at M2 | none known; drafted at M2 |
| D-F2-05 | Cost-optimised configuration from the roll-up | body | licence mix; tiers; commitments; keep design unchanged | none known; drafted at M2 | Cost each country's deployment separately |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| User counts, usage profile | S2, sponsor | ask |
| Existing agreements | Client | ask; else assume none, label |
| Platform choice | D-P1-01 | ask |
| Volumes, growth | P2, P5, A6 | assume and label |
| Contract prices | Client | assume list, label |
| Operating model, subscriptions | D-F3-01, D-A1-01 | ask |
| Step cost fields | S3 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: per-country cost and licence summary; template new

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Licensing FAQ | https://learn.microsoft.com/en-us/power-platform/admin/powerapps-flow-licensing-faq | microsoft | plans, requests, entitlements |
| Pay-as-you-go plan | https://learn.microsoft.com/en-us/power-platform/admin/pay-as-you-go-overview | microsoft | plan status |
| Copilot Studio billing | https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing | microsoft | Copilot Credits |
| Dataverse capacity | https://learn.microsoft.com/en-us/power-platform/admin/capacity-storage | microsoft | storage |
| Azure pricing, Cost Management, Fabric capacity | to find | microsoft | prices, budgets |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Pay-as-you-go plan status (pages differ) | volatile | no | Overview, FAQ |
| Plan names (per user renamed Premium), prices | volatile | no | Licensing FAQ |
| Copilot Credits unit, pack sizes | volatile | no | Billing page |
| Dataverse storage entitlements, prices | volatile | no | Capacity page |
| Request limits and add-ons | volatile | no | Licensing FAQ |
| Azure and Fabric regional prices | volatile | no | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Prices follow the D-F7-02 region |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same |

## Scenario seeds
1. Client holds Microsoft 365 seats for 400 users; 60 use one premium-feature app; an external agent is planned | decision: D-F2-01 | tier: Sonnet | condition: trade-off
2. Extract gives two statuses for the pay-as-you-go plan; client wants a pilot costed on it | decision: D-F2-01 | tier: Haiku | condition: conflict
3. Costing requested for a KSA deployment; extract holds only another region's list price | decision: D-F2-03 | tier: Sonnet | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/cost-licensing-capacity/licence-options.md | reference | D-F2-01 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F2-01 | F1, S1, S3 | chosen, licence_cost, depends_on |
| D-F2-02 | F1, P2, P5, A6 | chosen, run_cost, licence_cost |
| D-F2-03 | F5, every design skill | chosen, run_cost, licence_cost |
| D-F2-04 | A1, F3, A9 | chosen, depends_on |
| D-F2-05 | F1, S3 | chosen, run_cost, licence_cost, rule_fired |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, rules rest on sourced licensing facts
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| D-F2-02, D-F2-04 read P2, P5, A6, A1 yet feed them | owner | Catalogue Feeds column |
| Do billing or entitlements differ by region for UAE or KSA | research | D-F2-01 rules |
| Azure pricing and Fabric capacity pages not in inventory | research | Sources |
