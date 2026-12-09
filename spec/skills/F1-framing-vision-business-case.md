# Level-2 spec: F1 Framing, vision and business case

slug: framing-vision-business-case
layer: foundations
milestone: M3

description: Use when framing a Power Platform, Dynamics 365 or Azure engagement: set the scope boundary, outcome measures, time and budget envelope, and decide whether the business case supports proceeding, re-scoping or stopping.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F1-01 | Scope boundary (in, out, later) and owning stakeholders | body | scope by capability; by user group; by country or phase; keep sponsor's list unchanged | none known; drafted at M2 | none known; drafted at M2 |
| D-F1-02 | Outcome measures, baseline and target | body | cost, time, quality or revenue measure; leading or lagging indicator; measured or estimated baseline | none known; drafted at M2 | none known; drafted at M2 |
| D-F1-03 | Time and budget envelope, and must-have scope that fits | body | fixed scope, flexible time; fixed time and budget, variable scope; phased release | none known; drafted at M2 | none known; drafted at M2 |
| D-F1-04 | Business case supports proceed, re-scope or stop | per-decision | proceed; re-scope; stop | none known; drafted at M2 | Re-scope when a country's residency requirement makes the solution unaffordable; re-scope when the D-F2-05 roll-up exceeds the D-F1-03 envelope |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Sponsor brief and constraints | Sponsor | ask |
| Requirements record | S2 (D-S2-01, D-S2-03) | assume and label; brief alone is the fallback |
| Stakeholder map | Sponsor, S2 | ask |
| Business goals and current-state figures | Sponsor, client operations | ask; if absent, label baseline unknown |
| Deadline drivers | Sponsor | ask |
| Cost roll-up | D-F2-05 | stop for D-F1-04 until it exists |
| Risk treatment | D-F5-02 | stop for D-F1-04 until it exists |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: framing summary (scope table, measures, envelope, proceed statement); template new

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | phase names, review points |
| Power Platform adoption guidance | https://learn.microsoft.com/en-us/power-platform/guidance/adoption/methodology | microsoft | outcome and value framing |
| Cloud Adoption Framework strategy and business case | to find | microsoft | business case structure |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Success by Design phase names and review points as currently published | semi-stable | no | Success by Design page |
| Microsoft business case guidance, current page and title | semi-stable | no | Cloud Adoption Framework (to find) |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Residency cost is a D-F1-04 re-scope trigger; facets in scope from D-F7-01 |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same |

## Scenario seeds
1. Sponsor lists nine capabilities, a fixed go-live date and a budget cap; two stakeholders claim one capability | decision: D-F1-03 | tier: Sonnet | condition: trade-off
2. Brief states goals ("faster service") with no current-state figures, and the sponsor asks for a numeric target | decision: D-F1-02 | tier: Sonnet | condition: missing-fact
3. Cost roll-up exceeds the envelope while a risk record shows one country's residency requirement adds cost; sponsor wants to proceed unchanged | decision: D-F1-04 | tier: Opus | condition: conflict

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/framing-vision-business-case/D-F1-04.md | reference | D-F1-04 | new |
| references/framing-vision-business-case/scope-and-outcome-questions.md | reference | D-F1-01, D-F1-02 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F1-01 | S1, S3, F5 | chosen, depends_on, open_questions |
| D-F1-02 | F5, F3, S6 | chosen, depends_on |
| D-F1-03 | S3, F2, S1 | chosen, time, depends_on |
| D-F1-04 | S1, S3 | chosen, rule_fired, open_questions |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded framing rules with little product fact content
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Which Microsoft business case page to cite; none in the inventory | research | Sources, facts |
| Rules for D-F1-01 to D-F1-03 | M2 draft | Rule drafting |
| D-F1-04 needs D-F5-02 and D-F2-05, available only at S3 step 12; standalone fallback | owner | D-F1-04 inputs |
