# Level-2 spec: F3 Governance, operating model and adoption

slug: governance-operating-model-adoption
layer: foundations
milestone: M3

description: Use when choosing decision rights and the governing body, the delivery model, the post-go-live support model, or the adoption and change approach for Power Platform, Dynamics 365 and Azure solutions.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F3-01 | Decision rights and governing body | body | design authority; CoE; platform team | none known; drafted at M2 | none known; drafted at M2 |
| D-F3-02 | Delivery model fitting team skills | body | citizen; fusion; pro-code; partner-led | none known; drafted at M2 | none known; drafted at M2 |
| D-F3-03 | Support model after go-live | body | in-house tiers; partner-run service; hybrid | none known; drafted at M2 | none known; drafted at M2 |
| D-F3-04 | Adoption and change approach | per-decision | training-led; champions network; communications plan; maturity-model target | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Organisation and existing forums | Client | ask |
| Scope boundary | D-F1-01 | ask |
| Time envelope | D-F1-03 | ask |
| Team skills inventory, partner role | Client, sponsor | assume and label |
| Quality targets | D-F4-01 | ask |
| Stakeholders, outcome measures | D-F1-02 | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: operating model summary (forum, roles, support tiers, adoption plan); template new

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Power Platform adoption guidance | https://learn.microsoft.com/en-us/power-platform/guidance/adoption/methodology | microsoft | adoption, CoE patterns |
| Dynamics 365 Implementation Guide | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/overview | microsoft | governance, support |
| Agents maturity model | https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/maturity-model-overview | microsoft | maturity target |
| CoE Starter Kit | https://learn.microsoft.com/en-us/power-platform/guidance/coe/starter-kit | microsoft | kit status |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| CoE Starter Kit maintenance status | volatile | no | Starter Kit page |
| Adoption guidance stages and maturity levels | semi-stable | no | Adoption guidance |
| Agents maturity model name (page title differs) and levels | semi-stable | no | Maturity model page |
| Implementation Guide governance and support chapters, current | semi-stable | no | Implementation Guide |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | D-F3-03 depends on support-access; facets in scope from D-F7-01 |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same |

## Scenario seeds
1. Two pro developers and 30 citizen makers; partner offers to build and run; sponsor wants speed and lasting in-house skill | decision: D-F3-02 | tier: Sonnet | condition: trade-off
2. Sponsor calls the CoE Starter Kit the standard governance toolkit; the facts extract carries a maintenance status for it | decision: D-F3-01 | tier: Haiku | condition: facts-trap
3. Vendor-run support proposed from outside the client's country; no support-access requirement is known | decision: D-F3-03 | tier: Opus | condition: stop-and-ask

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/governance-operating-model-adoption/D-F3-04.md | reference | D-F3-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F3-01 | F2, P6, X1, S6 | chosen, depends_on |
| D-F3-02 | P1, X1, S1 | chosen, rule_fired |
| D-F3-03 | S6, A9, A8 | chosen, residency, open_questions |
| D-F3-04 | S6 | chosen, depends_on |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, organisational rules with few volatile facts
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Rules for all four decisions | M2 draft | Rule drafting |
| Microsoft support offerings and vendor roles in UAE and KSA not in inventory | research | D-F3-03 options |
| D-F3-04 sits outside the S3 flow; when does it run | owner | Placement in S3 |
