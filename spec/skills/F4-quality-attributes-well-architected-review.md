# Level-2 spec: F4 Quality attributes and Well-Architected review

slug: quality-attributes-well-architected-review
layer: foundations
milestone: M3

description: Use when setting quality targets (availability, RTO and RPO, performance, scale, accessibility), ranking trade-offs when they conflict, or choosing the Well-Architected review method and recording its verdict for a Power Platform or Azure solution.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F4-01 | Quality targets with measures | body | tiered by criticality; per component; one solution-wide target | none known; drafted at M2 | none known; drafted at M2 |
| D-F4-02 | Trade-off priority when targets conflict | body | rank pillars; weight by criticality; keep sponsor's order | none known; drafted at M2 | none known; drafted at M2 |
| D-F4-03 | Review method, pillar set and verdict | body | Azure Well-Architected; Power Platform Well-Architected; workload guides; combined | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Business criticality | Sponsor | ask |
| Outcome measures | D-F1-02 | ask |
| Non-functional requirements | S2 | assume and label |
| Time and budget envelope | D-F1-03 | ask |
| Platform mix | D-P1-01 | ask |
| Accessibility standard in force | Client, C1, C2 | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: quality target table and review verdict sheet; template new

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Power Platform Well-Architected | https://learn.microsoft.com/en-us/power-platform/well-architected/ | microsoft | pillars, review |
| Azure Well-Architected Framework and workload guides | to find | microsoft | pillars, workload guides |
| Accessibility standard for the client's sector | to find | standard | accessibility target |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Power Platform Well-Architected pillars and review guidance, current | semi-stable | no | Power Platform Well-Architected |
| Azure Well-Architected pillars and workload guide list | semi-stable | no | Azure Well-Architected (to find) |
| In-country DR options in the UAE and KSA, bounding RTO and RPO | residency | yes | to find |
| Accessibility standard and version | stable | no | Standards body (to find) |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | In-country DR options bound D-F4-01 RTO and RPO; open |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same |

## Scenario seeds
1. Sponsor wants top availability, zero data loss and a tight budget, and declines to rank them | decision: D-F4-02 | tier: Opus | condition: trade-off
2. RTO and RPO required for a KSA workload; the facts extract holds no DR option for either country | decision: D-F4-01 | tier: Opus | condition: missing-fact
3. Solution mixes a Power Platform app and an Azure back-end; sponsor asks for one pillar scorecard | decision: D-F4-03 | tier: Sonnet | condition: conflict

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/quality-attributes-well-architected-review/pillar-sets.md | reference | D-F4-03 | new |
| references/quality-attributes-well-architected-review/target-questions.md | reference | D-F4-01 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F4-01 | A9, A7, P2, S4 | chosen, depends_on, open_questions |
| D-F4-02 | F5, S3 | chosen, rule_fired |
| D-F4-03 | S3 | chosen, open_questions, risk |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, review method and target rules from sourced guidance
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Azure Well-Architected and accessibility standard URLs not in inventory | research | Sources table |
| In-country DR options per country (residency record) | research | D-F4-01 RTO and RPO bounds |
| Rules for all three decisions | M2 draft | Rule drafting |
