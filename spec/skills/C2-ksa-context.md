# Level-2 spec: C2 KSA regulatory and residency context

slug: ksa-context
layer: context
milestone: M3

description: Use when a design or residency decision involves Saudi Arabia and needs the national and sector regulator rules, government cloud policy, data governance and national identity onboarding, each with issuer, date and a confirm-with-legal label.

## Scope
- Country: KSA (national and sector regulators). Covers all sectors: core rules in the pack; the seven sector overlays are specified here and built at M3 as references loaded only when the sector applies.
- Covers: personal data protection, cross-border transfer, cloud and cybersecurity controls, data governance, government cloud policy, sector rules, Nafath and Absher onboarding.
- Leaves out: the residency requirement per data class (F7, D-F7-01), Microsoft service behaviour (register residency records), UAE (C1).
- Every item is labelled "not legal advice; confirm with the client or legal" and carries issuer, date and source.

## Issuers and sources
| Issuer or source | URL | Source type | Used for |
|---|---|---|---|
| Saudi Data and AI Authority (SDAIA) and its data office | to find | official-issuer | Personal data law, transfer rules, data governance |
| National Cybersecurity Authority (NCA) | to find | official-issuer | Cybersecurity and cloud controls |
| Communications, Space and Technology Commission | to find | official-issuer | Cloud framework, telecom |
| Digital Government Authority | to find | official-issuer | Government cloud policy |
| Public Investment Fund press release on the sovereign-cloud MoU | https://www.pif.gov.sa/en/news-and-insights/press-releases/2025/pif-site-and-microsoft-sign-mou-to-explore-sovereign-cloud-services-in-saudi-arabia/ | official-issuer | Sovereign cloud status |
| Absher portal | https://www.absher.sa | official-issuer | Absher and Nafath sign-in, business onboarding |
| Saudi Central Bank, health, energy and education authorities | to find | official-issuer | Sector rules |

## Items to cover
| Item | Country | Issuer | Volatility class | Residency record needed (yes or no) |
|---|---|---|---|---|
| Personal data protection law and implementing regulations | ksa | SDAIA | semi-stable | no |
| Cross-border transfer regulation | ksa | SDAIA | volatile | no |
| Essential cybersecurity controls | ksa | NCA | semi-stable | no |
| Cloud cybersecurity controls | ksa | NCA | semi-stable | no |
| Cloud computing regulatory framework and provider classification | ksa | Communications, Space and Technology Commission | semi-stable | no |
| National data governance and classification policies | ksa | SDAIA (to confirm) | semi-stable | no |
| Government cloud policy | ksa | Digital Government Authority (to confirm) | volatile | no |
| Sovereign or partner-operated cloud offerings: status and what each keeps in the country | ksa | PIF and other bodies | residency | yes |
| Banking and finance overlay: cybersecurity framework, outsourcing and cloud rules | ksa | Saudi Central Bank | semi-stable | no |
| Health overlay: health data rules | ksa | health authorities (to find) | semi-stable | no |
| Telecom overlay | ksa | Communications, Space and Technology Commission | semi-stable | no |
| Energy overlay | ksa | to find | semi-stable | no |
| Education overlay | ksa | to find | semi-stable | no |
| Government overlay | ksa | Digital Government Authority, NCA | volatile | no |
| Other-regulated overlay | ksa | to find | semi-stable | no |
| Nafath and Absher onboarding: eligibility, business use, relying-party process | ksa | to find | volatile | no |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, drafting from official sources with owner or legal confirmation
- Retires or trims old packs: none (no predecessor pack)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Official URLs for the issuers marked "to find" | research | Issuer table, every item |
| Source for Nafath relying-party onboarding; only the Absher sign-in page is in the register | research | Nafath item |
| Current status of the transfer regulation and implementing regulations | research | Transfer and PDPL items |
| Who confirms items with legal, and when | owner | The confirm label on every item |
| Authorities and sources for health, energy and education | research | Those three overlays |
| How large is the pack with all 16 items (planned about 1,500 words, a guide; legal content is not trimmed to fit); if larger, report to the owner, who may choose a residency-core extract | M2 draft | Pack size |
