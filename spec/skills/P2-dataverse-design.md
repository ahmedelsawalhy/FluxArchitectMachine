# Level-2 spec: P2 Dataverse design

slug: dataverse-design
layer: power-platform
milestone: M4

description: Use when designing Dataverse for a UAE or KSA solution: data model, security model, table types, extensibility, search and retention, throughput under service protection limits, and where documents and content live.

## Decisions owned
|Decision ID|Statement|Placement (body or per-decision)|Options to compare|Disqualify rules known now|Select rules known now|
|---|---|---|---|---|---|
|D-P2-01|Data model: tables and relationships|body|standard tables; custom tables|none known|none known; drafted at M4|
|D-P2-02|Dataverse security model|body|business units; roles; teams; row and column security|none known|none known; drafted at M4|
|D-P2-03|Table type per data set|body|standard; elastic; virtual|D1 residency per country (virtual: source location)|none known; drafted at M4|
|D-P2-04|Extensibility mechanism|per-decision|Power Fx; low-code; code plug-ins; custom APIs|D1 residency per country (services called)|none known; drafted at M4|
|D-P2-05|Search, retention and storage-capacity design|per-decision|Dataverse search; long-term retention; file storage|D1 residency per country (indexes, retained data)|none known; drafted at M4|
|D-P2-06|Throughput approach under service protection limits|per-decision|batching; concurrency control; retry|none known|none known; drafted at M4|
|D-P2-07|Where documents and content live|per-decision|SharePoint or Microsoft 365; Dataverse file and image columns; Azure Storage|D1 residency per country (files, search index)|none known; drafted at M4|

## Inputs
|Input|From (decision ID, skill or owner)|If missing: ask, assume and label, or stop|
|---|---|---|
|Requirements, entities|S2|assume and label|
|Operational data platform|D-P1-04|stop|
|Data classes, retention rules|D-F6-01, D-F6-02|ask|
|Authorisation model|D-A2-04|ask|
|Quality targets|D-F4-01|assume and label|
|Volumes, peak load, document types|owner|ask|
|Residency requirement and regions|D-F7-01, D-F7-02|stop|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: Dataverse design summary (tables, security, content stores)

## Microsoft and official sources to check
|Source|URL|Source type|Used for|
|---|---|---|---|
|Dataverse|https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-intro|microsoft|platform scope|
|Business units|https://learn.microsoft.com/en-us/power-platform/admin/wp-security-cds|microsoft|security model|
|Column-level security|https://learn.microsoft.com/en-us/power-platform/admin/field-level-security|microsoft|security model|
|Elastic tables|https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-edit-elastic-tables|microsoft|table type|
|Virtual tables|https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-edit-virtual-entities|microsoft|table type|
|Service protection limits|https://learn.microsoft.com/en-us/power-apps/developer/data-platform/api-limits|microsoft|throughput|
|Long-term retention|https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-retention-overview|microsoft|retention|
|File columns|https://learn.microsoft.com/en-us/power-apps/developer/data-platform/file-column-data|microsoft|content store|
|SharePoint|https://learn.microsoft.com/en-us/sharepoint/introduction|microsoft|content store|
|Azure Storage|https://learn.microsoft.com/en-us/azure/storage/common/storage-introduction|microsoft|content store|

## Facts to research
|Claim to establish|Volatility class|Residency record needed (yes or no)|Source to check|
|---|---|---|---|
|Where Dataverse data, files and backups are held, per country|residency|yes|Dataverse page; geography page to find|
|Where search indexes and retained data are held|residency|yes|search and retention pages|
|Where virtual table and elastic table data sit|residency|yes|table pages|
|Where SharePoint and OneDrive hold files and index|residency|yes|SharePoint page|
|Service protection limit values and retry guidance|volatile|no|service protection page|
|Elastic tables: preview parts, limits|volatile|no|elastic tables page|
|Long-term retention and file column limits|semi-stable|no|retention, file column pages|
|Storage capacity entitlements by licence|volatile|no|capacity page, F2 owns|

## Residency relevance
|Country|stored|processed|logged|backup-or-dr|support-access|Notes and open questions|
|---|---|---|---|---|---|---|
|uae|F-PP-029; F-PP-032|unknown|unknown|unknown|unknown|F-PP-029 is environment level; F-PP-032 covers SharePoint and OneDrive content. Search, retention, file columns, elastic and virtual tables have no record. D-F7-01 expected to scope stored, backup-or-dr, processed|
|ksa|unknown|unknown|unknown|unknown|unknown|No record names Saudi Arabia for Dataverse or SharePoint; open|

## Scenario seeds
1. Case records for both countries carry about four million scanned files a year, and the team asks whether Dataverse file columns can hold them | decision: D-P2-07 | tier: Sonnet | condition: residency-verdict
2. An events table grows by fifty million rows a month and still needs relational joins to accounts | decision: D-P2-03 | tier: Opus | condition: trade-off
3. A nightly load of two million rows is throttled; the notes quote a request limit from an older page | decision: D-P2-06 | tier: Haiku | condition: facts-trap

## References and cards needed
|File|Load tier (reference or card)|Loaded by which decision|Exists or new|
|---|---|---|---|
|references/dataverse-design/table-type-comparison.md|reference|D-P2-03|new|
|references/dataverse-design/D-P2-04.md to D-P2-07.md|reference|D-P2-04 to D-P2-07, one each|new|

## Feeds and handoffs
|Decision ID|Feeds skill|Record fields the receiver uses|
|---|---|---|
|D-P2-01|P3, P4, A6, S5|chosen|
|D-P2-02|P3, P5, A8|chosen, depends_on|
|D-P2-03|A3, A7, F2|chosen, residency|
|D-P2-04|X1, A3|chosen, residency|
|D-P2-05|F2, A9|chosen, run_cost|
|D-P2-06|A3, P4, S5|chosen|
|D-P2-07|A7, P5, F2|chosen, residency|

## Estimate and ownership
- Build cost: 300k Sonnet tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, Dataverse rules follow documented limits and patterns
- Retires or trims old packs: to read from spec/disposition.md at M4

## Open questions
|Question|Owner|Blocks|
|---|---|---|
|Which page gives Dataverse regions and backup location|research|residency row, D-P2-05|
|Residency records for search, retention, file columns, elastic and virtual tables|research|D1 on D-P2-03 to D-P2-05|
|Who sets the storage figures used in D-P2-05, F2 or P2|owner|D-P2-05 inputs|
