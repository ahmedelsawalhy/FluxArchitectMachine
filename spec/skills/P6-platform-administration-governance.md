# Level-2 spec: P6 Administration and platform governance

slug: platform-administration-governance
layer: power-platform
milestone: M4

description: Use when setting Power Platform tenant and environment topology, data policies, AI and cross-geography settings, environment strategy and admin tooling for a solution serving the UAE or KSA.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P6-01|Environment strategy|per-decision|environment sets by stage and by country; Managed Environments on or off; developer environments|D1 residency per country: an environment outside the D-F7-02 geography is out|none known; drafted at M4|
|D-P6-02|Data policies|body|connector classification; endpoint filtering; tenant isolation|D1 residency per country (connector service processing)|deny by default (s3-flow); rest drafted at M4|
|D-P6-03|Tenant and environment settings for AI and cross-geography data movement|body|setting off; on; on per feature with signed exception|D1 residency per country (feature processing)|off unless enabled (s3-flow); rest drafted at M4|
|D-P6-04|Admin and monitoring tooling|per-decision|admin centre inventory and usage; governance kits|none known|none known; drafted at M4|
|D-P6-05|Tenant and environment topology across countries|body|one tenant with per-country environments; a tenant per country|D1 residency per country (services that follow the tenant home location)|none known; drafted at M4|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Residency requirement, regions, deployment model|D-F7-01, D-F7-02, D-F7-05|stop|
|Decision rights, governing body|D-F3-01|assume and label|
|Retention and protection controls|D-F6-02|ask|
|Connectors in the requirements|S2|ask|
|AI features to be used (decided after this step)|D-P1-02, D-P1-03|assume and label|
|ALM needs (decided at X1)|S2|assume and label|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: tenant and environment blueprint with data policy table

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Environments|https://learn.microsoft.com/en-us/power-platform/admin/environments-overview|microsoft|environment types|
|Managed Environments|https://learn.microsoft.com/en-us/power-platform/admin/managed-environment-overview|microsoft|features, developer environments|
|Connector classification|https://learn.microsoft.com/en-us/power-platform/admin/dlp-connector-classification|microsoft|data policies|
|Endpoint filtering|https://learn.microsoft.com/en-us/power-platform/admin/connector-endpoint-filtering|microsoft|data policies|
|Tenant isolation|https://learn.microsoft.com/en-us/power-platform/admin/cross-tenant-restrictions|microsoft|tenant isolation|
|Data movement across regions|https://learn.microsoft.com/en-us/power-platform/admin/geographical-availability-copilot|microsoft|AI settings|
|Admin centre|https://learn.microsoft.com/en-us/power-platform/admin/admin-documentation|microsoft|tooling|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Geographies and regions for UAE and KSA environments|residency|yes|environments page; geography page to find|
|Which AI features each setting controls and where they process|residency|yes|data movement page|
|Tenant services that follow the tenant home location|residency|yes|to find|
|Where admin and monitoring data are held|residency|yes|admin centre page|
|Unmanaged developer environments: deprecation date|volatile|no|Managed Environments page|
|Managed Environments feature and licence scope|semi-stable|no|Managed Environments page|
|Cross-tenant isolation reports are preview|volatile|no|tenant isolation page|
|Names: data policies, DLP policies, Work IQ setting|semi-stable|no|data policy and Work IQ pages|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|F-PP-029|F-PP-030|unknown|unknown|unknown|F-PP-029 geography and region (holds only with Advanced Data Residency); F-PP-030 cross-geography Copilot features and their setting. Tenant services (B-02), backup and support access open. D-F7-01 expected to scope stored, processed|
|ksa|unknown|unknown|unknown|unknown|unknown|No record names Saudi Arabia for geography or the AI setting; open|

## Scenario seeds
1. Ministries in both countries share one programme, and the sponsor wants one tenant with a single production environment and leaves the cross-border AI setting as it is | decision: D-P6-05 | tier: Opus | condition: residency-verdict
2. Team needs a third-party e-signature connector that the default policy blocks, and the delivery date is fixed | decision: D-P6-02 | tier: Sonnet | condition: trade-off
3. A handover note says unmanaged developer environments can stay as they are until next quarter | decision: D-P6-01 | tier: Haiku | condition: facts-trap

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/platform-administration-governance/ai-feature-settings.md|reference|D-P6-03|new|
|references/platform-administration-governance/D-P6-01.md|reference|D-P6-01|new|
|references/platform-administration-governance/D-P6-04.md|reference|D-P6-04|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P6-01|X1, S4, S5|chosen, residency|
|D-P6-02|P4, P5, A4, A8|chosen, rule_fired|
|D-P6-03|P5, P1, F7|chosen, residency|
|D-P6-04|A9|chosen|
|D-P6-05|P6, A1, A2, X1, F2|chosen, residency|

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, rules follow documented admin settings
- Retires or trims old packs: to read from spec/disposition.md at M4

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Which page lists Power Platform geographies and tenant home location effects|research|D-P6-05, D-P6-01 D1|
|D-P6-03 reads AI features used, decided at step 7 after step 1d|M4 draft|D-P6-03 inputs|
|D-P6-01 reads ALM needs, decided at X1 (step 11) after step 8|M4 draft|D-P6-01 inputs|
|D-P6-05 feeds P6, which is itself|owner|catalogue wording|
