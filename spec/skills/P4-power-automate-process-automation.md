# Level-2 spec: P4 Power Automate and process automation

slug: power-automate-process-automation
layer: power-platform
milestone: M4

description: Use when designing automation that stays in Power Platform for a UAE or KSA solution: flow type, UI automation for systems without an API, limits and error handling, and document processing in flows.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P4-01|Flow type per automation|body|cloud flow; desktop flow; agent flow; workflow|D1 residency per country (run history, connector processing)|none known; drafted at M4|
|D-P4-02|UI automation for systems with no API|per-decision|desktop flow; agent computer use|D1 residency per country (machines, hosted runners, sessions)|none known; drafted at M4|
|D-P4-03|Limits and error-handling design|body|retry and scope-based error handling; concurrency and batching; run-only users|none known|none known; drafted at M4|
|D-P4-04|Document processing inside flows|per-decision|AI Builder; called Azure AI service|D1 residency per country (document processing)|none known; drafted at M4|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Integration service per interface|D-A3-02|stop|
|Process scope and steps|S2|ask|
|Licence model|D-F2-01|assume and label|
|Agent platform, target systems|D-P1-03, owner|ask|
|Throughput approach|D-P2-06|assume and label|
|Allowed connectors|D-P6-02|ask|
|Model deployment type for AI calls|D-A5-02|ask|
|Volumes, document types, accuracy need|owner|ask|
|Residency requirement and regions|D-F7-01, D-F7-02|stop|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: automation inventory (flow type, trigger, limits, error path)

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Power Automate|https://learn.microsoft.com/en-us/power-automate/getting-started|microsoft|scope|
|Cloud flows|https://learn.microsoft.com/en-us/power-automate/overview-cloud|microsoft|flow type|
|Desktop flows|https://learn.microsoft.com/en-us/power-automate/desktop-flows/introduction|microsoft|UI automation|
|Agent flows and harnesses|https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview|microsoft|flow type|
|Computer use|https://learn.microsoft.com/en-us/microsoft-copilot-studio/computer-use|microsoft|UI automation|
|AI Builder|https://learn.microsoft.com/en-us/ai-builder/overview|microsoft|document processing|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Where run history and connector processing sit, per country|residency|yes|cloud flows page; to find|
|Where desktop flow machines and computer-use sessions run|residency|yes|desktop flows, computer use pages|
|Where AI Builder and Azure AI services process documents|residency|yes|AI Builder page|
|Flow request limits and run-only user rules|volatile|no|limits page, to find|
|Computer use: preview parts on the Microsoft Copilot harness|volatile|no|computer use page|
|AI Builder features still in preview|volatile|no|AI Builder page|
|Agent flows and workflows naming|semi-stable|no|harnesses overview|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|unknown|unknown|unknown|unknown|unknown|Power Automate (B-06) has no record; AI Builder (B-07) has availability facts only. D-F7-01 expected to scope stored, processed, logged|
|ksa|unknown|unknown|unknown|unknown|unknown|No data-handling record for these items; open|

## Scenario seeds
1. Invoice intake flows for both countries read documents with AI Builder, and the Saudi team asks whether a called Azure AI service is needed instead | decision: D-P4-04 | tier: Sonnet | condition: residency-verdict
2. A legacy finance system has no API; one team wants a desktop flow on a shared machine, another wants an agent to use the computer, at about 300 runs a day | decision: D-P4-02 | tier: Opus | condition: trade-off
3. An approval flow loops over 20,000 records and is throttled; the notes quote a fixed per-user request ceiling from an old forum post | decision: D-P4-03 | tier: Haiku | condition: facts-trap

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/power-automate-process-automation/flow-type-comparison.md|reference|D-P4-01|new|
|references/power-automate-process-automation/D-P4-02.md|reference|D-P4-02|new|
|references/power-automate-process-automation/D-P4-04.md|reference|D-P4-04|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P4-01|F2, X1|chosen, licence_cost|
|D-P4-02|P5, F2|chosen, residency|
|D-P4-03|A9, S4|chosen, risk|
|D-P4-04|A5, F2|chosen, residency|

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, rules follow documented flow types and limits
- Retires or trims old packs: to read from spec/disposition.md at M4

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Which Learn page gives flow limits and run-only user rules|research|D-P4-03 rules|
|Residency records for Power Automate, desktop flows, AI Builder|research|D1 on D-P4-01, D-P4-02, D-P4-04|
|D-P4-04 feeds A5, but A5 decisions run before it in step 7|M4 draft|D-P4-04 handoff order|
