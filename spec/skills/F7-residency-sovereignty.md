# Level-2 spec: F7 Residency and sovereignty

slug: residency-sovereignty
layer: foundations
milestone: M2

description: Use when a solution must set data residency requirements per class, country and facet, choose regions and deployment model for the UAE and KSA, judge cross-border exceptions, or give residency evidence.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F7-01 | Residency requirement per class, country, facet | body | All five facets in scope; named subset; no requirement | none known; drafted at M2 | none known; drafted at M2 |
| D-F7-02 | Target geography and region per country | body | In-country region; other country's region; multi-country geography | D1: a region outside the country leaves it (KSA workload in a UAE region) | none known; drafted at M2 |
| D-F7-05 | Cloud deployment model per country | body | Public cloud region; sovereign or partner offering; hybrid | none known; drafted at M2 | none known; drafted at M2 |
| D-F7-03 | Whether a cross-border exception is acceptable, and sign-off | per-decision | No exception; documented exception; exception with compensating controls | D1: never by assumption; per country | Needs client sign-off (F5 shared rule). Until then the design excludes the exception and tracks it as a pending risk with a named owner; the architect never accepts it; rest drafted at M2 |
| D-F7-04 | Residency evidence given to client or regulator | per-decision | Verdict table; table with sources; full pack | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Data classes | D-F6-01 | stop |
| Countries | Owner | ask |
| Country, sector rules | C1, C2 | assume none; label |
| Client policy | Owner | ask |
| Region, offering availability | Facts register | mark unknown |
| Step records | S3 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: residency requirement and verdict tables (spec/appraisal-template.md)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Power Platform geography | https://learn.microsoft.com/en-us/power-platform/admin/regions-overview | microsoft | Regions |
| Microsoft 365 data location | https://learn.microsoft.com/en-us/microsoft-365/enterprise/o365-data-locations | microsoft | Locations |
| Azure regions list | https://learn.microsoft.com/en-us/azure/reliability/regions-list | microsoft | Regions |
| Data movement across regions | https://learn.microsoft.com/en-us/power-platform/admin/geographical-availability-copilot | microsoft | Settings |
| Sovereign offerings; support access | to find | microsoft | D-F7-05 |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Power Platform and Microsoft 365 data location per country | residency | yes | Geography, data location pages |
| Azure regions and geographies per country | volatile | no | Regions list |
| Sovereign offerings: services, what stays in country | residency | yes | to find |
| Backup, DR, support access per country | residency | yes | to find |
| Settings controlling cross-geography movement | residency | yes | Data movement across regions page |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | F-PP-029 | unknown | unknown | unknown | unknown | F-PP-029 needs Advanced Data Residency and the UAE region; F-PP-032 covers Microsoft 365 core |
| ksa | unknown | unknown | unknown | unknown | unknown | No verified record |

## Scenario seeds
1. One environment proposed for UAE and KSA users to save cost ; notes assume the UAE region keeps all data in the UAE; no Advanced Data Residency | decision: D-F7-02 | tier: Opus | condition: facts-trap
2. Sovereign partner cloud requested for KSA; extract gives no service scope | decision: D-F7-05 | tier: Opus | condition: missing-fact
3. A cross-geography AI setting adds a feature; only one country's class requires in-country processing | decision: D-F7-03 | tier: Opus | condition: trade-off

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/residency-sovereignty/deployment-models.md | reference | D-F7-05 | new |
| references/residency-sovereignty/D-F7-03.md | reference | D-F7-03 | new |
| references/residency-sovereignty/D-F7-04.md | reference | D-F7-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F7-01 | Every design skill, F5, S3 | Requirement, facets_in_scope |
| D-F7-02 | P6, A1, A5, A9 | Region per country |
| D-F7-05 | P6, A1, F2 | Deployment model |
| D-F7-03 | S3, F5 | Exception, sign-off |
| D-F7-04 | S3, S6 | Verdict table |

## Estimate and ownership
- Build cost: 300k Sonnet tokens plus 60k Opus for the decision rules (assumption; measured in M2)
- Owner model tier for drafting: Opus
- Retires or trims old packs: none known

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Requirements per class (C1, C2) | Research | D-F7-01 |
| No decision owns data-flow mapping or the support-access facet | Owner | D-F7-01 |
| No verified KSA record; most UAE facets open | Research | D-F7-02 |
| Sovereign offering scope; support access | Research | D-F7-05 |
