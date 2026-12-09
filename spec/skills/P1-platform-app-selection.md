# Level-2 spec: P1 Platform and app selection

slug: platform-app-selection
layer: power-platform
milestone: M4

description: Use when choosing the build platform, app type, agent platform, data platform, Dynamics 365 modules, offline approach or Arabic localisation for a Power Platform and Dynamics 365 solution in the UAE or KSA.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P1-01|Build platform per component|body|Power Platform; Dynamics 365 app; Azure custom; existing system|D1 residency per country: platform not offered in the D-F7-02 region is out|none known; drafted at M4|
|D-P1-02|App type per experience|body|canvas; model-driven; Code Apps; generative pages; Power Pages|D1 residency per country (authoring, generative features)|none known; drafted at M4|
|D-P1-03|Agent platform per AI use case|body|Copilot Studio; Foundry; custom code|D1 residency per country (prompts, model hosting)|none known; drafted at M4|
|D-P1-04|Operational data platform|per-decision|Dataverse; Azure data store; existing system of record|D1 residency per country|none known; drafted at M4|
|D-P1-05|Dynamics 365 apps and modules|per-decision|modules to list at research|D1 residency per country (module storage, processing)|none known; drafted at M4|
|D-P1-06|Offline and mobile strategy|per-decision|offline model-driven or canvas; custom mobile app; online only|D1 residency per country (offline copies)|none known; drafted at M4|
|D-P1-07|Language and localisation, asked per channel first|per-decision|not in scope for the channel; native Arabic and right-to-left per app type; custom handling; translation|D1 residency per country (translation processing); D2: option that cannot meet a need the customer stated for that channel is out; where the customer does not care, "not in scope" is chosen and constrains no app type or platform|Arabic and right-to-left is never a default requirement; the decision starts by asking per channel whether it matters; drafted at M4|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Requirements and fit-gap|D-S2-01, D-S2-03|assume and label|
|Delivery model, team skills|D-F3-02|assume and label|
|Time and budget envelope|D-F1-03|ask|
|Residency requirement, regions|D-F7-01, D-F7-02|stop|
|Data classes, AI risk level|D-F6-01, D-F6-03|ask|
|Users, devices, connectivity; per channel, whether Arabic and right-to-left matter (not assumed)|owner, S2|ask|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: platform and app selection summary, one line per component

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Power Apps overview|https://learn.microsoft.com/en-us/power-apps/powerapps-overview|microsoft|app types|
|Code Apps|https://learn.microsoft.com/en-us/power-apps/developer/code-apps/overview|microsoft|status|
|Generative pages|https://learn.microsoft.com/en-us/power-apps/maker/model-driven-apps/generative-pages|microsoft|status, regions|
|Mobile offline|https://learn.microsoft.com/en-us/power-apps/mobile/mobile-offline-overview|microsoft|offline status|
|Dynamics 365|https://learn.microsoft.com/en-us/dynamics365/get-started/|microsoft|module list|
|Copilot Studio|https://learn.microsoft.com/en-us/microsoft-copilot-studio/fundamentals-what-is-copilot-studio|microsoft|agent platform|
|Microsoft Foundry|https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-foundry|microsoft|agent platform|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Platforms offered in UAE and KSA regions|residency|yes|Dynamics 365 page; geography page to find|
|Where generative pages and Copilot features process data|residency|yes|generative pages page|
|Where Copilot Studio and Foundry process prompts|residency|yes|Copilot Studio, Foundry pages|
|Where offline copies are held|residency|yes|mobile offline page|
|Generative pages status and regional limits|volatile|no|generative pages page|
|Code Apps status|volatile|no|Code Apps page|
|Mobile offline status (two Learn pages differ)|volatile|no|mobile offline page|
|Arabic and right-to-left support per app type|semi-stable|no|to find|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|F-PP-029|F-PP-030|unknown|unknown|unknown|F-PP-029 holds only with Advanced Data Residency and the UAE region selected. Records are environment level and Copilot features; Power Apps, Dynamics 365 apps and Foundry have none. D-F7-01 expected to scope stored and processed|
|ksa|unknown|unknown|unknown|unknown|unknown|No record names Saudi Arabia here; region availability open|

## Scenario seeds
1. Client serves both countries and wants generative pages plus Copilot summaries on Dynamics 365 records, saying preview features are acceptable | decision: D-P1-02 | tier: Sonnet | condition: residency-verdict
2. Field inspectors work in basements with patchy signal; one Learn page calls mobile offline preview and another describes it as available | decision: D-P1-06 | tier: Haiku | condition: conflict
3. Case-management need is mostly met by a Dynamics 365 app, but the team is citizen developers and the budget envelope is tight | decision: D-P1-01 | tier: Opus | condition: trade-off

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/platform-app-selection/app-type-comparison.md|reference|D-P1-02|new|
|references/platform-app-selection/D-P1-04.md to D-P1-07.md|reference|D-P1-04 to D-P1-07, one each|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P1-01|every P and A skill, F2, S3|chosen, residency|
|D-P1-02|P2, P3, A2, X1|chosen, residency|
|D-P1-03|P5, A5, A4|chosen, residency|
|D-P1-04|P2, A7, A6|chosen, residency|
|D-P1-05|P2, F2, X1, S5|chosen, licence_cost|
|D-P1-06|P2, A2, A8, X1|chosen, residency|
|D-P1-07|P2, P3, P5, A5, S4|chosen, depends_on|

## Estimate and ownership
- Build cost: 300k Sonnet tokens plus 60k Opus for the decision rules (assumption; measured in M2)
- Owner model tier for drafting: Opus, platform choice sets which S3 steps apply
- Retires or trims old packs: to read from spec/disposition.md at M4

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Which page lists Power Platform and Dynamics 365 regions|research|D-P1-01 D1|
|Which page covers Arabic and right-to-left per app type (owner Q2: asked per channel, never a default)|research|D-P1-07|
|Do Power Apps, Dynamics 365 apps, Foundry get residency records|research|D-P1-02 to D-P1-06 verdicts|
|names.yml lists only generic Dynamics 365|research|D-P1-05 options|
