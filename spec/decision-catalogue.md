# Decision catalogue

Status: **locked at M1.3 (taxonomy lock, `docs/m1/taxonomy-lock.md`), subject to the owner's answers to its questions.** Skill IDs come from `spec/vocabulary.yml`. Source: ROADMAP 2.2 and section 3.

**No residency fact is asserted in this catalogue.** The residency column says what each decision's residency verdict depends
on. Each entry is a question for M1.2 (the UAE and KSA baseline) to answer from sourced facts in the register, or a rule the
owner has set. Until a fact exists, the verdict for that facet is `unknown`, with an open question.

The catalogue holds **131 decisions** owned by the 29 skills: Foundations 29, Power Platform 38, Azure 39, Cross-cutting 5,
Delivery 20. Every decision has exactly one owning skill, and every skill owns at least one decision. A skill's
`decisions_owned` frontmatter lists the IDs below. Other skills may use a decision's record as an input; they never re-decide it.

- **Decision ID:** `D-<skill id>-<nn>`, for example `D-P5-01`. Pattern `^D-(F[1-7]|P[1-6]|A[1-9]|X1|S[1-6])-[0-9]{2}$`. IDs are
  never reused or renumbered; a new decision takes the owning skill's next free number, and a retired decision keeps its ID with
  status retired.
- **Key inputs:** the decision IDs named here are the records the decision reads. In S3, each must come from an earlier step
  (`spec/s3-flow.md`, "Step order rule").
- **Feeds:** skills that take this decision's record as an input, plus loop-back. A feed to a skill that runs at an earlier step (`spec/s3-flow.md`) is an input for a re-open, not a dependency of any earlier step. The step order rule applies to Key inputs only.
- **Residency depends on:** what decides the residency verdict, which is always given per country (UAE and KSA separately) and per
  facet (stored, processed, logged, backup-or-dr, support-access), using the vocabulary values. Anything outside the country is
  `leaves-the-country`. "-" means the decision does not itself move data; the skill still points to F7.
- A decision is appraised on the shared table (benefit, build effort, time to deliver, run cost, licence cost, risk, residency fit)
  when two or more of its options differ materially; otherwise its record is filled without a full appraisal. That is not
  repeated per row.
- Context packs C1 and C2 own no decisions: they supply regulatory facts that F7 and other skills read.

