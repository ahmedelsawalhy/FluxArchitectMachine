# Level-2 spec: P5 Copilot Studio and agents

slug: copilot-studio-agents
layer: power-platform
milestone: M2

description: Use when designing a Copilot Studio agent for a UAE or KSA solution: harness and decomposition, knowledge, tools and MCP, channels, agent controls, and extending Microsoft 365 Copilot.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P5-01|Harness and agent decomposition|body|Microsoft Copilot, standard or Customer Conversation harness; single, child or connected agents|D1 residency per country (harness feature processing)|none known; drafted at M2|
|D-P5-02|Knowledge sources and grounding|body|Copilot Studio knowledge sources; Dataverse business skills; Copilot connectors; Foundry index (D-A5-03)|D1 residency per country (grounding queries, indexes)|none known; drafted at M2|
|D-P5-03|Agent tools and authentication|body|connectors; MCP; agent-to-agent; flows; computer use|D1 residency (tool endpoint region); D2: connector or feature not allowed by D-P6-02 or D-P6-03 is out until re-opened|none known; drafted at M2|
|D-P5-04|Channels and publishing targets|per-decision|Teams; Microsoft 365 Copilot; web; voice|D1 residency per country (channel processing); unconfirmed Saudi processing is "not confirmed" (F5 shared rule): the agent goes live for Saudi data only after a named client owner accepts the risk in writing, and is held back until then|none known; drafted at M2|
|D-P5-05|Agent-level controls|per-decision|authentication mode; sharing; maker restrictions; generative settings|none known|none known; drafted at M2|
|D-P5-06|Extension approach for Microsoft 365 Copilot|per-decision|declarative agent; API plugin or MCP tool; Copilot connector; Copilot Studio agent published to it|D1 residency per country (Copilot processing, endpoints)|none known; drafted at M2|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Agent platform per use case|D-P1-03|stop|
|AI risk level, data classes|D-F6-03, D-F6-01|ask|
|Model deployment type|D-A5-02|ask|
|Non-human identity|D-A2-03|assume and label|
|Licence model|D-F2-01|assume and label|
|Data policies, AI settings|D-P6-02, D-P6-03|stop|
|Content locations, audience, tools|owner, S2|ask|
|Residency requirement and regions|D-F7-01, D-F7-02|stop|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: agent design sheet (harness, knowledge, tools, channels, controls)

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Copilot Studio|https://learn.microsoft.com/en-us/microsoft-copilot-studio/fundamentals-what-is-copilot-studio|microsoft|scope|
|Harnesses|https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview|microsoft|harness choice|
|Child and connected agents|https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-add-other-agents|microsoft|decomposition|
|Knowledge sources|https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-copilot-studio|microsoft|grounding|
|MCP in Copilot Studio|https://learn.microsoft.com/en-us/microsoft-copilot-studio/agent-extend-action-mcp|microsoft|tools|
|Dataverse business skills|https://learn.microsoft.com/en-us/microsoft-sales-copilot/business-skills-dataverse|microsoft|grounding reference|
|Declarative agents|https://learn.microsoft.com/en-us/microsoft-365-copilot/extensibility/overview-declarative-agent|microsoft|extension|
|MCP and API plugins|https://learn.microsoft.com/en-us/microsoft-365-copilot/extensibility/overview-api-plugins|microsoft|extension|
|Copilot connectors|https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/overview|microsoft|extension|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Where each harness stores and processes data, per country|residency|yes|harnesses overview|
|Where grounding queries run and indexes are held|residency|yes|knowledge sources page|
|Where channels and tool endpoints process data|residency|yes|to find|
|Where Microsoft 365 Copilot processes prompts, per country|residency|yes|extensibility pages|
|Harness names: two Learn pages differ|semi-stable|no|harnesses overview, licensing page|
|Preview parts: connected agent types, business skills, computer use|volatile|no|agents, business skills pages|
|Credit consumption by channel and feature|volatile|no|licensing page, F2 owns|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|F-PP-031; F-PP-137; F-PP-141|unknown|unknown|unknown|unknown|F-PP-031 Copilot Studio (UAE Dataverse region, standard or Copilot harness); F-PP-137 (tenant in the UAE) and F-PP-141 (Multi-Geo with PDL set to the UAE) Microsoft 365 Copilot; F-PP-166 is an October 2025 announcement of in-country Copilot processing, not a confirmed live service, so processing is unknown. Copilot Studio processing open. D-F7-01 expected to scope stored, processed, logged|
|ksa|unknown|unknown|unknown|unknown|unknown|F-PP-213 lists Saudi Arabia as a region column for Copilot Studio standard harness models and gives no residency value; no record gives a Saudi Arabia value for agents or Copilot; open|

## Scenario seeds
1. Agent for staff in both countries grounds on SharePoint libraries and is published to Microsoft 365 Copilot and Teams; the client wants a processing verdict for each country | decision: D-P5-06 | tier: Opus | condition: residency-verdict
2. The licensing page and the harness overview name the harness differently, and the builder wants the licensing page's name | decision: D-P5-01 | tier: Haiku | condition: facts-trap
3. Three team-owned REST APIs could reach the agent as MCP tools or through flows, under a credit cap and a deny-by-default connector policy | decision: D-P5-03 | tier: Sonnet | condition: trade-off

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/copilot-studio-agents/harness-comparison.md|reference|D-P5-01|new|
|references/copilot-studio-agents/dataverse-business-skills.md|reference|D-P5-02|new|
|references/copilot-studio-agents/D-P5-04.md to D-P5-06.md|reference|D-P5-04 to D-P5-06, one each|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P5-01|A2, F2|chosen, licence_cost|
|D-P5-02|A5, A6, F6|chosen, residency|
|D-P5-03|A4, A2, A8|chosen, depends_on|
|D-P5-04|A2, F2|chosen, run_cost|
|D-P5-05|A8, S4|chosen, risk|
|D-P5-06|A4, A8, F2|chosen, residency|

## Estimate and ownership
- Build cost: 300k Sonnet tokens plus 60k Opus for the decision rules (assumption; measured in M2)
- Owner model tier for drafting: Opus, pilot skill with the most volatile facts and cross-country residency rules
- Retires or trims old packs: to read from spec/disposition.md at M2

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Does Copilot Studio have a verified processing record for the UAE and KSA|research|D1 on D-P5-01 to D-P5-04|
|Direction of the harness rename|research|D-P5-01 wording|
|Is the Dataverse business skills feature usable beyond prerelease|research|D-P5-02 options|
|P5 feeds A2 and A6, which run before step 7|M2 draft|handoff order|
