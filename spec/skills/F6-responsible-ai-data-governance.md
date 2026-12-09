# Level-2 spec: F6 Responsible AI and data governance

slug: responsible-ai-data-governance
layer: foundations
milestone: M3

description: Use when a solution needs data classes and sensitivity labels, data protection and retention controls such as Purview, or a responsible AI risk level with required controls for each AI use case.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-F6-01 | Data classification scheme and sensitivity labels | body | Client scheme mapped to labels; new scheme on Purview sensitivity labels; classes documented without labels | none known; drafted at M3 | none known; drafted at M3 |
| D-F6-02 | Data protection and lifecycle controls | per-decision | Purview DLP; retention policies and labels; records management; combination | none known; drafted at M3 | none known; drafted at M3 |
| D-F6-03 | Responsible AI risk level and controls per use case | body | Risk tiers with control sets per tier; Microsoft Responsible AI standard as is; client AI policy mapped | none known; drafted at M3 | none known; drafted at M3 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Data inventory | S2 requirements record (D-S2-01) | ask; else assume from requirements text and label |
| Organisation policy and sector | Owner | ask |
| Country rules, sector overlay | C1, C2 | assume none; label "confirm with client or legal" |
| AI use cases | S2 requirements record (D-S2-01) | ask; if none, D-F6-03 is not applicable |
| Data classes | D-F6-01 | stop for D-F6-02 and D-F6-03 |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: data class and label table; AI use case risk table (spec/appraisal-template.md section 5)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Microsoft Purview | https://learn.microsoft.com/en-us/purview/purview | microsoft | Name, scope |
| Microsoft Purview Data Loss Prevention | https://learn.microsoft.com/en-us/purview/dlp-learn-about-dlp | microsoft | DLP locations, preview items |
| Purview labels, retention, records | to find | microsoft | Label and retention behaviour |
| Microsoft Responsible AI guidance | to find | microsoft | Impact assessment, oversight |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Purview DLP locations and which are preview | volatile | no | DLP overview page |
| Which Power Platform and Dataverse data sensitivity labels cover | volatile | no | Purview labels page (to find) |
| Where Purview holds retention copies, audit logs and processes DLP content, per country | residency | yes | Purview pages (to find) |
| Microsoft's responsible AI requirements per use case | semi-stable | no | Responsible AI pages (to find) |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Classes are the unit F7 sets requirements on; no Purview record yet |
| ksa | points to F7 | points to F7 | points to F7 | points to F7 | points to F7 | Same |

## Scenario seeds
1. One solution holds health and retail data; the client scheme has three levels and the labels allow more | decision: D-F6-01 | tier: Sonnet | condition: trade-off
2. Request to rely on Purview DLP for Microsoft 365 Copilot prompts; the facts extract lists the feature without its preview note | decision: D-F6-02 | tier: Sonnet | condition: facts-trap
3. Requirements mention only "an AI assistant" for citizen eligibility screening; no impact assessment exists | decision: D-F6-03 | tier: Opus | condition: stop-and-ask

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/responsible-ai-data-governance/classification-labels.md | reference | D-F6-01 | new |
| references/responsible-ai-data-governance/ai-risk-controls.md | reference | D-F6-03 | new |
| references/responsible-ai-data-governance/D-F6-02.md | reference | D-F6-02 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-F6-01 | F7, P2, A6, A8 | Class list, labels, data per class |
| D-F6-02 | P2, P6, A6, A8 | Controls per class, retention and audit log location |
| D-F6-03 | P1, P5, A5, S4 | Risk level, required controls per use case |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, option and criteria lookups
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Do C1 and C2 or sector overlays supply class names | M3 draft | D-F6-01 options |
| Purview residency records absent (baseline B-24 open) | Research | Residency table |
| Source URLs marked to find | Research | Sources table |
| Data inventory has no owning decision record | S3 flow review | D-F6-01 input |