## Foundations

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-F1-01 | Choose the scope boundary (in, out, later) and the stakeholders who own it | Sponsor brief, S2 requirements, stakeholder map | S1, S3, F5 | - |
| D-F1-02 | Choose the outcome measures, baseline and target for the solution's value | Business goals, current-state figures, D-F1-01 | F5, F3, S6 | - |
| D-F1-03 | Choose the time and budget envelope and the must-have scope that fits it | Sponsor constraints, D-F1-01, deadline drivers | S3, F2, S1 | - |
| D-F1-04 | Choose whether the business case supports proceeding: proceed, re-scope or stop | D-F2-05 roll-up, D-F1-02, D-F5-02 risks | S1, S3 | Rule: a country whose residency requirement makes the solution unaffordable is a re-scope trigger |
| D-F2-01 | Choose the licence model per user population and component (per user, per app, pay-as-you-go, Copilot Credits, existing Microsoft 365 entitlements) | User counts, usage profile, existing agreements, D-P1-01, D-P1-02, D-P1-03, D-P1-05 | F1, S1, S3 | Whether billing or feature entitlements differ by region for either country |
| D-F2-02 | Choose the capacity entitlements to buy (Dataverse storage, credit packs, Power BI or Fabric capacity, request add-ons) | Volumes from P2, P5, A6; growth | F1, P2, P5, A6 | Which environment or region each capacity purchase applies to |
| D-F2-03 | Choose the cost basis for appraisal: list or contract price, currency, region, term, commitments | Owner contract prices, facts register prices | F5, every design skill | Rule: prices are taken for the region each country deploys to |
| D-F2-04 | Choose the FinOps controls: budgets, tagging, cost allocation, alerts, billing policies | Operating model D-F3-01, subscription layout D-A1-01 | A1, F3, A9 | Draft proposal: where cost, billing and usage data are held and exported, per country (logged facet) |
| D-F2-05 | Choose the cost-optimised configuration from the design's cost roll-up (licence mix, tiers, commitments) | All step records' cost fields, D-F2-03 | F1, S3 | Rule: per-country deployments are costed separately |
| D-F3-01 | Choose decision rights and the governing body (design authority, CoE or platform team) | Organisation, existing forums, D-F1-01 | F2, P6, X1, S6, A1, A2, P5 | - |
| D-F3-02 | Choose the delivery model that fits the team's skills (citizen, fusion, pro-code, partner-led) | Team skills inventory, time envelope D-F1-03, D-F3-01 | P1, X1, S1, P2, A3, A5 | - |
| D-F3-03 | Choose the support model after go-live (tiers, who runs what, vendor role) | D-F3-01, quality targets D-F4-01, D-F3-02, D-F7-01, D-F7-02, D-F7-05 | S6, A9, A8, A3 | Who can reach the data for support, and from which country (support-access facet) |
| D-F3-04 | Choose the adoption and change approach (training, champions, communications, maturity target) | Stakeholders, D-F1-02, D-F1-03 | S6 | - |
| D-F4-01 | Choose the quality targets with measures (availability, RTO and RPO, performance, scale, accessibility) | Business criticality, D-F1-02, S2 non-functional requirements | A9, A7, P2, S4, A1, A3, A5, A6, F3, F7, S3 | Which disaster-recovery options exist in each country, which bounds the RTO and RPO that in-country DR can meet |
| D-F4-02 | Choose the trade-off priority when quality targets conflict | D-F4-01, D-F1-03 | F5, S3 | - |
| D-F4-03 | Choose the review method and pillar set (Azure or Power Platform Well-Architected, workload guides) | Platform mix D-P1-01, D-F4-01 | S3 | - |
| D-F4-04 | Choose the Well-Architected review verdict: pass, pass with conditions or blocked, with each finding's route | D-F4-03, D-F4-01, step records | S3, F5 | - |
| D-F5-01 | Choose the appraisal scoring rule: how benefit, effort, time, cost, risk and residency fit combine, and which results disqualify | Owner priorities, D-F4-02 | Every design skill, S3 | Rule: a residency result that breaks D-F7-01 for a country disqualifies the option for that country; the other country keeps it, judged on its own record (owner decision OD41 item 1) |
| D-F5-02 | Choose the treatment of each risk and assumption (accept, mitigate, transfer, avoid) and its owner | Step records' risks and open questions | F1, S3, S6 | Rule: unknown residency is carried as a risk with an owner, never as an assumption |
| D-F5-03 | Choose which decisions become ADRs and their status (proposed, accepted, superseded) | Step records, D-F5-01 | S3, S6 | Rule: ADRs keep the per-country verdict |
| D-F6-01 | Choose the data classification scheme and sensitivity labels for the solution's data | Data inventory from S2, organisation policy, C1 or C2, AI use cases named in the requirements record | F7, P2, A6, A8, P1, P5, A2, A5, S4 | Classes are the unit F7 sets residency requirements on |
| D-F6-02 | Choose data protection and lifecycle controls (Purview data loss prevention, retention, records) | D-F6-01, sector rules | P2, P6, A6, A8, A9, S5 | Where retention copies and audit logs are held for each country |
| D-F6-03 | Choose the responsible AI risk level and required controls per AI use case (impact assessment, human oversight, transparency) | AI use cases named in the requirements record, D-F6-01 | P1, P5, A5, S4, A4, A8 | Where evaluation and monitoring data are processed for each country |
| D-F7-01 | Choose the residency requirement per data class, per country and per facet, and the acceptable exceptions | D-F6-01, C1, C2, sector overlays, client policy, D-F7-06 | Every design skill, F5, S3 | Owns the requirement every other residency verdict is tested against |
| D-F7-02 | Choose the target geography and region per country (Power Platform geography, Azure region, Microsoft 365 data location) | D-F7-01, D-F7-05, region availability facts, D-F4-01 | P6, A1, A5, A9, A8 | Which geographies and regions exist for each country (M1.2). Rule: a KSA workload in a UAE region leaves the country |
| D-F7-03 | Choose whether a documented cross-border exception is acceptable, under which controlling setting, and who signs it off | Step records with in-country-with-exceptions or leaves-the-country | S3, F5 | Rule: per country; never by assumption |
| D-F7-04 | Choose the residency evidence the client or regulator receives (verdict table, sources, settings, open questions) | All step records' residency verdicts | S3, S6 | Rule: per country |
| D-F7-05 | Choose the cloud deployment model per country: public cloud region, a sovereign or partner-operated cloud offering, or hybrid with on-premises | D-F7-01, C1, C2, offering availability facts | F7, P6, A1, F2 | Which sovereign or partner offerings exist for each country, which services they include, and what each keeps in the country (M1.2) |
| D-F7-06 | Choose the data-flow map: every hop the data takes between systems, with the country each system sits in | Interfaces and data inventory in the requirements record, D-F6-01 | A1, A3, A8, X1 | Draft proposal: which hops cross a border and through which intermediary, per country; the map records the country of each system and sets no requirement (D-F7-01 does) |

