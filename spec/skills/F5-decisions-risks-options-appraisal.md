# Level-2 spec: F5 Decisions, risks and options appraisal

slug: decisions-risks-options-appraisal
layer: foundations
milestone: M2

description: Use when a design step must compare options on the shared appraisal table, record each risk and assumption with a treatment and owner, or decide which decisions become ADRs and in what status.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F5-01 | Appraisal scoring rule and disqualifiers | body | Weighted score; disqualify then rank by owner priority; unweighted table, no total | D1: residency result that breaks D-F7-01 for any country disqualifies the option | none known; drafted at M2 |
| D-F5-02 | Treatment and owner per risk and assumption | body | Accept; mitigate; transfer; avoid | D1: unknown residency cannot be treated as an assumption; it is a risk with an owner | Shared residency rule, which the other specs point to: an unknown or unconfirmed residency fact gets the verdict "not confirmed". Only a named client owner can accept it, in writing, for that country, stating the date and exactly what is accepted; the solution architect cannot accept it for the client. An acceptance covers only the facts it names, and is re-checked when Microsoft confirms or changes a named fact or the fact's recheck date passes; rest drafted at M2 |
| D-F5-03 | Which decisions become ADRs, and status | body | ADR for every decision; ADR above a threshold; record only | D1: an ADR that drops the per-country residency verdict is not valid | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Owner priorities (benefit, time, cost, risk) | Owner | stop and ask; never assume weights |
| Trade-off priority when targets conflict | D-F4-02 | assume and label, then raise as open question |
| Step records with risks and open questions | S3 | stop; nothing to treat |
| Residency requirement per country | D-F7-01 | assume nothing; mark residency fit open |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: appraisal table, risk and assumption register, ADR (spec/appraisal-template.md sections 5.1 to 5.3)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Power Platform Well-Architected | https://learn.microsoft.com/en-us/power-platform/well-architected/ | microsoft | Trade-off wording |
| Azure Architecture Center, ADR guidance | to find | microsoft | ADR fields and statuses |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| ADR practice and recommended fields in Microsoft guidance | stable | no | Azure Architecture Center ADR page |
| How Microsoft frames trade-offs between pillars | semi-stable | no | Well-Architected trade-offs page |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | F5 applies D-F7-01, never sets it |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same; facets in scope come from D-F7-01 |

## Scenario seeds
1. Three options serve both countries; the cheapest has an open processed facet for one country and the highest-benefit one is slower; owner ranks time first | decision: D-F5-01 | tier: Sonnet | condition: trade-off
2. A step record states a residency assumption for one country that no source supports; the register shows the facet as unknown | decision: D-F5-02 | tier: Sonnet | condition: conflict
3. Twelve records arrive; one supersedes an accepted ADR and the exception sign-off for one country is absent | decision: D-F5-03 | tier: Opus | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/decisions-risks-options-appraisal/appraisal-table.md | reference | D-F5-01 | new |
| references/decisions-risks-options-appraisal/risk-register.md | reference | D-F5-02 | new |
| references/decisions-risks-options-appraisal/adr-template.md | reference | D-F5-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F5-01 | Every design skill, S3 | Scoring rule, disqualifier list, effort scale |
| D-F5-02 | F1, S3, S6 | Treatment, owner, open residency risks |
| D-F5-03 | S3, S6 | ADR list, status, per-country verdict |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, method and templates already frozen at M0.1
- Retires or trims old packs: none known; spec/disposition.md decides

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| ADR threshold (cost, risk or residency level) | Owner | D-F5-03 options |
| Microsoft ADR guidance URL | Research | Sources table |
| Who may own a risk in a client engagement | Owner | D-F5-02 rules |
