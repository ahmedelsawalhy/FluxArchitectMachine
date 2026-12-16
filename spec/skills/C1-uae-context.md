# Level-2 spec: C1 UAE regulatory and residency context

slug: uae-context
layer: context
milestone: M3

description: Use when a design or residency decision involves the UAE and needs the federal and emirate-level rules, government cloud policy, sector rules and national identity onboarding, each with issuer, date and a confirm-with-legal label.

## Scope
- Country: UAE (federal, emirate-level and free-zone regimes). Covers all sectors: core rules in the pack; the seven sector overlays (banking and finance, health, government, telecom, energy, education, other-regulated) are specified here and built at M3 as references loaded only when the sector applies.
- Level: the federal level, the emirate level, and the separate regimes that apply inside the UAE to the financial free zones. Which emirates beyond Abu Dhabi and Dubai, and which free zones beyond the two financial ones (DIFC and ADGM, both candidates to confirm), are in scope is an open question for the owner.
- Covers: personal data protection, cross-border transfer, government cloud policy, information assurance baselines, sector rules, UAE PASS onboarding.
- Leaves out: the residency requirement per data class (F7, D-F7-01), Microsoft service behaviour (register residency records), KSA (C2).
- Every item is labelled "not legal advice; confirm with the client's legal team" and carries issuer, date and source.