## Power Platform

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-P1-01 | Choose the build platform per solution component: Power Platform, a Dynamics 365 app, Azure custom, or an existing system | S2 fit-gap, D-F3-02, D-F1-03 | Every P and A skill, F2, S3 | Whether each platform is offered in the country's region from D-F7-02. Rule: a platform not offered there is disqualified |
| D-P1-02 | Choose the app type per experience: canvas, model-driven, Code Apps, generative pages, Power Pages | Users, devices, offline need, D-F3-02 | P2, P3, A2, X1 | Where each app type's authoring and generative features process data |
| D-P1-03 | Choose the agent platform per AI use case: Copilot Studio, Foundry, or custom code | Use case, team skills, channel, D-F6-03 | P5, A5, A4 | Where each platform processes prompts and runs models, per country |
| D-P1-04 | Choose the operational data platform: Dataverse, an Azure data store, or the existing system of record | Data volume, relational and security needs, D-P1-01, D-F3-02, D-F6-01 | P2, A7, A6 | Where each candidate store holds data, per country |
| D-P1-05 | Choose the Dynamics 365 apps and modules for the components D-P1-01 assigns to Dynamics 365 | D-P1-01, S2 fit-gap D-S2-03, D-F1-03 | P2, F2, X1, S5 | Where each app and module stores and processes data, and whether any differs from the environment's geography (M1.2) |
| D-P1-06 | Choose the offline and mobile strategy per experience: offline-capable model-driven or canvas app, a custom mobile app, or online only | D-P1-02, devices, connectivity where users work, D-F6-01, D-F3-02 | P2, A2, A8, X1 | Where offline copies are held, which depends on where devices are used and on device policy |
| D-P1-07 | Choose the language and localisation approach per experience, starting with whether Arabic and right-to-left matter for each channel (where they do not, the option is "not in scope" and nothing is constrained): Arabic and right-to-left layout, multilingual content, translation, regional formats | Audiences per country, D-P1-02, S2 requirements, D-F3-02, D-F6-01 | P2, P3, P5, A5, S4 | Where translation and language features process text, per country |
| D-P2-01 | Choose the data model: tables, relationships, standard or custom tables | S2 requirements, D-P1-04 | P3, P4, A6, S5 | - |
| D-P2-02 | Choose the Dataverse security model: business units, roles, teams, row and column security | Organisation structure, D-F6-01, D-A2-04 | P3, P5, A8 | - |
| D-P2-03 | Choose the table type per data set: standard, elastic or virtual | Volume, access pattern, audit needs | A3, A7, F2 | Where each table type's data is held; for virtual tables, where the source holds it |
| D-P2-04 | Choose the extensibility mechanism: Power Fx, low-code or code plug-ins, custom APIs | Logic complexity, D-F3-02 | X1, A3, P3 | Where any service called from the logic runs |
| D-P2-05 | Choose the storage-capacity design: forecast by category, file storage included, and the response when it exceeds the entitlement | Volumes, D-P2-07, D-P2-09 | F2 | - |
| D-P2-06 | Choose the throughput approach under Dataverse service protection limits (batching, concurrency, retry) | Peak load, D-F4-01 | A3, A9, P4, S5 | - |
| D-P2-07 | Choose where documents and content live: SharePoint or Microsoft 365, Dataverse file and image columns, or Azure Storage, and how records link to them | Document volumes and types, D-P1-04, D-F6-02 | A7, P5, F2 | Where each store holds files and their search index, per country |
| D-P2-08 | Choose the Dataverse search design: indexed tables, default scope, none, or search handed outside Dataverse | D-P2-01, D-F6-01, D-P1-07 | A5, P5 | Where the search index is held, per country |
| D-P2-09 | Choose the retention design: keep online, long-term retention, archive out, or scheduled deletion | D-F6-02, D-P2-01, volumes | S5, A7, A9, F2 | Where retained and archived data are held, per country |
| D-P3-01 | Choose the Power Pages authentication set-up per external audience, using the identity provider from D-A2-01 | D-A2-01, D-A2-05, audiences, D-A2-02, D-P1-07, D-F6-01 | A8 | - |
| D-P3-02 | Choose the Power Pages permission model (table permissions, web roles, merged security roles) | D-P2-02, audiences, D-F6-01, D-A8-01 | A8, S4 | - |
| D-P3-03 | Choose the anonymous access scope and abuse controls (rate limits, bot protection) | Public content, threat model D-A8-01, D-F6-01 | A1, A8 | - |
| D-P3-04 | Choose where portal logic runs: server-side logic, client-side, or an Azure back-end | Logic sensitivity, D-P2-04 | A7, A3 | The region of any Azure back-end, tested against D-F7-01 |
| D-P4-01 | Choose the flow type per automation that stays in Power Platform: cloud flow, desktop flow, agent flow or workflow | D-A3-02 result, process, licence model | F2, X1, P5 | Where flow run history is held and where each connector's service processes data |
| D-P4-02 | Choose the UI automation approach for systems with no API: desktop flow or agent computer use | Target system, volume, D-P1-03 | P5, F2 | Where machines, hosted runners and computer-use sessions run |
| D-P4-03 | Choose the limits and error-handling design for flows (request limits, retries, concurrency) | Volumes, D-P2-06, D-P4-05 | A9, S4 | - |
| D-P4-04 | Choose the document processing approach inside flows: AI Builder or a called Azure AI service | Document types, accuracy need, D-A5-02 | A5, F2 | Where AI Builder and the Azure AI service process documents, per country |
| D-P4-05 | Choose the connection and run identity for each production flow: owner connection, run-only users or non-human identity | D-A2-03, D-P2-02, D-F6-01 | A8, S4 | - |
| D-P5-01 | Choose the Copilot Studio harness and agent decomposition (single, child or connected agents) | Use case, D-P1-03 | A2, F2 | Where each harness feature processes data |
| D-P5-02 | Choose the knowledge sources and grounding for each agent | Content locations, D-F6-01 | A5, A6, F6 | Where grounding queries run and where indexes are held, per source |
| D-P5-03 | Choose the agent's tools (connectors, MCP, agent-to-agent, flows, computer use) and how each authenticates | Tools each agent needs, D-A2-03, D-P6-06 | A4, A2, A8 | The region of each tool's endpoint |
| D-P5-04 | Choose the channels and publishing targets (Teams, Microsoft 365 Copilot, web, voice) | Audience, D-F2-01 | A2, F2 | Where each channel service processes messages |
| D-P5-05 | Choose the agent-level controls: authentication mode, sharing and maker restrictions | D-F6-03, D-P6-02, D-P5-02, D-P5-03, D-A2-05, D-F3-01 | A8, S4 | - |
| D-P5-06 | Choose the extension approach when Microsoft 365 Copilot is a channel: declarative agent, API plugin or MCP tool, Copilot connector, or a Copilot Studio agent published to it | D-P5-04, D-P5-03, D-P1-03, D-F6-03 | A4, A8, F2 | Where Microsoft 365 Copilot processes prompts for each country, and where each plugin or connector endpoint runs |
| D-P5-07 | Choose the agent's generative settings: model and provider within D-A5-02, web search, answers limited to named sources, and cross-geography use within D-P6-03 | D-A5-02, D-P6-03, D-F6-03, D-P5-02, D-F7-01 | A8, S4, F7 | Draft proposal: where prompts are processed for the chosen model, provider and web search, per country |
| D-P6-01 | Choose the environment strategy: number, types, purpose, Managed Environments, developer environments | D-F7-02, D-P6-05, D-F3-01, ALM needs, D-F4-01 | X1, S4, S5 | Rule: each environment is created in the geography D-F7-02 sets |
| D-P6-02 | Choose the data policies: connector classification and endpoint filtering | D-F6-02, connectors named in the requirements record | P4, P5, A4, A8 | Where each allowed connector's service processes data |
| D-P6-03 | Choose the tenant and environment settings for AI and cross-geography data movement, including Copilot in Fabric and Microsoft 365 web search | D-F7-01, D-F7-02, AI features used | P5, P1, F7, A6 | Which features these settings control and where each feature processes data with them on or off |
| D-P6-04 | Choose the admin and monitoring tooling (admin centre inventory and usage, governance kits) | D-F3-01 | A9 | - |
| D-P6-05 | Choose the tenant and environment topology across the two countries: one tenant with per-country environments, or a tenant per country | D-F7-02, D-F7-05, D-F3-01 | P6, A1, A2, X1, F2 | Which tenant-level services and data follow the tenant's home location rather than the environment's geography (M1.2) |
| D-P6-06 | Choose the tenant isolation setting: on, on with named tenants allowed, or off | D-P6-05, D-F7-01, D-F7-02, cross-tenant integrations in the requirements record | P4, P5, A4, A8 | Where data goes on each allowed cross-tenant path, per country |

