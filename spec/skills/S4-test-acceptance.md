# Level-2 spec: S4 Test and acceptance

slug: test-acceptance
layer: delivery
milestone: M6

description: Use when planning how a Power Platform, Dynamics 365 or Azure solution will be tested and accepted: choose test levels and tools, set acceptance and exit criteria, and decide what test data may be used and where.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S4-01 | Test strategy, levels and tools | body | manual scripted; automated UI; automated API and plug-in tests; performance and load tests; agent evaluation sets | none known; drafted at M2 | none known; drafted at M2 |
| D-S4-02 | Acceptance and exit criteria | body | per-requirement sign-off; business scenario acceptance; defect-threshold exit; combined | none known; drafted at M2 | none known; drafted at M2 |
| D-S4-03 | Test data approach | body | synthetic; masked copy; production copy | D1 residency: production copy into a non-production environment that fails D-F7-01 for a country | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Quality targets | D-F4-01 | stop |
| ALM tooling and environments | D-X1-01, D-P6-01 | assume and label |
| Threat model | D-A8-01 | assume and label |
| Requirement set and priorities | D-S2-01 | stop |
| Data classes | D-F6-01 | ask |
| Residency requirement per country | D-F7-01 | ask, then label open |
| Accepted design | D-S3-04 | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: test strategy and acceptance criteria sheet (templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Pipelines in Power Platform | https://learn.microsoft.com/en-us/power-platform/alm/pipelines | microsoft | release gates between test stages |
| Dataverse capacity storage | https://learn.microsoft.com/en-us/power-platform/admin/capacity-storage | microsoft | cost of copying data to test environments |
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | test phase framing |
| Power Platform and Azure test tooling pages | to find | microsoft | tool names and status |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Current names and statuses of test tools named in options | volatile | no | to find |
| Test environment types and capacity cost of a copy | semi-stable | no | capacity storage page |
| Where a copy loaded into a non-production environment is held and backed up | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | Only D-S4-03 moves data; D-F7-01 sets facets in scope; values come from F7 |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; open until test environment geography is known |

## Scenario seeds
1. Go-live date is fixed and the test window fits either full regression or load testing, not both | decision: D-S4-01 | tier: Sonnet | condition: trade-off
2. Client wants production records of KSA customers copied into a shared non-production environment whose geography is not in the facts extract | decision: D-S4-03 | tier: Sonnet | condition: missing-fact
3. The facts extract lists a test tool under a former name while a current page uses another | decision: D-S4-01 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/test-acceptance/test-levels-and-tools.md | reference | D-S4-01 | new |
| references/test-acceptance/acceptance-criteria-patterns.md | reference | D-S4-02 | new |
| references/test-acceptance/test-data-options.md | reference | D-S4-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S4-01 | S6 | chosen, depends_on |
| D-S4-02 | S6 | chosen, depends_on |
| D-S4-03 | P6, S5 | chosen, residency, open_questions |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded drafting from sources
- Retires or trims old packs: test strategy (1 pack, spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Test tools are absent from the product inventory: which names and pages? | research | options, facts |
| D-S4-03 feeds P6, which D-S4-03 reads through D-P6-01: is this a re-open of environments? | owner | feeds table |
| D-S5-03 reads D-S4-02 and feeds S4: which runs first? | owner | D-S4-02 inputs |
| Rules for all three decisions | M2 draft | rule_triggers |
