# Level-2 spec: A4 API management and AI gateway

slug: azure-api-management-ai-gateway
layer: azure
milestone: M5

description: Use when deciding whether and how to front APIs with Azure API Management, set AI gateway policies, expose or govern MCP servers, or connect Azure APIs to Power Platform, judged per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A4-01 | Whether and how APIs sit behind API Management | body | no gateway; internal gateway; external gateway; with workspaces | D1 residency: gateway or analytics outside the country | none known; drafted at M5 |
| D-A4-02 | AI gateway policies | body | token limits; load balancing across deployments; semantic caching; content safety calls; no AI gateway | D1 residency: caches or prompt logs outside the country | none known; drafted at M5 |
| D-A4-03 | MCP server exposure and governance | per-decision | expose REST API as MCP; govern existing server; no exposure | none known; drafted at M5 | none known; drafted at M5 |
| D-A4-04 | How Azure APIs reach Power Platform | body | custom connector; via API Management; certified connector | none known; drafted at M5 | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Integration style, consumers | D-A3-01, S2 | ask |
| Network topology | D-A1-02 | assume and label |
| Model deployment type | D-A5-02 | stop, for D-A4-02 |
| AI risk controls | D-F6-03 | assume and label |
| Agent tools, Foundry agent type | D-P5-03, D-A5-04 | ask, for D-A4-03 |
| Data policies | D-P6-02 | assume and label |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: API exposure table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure API Management | https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts | microsoft | tiers |
| AI gateway in API Management | https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities | microsoft | AI policies |
| API Management workspaces | https://learn.microsoft.com/en-us/azure/api-management/workspaces-overview | microsoft | workspaces |
| MCP server in API Management | https://learn.microsoft.com/en-us/azure/api-management/export-rest-mcp-server | microsoft | MCP |
| Certified connector requirements | to find | microsoft | D-A4-04 |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Tier support for workspaces and AI gateway features | volatile | no | key concepts, workspaces pages |
| Unified model API in the AI gateway: preview status | volatile | no | AI gateway page |
| MCP server feature status | volatile | no | MCP page |
| API Management offered in UAE and KSA regions | volatile | no | to find |
| Where the gateway runs and analytics are held | residency | yes | to find |
| Where semantic caches and prompt logs hold prompts | residency | yes | AI gateway page, to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | No verified record (baseline B-22). Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE. |

## Scenario seeds
1. One gateway fronts model deployments for both countries; prompt logs and semantic cache must stay in each country | decision: D-A4-02 | tier: Sonnet | condition: residency-verdict
2. Internal REST API used by Power Platform and an agent; gateway tier cost against governance and reuse | decision: D-A4-04 | tier: Sonnet | condition: trade-off
3. Notes call the MCP feature and the unified model API production-ready | decision: D-A4-03 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-api-management-ai-gateway/D-A4-03.md | reference | D-A4-03 | new |
| references/azure-services/azure-api-management.md | card | D-A4-01 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A4-01 | A1, A8, F2 | chosen, cost |
| D-A4-02 | A5, A9, F2 | chosen, residency |
| D-A4-03 | A5, A8, X1 | chosen |
| D-A4-04 | P4, P5, X1 | chosen, connector path |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product-page rules
- Retires or trims old packs: none (built from research)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| D-A4-01 feeds A1 (step 5) but runs at step 6 | M2 draft | step order |
| Which Learn page lists certified connector requirements | research | D-A4-04 |
| Do Learn pages state gateway and cache residency | research | D1 rules |