## Azure

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-A1-01 | Choose the landing zone placement: existing platform landing zone, new workload landing zone, subscription layout | Client estate, D-F3-01, D-F7-02, D-P6-05 | A7, A8, A9, F2, X1 | Which regions the subscription layout and its policy allow, per country |
| D-A1-02 | Choose the network topology and private endpoint policy | D-A1-01, D-F4-01, D-A8-04 | A3, A4, A7, A8 | - |
| D-A1-03 | Choose the connectivity between Power Platform, Azure and on-premises (VNet support, data gateway, private or public with IP rules) | D-P1-01, systems reached, D-A1-02 | A3, A7, P2 | The region of the subnet, gateway and any relay service |
| D-A1-04 | Choose the edge and WAF for internet-facing endpoints, including Power Pages (Front Door, Application Gateway, built-in) | D-P3-03, threat model D-A8-01 | A8, F2 | Where each edge or WAF option terminates, inspects and logs traffic, per country |
| D-A2-01 | Choose the identity provider and tenant model per user population (workforce, external, guest) | Audiences, D-P1-02, D-P6-05 | P3, P5, A4 | Where each provider or tenant holds directory data, per country |
| D-A2-02 | Choose the authentication strength and Conditional Access per population | D-F6-01, D-A8-04 | P3, P5, A8 | Where sign-in logs are held |
| D-A2-03 | Choose the non-human identity per workload (managed identity, service principal with federated credential, Agent ID, application user) | Components from P and A steps | X1, P4, P5, A3, A8 | - |
| D-A2-04 | Choose the authorisation model across services (Azure RBAC, app roles, groups, privileged access) | D-F3-01, D-A2-01 | P2, A8 | - |
| D-A2-05 | Choose whether and how external users sign in with each country's national digital identity scheme, and how it federates with the external identity provider | D-A2-01, audiences per country, C1, C2, national scheme facts | P3, P5, A8 | Where each scheme and the federating provider process identity assertions and hold sign-in logs (the UAE and KSA schemes are facts to verify in M1.2) |
| D-A3-01 | Choose the integration style per interface: synchronous API, messaging, events, batch or file | S2 interfaces, D-F4-01 | A4, A7, P4 | - |
| D-A3-02 | Choose the integration service per interface: Power Automate, Logic Apps (Consumption or Standard), Functions, Data Factory or Fabric pipelines | D-A3-01, D-F3-02, D-A1-03, workload figures (rates with unit and window, payload sizes, peaks, request amplification, execution concurrency and duration) from the D-S2-01 record, stated or derived and labelled, D-P2-06 for Dataverse throttling, D-F4-01 for performance targets only | P4, A7, X1 | Where each service and hosting option processes data, per country |
| D-A3-03 | Choose the messaging service and tier: Service Bus, Event Grid, Event Hubs | D-A3-01, ordering needs, workload figures (rates with unit and window, payload sizes, peaks, retention or replay window, fan-out, entity backlog) from the D-S2-01 record, stated or derived and labelled, D-P2-06 for Dataverse throttling, D-F4-01 for availability and recovery targets only | A9, F2 | Where each service and tier stores messages and replicates them, per country |
| D-A3-04 | Choose the reliability pattern: retries, dead-lettering, idempotency, ordering | D-A3-03, D-F4-01 | A9, S4 | - |
| D-A3-05 | Choose how Dataverse events reach Azure (service endpoint, webhook, flow) | D-P2-04, D-A3-03 | P2, A9 | - |
| D-A3-06 | Choose the notification service per channel (email, SMS, voice): Power Automate connectors, Azure Communication Services, or a third-party platform | D-A3-01, D-A3-02, D-P1-05, D-P1-07, volumes | P4, F2, A9 | Where each service processes and stores content and delivery logs, per country, and whether it reaches national numbers |
| D-A4-01 | Choose whether and how APIs are fronted by API Management (tier, internal or external, workspaces) | D-A3-01, consumers, D-A1-02, D-P1-03, D-A1-03, D-F3-01, D-A2-01, D-A1-01, D-F1-03 | A1, A8, F2 | Where the gateway runs and where its analytics are held, per country |
| D-A4-02 | Choose the AI gateway policies: token limits, load balancing across deployments, semantic caching, content safety calls | D-A5-02, D-F6-03, D-A4-01, D-A5-05 | A5, A9, F2 | Where semantic caches and prompt logs hold prompts, per country |
| D-A4-03 | Choose the MCP server exposure and governance (expose a REST API as MCP, govern an existing server) | D-P5-03, D-A5-04 | A5, A8, X1 | - |
| D-A4-04 | Choose how Azure APIs reach Power Platform (custom connector, via API Management, certified connector) | D-A4-01, D-P6-02, D-A1-03, D-A2-03, D-F2-01 | P4, P5, X1 | - |
| D-A5-01 | Choose the model per AI use case (capability, latency, cost) | Use cases, D-P1-03, evaluation results | A4, F2 | Which deployment types each model offers for each country |
| D-A5-02 | Choose the model deployment type and region per country: global, data-zone or regional | D-F7-01, D-F7-02, D-A5-01 | P5, P4, A4, F2, A8, A9 | Which deployment types exist in or for each country, and where each processes prompts (M1.2) |
| D-A5-03 | Choose the retrieval approach for Foundry-based solutions (classic index or agentic retrieval) and index location | Content sources, D-F6-01 | A6, F2 | Where the index and its content copies are held, per country |
| D-A5-04 | Choose the Foundry agent type and framework (prompt or hosted agent, agent framework) | D-P1-03, team skills | A4, A7, X1 | The region where agent compute runs |
| D-A5-05 | Choose the guardrail and evaluation set-up (content filters, evaluations, red teaming) | D-F6-03 | S4, A9 | Where evaluation runs and their data are held |
| D-A6-01 | Choose the analytics platform: Fabric, Power BI alone, or an existing platform | Reporting needs, D-F2-01 | F2, A9 | The capacity region per country |
| D-A6-02 | Choose how Dataverse data reaches analytics (Fabric Link, Synapse Link, dataflows, direct query) | D-P2-01, latency need, D-A6-01 | P2, F2 | Where each option lands copies |
| D-A6-03 | Choose the reporting approach: in-app charts and dashboards, Power BI reports, embedded analytics | Audiences, D-P1-02, D-A6-01 | P1, F2 | - |
| D-A6-04 | Choose the catalogue and lineage approach (Purview Data Map and catalogue) | D-F6-01, data estate, D-A6-01 | F6, A8 | Where catalogue metadata is held |
| D-A7-01 | Choose the compute host per custom component: App Service, Container Apps, Functions plan | Components from D-P1-01, D-A3-02, D-A5-04 | A1, A9, X1 | The region per country |
| D-A7-02 | Choose the data store per data set outside Dataverse: Azure SQL, Cosmos DB, Storage | D-P1-04, D-P2-07, access pattern, D-F7-01, D-F7-02, D-F3-02, D-F3-03 | A9, A6, S5 | The primary and replica regions per country |
| D-A7-03 | Choose the tier, SKU and scaling for compute and stores | D-F4-01, D-F2-03, D-F7-01, D-F7-02, D-A1-01, D-A1-02, D-A1-03, D-F3-02, D-F3-03, D-A7-01, D-A7-02 | F2, A9 | Whether the tier's redundancy options exist in the country's region |
| D-A8-01 | Choose the threat model method and the mitigations for the top threats | Requirements record, D-F6-01, D-A8-04, D-F7-01, D-F6-03 | P3, A1, S4 | - |
| D-A8-02 | Choose secrets, keys and certificate management (Key Vault tier, customer-managed keys, including for Dataverse) | D-F6-01, sector rules, D-A8-04, D-A1-02, D-A2-03, D-A2-04, D-P4-05 | P2, A7, X1, A9 | Where keys and HSMs are held, per country |
| D-A8-03 | Choose security monitoring and response (Defender plans, Sentinel, Power Platform logs) | D-A8-04, D-F3-03, D-F7-02, D-F6-02 | A9, F2 | Where security logs are held (logged facet), per country |
| D-A8-04 | Choose the control baseline and its policy enforcement (cloud security benchmark, Azure Policy, regulatory mapping) | C1, C2, sector overlays, D-F7-01 | A1, A2, S4 | Whether the baseline restricts allowed regions per country |
| D-A9-01 | Choose the monitoring and telemetry design (Monitor, Application Insights, workspace location, agent monitoring) | D-F4-01, components, D-A8-03, D-A8-02, D-A5-05, D-P6-04 | S6, F2 | The workspace region per country, and whether telemetry carries personal data |
| D-A9-02 | Choose the resilience and DR strategy that meets RTO and RPO (zones, secondary region, Dataverse and Power Platform DR options) | D-F4-01, D-F7-02, D-F7-01, D-A9-01, D-A3-03, D-A7-02, D-A7-03, D-A6-01 | F2, S6 | Which secondary locations and DR options exist per country (M1.2). Rule: a secondary location outside the country is leaves-the-country for backup-or-dr |
| D-A9-03 | Choose the backup and restore approach per data store, Dataverse included | D-F4-01, D-F6-02, D-A9-01, D-A9-02, D-A8-02, D-A7-02, D-A7-03 | S5, S6 | Where backup copies are held, per country |
| D-A9-04 | Choose the service level objectives, alert rules and health model | D-F4-01, D-F3-03, D-A9-01, D-A9-02, D-A9-03, D-A8-03, D-A3-04, D-A5-05, D-P2-06, D-P4-03 | S6 | Draft proposal: where alert and health notifications and their delivery logs, which can carry content, are processed and held, per country |

