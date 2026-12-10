# Level-2 spec: C1 UAE regulatory and residency context

slug: uae-context
layer: context
milestone: M3

description: Use when a design or residency decision involves the UAE and needs the federal and emirate-level rules, government cloud policy, sector rules and national identity onboarding, each with issuer, date and a confirm-with-legal label.

## Scope
- Country: UAE (federal, emirate-level and free-zone regimes). Covers all sectors: core rules in the pack; the seven sector overlays are specified here and built at M3 as references loaded only when the sector applies.
- Covers: personal data protection, cross-border transfer, government cloud policy, information assurance baselines, sector rules, UAE PASS onboarding.
- Leaves out: the residency requirement per data class (F7, D-F7-01), Microsoft service behaviour (register residency records), KSA (C2).
- Every item is labelled "not legal advice; confirm with the client or legal" and carries issuer, date and source.

## Issuers and sources
| Issuer or source | URL | Source type | Used for |
|---|---|---|---|
| UAE Data Office or federal legislation portal | to find | official-issuer | Federal personal data law, transfer rules |
| Telecommunications and Digital Government Regulatory Authority (TDRA) | https://tdra.gov.ae/en/About/tdra-sectors/information-and-digital-government | official-issuer | Government cloud policy, information assurance, telecom, UAE PASS |
| UAE PASS developer documentation | https://docs.uaepass.ae/overview | official-issuer | Onboarding, account types, entity eligibility |
| Abu Dhabi Department of Government Enablement | https://www.dge.gov.ae/en/news/microsoft-g42 | official-issuer | Abu Dhabi government sovereign cloud status |
| Dubai and Abu Dhabi security authorities | to find | official-issuer | Emirate information security rules |
| DIFC and ADGM data protection authorities | to find | official-issuer | Free-zone data protection regimes |
| Central Bank of the UAE, health, energy and education authorities | to find | official-issuer | Sector rules |

## Items to cover
| Item | Country | Issuer | Volatility class | Residency record needed (yes or no) |
|---|---|---|---|---|
| Federal personal data protection law | uae | federal government (to confirm) | semi-stable | no |
| Cross-border transfer conditions and executive regulations | uae | UAE Data Office (to confirm) | volatile | no |
| DIFC and ADGM data protection regimes | uae | DIFC, ADGM authorities | semi-stable | no |
| Federal government cloud and data policy | uae | TDRA (to confirm) | volatile | no |
| Sovereign or partner-operated cloud offerings for government: status and what each keeps in the country | uae | emirate government bodies | residency | yes |
| Federal information assurance baseline | uae | TDRA (to confirm) | semi-stable | no |
| Dubai and Abu Dhabi information security rules | uae | emirate authorities (to confirm) | semi-stable | no |
| Banking and finance overlay: outsourcing, cloud and data rules | uae | Central Bank of the UAE | semi-stable | no |
| Health overlay: health data rules and emirate health authority rules | uae | federal and emirate health authorities | semi-stable | no |
| Telecom overlay | uae | TDRA | semi-stable | no |
| Energy overlay | uae | to find | semi-stable | no |
| Education overlay | uae | to find | semi-stable | no |
| Government overlay | uae | federal and emirate bodies | volatile | no |
| Other-regulated overlay | uae | to find | semi-stable | no |
| UAE PASS onboarding: entity eligibility, agreements, go-live, account assurance levels | uae | UAE PASS programme | volatile | no |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, drafting from official sources with owner or legal confirmation
- Retires or trims old packs: the UAE regulatory and residency context pack (monolith, split); the national digital identity onboarding content from the integration packs

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Official URLs for the issuers marked "to find" | research | Issuer table, every item |
| Current status of executive regulations for transfers | research | Transfer item |
| Who confirms items with legal, and when | owner | The confirm label on every item |
| Authorities and sources for energy and education | research | Those two overlays |
| How large is the pack with all 15 items (planned about 1,500 words, a guide; legal content is not trimmed to fit); if larger, report to the owner, who may choose a residency-core extract | M2 draft | Pack size |
