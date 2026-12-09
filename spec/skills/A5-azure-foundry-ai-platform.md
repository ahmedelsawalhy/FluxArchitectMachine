# Level-2 spec: A5 Foundry and AI platform

slug: azure-foundry-ai-platform
layer: azure
milestone: M5

description: Use when choosing a model, its deployment type and region per country, a retrieval approach, a Foundry agent type and framework, or guardrails and evaluation for an AI use case on Azure.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A5-01 | Model per AI use case | body | models sold by Azure; partner and community models | none known; drafted at M5 | none known; drafted at M5 |
| D-A5-02 | Deployment type and region per country | body | global; data-zone; regional; developer | D1 residency: global or multi-country zone processing | none known; drafted at M5 |
| D-A5-03 | Retrieval approach and index location | per-decision | classic search; agentic retrieval | D1 residency | none known; drafted at M5 |
| D-A5-04 | Foundry agent type and framework | per-decision | prompt agent; hosted agent; Agent Framework | D1 residency | none known; drafted at M5 |
| D-A5-05 | Guardrails and evaluation set-up | body | content filters; Content Safety; evaluations; red teaming | D1 residency | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| AI use cases, agent platform, team skills | D-P1-03, D-F3-02 | stop |
| Residency requirement, region per country | D-F7-01, D-F7-02 | stop |
| Data classes, AI risk level | D-F6-01, D-F6-03 | assume and label |
| Content sources | S2 requirements | ask |
| Evaluation results | client | assume and label |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: model and deployment table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Microsoft Foundry | https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-foundry | microsoft | names |
| Foundry Models | https://learn.microsoft.com/en-us/azure/ai-foundry/openai/overview | microsoft | models |
| Deployment types | https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/concepts/deployment-types | microsoft | D-A5-02 |
| Foundry IQ | https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search | microsoft | retrieval |
| Foundry Agent Service | https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview | microsoft | agents |
| Microsoft Agent Framework | https://learn.microsoft.com/en-us/agent-framework/overview/ | microsoft | frameworks |
| Azure AI Content Safety | https://learn.microsoft.com/en-us/azure/ai-services/content-safety/overview | microsoft | guardrails |
| Model region availability | to find | microsoft | D-A5-02 |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Foundry renames; Azure OpenAI naming | semi-stable | no | Foundry pages |
| Models per deployment type in UAE and KSA regions; data zones named | volatile | no | region availability, deployment pages |
| Preview and retiring features | volatile | no | product pages |
| Where deployment types process prompts and hold abuse-monitoring data | residency | yes | deployment pages |
| Where indexes, content copies, agent compute and evaluation data are held | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | F-AZ-269 | unknown | unknown | unknown | Record covers Content Safety only, not model deployments. |
| ksa | unknown | unknown | unknown | unknown | unknown | No verified record. |

## Scenario seeds
1. KSA agent needs a large language model; processing must stay in country; availability tables list another country's region | decision: D-A5-02 | tier: Opus | condition: residency-verdict
2. Summarisation use case; a cheaper low-latency model against a larger, more accurate one; evaluation results exist for one | decision: D-A5-01 | tier: Sonnet | condition: trade-off
3. Foundry IQ index must be in country for KSA; no search region fact is available | decision: D-A5-03 | tier: Sonnet | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-foundry-ai-platform/models-by-deployment-type.md | reference | D-A5-01, D-A5-02 | new |
| references/azure-foundry-ai-platform/D-A5-03, -04.md | reference | those decisions | new |
| references/azure-services/ cards: Foundry, Azure OpenAI, Foundry IQ, Content Safety | card | D-A5-01, -03, -05 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A5-01 | A4, F2 | chosen, cost |
| D-A5-02 | P5, P4, A4, F2 | chosen, residency |
| D-A5-03 | A6, F2 | chosen, location |
| D-A5-04 | A4, A7, X1 | chosen |
| D-A5-05 | S4, A9 | chosen |

## Estimate and ownership
- Build cost: 300k Sonnet tokens plus 60k Opus for the decision rules (assumption; measured in M2)
- Owner model tier for drafting: Opus, residency-sensitive decision rules
- Retires or trims old packs: none (built from research)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Which page lists model availability by region for UAE and KSA | research | D-A5-01, D-A5-02 |
| Are deployment-type residency records verifiable for UAE and KSA | research | D1 of D-A5-02 |