## Cross-cutting

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-X1-01 | Choose the ALM tooling: Pipelines in Power Platform, Azure DevOps or GitHub | D-F3-02, D-P6-01, D-P6-05, D-F7-01, D-F7-02, D-F7-05, D-F2-01, D-F3-01 | S4, S6 | Where repository and pipeline data are held, per country |
| D-X1-02 | Choose the solution structure: publishers, segmentation, managed layers | D-P1-02, D-P2-04, D-F3-01, D-F3-02 | S5, S6 | - |
| D-X1-03 | Choose source control and branching (Dataverse Git integration or export and unpack) | D-X1-01, D-F6-01, D-A8-02 | S4 | Whether source holds configuration data, and where the repository is held |
| D-X1-04 | Choose infrastructure as code and the deployment identity (Bicep or Terraform, workload identity federation) | D-A1-01, D-A2-03 | A1, S6 | Where build agents run and state files are held |
| D-X1-05 | Choose the promotion path, approvals and release gates across environments | D-P6-01, D-F3-01 | S4, S6 | - |

## Delivery

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-S1-01 | Choose bid or no-bid and the response strategy | Tender, fit with team, D-F1-01 | S2, F1 | Rule: a residency requirement the offer cannot meet is a no-bid trigger |
| D-S1-02 | Choose the proposed solution outline, assumptions and exclusions | Tender, D-P1-01 draft, D-F7-01 draft | S3, F2 | Rule: the proposal states its residency position per country; unconfirmed stays not confirmed |
| D-S1-03 | Choose the estimation method and contingency | Scope, effort sizes, D-F2-03 | F1, F2 | - |
| D-S2-01 | Choose the requirement set and priorities from incomplete inputs (ask, assume and label, or stop) | Notes, documents, interviews | S3, F1, S4 | Rule: capture residency and sector requirements per country |
| D-S2-02 | Choose the process scope and the level of process modelling needed | Business documents, D-F1-01 | S3, P4 | - |
| D-S2-03 | Choose the fit-gap disposition per requirement: standard, configure, extend, build, out of scope | D-S2-01, candidate products | P1, S1, F1 | - |
| D-S3-01 | Choose which S3 steps apply and the design depth for each | D-S2-01, D-F1-01, D-F1-03 | Every design skill | Rule: the residency steps always run |
| D-S3-02 | Choose to loop back, and to which step, when a later step finds a disqualifier | Step records, D-F5-01 | Every design skill, F7, F1 | Late residency disqualifiers are the main trigger |
| D-S3-03 | Choose the design documentation set and views for the audience | Audience, D-F5-03 | S4, S6, X1 | Rule: the residency evidence from D-F7-04 is part of the set |
| D-S3-04 | Choose whether the integrated design is ready for build, with its open questions; a provisional effort or time estimate only flags an open item for the development manager and the project manager, is not one of the design's open questions and never blocks readiness (common file section 4) | All records, D-F4-04 | S4, S5, S6, F1 | Rule: open residency questions block readiness unless a named client owner accepts them in writing, by a specific acceptance that names the residency risk itself (a general sign-off does not count), or a confirmed answer or exception settles them (common file section 1, Gates item 5, the OD13 route; section 8; owner decision OD42 item 2) |
| D-S4-01 | Choose the test strategy, levels and tools | D-F4-01, D-X1-01, D-A8-01 | S6 | Draft proposal: where a hosted test, evaluation or red-teaming tool stores or processes test data, per country, tested like the D-S4-03 rule |
| D-S4-02 | Choose the acceptance and exit criteria | D-S2-01, D-F4-01 | S6, S5 | - |
| D-S4-03 | Choose the test data approach (synthetic, masked copy, production copy) | D-F6-01, D-P6-01, D-F7-01, D-F7-02, D-F6-02, D-A2-05 | P6, S5 | Rule: a production copy into a non-production environment must meet D-F7-01 |
| D-S5-01 | Choose the migration approach: big bang, phased or trickle, and the tooling | Volumes, downtime window, D-P2-06, D-S5-02, D-S5-04 | S6, X1 | Where the staging store is held, per country |
| D-S5-02 | Choose the migration scope, cleansing and archive rules | D-P2-01, D-F6-02, D-F7-01, D-S4-03, D-A7-02 | S6, F2 | Where archived data is held, per country |
| D-S5-03 | Choose the reconciliation and validation method | D-S5-01, D-S4-02 | S4, S6 | Draft proposal: where comparison workspaces, discrepancy reports and reconciliation evidence holding row copies are kept, per country |
| D-S5-04 | Choose the route from on-premises customer engagement deployments to online | Current version, customisations, D-P6-01 | S6, X1 | The target environment's geography per country |
| D-S6-01 | Choose the cutover plan, rehearsal count, rollback criteria and go or no-go rule | D-S5-01, D-S4-02, D-S4-03, D-S5-03, D-S5-04, D-A9-02, D-A9-03, D-X1-05, D-F3-01, D-F7-01, D-F7-02 | F3 | Draft proposal: where rehearsal, cutover and rollback copies and any hosted cutover tool hold data, per country (stored and backup-or-dr), and whether the production region is the one D-F7-02 sets |
| D-S6-02 | Choose the hypercare model, duration and exit criteria | D-F3-03, D-A9-04 | F3, A9 | Who has support access during hypercare, and from which country |
| D-S6-03 | Choose the release cadence and how platform updates are absorbed after go-live | D-X1-05, Microsoft release cycle, D-S4-01, D-P6-01, D-F3-01, D-S6-02 | X1, F3 | Draft proposal: whether a platform update or release wave switches on a feature that moves data outside the country, per country; such a feature goes back to D-P6-03 and D-F7-03 |

