# Level-2 spec: A1 Landing zone, networking, edge and Power Platform connectivity

slug: azure-landing-zone-networking
layer: azure
milestone: M5

description: Use when choosing the Azure landing zone and subscription layout, network topology and private endpoints, Power Platform to Azure or on-premises connectivity, or the edge and WAF for internet-facing endpoints, judged per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A1-01 | Landing zone placement and subscription layout | body | existing platform landing zone; new workload landing zone | D1 residency: region outside D-F7-02 for a country | none known; drafted at M5 |
| D-A1-02 | Network topology and private endpoint policy | body | hub-and-spoke; isolated workload VNet; public with restrictions | D1 residency | none known; drafted at M5 |
| D-A1-03 | Connectivity of Power Platform, Azure and on-premises | body | VNet support; data gateway; private; public with IP rules | D1 residency: subnet, gateway or relay region | none known; drafted at M5 |
| D-A1-04 | Edge and WAF for internet-facing endpoints | per-decision | Front Door; Application Gateway; built-in | D1 residency: termination, inspection or logging outside the country | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Existing Azure estate | client, S2 | ask |
| Region per country | D-F7-02 | stop |
| Tenant topology | D-P6-05 | assume and label |
| Availability and recovery targets | D-F4-01 | assume and label |
| Control baseline, threat model | D-A8-04, D-A8-01 | assume and label |
| Platform per component | D-P1-01 | stop |
| Systems to reach | S2 requirements | ask |
| Anonymous access scope | D-P3-03 | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: landing zone and network summary (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure landing zones | https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone | microsoft | layout |
| Azure Virtual Network | https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-overview | microsoft | topology |
| Private endpoint | https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview | microsoft | private access |
| Azure Front Door | https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview | microsoft | edge |
| Azure Application Gateway | https://learn.microsoft.com/en-us/azure/application-gateway/overview | microsoft | regional edge |
| Power Platform VNet support, data gateway | to find | microsoft | D-A1-03 |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Application landing zone renamed workload landing zone | volatile | no | CAF what's new |
| Application Gateway v1 retired | semi-stable | no | Application Gateway page |
| Front Door and WAF tiers and preview features | volatile | no | Front Door page |
| Edge and WAF services offered in UAE and KSA regions | volatile | no | product availability pages |
| Where edge and gateway services terminate, inspect, log | residency | yes | Front Door page, to find |
| Power Platform VNet support regions and pairing | volatile | no | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | No verified networking record. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE; Saudi region coverage unconfirmed. |

## Scenario seeds
1. KSA-only workload; client's landing zone is in a UAE region; notes say the Saudi region is available | decision: D-A1-01 | tier: Sonnet | condition: residency-verdict
2. Public portal for both countries; client wants low latency, in-country WAF logs and one edge | decision: D-A1-04 | tier: Sonnet | condition: trade-off
3. Notes name an application landing zone and Application Gateway v1 for a flow reaching an on-premises ERP | decision: D-A1-03 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-landing-zone-networking/D-A1-04.md | reference | D-A1-04 | new |
| references/azure-services/azure-front-door.md | card | D-A1-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A1-01 | A7, A8, A9, F2 | chosen, regions, residency |
| D-A1-02 | A3, A4, A7 | chosen, private endpoint policy |
| D-A1-03 | A3, A7, P2 | chosen, gateway region, residency |
| D-A1-04 | A8, F2 | chosen, log location, cost |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product-page rules
- Retires or trims old packs: landing zone and networking pack

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Which Learn pages cover Power Platform VNet support | research | D-A1-03 facts |
| D-A1-03 feeds P2 (step 4) but runs at step 5 | M2 draft | step order |
