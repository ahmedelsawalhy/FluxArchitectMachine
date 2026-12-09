# Level-2 spec: S2 Discovery, requirements and fit-gap

slug: discovery-requirements-fit-gap
layer: delivery
milestone: M6

description: Use when turning scattered notes, documents or interviews into a prioritised requirements record, choosing how far to model processes, or assigning each requirement a fit-gap disposition when inputs are incomplete.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-S2-01 | Requirement set and priorities from incomplete inputs | body | per gap: ask; assume and label; stop | D1: a set with no per-country residency and sector entry is not ready | none known; drafted at M2 |
| D-S2-02 | Process scope and modelling level | body | no model; step list; high-level flow; detailed notation | none known; drafted at M2 | none known; drafted at M2 |
| D-S2-03 | Fit-gap disposition per requirement | body | standard; configure; extend; build; out of scope | none known; drafted at M2 | none known; drafted at M2 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Notes, documents, interview text | owner or client | stop |
| Scope boundary | D-F1-01 | assume and label |
| Candidate products | S1 outline D-S1-02 or brief | ask |
| Countries in scope | owner | ask |
| Sector and client policy | owner | ask, then label open |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: requirements record with labelled assumptions, and a fit-gap table (templates new)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Dynamics 365 Implementation Guide | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/overview | microsoft | fit-gap reference |
| Success by Design | https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/success-by-design | microsoft | discovery phase framing |
| Dynamics 365 | https://learn.microsoft.com/en-us/dynamics365/get-started/ | microsoft | app and module names |
| Dynamics 365 app capability pages | to find | microsoft | standard versus extend checks |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Names of Dynamics 365 apps and modules named in fit-gap | semi-stable | no | Dynamics 365 page |
| A capability counted as standard is generally available, not preview | volatile | no | to find |
| Success by Design is the current framework name | semi-stable | no | Success by Design page |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | Captures requirements only; D-F7-01 sets facets in scope; values come from F7 |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE |

## Scenario seeds
1. Meeting notes where two stakeholders give different approval limits for the same process | decision: D-S2-01 | tier: Sonnet | condition: conflict
2. Notes for a two-country rollout say nothing on data location and the owner wants the record today | decision: D-S2-01 | tier: Haiku | condition: stop-and-ask
3. A standard Dynamics 365 capability meets most of a requirement, while an extension would meet all of it at added build and upgrade cost | decision: D-S2-03 | tier: Sonnet | condition: trade-off

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/discovery-requirements-fit-gap/gap-question-bank.md | reference | D-S2-01 | new |
| references/discovery-requirements-fit-gap/process-modelling-levels.md | reference | D-S2-02 | new |
| references/discovery-requirements-fit-gap/dynamics-365-fit-gap.md | reference | D-S2-03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-S2-01 | S3, F1, S4 | chosen, rule_fired, residency, open_questions |
| D-S2-02 | S3, P4 | chosen, depends_on |
| D-S2-03 | P1, S1, F1 | chosen, rejected, effort, open_questions |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, bounded drafting from sources
- Retires or trims old packs: business analysis, requirements, tender reading and process documentation (3 packs, spec/disposition.md)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Candidate products for D-S2-03 come from P1, which reads D-S2-03: where do they start? | owner | D-S2-03 inputs |
| D-S2-03 feeds S1 although S1 precedes S2: is this a re-estimate after discovery? | owner | feeds table |
| Are ask, assume and stop the options of D-S2-01 per gap, or the rule that picks them? | M2 draft | D-S2-01 rules |
| Dynamics 365 app capability pages | research | sources table |
| Rules for D-S2-02 and D-S2-03 | M2 draft | rule_triggers |
