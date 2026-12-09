# Level-2 spec: S3 Design a solution

slug: design-a-solution
layer: delivery
milestone: M2

description: Use when designing a solution end to end: choose which design steps apply and how deep, loop back on a disqualifier, assemble the documentation set, and give the readiness verdict with open questions, per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S3-01 | Which steps apply, and design depth | body | per step: outline, standard or full depth; not-applicable | D1: steps 1a to 1d, 2, 9, 12, 13 cannot be not-applicable | none known; drafted at M2 |
| D-S3-02 | Loop back, and to which step | body | loop to earliest cause; re-run with next-best option; re-scope via F1; escalate; continue | D1 residency: continue is out when every option has meets_requirement no for a country; dropping a compliant item to save money is out | s3-flow causes: earliest cause; largest cost item; re-open D-P6-02 or D-P6-03; escalate after two loop-backs. Order at M2. A largest cost item that also meets a residency requirement stays: show the overrun, ask the owner to raise the budget or cut scope elsewhere |
| D-S3-03 | Documentation set and views for the audience | per-decision | ADR log and records only; design document with views; client evidence pack | D1: a set without the D-F7-04 residency evidence | none known; drafted at M2 |
| D-S3-04 | Ready for build, with open questions | body | ready; ready with accepted open questions; not ready | D1: verdict per country; "ready with accepted open questions" needs written client acceptance (F5 shared rule) of every open residency item for that country, else that country is "not ready" while the other can be ready | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Requirements record | D-S2-01, D-S2-03 | assume from brief, gaps labelled |
| Scope and envelope | D-F1-01, D-F1-03 | assume and label |
| Appraisal rule | D-F5-01 | stop |
| Step records with depends_on | each step | stop |
| ADR statuses and review verdict | D-F5-03, D-F4-03 | ask |
| Audience for the design | owner | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: integrated design document and readiness verdict (spec/s3-flow.md; templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | design phase framing |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Product names in the design are current, by alias map | semi-stable | no | owning skills' pages |
| Each service in the design has a residency record inside 60 days | residency | yes | owning skills' pages |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | S3 holds step records, not values; D-F7-01 sets facets in scope; verdict is the worst among them |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; judged per s3-flow |

## Scenario seeds
1. Every option for one step has meets_requirement no for the KSA but yes for the UAE, the earliest cause is two steps back, and one loop-back on it has already run | decision: D-S3-02 | tier: Opus | condition: residency-verdict
2. Cost roll-up exceeds the envelope and the largest cost item is also the item that meets the UAE requirement | decision: D-S3-02 | tier: Opus | condition: trade-off
3. All steps have records, two KSA facets are unknown, and the owner asks for a ready verdict today | decision: D-S3-04 | tier: Sonnet | condition: stop-and-ask

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/design-a-solution/step-routing-table.md | reference | D-S3-01 | new |
| references/design-a-solution/loop-back-causes.md | reference | D-S3-02 | new |
| references/design-a-solution/D-S3-03.md | reference | D-S3-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S3-01 | every design skill | chosen, rule_fired |
| D-S3-02 | every design skill, F7, F1 | chosen, depends_on, residency |
| D-S3-03 | S4, S6, X1 | chosen, depends_on |
| D-S3-04 | S4, S5, S6, F1 | chosen, residency, open_questions |

## Estimate and ownership
- Build cost: 300k Sonnet tokens plus 60k Opus for the decision rules (assumption; measured in M2)
- Owner model tier for drafting: Opus
- Retires or trims old packs: none (spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Step 7 applies only after D-P1-03 (step 2): how does D-S3-01 re-run when a later record changes applicability? | M2 draft | D-S3-01 rules |
| What do outline, standard and full depth mean per step? | M2 draft | D-S3-01 options |
| 108,220-token run ceiling rests on 420 tokens per decision section | research | build cost |
| Views list | M2 draft | D-S3-03 rules |
