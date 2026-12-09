# Level-2 spec: A2 Identity

slug: azure-identity
layer: azure
milestone: M5

description: Use when choosing the identity provider and tenant model, authentication strength, non-human identity, authorisation model, or national digital identity sign-in for external users, judged per country.

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|
| D-A2-01 | Identity provider and tenant model | body | Entra ID workforce; Entra External ID; guest access; Azure AD B2C | D1 residency: directory data location | none known; drafted at M5 |
| D-A2-02 | Authentication strength and Conditional Access | body | Conditional Access with MFA; stronger authentication strengths | D1 residency: sign-in log location | none known; drafted at M5 |
| D-A2-03 | Non-human identity per workload | body | managed identity; service principal with federated credential; Agent ID; application user | none known; drafted at M5 | none known; drafted at M5 |
| D-A2-04 | Authorisation model across services | per-decision | Azure RBAC; app roles; groups; privileged access | none known; drafted at M5 | none known; drafted at M5 |
| D-A2-05 | National digital identity sign-in | per-decision | federate national scheme; provider sign-in only | D1 residency: assertions, sign-in logs | none known; drafted at M5 |

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Audiences per country | S2, client | ask |
| App types | D-P1-02 | ask |
| Tenant topology | D-P6-05 | assume and label |
| Data classes | D-F6-01 | assume and label |
| Governing body, control baseline | D-F3-01, D-A8-04 | assume and label |
| Components needing identities | P and A records | assume and label |
| National scheme facts | C1, C2 | ask |

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: identity map (new template)

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Entra External ID | https://learn.microsoft.com/en-us/entra/external-id/external-identities-overview | microsoft | external users |
| Azure AD B2C | https://learn.microsoft.com/en-us/azure/active-directory-b2c/overview | microsoft | status |
| Conditional Access | https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview | microsoft | policies |
| Managed identities | https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview | microsoft | workload identity |
| Entra Agent ID | https://learn.microsoft.com/en-us/entra/agent-id/identity-platform/what-is-agent-id | microsoft | agents |
| Azure RBAC | https://learn.microsoft.com/en-us/azure/role-based-access-control/overview | microsoft | authorisation |
| Privileged Identity Management | https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-configure | microsoft | privileged access |
| UAE and KSA national scheme documentation | to find | official-issuer | D-A2-05 |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
| Azure AD B2C status; External ID as successor | volatile | no | B2C page |
| Agent ID and Conditional Access for agents: preview limits | volatile | no | Agent ID page |
| Where directory, tenant data and sign-in logs are held | residency | yes | to find |
| National scheme per country; whether External ID federates it | volatile | no | issuer pages |

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown | No verified identity record. Facets set by D-F7-01. |
| ksa | unknown | unknown | unknown | unknown | unknown | As UAE. |

## Scenario seeds
1. External customers in both countries; earlier portal used Azure AD B2C; directory data and sign-in logs must stay in country | decision: D-A2-01 | tier: Sonnet | condition: residency-verdict
2. Agent and flow workloads need non-human identities; team wants one pattern | decision: D-A2-03 | tier: Sonnet | condition: trade-off
3. Citizens in both countries sign in with a national digital identity; notes assume the provider supports both schemes | decision: D-A2-05 | tier: Opus | condition: missing-fact

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| references/azure-identity/D-A2-05.md | reference | D-A2-05 | new |
| references/azure-identity/D-A2-04.md | reference | D-A2-04 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A2-01 | P3, P5, A4 | chosen, tenant, residency |
| D-A2-02 | P3, P5, A8 | chosen, log location |
| D-A2-03 | X1, P4, P5, A3 | chosen |
| D-A2-04 | P2, A8 | chosen, roles |
| D-A2-05 | P3, P5, A8 | chosen, residency |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, product-page rules
- Retires or trims old packs: none (built from research)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| D-A2-03 needs components from steps 4 to 8; it runs at step 3 | M2 draft | step order |
| Which pages state directory and sign-in log location | research | D1 of D-A2-01 |
| Which schemes exist and whether Microsoft documents them | research | D-A2-05 |
