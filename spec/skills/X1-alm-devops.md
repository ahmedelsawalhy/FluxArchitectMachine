# Level-2 spec: X1 ALM and DevOps

slug: alm-devops
layer: cross-cutting
milestone: M6

description: Use when choosing ALM tooling, solution structure, source control, infrastructure as code with its deployment identity, or the promotion path and release gates for Power Platform and Azure solutions.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-X1-01 | ALM tooling | body | Pipelines in Power Platform; Azure DevOps; GitHub | D1: option with meets_requirement no for a country is out for it | none known; drafted at M6 |
| D-X1-02 | Solution structure | body | One solution; segmented by component; publishers per team with managed layers | none known; drafted at M6 | none known; drafted at M6 |
| D-X1-03 | Source control and branching | per-decision | Dataverse Git integration; export and unpack | D1: as D-X1-01 | none known; drafted at M6 |
| D-X1-04 | Infrastructure as code and deployment identity | per-decision | Bicep; Terraform; workload identity federation or stored secret | D1: as D-X1-01 | none known; drafted at M6 |
| D-X1-05 | Promotion path, approvals, release gates | body | Pipelines with approvals; Azure DevOps or GitHub gates; manual import | none known; drafted at M6 | none known; drafted at M6 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Delivery model, decision rights | D-F3-02, D-F3-01 | assume and label |
| Environment set | D-P6-01 | stop |
| App type, extensibility | D-P1-02, D-P2-04 | assume and label |
| Landing zone, non-human identity | D-A1-01, D-A2-03 | ask; none if no Azure components |
| Existing client tooling | Owner | ask |
| Residency requirement, regions | D-F7-01, D-F7-02 | mark unknown; open question |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: ALM pipeline and promotion table (spec/appraisal-template.md)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Pipelines in Power Platform | https://learn.microsoft.com/en-us/power-platform/alm/pipelines | microsoft | Pipelines |
| Azure DevOps | https://learn.microsoft.com/en-us/azure/devops/user-guide/what-is-azure-devops | microsoft | Tooling |
| Dataverse Git integration | https://learn.microsoft.com/en-us/power-platform/alm/git-integration/overview | microsoft | Source control |
| Solutions | https://learn.microsoft.com/en-us/power-platform/alm/solution-concepts-alm | microsoft | Structure |
| Bicep | https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview | microsoft | IaC |
| Workload identity federation | https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation | microsoft | Deployment identity |
| GitHub; Terraform on Azure | to find | microsoft | Tooling, IaC |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Pipelines status, prerequisites, limits | volatile | no | Pipelines page |
| Where pipelines store solution artefacts, per country | residency | yes | Pipelines page |
| Azure DevOps data location and hosted agent regions, per country | residency | yes | to find |
| GitHub data location, per country | residency | yes | to find |
| Git integration status, supported components, limits | volatile | no | Git integration page |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | No verified ALM record; stored, processed, logged are candidates; D-F7-01 decides |
| ksa | unknown | unknown | unknown | unknown | unknown | Same; research needed |

## Scenario seeds
1. One Azure DevOps organisation is proposed to deploy to UAE and KSA environments; repository data location is not in the extract | decision: D-X1-01 | tier: Sonnet | condition: residency-verdict
2. Citizen makers lead delivery; a partner adds code plug-ins; solution layout is undecided | decision: D-X1-02 | tier: Sonnet | condition: trade-off
3. Request to use Dataverse Git integration in test and production environments | decision: D-X1-03 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/alm-devops/tooling-comparison.md | reference | D-X1-01 | new |
| references/alm-devops/D-X1-03.md | reference | D-X1-03 | new |
| references/alm-devops/D-X1-04.md | reference | D-X1-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-X1-01 | S4, S6 | Tool, data location |
| D-X1-02 | S5, S6 | Solution layout |
| D-X1-03 | S4 | Branching |
| D-X1-04 | A1, S6 | IaC tool, deployment identity |
| D-X1-05 | S4, S6 | Promotion path, gates |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, option comparison
- Retires or trims old packs: none known; see spec/disposition.md

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| No first-party GitHub or Terraform source in inventory | Research | Sources, D-X1-01 |
| No verified residency record for ALM tools (baseline B-02 open) | Research | Residency table |
| D-X1-04 deployment identity versus D-A2-03 | M6 draft | D-X1-04 rules |
