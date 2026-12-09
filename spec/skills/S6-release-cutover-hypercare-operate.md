# Level-2 spec: S6 Release, cutover, hypercare and operate

slug: release-cutover-hypercare-operate
layer: delivery
milestone: M6

description: Use when planning go-live: choose the cutover plan, rehearsals, rollback criteria and go or no-go rule, the hypercare model and exit criteria, and the release cadence for absorbing platform updates after go-live.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S6-01 | Cutover plan, rehearsals, rollback, go or no-go rule | body | single cutover; phased or pilot-first; parallel run; rehearsal count one, two or three | none known; drafted at M2 | none known; drafted at M2 |
| D-S6-02 | Hypercare model, duration, exit criteria | body | vendor-led; joint; client-led | D1: support access from a country that fails D-F7-01 on support-access | none known; drafted at M2 |
| D-S6-03 | Release cadence and absorbing platform updates | body | follow Microsoft cycle; hold updates until tested; fixed own cadence | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Migration approach and load timings | D-S5-01 | assume and label |
| Acceptance and exit criteria | D-S4-02 | stop |
| Support model | D-F3-03 | ask |
| Service level objectives and alerts | D-A9-04 | assume and label |
| Promotion path and release gates | D-X1-05 | assume and label |
| Residency requirement per country | D-F7-01 | ask, then label open |
| Contractual go-live date and downtime window | owner | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: cutover runbook outline, hypercare plan, release calendar (templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | go-live phase framing |
| Dynamics 365 Implementation Guide | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/overview | microsoft | cutover and hypercare guidance |
| Pipelines in Power Platform | https://learn.microsoft.com/en-us/power-platform/alm/pipelines | microsoft | release gates |
| Release plans and update channels | to find | microsoft | platform update cycle |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Release wave dates and update timing | volatile | no | to find |
| How updates can be deferred or controlled per environment | volatile | no | to find |
| Who at Microsoft can reach a customer environment, from which country | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | Only hypercare support access moves data; D-F7-01 sets facets in scope; values come from F7 |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; open for research |

## Scenario seeds
1. A rehearsal shows load timings over the downtime window while the go-live date is contractual | decision: D-S6-01 | tier: Sonnet | condition: trade-off
2. Hypercare is planned with an offshore vendor team, and the facts extract has no support-access answer for the KSA | decision: D-S6-02 | tier: Sonnet | condition: missing-fact
3. Two sources give different dates for the next platform release wave | decision: D-S6-03 | tier: Haiku | condition: conflict

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/release-cutover-hypercare-operate/cutover-checklist.md | reference | D-S6-01 | new |
| references/release-cutover-hypercare-operate/hypercare-models.md | reference | D-S6-02 | new |
| references/release-cutover-hypercare-operate/release-cadence-options.md | reference | D-S6-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S6-01 | F3 | chosen, risk, depends_on |
| D-S6-02 | F3, A9 | chosen, residency, open_questions |
| D-S6-03 | X1, F3 | chosen, time, depends_on |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded drafting from sources
- Retires or trims old packs: transition and cutover planning (1 pack, spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| The title says operate, yet no decision covers operation beyond D-S6-03: confirm | owner | scope |
| D-S6-02 reads D-F3-03 and feeds F3: is it an input to a later support model review? | owner | feeds table |
| Release plan and update control pages | research | sources, facts |
| Support-access records per country | research | D-S6-02 D1 |
| Rules for all three decisions | M2 draft | rule_triggers |
