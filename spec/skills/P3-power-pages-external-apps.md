# Level-2 spec: P3 Power Pages and external apps

slug: power-pages-external-apps
layer: power-platform
milestone: M4

description: Use when designing a Power Pages portal or other external-facing app for UAE or KSA users: sign-in set-up, permissions, anonymous access and abuse controls, and where portal logic runs.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P3-01|Authentication set-up per external audience|body|Entra External ID; Entra ID guests; another provider by standard protocol (to confirm)|none known|none known; drafted at M4|
|D-P3-02|Permission model|body|table permissions; web roles; merged security roles|none known|none known; drafted at M4|
|D-P3-03|Anonymous access scope and abuse controls|body|no anonymous access; scoped read-only anonymous; anonymous with rate limits and bot protection|none known|none known; drafted at M4|
|D-P3-04|Where portal logic runs|per-decision|server-side logic; client-side; Azure back-end|D1 residency per country: Azure back-end region tested against D-F7-01|none known; drafted at M4|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Power Pages chosen as app type|D-P1-02|stop|
|Identity provider, national scheme|D-A2-01, D-A2-05|stop|
|Dataverse security model|D-P2-02|ask|
|Extensibility mechanism|D-P2-04|assume and label|
|Threat model|D-A8-01|assume and label|
|Audiences per country, public content|S2, owner|ask|
|Residency requirement and regions|D-F7-01, D-F7-02|stop|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: portal access design (audiences, sign-in, permissions, anonymous scope)

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Power Pages introduction|https://learn.microsoft.com/en-us/power-pages/introduction|microsoft|scope, status|
|Table permissions|https://learn.microsoft.com/en-us/power-pages/security/table-permissions|microsoft|permission model|
|Web roles|https://learn.microsoft.com/en-us/power-pages/security/create-web-roles|microsoft|permission model|
|Microsoft Entra External ID|https://learn.microsoft.com/en-us/entra/external-id/external-identities-overview|microsoft|sign-in options|
|Power Pages authentication|to find|microsoft|D-P3-01 options|
|Power Pages anonymous access, limits|to find|microsoft|D-P3-03 options|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Power Pages availability, data stored and processed, per country|residency|yes|Power Pages page; geography page to find|
|Where portal logs and Azure back-end calls run|residency|yes|to find|
|Supported sign-in providers and any deprecations|volatile|no|authentication page, to find|
|Table permissions: custom access type is preview|volatile|no|table permissions page|
|Built-in rate limiting and bot protection, if any|volatile|no|to find|
|Web role and merged security role behaviour|semi-stable|no|web roles page|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|unknown|unknown|unknown|unknown|unknown|Power Pages (B-05) has no verified record. Whether the environment-level record covers portal data is open. D-F7-01 expected to scope stored, processed, logged|
|ksa|unknown|unknown|unknown|unknown|unknown|No record names Saudi Arabia for Power Pages; open|

## Scenario seeds
1. Citizen portal for both countries calls an Azure back-end for eligibility logic; the Saudi team proposes the nearest UAE region | decision: D-P3-04 | tier: Sonnet | condition: residency-verdict
2. Public service portal expects heavy anonymous traffic to a content list and one form, while the security lead wants every page behind sign-in | decision: D-P3-03 | tier: Opus | condition: trade-off
3. Contractors sign in with a national digital identity, but the requirements do not say which user types see which tables | decision: D-P3-02 | tier: Sonnet | condition: missing-fact

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/power-pages-external-apps/permission-model.md|reference|D-P3-02|new|
|references/power-pages-external-apps/D-P3-04.md|reference|D-P3-04|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P3-01|A8|chosen, depends_on|
|D-P3-02|A8, S4|chosen|
|D-P3-03|A1, A8|chosen, risk|
|D-P3-04|A7, A3|chosen, residency|

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, rules follow documented portal features
- Retires or trims old packs: to read from spec/disposition.md at M4

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Which Learn pages cover Power Pages authentication and anonymous access limits|research|D-P3-01, D-P3-03 options|
|Residency record for Power Pages and its logs|research|residency row, D-P3-04 D1|
|D-P3-04 feeds A3 but runs at S3 step 8, after A3 (step 6)|M4 draft|D-P3-04 handoff order|