## Needs decided at the lock

The four needs left open at M0 each have one owner and one decision (`docs/m1/taxonomy-lock.md`): Arabic and right-to-left support and localisation (D-P1-07),
documents and content stores (D-P2-07), Microsoft 365 Copilot extensibility (D-P5-06) and notification services (D-A3-06).

## Cross-skill handoffs

| From | Record | To | Why it matters |
|---|---|---|---|
| S2 | D-S2-01, D-S2-03 | S3, P1, F1 | Design starts from prioritised, labelled requirements |
| F6 | D-F6-01 classes | F7, P2, A8 | Residency requirements and controls are set per class |
| F7 | D-F7-01 requirement, D-F7-05 deployment model, D-F7-02 regions | Every design skill | Every option's per-country verdict is tested against them |
| F5 | D-F5-01 scoring rule | Every design skill | One appraisal method; residency failure disqualifies |
| F2 | D-F2-03 cost basis | Every design skill | Costs are comparable across steps |
| F4 | D-F4-01 targets | A9, A7, P2, S4 | RTO, RPO and performance drive tiers and DR |
| P6 | D-P6-05 topology, D-P6-02 data policies, D-P6-06 tenant isolation | A1, A2, P4, P5, A4 | Tenant layout and connector policy bound later choices |
| P1 | D-P1-01 to D-P1-07 | P2 to P5, A5, A7 | Platform choice sets which steps apply |
| A2 | D-A2-01, D-A2-03, D-A2-05 | P3, P5, X1 | Pages and agents consume, not choose, identity |
| A5 | D-A5-02 deployment type | P5, P4, A4 | Agent and flow AI processing location per country |
| P6 | D-P6-01 environments | X1, S4, S5 | Promotion and test data follow the environment set |
| All design skills | cost and residency fields | F2, F7 | Roll-up (D-F2-05) and residency evidence (D-F7-04) |
| S3 | D-S3-04 design | S4, S5, S6 | Build, migrate and release from one accepted design |

