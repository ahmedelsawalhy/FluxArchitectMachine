# Level-2 spec: A8 Security and threat modelling

slug: azure-security-threat-modelling
layer: azure
milestone: M5

description: Use when choosing the threat model method, secrets and key management, security monitoring and response, or the control baseline and policy enforcement for an Azure and Power Platform solution in the UAE or KSA.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A8-01 | Threat model method and top-threat mitigations | body | methods to find (open question); mitigations per threat | none known; drafted at M5 | none known; drafted at M5 |
| D-A8-02 | Secrets, keys and certificates | body | Key Vault Standard; Key Vault Premium; Managed HSM; Microsoft-managed keys | D1 residency (where keys and HSMs are held) | none known; drafted at M5 |
| D-A8-03 | Security monitoring and response | per-decision | Defender plans; Sentinel; Power Platform logs only | D1 residency (logged facet) | none known; drafted at M5 |
| D-A8-04 | Control baseline and policy enforcement | body | cloud security benchmark; Azure Policy; regulatory mapping | none known; drafted at M5 | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Requirements record, sector | S2 | ask |
| Data classes, residency requirement | D-F6-01, D-F7-01 | stop |
| Regulatory rules, sector overlay | C1, C2 | stop |
| Support model | D-F3-03 | assume and label |
| Region per country | D-F7-02 | stop |
| Baseline for threat model and monitoring | D-A8-04 | stop |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: threat register and control baseline table (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Azure Key Vault | https://learn.microsoft.com/en-us/azure/key-vault/general/overview | microsoft | tiers |
| Managed HSM | https://learn.microsoft.com/en-us/azure/key-vault/managed-hsm/overview | microsoft | HSM |
| Defender for Cloud | https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction | microsoft | plans |
| Microsoft Sentinel | https://learn.microsoft.com/en-us/azure/sentinel/overview | microsoft | SIEM |
| Azure Policy | https://learn.microsoft.com/en-us/azure/governance/policy/overview | microsoft | enforcement |
| Cloud security benchmark | https://learn.microsoft.com/en-us/security/benchmark/azure/introduction | microsoft | baseline |
| Cloud security benchmark v2 | https://learn.microsoft.com/en-us/security/benchmark/azure/overview | microsoft | preview status |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Key Vault tiers, Managed HSM, Dataverse customer-managed keys | volatile | no | Key Vault pages, to find |
| Where keys and HSM content are held, replicated | residency | yes | to find |
| Sentinel portal change dates; Defender plans in UAE and KSA | volatile | no | Sentinel, Defender pages |
| Where Sentinel and Defender hold, process and log data | residency | yes | Sentinel, Defender pages |
| Benchmark v1 and v2 status | volatile | no | both benchmark pages |
| Where Power Platform audit logs are held | residency | yes | to find |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | F-AZ-290 | F-AZ-291 | unknown | unknown | unknown | Records cover Sentinel only; Key Vault, Defender, Policy open. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | Sentinel KSA offering open. |

## Scenario seeds
1. Security logs for a UAE workload go to Sentinel; notes assume the workspace region decides every facet | decision: D-A8-03 | tier: Sonnet | condition: residency-verdict
2. Customer-managed keys for Dataverse and a custom store; the team prefers the cheapest vault tier; a sector rule asks for key control | decision: D-A8-02 | tier: Sonnet | condition: trade-off
3. Notes name the benchmark version from an older pack; the extract holds two versions | decision: D-A8-04 | tier: Haiku | condition: facts-trap

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-security-threat-modelling/D-A8-03.md | reference | D-A8-03 | new |
| references/azure-services/ cards: Key Vault, Defender for Cloud, Sentinel | card | D-A8-02, -03 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A8-01 | P3, A1, S4 | chosen, risk |
| D-A8-02 | P2, A7, X1 | chosen, residency |
| D-A8-03 | A9, F2 | chosen, cost, residency |
| D-A8-04 | A1, A2, S4 | chosen |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product comparison
- Retires or trims old packs: security architecture pack

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Which threat model methods to compare | research | D-A8-01 options |
| D-A8-02 feeds P2 and A7 (steps 4, 8) but runs at step 9 | owner | step order |
| Dataverse customer-managed key page | research | D-A8-02 |
