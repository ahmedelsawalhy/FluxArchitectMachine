# Level-2 spec: S1 Pre-sales and proposal

slug: presales-proposal
layer: delivery
milestone: M6

description: Use when reading a tender or brief to decide bid or no-bid, shape the proposed solution outline with its assumptions and exclusions, and choose how to estimate effort and contingency.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S1-01 | Bid or no-bid, and response strategy | body | bid; qualified bid; partner-led bid; no-bid | D1 residency: a requirement the offer cannot meet in a country triggers no-bid | none known; drafted at M2 |
| D-S1-02 | Solution outline, assumptions, exclusions | body | outline by platform route (Power Platform, Dynamics 365 app, Azure custom, existing system); hybrid | D1 residency: no per-country residency assumption, no outline | none known; drafted at M2 |
| D-S1-03 | Estimation method and contingency | body | bottom-up; analogy to past work; size bands; three-point; fixed or risk-based contingency | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Tender or brief text | owner or client | stop |
| Team fit and skills | D-F3-02 | ask |
| Scope boundary draft | D-F1-01 | assume and label |
| Platform route draft | D-P1-01 draft | assume and label |
| Residency requirement draft per country | D-F7-01 draft | ask, then label open |
| Cost basis | D-F2-03 | assume list price, label |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: bid or no-bid memo, proposal outline, estimate sheet (templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | phase names |
| Dynamics 365 Implementation Guide | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/overview | microsoft | estimation guidance |
| Dynamics 365 | https://learn.microsoft.com/en-us/dynamics365/get-started/ | microsoft | product names |
| Licensing and price pages | to find | microsoft | licence assumptions (F2 owns figures) |
| UAE and KSA tender rules | to find | official-issuer | tender conditions (C1, C2 own) |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Success by Design is the current framework name | semi-stable | no | Success by Design page |
| Platforms are offered in a UAE or KSA region | residency | yes | to find |
| Licence names in an outline are current | volatile | no | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | Offer-level only; D-F7-01 sets facets in scope; values come from F7 |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; KSA platform region availability is open |

## Scenario seeds
1. Tender with a fixed price, a short deadline and thin partner capacity, strategic value unclear | decision: D-S1-01 | tier: Sonnet | condition: trade-off
2. Tender says data must stay in the KSA while the draft outline names a platform whose KSA region is not in the facts extract | decision: D-S1-02 | tier: Sonnet | condition: missing-fact
3. Two-page scope, fixed-price request, and two past-work estimate bands that disagree | decision: D-S1-03 | tier: Sonnet | condition: conflict

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/presales-proposal/tender-reading-checklist.md | reference | D-S1-01 | new |
| references/presales-proposal/proposal-outline.md | reference | D-S1-02 | new |
| references/presales-proposal/estimation-bands.md | reference | D-S1-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S1-01 | S2, F1 | chosen, rule_fired, residency, open_questions |
| D-S1-02 | S3, F2 | chosen, residency, depends_on |
| D-S1-03 | F1, F2 | chosen, effort, time, licence_cost |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded drafting from sources
- Retires or trims old packs: none; receives the tender-reading checklist from the business analysis packs (spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| D-F1-01 reads S2 requirements yet feeds S1, which runs first: which draft does S1 read? | owner | D-S1-01 inputs |
| What form do the D-P1-01 and D-F7-01 drafts take outside S3? | M2 draft | D-S1-02 inputs |
| UAE and KSA region availability, licensing and tender source pages | research | D1 rules, sources table |
| Select rules for all three decisions | M2 draft | rule_triggers |