## Decisions that could belong to two skills

| Decision | Candidates | Assigned | Reason |
|---|---|---|---|
| Region and geography per country | F7, P6, A1, A5 | F7 (D-F7-02); A5 keeps model deployment type (D-A5-02) | One place for the in-country requirement; deployment type is product-specific |
| Cloud deployment model per country (public, sovereign or partner, hybrid) | F7, A1 | F7 (D-F7-05) | It is a residency and sovereignty choice; A1 builds the landing zone inside it |
| Tenant and environment topology across countries | P6, A2, F7 | P6 (D-P6-05) | It is a tenant and environment decision; A2 and A1 work inside it, F7 sets the requirement |
| Cross-geography settings for AI features | P6, F7, P5 | P6 (D-P6-03) | It is a tenant and environment setting; F7 sets the requirement and signs off exceptions |
| Tenant isolation and cross-tenant connections | P6, A2, F7 | P6 (D-P6-06) | It is a tenant setting; F7 sets the requirement and signs off exceptions (D-F7-03) |
| Generative settings of an agent | P5, A5, P6 | P5 (D-P5-07) | Agent-level settings; A5 keeps the deployment type (D-A5-02), P6 the tenant switches (D-P6-03) |
| Data classification | F6, F7 | F6 (D-F6-01) | F7 sets the residency requirement per class, not sensitivity |
| Purview | F6, A6 | F6 for protection (D-F6-02); A6 for catalogue (D-A6-04) | Policy versus estate mapping |
| External user identity for Power Pages | A2, P3 | A2 chooses the provider; P3 configures it | Provider choice spans apps and agents |
| National digital identity for external users | A2, P3 | A2 (D-A2-05) | The scheme serves every external channel, not only Power Pages |
| Edge and WAF for portals | A1, P3 | A1 (D-A1-04) | One edge decision for every internet-facing endpoint |
| Power Platform to Azure connectivity | A1, P6 | A1 (D-A1-03) | Roadmap places it in A1 |
| Power Automate versus Logic Apps or Functions | P4, A3 | A3 chooses the service (D-A3-02); P4 designs the flow | Integration service choice spans both platforms |
| Desktop flow versus agent computer use | P4, P5 | P4 (D-P4-02) | It is an automation choice; P5 only adds the tool |
| Model for a Copilot Studio agent | P5, A5 | A5 (D-A5-01, D-A5-02) | Residency of model processing is decided once |
| Language and localisation (Arabic, right-to-left) | P1, P3, P5, A5 | P1 (D-P1-07) | The need decides which app types and platforms qualify; the others read the record |
| Where documents and content live | P2, A7, P1 | P2 (D-P2-07) | One store decision; A7 sets the Azure Storage tier only when the store is Azure Storage |
| Microsoft 365 Copilot extension approach | P5, A4, P1 | P5 (D-P5-06) | The extension choice follows the publishing channel P5 owns; A4 owns gateway exposure |
| Notification services (email, SMS, voice) | A3, P4 | A3 (D-A3-06) | An integration-service choice, the same shape as D-A3-02; P4 designs the flow |
| Copilot Studio versus Foundry | P1, P5, A5 | P1 (D-P1-03) | Platform choice belongs to P1 |
| MCP | P5, A4 | P5 chooses tools (D-P5-03); A4 chooses exposure (D-A4-03), after P5 | Consumer side first, then provider side |
| Functions | A3, A7 | A3 decides to use it; A7 chooses plan and host | Purpose versus hosting |
| Capacity | F2, P2 | F2 buys (D-F2-02); P2 designs storage use (D-P2-05) | Purchase versus design |
| Backup and DR, Dataverse included | A9, P6 | A9 (D-A9-02, D-A9-03) | Audit found backup repeated across packs; one home |
| Support model | F3, S6 | F3 (D-F3-03); S6 owns hypercare | Lasting model versus transition |
| Cutover rehearsals | S5, S6 | S6 (D-S6-01) | S5 supplies load timings |
| Design review | F4, S3 | F4 reviews pillars (D-F4-03) and gives the review verdict (D-F4-04); S3 gives readiness (D-S3-04) | Quality review versus integration verdict |
| Dynamics 365 app versus custom, and which apps and modules | P1, S2 | P1 (D-P1-01, D-P1-05); S2 does fit-gap | Fit-gap is evidence, not the platform or module choice |
| Offline and mobile strategy | P1, P2, A2 | P1 (D-P1-06) | It follows from the app type; P2 and A2 configure what it needs |