**What the pack is.** A context pack owns no decisions (decision catalogue: context packs C1 and C2 own no decisions). It supplies regulatory and government-scheme facts that other skills read. It states what a rule says, who issued it, when, in what status and from which source. It never decides whether a solution complies, and it never sets the residency requirement for a data class (that is D-F7-01). It is a library pack and holds no engagement facts; engagement context packs (the client's contract, tender conditions, policies) stay in the knowledge base.

**Covers, in more detail.**
- Personal data protection: the federal personal data law and its executive regulations, data subject rights, records and impact assessments, breach notification, supervisory powers and penalties, and how the law interacts with sector, government and free-zone regimes.
- Cross-border transfer of personal data, and any rule that requires data to be stored or processed in the UAE or restricts access to it from abroad (localisation and remote-access rules), whether federal, emirate-level or sector-specific.
- Financial free-zone data protection regimes (DIFC and ADGM, both candidates to confirm).
- Cybersecurity, information assurance and cloud security requirements on entities and on cloud use.
- Government cloud and digital government policy at federal level and in Abu Dhabi and Dubai, and government data classification and handling rules.
- Sovereign and partner-operated cloud offerings for the UAE: the status of each and what it keeps in the country (a residency-class item).
- UAE PASS: what the scheme is, who may use each feature, user populations and account levels, relying-party onboarding for private and government entities, technical integration facts, charges, and how it can be federated with an external identity provider.
- Cross-cutting rules that the design skills read: digital accessibility requirements, public procurement and tender rules, and electronic signature and trust-service rules as they bear on UAE PASS signature levels.
- The seven sector overlays.

**Also leaves out.**
- Residency requirement per data class, country and facet, and acceptable exceptions: F7 (D-F7-01 to D-F7-05).
- Microsoft service behaviour, including regions, geographies, data zones, deployment types, backup, support access and every per-facet residency value for a Microsoft service: the register's residency records, read by F7 and by each design skill. The pack points to them and does not restate them.
- KSA: C2. A KSA workload placed in a UAE region leaves the country (vocabulary residency rule); the pack records that its UAE items never satisfy a KSA requirement.
- The client's own policy, contract terms and tender conditions, and any other engagement fact.
- Legal advice and legal conclusions.
- Other Gulf countries.
- Tax, VAT and e-invoicing, labour, intellectual property, consumer protection and cybercrime law, unless the owner extends the scope (open question). They are not assumed out of scope silently: the pack records "not covered" for each.

**How each item is written.**
- A rule is stated as a requirement ("an entity of type X must ..."), never as a product choice. No product name appears in a rule.
- Each item carries: the instrument or scheme name; the issuer; the date of the instrument, the date it came into force and the date last amended where the source gives them (otherwise "date not given"); the status (in force, draft, announced, repealed or unknown); who it binds; the official source URL; the date the source was read; and the label "not legal advice; confirm with the client's legal team".
- Volatile or status-bearing statements are facts in the register, cited with a fact marker once research has given them an ID. Stable structure (what a regulator is for) may be stated plainly.
- Regulator and government publications are `official-issuer` sources. Microsoft pages are not used for rules. They are used only for the Microsoft side of a UAE item (for example the Entra External ID federation page, or Microsoft's own announcements of an offering).
- A law-firm or press page ranks below an official source. Where only such a page can be read, the item is marked unverified and is not stated as a requirement.
- Government press releases (the Abu Dhabi Department of Government Enablement release on the Microsoft and Core42 agreement) are acceptable `official-issuer` sources as dated announcements only, never as proof of a requirement (owner answer to question 4, 2026-12-10).
- A vendor statement quoted inside a government release (for example the G42 quotation about the Core42 Sovereign Public Cloud) is not a statement by the regulator about data location. It is recorded as a vendor statement.
- Where two official pages disagree, both are shown with their dates and the item says which one the pack relied on and why, or that it relied on neither. The known case is the UAE PASS visitor population (see Open questions).
- Silence is never a finding. Each core topic and each overlay carries a coverage line: covered, not covered, or not researched. A consumer skill that finds no UAE rule for a sector must not read the absence as "no rule exists". F7, F6 and A8 each say "assume none; label" or "stop" when a rule is missing, so the pack must make "not covered" explicit.
- Official instruments may be published in Arabic first. The pack records which language version was read. The excerpt kept for the re-check is verbatim, 25 words or fewer, in the language read.
- Arabic is never assumed to be a requirement (owner answer to question 2, 2026-12-10). The pack records a language rule only where an official source states one.

**Size and loading.** The core pack is planned at about 1,500 words (about 2,250 tokens). That figure is a guide, not a cap: legal content is never trimmed to fit (owner decisions OD14 and OD15). The measured size is reported to the owner. A residency-core extract per pack remains the fallback only if M2 or M3 measures a fail of the two-country budget, and the owner decides it. The core pack is not a skill and is not one of the three references, but every token of it counts as load, and a task loads one core pack per country in scope. Each sector overlay is a reference, counts among the three (advisory) references and loads only when the engagement's sector applies. The item list below is longer than the planned size allows if every row is stated at full length. Splitting it between the core pack and the overlays is an open question for the M3 draft.

**Inputs the pack needs and what happens when each is missing.**

| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Whether the UAE is in scope for each workload | Owner; S3 entry | ask. Never assumed. If the UAE is not in scope the pack is not loaded. |
| Emirate of each workload and of the contracting entity | Owner; S2 requirements | ask. If still unknown, state the federal rules, mark emirate-level and free-zone rules "not yet applicable" and record an open question. Never assume Abu Dhabi or Dubai. |
| Entity type: federal government, emirate government, semi-government, private, or free-zone entity | Owner; S2 | ask. It decides which rules bind (government cloud policy, personal data law exclusions, free-zone regime). Never assumed. |
| Sector, one or several | Owner; S2 | ask. If unknown, load the core pack only and record "sector rules not checked". Load one overlay per named sector. |
| Data classes and data inventory | D-F6-01; S2 | assume none and label. The pack states rules by type of data and leaves the mapping to classes to F6 and F7. It never invents class names. |
| Client policy and contractual obligations | Owner | ask. The pack never infers them from the sector. |
| Whether UAE PASS, or any national sign-in, is in the design, and for which audiences (citizens, residents, visitors, businesses) | D-A2-05; audiences per country | ask. If not in the design, skip the UAE PASS items. If audiences include visitors, state the disagreeing official statements. |
| Whether a sovereign, partner-operated or government cloud is proposed or mandated | D-F7-05; owner | ask. If not, state only that the status of offerings is in the pack and was not applied. |
| Who confirms items with legal, and when | Owner; client legal team | assume none and label "not legal advice; confirm with the client's legal team" on every item. Roadmap assumption 3 names the owner or the client's legal team; the owner has not stated it (open question). |
| Date of the check, and whether the agent can fetch | Capability switch (common file) | assume cannot fetch. Cite each item with its date read and show "re-check due" for any item past its re-check date. If it can fetch, re-verify the listed volatile items before use. |
| Language of the official text relied on | Research | assume the official text is authoritative in its original language. Record the language read. |

**Residency relevance (UAE and KSA).** The pack moves no customer data. It handles regulatory content, so the notes below record what the pack must establish for F7, not a verdict on a service. Every facet is unknown for every UAE rule, because the register holds no regulation record for any UAE rule: its UAE context facts cover UAE PASS, the Abu Dhabi sovereign-cloud agreement, the Core42 offering and the Entra External ID federation page, and none gives a facet value. Fact IDs are not written in this spec (rule SP07); research assigns them for items without one, and the Microsoft service records that F7 will test against are named by subject.

| Country | stored | processed | logged | backup-or-dr | support-access |
|---|---|---|---|---|---|
| uae | unknown | unknown | unknown | unknown | unknown |
| ksa | n/a | n/a | n/a | n/a | n/a |

UAE, what each facet asks of the pack. D-F7-01 is expected to consider all five facets for any data class a UAE rule covers, and to narrow the set only where a rule says so. Which facets each UAE rule actually covers is not established from any source read; it is the central open question.
- Stored: which federal, emirate or sector rules require UAE storage (personal data, government data, health, banking)?
- Processed: does the personal data transfer regime treat processing abroad as a transfer, and do government or sector rules bar it?
- Logged: do cyber, audit or sector rules require UAE log retention, or restrict log export?
- Backup-or-dr: do any rules restrict where backups and disaster-recovery copies sit, and is disaster recovery in another country allowed?
- Support-access: do any rules restrict remote access by personnel outside the UAE, including vendor support? No Microsoft page read states where Microsoft support engineers can reach customer data, so support-access is unknown for every UAE item.

UAE, Microsoft records already in the register for F7 to test against (named by subject, not restated as a rule; statuses as read on 2026-12-09, each to be re-checked):
- Dataverse and Dynamics 365 environments: stored is in-country with exceptions, and only when Advanced Data Residency covers all Microsoft 365 seats and the UAE region is chosen at environment creation; table and column names and the application name, description and logo are stored globally. Processed, logged, backup-or-dr and support-access are unknown. The Product Terms say the statement about copies stored in a different place does not apply to the UAE.
- Microsoft 365 core services content (mailbox, SharePoint, OneDrive, Teams chat, stored Copilot interaction content) of a tenant provisioned in the UAE: stored at rest only in the UAE Geo under the Product Terms commitment. Other facets unknown. Agent 365 prompts and responses: the same stored commitment, other facets unknown.
- Microsoft 365 Copilot interaction content under Multi-Geo with the UAE as preferred data location: stored in-country, except users with no valid preferred location, who fall back to the tenant's primary geography. Processing is not covered.
- Copilot Studio (UAE Dataverse region, standard and Microsoft Copilot harnesses): stored in-country with exceptions (replication inside the geography; support, troubleshooting and legal transfers with no destination stated; global services). The Customer Conversation harness lists UAE North only. Other facets unknown.
- Cross-geography generative AI features in Power Platform and Dynamics 365: processing leaves the country (United States) when the Move data across regions setting is on, and generally available features are on by default. Copilot in Fabric: processing leaves the country when the cross-geography tenant setting is on.
- Microsoft 365 Copilot in-country processing for qualified UAE organisations: announced in October 2025 for early 2026, a later Microsoft blog says end of 2026, and no page read confirms it is live. Recorded as an announcement with no facet value.
- Dataverse backup and self-service disaster recovery: two first-party pages disagree on whether backups stay in the primary region or can leave the sovereign boundary. Both are shown and neither is ruled on. UAE self-service disaster recovery exists but is capacity-constrained, and no page names the secondary region.
- Azure regions UAE North (Dubai, three availability zones) and UAE Central (Abu Dhabi, no availability zones), paired with each other.
- Azure Speech: stored in-country, processed in-country with an exception for Voice Live. Azure AI Content Safety: processed in-country with exceptions for features routed globally or by data zone. Azure Language: stored and processed in the deployed region. Foundry Global deployments might process anywhere the model is deployed (unverified).
- Microsoft Sentinel on a UAE workspace: stored in the workspace region. Processed is unknown: the page sends workspaces outside Europe and Israel to a US region and does not name the UAE, so leaving the country is a high likelihood only (unconfirmed) and the facet is an open question. Azure Monitor Logs with workspace replication: stored and processed in the chosen primary and secondary regions, and the Middle East region group also lists Qatar Central, so in-country only if both are UAE regions.
- Microsoft's September 2026 sovereign-cloud, Project Digital Shield and data-protection sovereignty announcements for the UAE: announced and conditional, availability not stated.
- Baseline coverage: 17 of 150 UAE facet cells have a verified value in the residency baseline (docs/residency-baseline.md), mostly stored and processed, with a few backup-or-dr.

KSA. Not covered by this pack: C2 holds Saudi Arabia. A UAE rule, a UAE region or a UAE offering never satisfies a KSA requirement. No verified KSA facet value exists for any baseline item.

**Who reads the pack, and what they take from it.**
- F7, D-F7-01: rule statements with issuer, date, status and who each binds, to set the requirement per class and facet. D-F7-05: the status and scope of each sovereign or partner offering. D-F7-02 reads it indirectly through D-F7-01.
- F6, D-F6-01: the government and sector classification schemes and their class names, if the pack supplies them (open question).
- A2, D-A2-05: the UAE PASS facts (features, populations, levels, onboarding, endpoints, charges, federation) and the national-scheme residency questions.
- A8, D-A8-04: the information assurance and cloud security standards that a control baseline must map to, and the sector standards.
- F4: the accessibility standard in force (F4's input lists the client, C1 and C2).
- S1: UAE tender and procurement rules that bear on an offer (S1 lists "UAE and KSA tender rules" as owned by C1 and C2).
- S3 step 1b (data governance and residency per country) reads C1 and the sector overlay when the UAE is in scope.
- A3, D-A3-06 (notification services): the telecom overlay's rules on SMS and voice to UAE numbers, where the engagement sends notifications to the UAE.
- Sector overlays are read by the same consumers, only for the engagement's sector.

**How the pack is checked.** A pack has no scenario seeds, because it is not a skill and owns no decisions. Its value is checked through scenarios of the skills that read it (the scenario field `may_load` names it), through the F7, A2 and A8 scenarios that need a UAE rule, and through the two-country typical tasks for its size. Its items are checked by the facts pipeline: excerpt-presence by Haiku, whether a source supports a claim by Sonnet, and a later Opus review.

## Issuers and sources
| Issuer or source | URL | Source type | Used for |
|---|---|---|---|
| UAE Data Office or federal legislation portal | to find | official-issuer | Federal personal data law, executive regulations, transfer rules and guidance; official texts, amendment history and status of federal laws and decrees |
| Telecommunications and Digital Government Regulatory Authority (TDRA) | https://tdra.gov.ae/en/About/tdra-sectors/information-and-digital-government | official-issuer | Government cloud policy, information assurance, telecom, UAE PASS (the national digital identity developed with Digital Dubai) |
| UAE PASS developer documentation | https://docs.uaepass.ae/overview | official-issuer | Onboarding, account types, entity eligibility; what UAE PASS is, managing bodies and features |
| Abu Dhabi Department of Government Enablement | https://www.dge.gov.ae/en/news/microsoft-g42 | official-issuer | Abu Dhabi government sovereign cloud status (dated announcement only, 2025-03-18; not a requirement and not a delivered service) |
| Dubai and Abu Dhabi security authorities | to find | official-issuer | Emirate information security rules |
| DIFC and ADGM data protection authorities | to find | official-issuer | Free-zone data protection regimes; transfer and processor rules |
| Central Bank of the UAE, health, energy and education authorities | to find | official-issuer | Sector rules |
| Federal cybersecurity authority (name to find) | to find | official-issuer | Information assurance and cybersecurity standards, cloud security requirements, incident reporting |
| TDRA telecom regulation pages | to find | official-issuer | Telecom overlay: rules on telecom services, SMS and voice, hosting |
| TDRA Digital Government, UAE Pass service page | https://dgov.tdra.gov.ae/services/uae-pass | official-issuer | UAE PASS populations, registration documents, and the nine-step process for government entities |
| UAE PASS developer documentation home | https://docs.uaepass.ae/ | official-issuer | Managing bodies, which entity types can use each feature |
| UAE PASS developer FAQ | https://docs.uaepass.ae/faq | official-issuer | Populations, visitor support, charges (undated lines; treat as unconfirmed) |
| UAE PASS web authentication endpoints | https://docs.uaepass.ae/feature-guides/authentication/web-application/endpoints | official-issuer | Production and staging OAuth 2.0 endpoints |
| UAE PASS authorisation code and access token pages | https://docs.uaepass.ae/feature-guides/authentication/web-application/1.-obtaining-the-oauth2-access-code and https://docs.uaepass.ae/feature-guides/authentication/web-application/2.-obtaining-the-access-token | official-issuer | acr_values, token response, ID token behaviour |
| UAE PASS mobile application requirements | https://docs.uaepass.ae/feature-guides/authentication/mobile-application/requirements | official-issuer | Mobile flow: web view, Mobile ID URI scheme that launches the Mobile ID application |
| UAE PASS attributes list | https://docs.uaepass.ae/resources/attributes-list | official-issuer | userType and the level-of-assurance attribute returned to relying parties |
| UAE PASS user account types | https://docs.uaepass.ae/quick-start-guide-uae-pass-staging-environment/user-account-types | official-issuer | SOP1, SOP2 and SOP3 account levels and how each is verified |
| UAE PASS onboarding, initiation phase | https://docs.uaepass.ae/getting-onboarded-with-uae-pass/onboarding-process-for-uae-pass-service-providers/initiation-phase | official-issuer | Request through the developer portal, entity type, trade licence for private entities |
| UAE PASS onboarding, development phase | https://docs.uaepass.ae/getting-onboarded-with-uae-pass/onboarding-process-for-uae-pass-service-providers/development-phase | official-issuer | Service provider agreement or MOU, staging credentials |
| UAE PASS onboarding, go-live phase | https://docs.uaepass.ae/getting-onboarded-with-uae-pass/onboarding-process-for-uae-pass-service-providers/go-live-phase | official-issuer | Go-live form per feature, production credentials, production assessment |
| Abu Dhabi Department of Government Enablement and Abu Dhabi Digital Authority, policy pages | to find | official-issuer | Abu Dhabi government data, cloud and information security policy; UAE PASS co-management |
| Digital Dubai | to find | official-issuer | Dubai government data, cloud and digital policy; UAE PASS co-management |
| Government identity and digital-service bodies of other emirates (scope to decide) | to find | official-issuer | Emirate-level government policy outside Abu Dhabi and Dubai, only if the owner puts those emirates in scope |
| Securities and capital markets regulator (name to find) | to find | official-issuer | Banking and finance overlay: capital markets technology and data rules |
| Financial free-zone financial regulators (names to find) | to find | official-issuer | Banking and finance overlay: technology and outsourcing rules for firms in those zones |
| Federal health regulator and emirate health authorities, including those of Abu Dhabi and Dubai (names to find) | to find | official-issuer | Health overlay: health data, hosting and information-exchange rules |
| Federal and emirate finance departments and procurement authorities (names to find) | to find | official-issuer | Public procurement and tender rules for cloud and software offers |
| Authority for digital accessibility requirements (name to find) | to find | official-issuer | Accessibility standard in force for public-facing and government digital services |
| Core42 and G42 public pages on the Core42 Sovereign Public Cloud | to find | official-issuer | Offering scope, services, data location, who may buy it. A company page is a vendor source; the pack records it as a vendor statement unless a UAE government body states it |
| Microsoft Learn, Microsoft Entra External ID custom OpenID Connect federation | https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-custom-oidc-federation-customers | microsoft | Microsoft side of UAE PASS federation: what an external tenant needs from an OpenID Connect provider. Not a source for any rule |
| Microsoft blog, Middle East commitment announcement of 2026-09-23 | https://blogs.microsoft.com/on-the-issues/2026/09/23/microsoft-strengthens-its-commitment-to-the-middle-east-by-investing-in-technology-digital-resilience-and-people/ | microsoft | Microsoft sovereign-cloud and data-protection sovereignty announcements for the UAE (announced, conditional). Owned by F7's offering facts; C1 points to it |
| Microsoft Middle East and Africa news centre, Core42 whitepaper release | https://news.microsoft.com/en-xm/2025/05/27/microsoft-and-core42-present-comprehensive-whitepaper-on-the-critical-role-of-sovereign-public-clouds-in-the-ai-era/ | microsoft | Microsoft naming of the Core42 Sovereign Public Cloud on Azure for the UAE. Does not state data location or service scope |
| Microsoft news, Microsoft 365 Copilot in-country processing in the UAE | https://news.microsoft.com/source/emea/2025/10/microsoft-announces-in-country-data-processing-for-microsoft-365-copilot-in-the-uae-to-accelerate-ai-adoption/ | microsoft | Announced in-country processing for qualified UAE organisations; owned by the register's residency record, C1 states it only as an announcement |

## Items to cover
| Item | Country | Issuer | Volatility class | Residency record needed (yes or no) |
|---|---|---|---|---|
| Federal personal data protection law: scope, exclusions, roles and lawful bases | uae | federal government (to confirm) | semi-stable | no |
| Federal personal data law: data subject rights, records, impact assessment, data protection officer and breach notification | uae | UAE Data Office (to confirm) | semi-stable | no |
| Federal personal data law: supervisory powers, penalties and enforcement practice | uae | UAE Data Office (to confirm) | volatile | no |
| Interaction of the federal personal data law with sector, government and free-zone regimes (which regime binds which entity type) | uae | UAE Data Office and sector regulators (to find) | volatile | no |
| Cross-border transfer conditions, routes and regulator guidance, executive regulations and their implementation status | uae | UAE Data Office (to confirm) | volatile | no |
| DIFC and ADGM data protection regimes, including cross-border transfer and processor rules | uae | DIFC, ADGM authorities | semi-stable | no |
| Rules requiring data to be stored or processed in the UAE, or limiting access from abroad, outside the personal data law (sector-neutral and government localisation rules), with the facets each covers | uae | to find | volatile | no |
| Federal government cloud and data policy | uae | TDRA (to confirm) | volatile | no |
| Federal information assurance baseline and cybersecurity standards for UAE entities, including incident reporting duties | uae | TDRA (to confirm) and federal cybersecurity authority (to find) | semi-stable | no |
| Cloud security requirements for cloud use by regulated and government entities, including provider assurance expectations | uae | to find | semi-stable | no |
| Critical and national infrastructure protection rules, where the engagement's entity qualifies | uae | to find | semi-stable | no |
| Dubai and Abu Dhabi information security rules | uae | emirate authorities (to confirm) | semi-stable | no |
| Abu Dhabi and Dubai government data management, cloud and digital policy | uae | Abu Dhabi Department of Government Enablement, Abu Dhabi Digital Authority, Digital Dubai (to confirm) | volatile | no |
| Government data classification, sharing and handling rules (federal and emirate), as an input to D-F6-01 | uae | to find | semi-stable | no |
| Sovereign or partner-operated cloud offerings for government: status and what each keeps in the country | uae | emirate government bodies | residency | yes |
| Abu Dhabi government sovereign cloud agreement with Microsoft and Core42: status, scope and what stays in the UAE | uae | Abu Dhabi Department of Government Enablement | residency | yes |
| Core42 Sovereign Public Cloud: services included, data location, who may buy it, onboarding terms | uae | Core42, a G42 company (vendor; to confirm) | residency | yes |
| Microsoft sovereign cloud portfolio for the UAE (Sovereign Public Cloud, Sovereign Private Cloud, Project Digital Shield, data-protection sovereignty and business continuity commitments): availability per service | uae | Microsoft (not a UAE issuer) | residency | yes |
| Other sovereign or partner-operated cloud offerings serving UAE entities, and what each keeps in the country | uae | to find | residency | yes |
| UAE PASS: what it is, who runs it, features (authentication, data and document sharing, digital signature) and which entity types may use each | uae | UAE PASS (Digital Dubai, TDRA, Abu Dhabi Digital Authority) | volatile | no |
| UAE PASS: user populations (citizens, residents, visitors, GCC citizens), documents needed to register, and the disagreeing statements on visitor support | uae | UAE PASS and TDRA Digital Government | volatile | no |
| UAE PASS onboarding: entity eligibility, agreements, go-live, account assurance levels | uae | UAE PASS programme | volatile | no |
| UAE PASS: account levels SOP1, SOP2 and SOP3, how each is verified and what each allows | uae | UAE PASS | volatile | no |
| UAE PASS: relying-party onboarding for private entities (developer portal request, trade licence, service provider agreement, staging, go-live form, production assessment) | uae | UAE PASS | volatile | no |
| UAE PASS: onboarding for government entities (nine-step TDRA process, MOU, TDRA approval; document sharing through GSB) | uae | TDRA Digital Government and UAE PASS | volatile | no |
| UAE PASS: technical integration (OAuth 2.0 endpoints for production and staging, token and ID token behaviour, acr_values, userType, web and mobile flows) | uae | UAE PASS | volatile | no |
| UAE PASS: charges and service terms | uae | UAE PASS | volatile | no |
| UAE PASS: federation with an external identity provider such as Microsoft Entra External ID custom OpenID Connect, what is documented and what is not | uae | UAE PASS (official-issuer) and Microsoft Learn (microsoft) | volatile | no |
| Electronic signature and trust-service rules: legal effect of the advanced and qualified signature levels UAE PASS offers | uae | to find | semi-stable | no |
| Digital accessibility requirements for public-facing and government digital services, as an input to F4 | uae | to find | semi-stable | no |
| Public procurement and tender rules bearing on cloud and software offers, as an input to S1 | uae | federal and emirate finance and procurement authorities (to confirm) | volatile | no |
| Banking and finance overlay: outsourcing, cloud, cybersecurity, operational resilience and data rules for banks and other licensed financial institutions | uae | Central Bank of the UAE | semi-stable | no |
| Banking and finance overlay: capital markets technology and data rules, and technology and outsourcing rules for firms in the financial free zones | uae | securities regulator and financial free-zone regulators (to find) | semi-stable | no |
| Health overlay: health data rules and emirate health authority rules (federal, Abu Dhabi and Dubai health data, hosting and information-exchange rules) | uae | federal and emirate health authorities | semi-stable | no |
| Telecom overlay: rules on telecom services, hosting, and SMS and voice messaging to UAE numbers (including any sender registration), as an input to D-A3-06 | uae | TDRA | semi-stable | no |
| Energy overlay: electricity, water, oil and gas rules on technology, data and critical infrastructure | uae | to find | semi-stable | no |
| Education overlay: student data, e-learning and technology rules for federal and emirate education institutions | uae | to find | semi-stable | no |
| Government overlay: rules for federal and emirate government entities beyond the core government items, including shared government platforms and hosting mandates | uae | federal and emirate bodies | volatile | no |
| Other-regulated overlay: sectors outside the six above (for example insurance, legal and professional services, real estate, transport and aviation, defence and security), scope to confirm | uae | to find | semi-stable | no |

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2). It comes from the budget's two skill-equivalents for C1 and C2 (600k, assumption A-6), plus about 30k Haiku (10% of the draft figure, assumption A-3), plus a share of the Opus batch review at M3. The budget gives the packs no separate figure for scenario runs or grading, which the 910k per skill includes for skills; whether the pack needs more is an open question. The 300k was set for about 16 items each; this list has about 40 rows, so the figure may be low, and the M3 draft reports the actual.
- Planned size: about 1,500 words (about 2,250 tokens) for the core pack as a guide, not a cap. Legal content is never trimmed to fit. The measured size is reported to the owner against the 11,500 two-country budget, and a residency-core extract is a fallback only if a measurement fails and the owner chooses it. The seven overlays are references loaded when the sector applies.
- Owner model tier for drafting: Sonnet, drafting from official sources with owner or legal confirmation. The pack owns no decision rules; Opus reviews it in the M3 batch, and the client's legal team or the owner confirms each item before release (assumption; open question).
- Re-check cadence: the volatility classes above are provisional. Items that state a status (offerings, UAE PASS onboarding, executive regulations, procurement rules) are volatile (90 days); instruments and standards are semi-stable (180 days); residency-class items are 60 days. A residency item is also re-checked whenever a skill run relies on it (capability switch).
- Retires or trims old packs: the UAE regulatory and residency context pack (monolith, split between this pack and other skills; retires at the M3 close); the national digital identity onboarding content from the integration packs (moves here, spec/disposition.md). The old pack is not a source of facts: every item is re-sourced from an official issuer. Whether the old pack may serve as a topic checklist is an open question. Anything in it that is an engagement fact stays in the knowledge base as an engagement context pack.

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Official URLs for the issuers marked "to find" or "to confirm": federal legislation portal, UAE Data Office, cybersecurity authority, TDRA telecom pages, Abu Dhabi and Dubai government policy pages, the central bank and securities regulator, DIFC and ADGM, health, energy, education, procurement and accessibility authorities | research | Issuer table, every item |
| Are the candidate issuer and regulator names in this spec correct? They were named from the drafter's general knowledge, not from any repository source or the register (except TDRA, Digital Dubai, Abu Dhabi Digital Authority and the Department of Government Enablement, which UAE PASS and government pages name); none enters the pack until read at an official source. The same applies to the instruments the researcher may meet (for example emirate health information-exchange and information-security standards, the free-zone data protection laws, and the federal health ICT law), which are things to look for only | research | Issuer table, every item whose issuer is a candidate |
| Which UAE rules, federal, emirate-level or sector, require storage or processing in the UAE, and which restrict access from abroad; and for each, which of the five facets (stored, processed, logged, backup-or-dr, support-access) it covers | research, then client legal | D-F7-01 facets in scope; every residency verdict |
| Does any UAE rule restrict where backups and disaster-recovery copies are held, and is disaster recovery in another country permitted for any class of data | research, then client legal | Backup-or-dr facet in D-F7-01; D-F7-02 |
| Does any UAE rule restrict support or remote access to data by personnel outside the UAE, including a cloud vendor's support engineers (no Microsoft page read names the UAE for support access) | research, then client legal | Support-access facet in D-F7-01; D-F7-05 |
| Do UAE rules on logs and audit trails require in-country retention or restrict export | research, then client legal | Logged facet in D-F7-01 |
| Current status of executive regulations for transfers and of any transfer guidance, and what is in force today | research | Personal data law items; cross-border transfer item |
| How the personal data law's scope interacts with government entities, sector regimes (health, banking and credit) and free zones: which regime binds which entity type | research, then client legal | Scope and interaction items; D-F7-01 |
| Where federal and emirate-level rules overlap or conflict, which prevails, and how the pack states it without giving legal advice | research, then client legal | Government cloud and data items; pack structure |
| Which emirates beyond Abu Dhabi and Dubai are in scope for government policy, and which free zones beyond DIFC and ADGM | owner | Emirate-level and free-zone items; issuer table |
| Authorities and sources for energy and education | research | Those two overlays |
| Are the seven overlay names enough, and what is the scope of other-regulated | owner | Overlays; other-regulated item |
| Do C1 and C2 or the sector overlays supply class names for D-F6-01 (this is also F6's open question), and which government or sector classification schemes exist | M3 draft; F6 | D-F6-01 options; government data classification item |
| Does UAE PASS publish an OpenID Connect discovery document; can Microsoft Entra External ID federate to UAE PASS directly or does it need a broker (the Microsoft pages read name no national identity scheme and the UAE PASS endpoints page lists no discovery address) | research | UAE PASS federation item; D-A2-05 |
| UAE PASS visitor support: the TDRA page says visitors can use it with a passport or other official document, one FAQ line marks visitors as upcoming, and another FAQ line says visitors can register with a passport or GCC ID. Which statement is current, and from what date (the FAQ pages are undated) | research | UAE PASS populations item; D-A2-05 audiences |
| UAE PASS charges: the FAQ line says there are no charges but mentions a review in 2021 and is undated. What are the current terms, and who confirms (the onboarding team) | research, owner | UAE PASS charges item; F2 cost basis |
| Where UAE PASS processes identity assertions and holds sign-in logs, and whether a relying party can influence it (no page read says) | research | Residency of identity processing and logging in D-A2-05 and D-F7-01 |
| How acr_values map to the SOP1, SOP2 and SOP3 levels: the sample request uses a low authentication level and the userType attribute carries the level, but the mapping is not stated on any page read | research | UAE PASS technical integration item |
| What GSB means in the UAE PASS document-sharing line for government entities, and whether the route is documented: the page names the abbreviation without expanding it | research | UAE PASS government onboarding item |
| Current delivery status and scope of the Abu Dhabi sovereign cloud: the Department of Government Enablement release describes an agreement and a target ("will create"), not a delivered service, and the register holds the fact as unverified | research | Abu Dhabi sovereign cloud item; D-F7-05 |
| What the Core42 Sovereign Public Cloud includes, where data is held, whether the private sector can buy it, and what Microsoft or the UAE government states about it (the one statement read is a vendor quotation) | research | Core42 item; D-F7-05 |
| Availability per service and country of Microsoft's September 2026 sovereign-cloud, Project Digital Shield and data-protection sovereignty announcements: they are announced and conditional, with no per-country availability | research | Microsoft sovereign portfolio item; D-F7-05 |
| Boundary between C1 and the register: C1 states government and regulator announcements as dated announcements; the register's residency records hold Microsoft service behaviour, including Microsoft's own announcements such as Microsoft 365 Copilot in-country processing. Confirm that this split holds for every announced capability | owner; F7 | Offering items; residency-class rows |
| Who confirms items with legal, and when. The roadmap assumes the owner or the client's legal team; the owner has not stated it | owner | The confirm label on every item |
| What "date" the label shows: date of the instrument, date in force, date last amended or date read. This spec proposes all four where the source gives them | owner | Item form |
| Unreachable official sources: five TDRA pages returned a 503 error at the gate I re-fetch of the register. What is the handling: a browser-rendered fetch step in research, a manual read, or mark the item unverified | research; owner | Verification of every UAE item |
| Which language of an official instrument governs, and how the pack quotes it where the Arabic text is the official one; whether the 25-word verbatim excerpt may be in Arabic | owner; research | Facts schema use for UAE items |
| Whether volatility classes are right: instruments are provisionally semi-stable, statuses and onboarding volatile; some regulators change guidance often | research | Re-check cadence for every item |
| Partly answered by OD29 (2026-12-13): e-invoicing is in scope as an integration service (the pack holds the tax-authority rules such a service must meet) for a solution that issues, exchanges or stores tax invoices, and strict ERP and finance platforms are outside the library's scope. Still open: does this pack cover UAE e-invoicing, VAT and other tax-technology rules for such a solution, and the rest of the "leaves out" list (labour, intellectual property, consumer protection, cybercrime) | owner | Scope; D-F2 inputs if tax is added |
| Does the pack state any language requirement (for example Arabic in government-facing documents or portals), only where an official source states one; Arabic is never a default | owner | D-P1-07 inputs |
| Procurement and tender rules: which entity types, and whether in-country value scoring or local content rules are in scope for S1 | owner; research | Tender rules item; S1 |
| Which accessibility standard is in force and for which entities | research | Accessibility item; F4 input |
| Whether the old UAE pack may serve as a topic checklist even though it is not a source of facts, and who checks what it held against the new item list | owner | Drafting; the disposition row |
| Split of the item list between the core pack and the overlays: are emirate government policies and government data classification core or overlay, and where does the government overlay start | M3 draft | Pack structure; pack size |
| How large is the pack with all rows stated (planned about 1,500 words, a guide, not a cap; legal content is not trimmed to fit); if larger, report to the owner, who may choose a residency-core extract or a different split | M3 draft | Pack size; two-country budget |
| Source layout and metadata for a pack: the sidecar schema, the source layout and the lint rules describe skills only (the sidecar id pattern excludes C1 and C2), so where do the pack, its overlay references and any metadata live, and how does the linter check a pack's facts | owner; tooling at the M3 entry | Building the pack |
| Whether the pack needs a trigger test (L13 names tests per skill ID), and which near-miss prompts apply (C2, F7, A2) | M3 draft | Catalogue line quality |
| Cost of scenario runs and grading for the pack, which the budget does not price separately (the packs carry 300k each; skills carry 910k) | owner | M3 budget |
