---
name: copilot-studio-agents
description: "Use when designing a Copilot Studio agent for a UAE or KSA solution: harness and decomposition, knowledge, tools and MCP, channels, agent controls, and extending Microsoft 365 Copilot."
---

# Copilot Studio and agents

Load `common/library-common.md` first if this task has not loaded it. This body adds only what is specific to P5. The residency check, unknown values, the record, and who may accept a preview feature, a risk or an unconfirmed residency fact are in its sections 2, 3, 4 and 8.

## Inputs

| Input | Used for | If missing |
|---|---|---|
| Agent platform per use case (D-P1-03) | Every decision; another platform makes every P5 record not-applicable | Stop. |
| Countries in scope and the workload in each; requirement per data class, country and facets in scope (D-F7-01); target region per environment (D-F7-02) | Residency check; D1 of every decision; D-P5-01 A.D2 | Stop. Never assumed. |
| Deployment model per country (D-F7-05) | Residency check | Ask. |
| Data policies (D-P6-02); cross-geography and AI settings (D-P6-03) | D-P5-01 B.D4; D-P5-02 D2; D-P5-03 A.D2; D-P5-05 B.D2, C.D1; D-P5-07 | Stop. Whether D-P6-03 may be assumed off is an open question. |
| AI risk level and oversight scope (D-F6-03); data classes (D-F6-01) | D-P5-02 D3, D5; D-P5-03 B.D4, B.D5; D-P5-05 A.D2, B.D1, B.D2; D-P5-06 D4, D5; D-P5-07 D3, S2 | Ask. Until answered, carry on with a labelled assumption of high risk and the most sensitive class in use, kept provisional with an open question: the chosen option carries the controls it calls for where it can, as provisional design controls that make no option ineligible (each one it cannot carry is an open question), and no option is removed on the assumed value; it stays with the open question, a selection resting on it is provisional, and a named customer person may accept the risk in writing (owner decision OD41 item 2). |
| Use cases, audiences per country, channels wanted (D-S2-01) | D-P5-01 part A; D-P5-04 | Ask. |
| Corpora each agent needs, which are mandatory, where each lives and its volume (D-P2-07); Dataverse security model (D-P2-02) | D-P5-02 scope, D4, D8, S5 to S9, aggregate check; D-P5-03 B.D4, B.S2 | Ask. With per-user permissions unanswered, D-P5-03 part B's default still chooses end-user sign-in where it survives, provisional on that input, with the open question. |
| Which sources apply the asking user's permissions | D-P5-02 D4 | Ask; else one open question per source. |
| Tools each agent needs and the systems they reach (D-S2-01, D-P4-01, D-P4-02, D-A4-04); integration choices (D-A3 and D-P4 records) | D-P5-03 part A | Ask. |
| Operator, terms and region of each third-party MCP server or custom connector | D-P5-03 A.D1, A.D4, A.S7, A.S8; D-P5-06 S2 | Ask; with any of the three not stated, A.D4 keeps the tool with every facet `unknown` and an open question, and a selection resting on it is provisional. A third-party MCP server that is the only route is chosen by A.S7 provisionally: a pending candidate until a named customer person accepts the risk in writing, then an accepted provisional recommendation. A server whose three are stated is assessed (its stated terms give facet values only once research has recorded them as a register residency fact, common file, section 2 item 3 (b)) and, when it survives, chosen by A.S8. Either way it receives synthetic or made-up data only, in every environment, until the handling of the actual data paths is documented and every applicable restriction is assessed affirmatively, or a confirmed exception covers it; a written acceptance never lifts that hold. |
| Cross-tenant setting of the D-P6-06 record (on, on with named tenants allowed, or off), the connection types and directions it covers and whether its allow-list is confirmed; each tool's originating, agent and authentication tenants and authentication type | D-P5-03 A.D7 | Ask. Unknown removes nothing: an open question to P6 per tool that may cross tenants, and the selection is provisional. |
| Authentication methods each tool supports | D-P5-03 B.D1, A.D6 | Ask; else an open question per tool, and the selection is provisional. |
| Non-human identity (D-A2-03) | D-P5-03 B.D3, B.S3 | Assume end-user sign-in where possible and label it, kept provisional; D-A2-03 runs at step 3 and reads later components. With no D-A2-03 record, B.D3 removes nothing: a non-human identity stays with an open question to A2. |
| Identity provider per audience, authentication strength, national digital identity federation (D-A2-01, D-A2-02, D-A2-05); groups (D-A2-04) | D-P5-03 B.S2; D-P5-04 D3; D-P5-05 parts A and B | Ask. |
| Required publishing targets per audience population | D-P5-04 scope, S1 to S4 | Ask; with none recorded, D-P5-04 runs once per population. |
| Model deployment type (D-A5-01, D-A5-02); index location (D-A5-03, A6 record) | D-P5-07; D-P5-02 S2 | Ask. |
| Evidence of where each model processes prompts, per country | D-P5-07 D1, D2, S1 | Ask; else an open question: S1 does not fire and the generative features for that country are held. |
| Language and localisation per channel (D-P1-07) | D-P5-01 A.D4; D-P5-02 D7; D-P5-04 D4 | Ask. Never assume Arabic is required or excluded. |
| Licence model (D-F2-01) | D-P5-04 D2; D-P5-06 D2; costs | Assume no entitlement and label it; costs unknown with an open question; an unknown licence never fires D2. |
| Governing body and decision rights (D-F3-01) | D-P5-05 C.S1 | Assume makers limited to named individuals and label it. |
| Human handover or escalation channel (D-S2-01, D-F6-03) | D-P5-07 D3, S2 | Ask. |
| Existing written acceptances by a named person at the customer: preview risk, unconfirmed Saudi processing (tolerance from D-F4-01) | Every preview rule; D-P5-04 D1 | Read what exists at step 7; D-F5-02 registers it at step 12. Ask. A tolerance is not an acceptance; without one the preview option is out and the Saudi scope stays held back. For Saudi processing only a release event of the OD13 release predicate releases the hold, never a general sign-off (common file, section 1, Gates item 5), and going live for Saudi data needs the criterion met on reassessed evidence, an effective authorised exception, or the separate written go-live waiver (section 8); an adverse answer alone releases nothing. |
| Usage profile: conversations per month, concurrency, peak | Run cost | Ask; else consumption and run cost are unknown with an open question. |
| Existing agents, Copilot connectors, real-time Power Platform connectors, licences and tenant estate | D-P5-01 B.S1; D-P5-02 S1, S3, S4, S10; D-P5-06 S1 | Ask. |
| Mandatory requirements per corpus (freshness, permissions, languages), whether tool-based retrieval is permitted, and every capability the requirements state for the agent's answers | D-P5-02 and D-P5-07 coverage, D-P5-02 S10, D-P5-07 S4 | Ask; until known, coverage is an open question and a selection resting on it is provisional. |
| Contract prices (Copilot Credits, Microsoft 365 Copilot add-on) | Costs | Register list prices with their checked date, else unknown with an open question. |

## Decisions

**Coverage states** (owner decision OD41 item 5). Where a decision lists mandatory requirements or capabilities before its select rules (D-P5-02, D-P5-06, D-P5-07), each option is, per requirement, shown to work (a record or test shows it), not yet known (nothing shows it either way) or shown not to work. This is a selection precondition and the order of two passes, not a ranking (common file, section 1). The proven pass runs the select rules and the default over options shown to work on every requirement; only when nothing is eligible there does the provisional pass run them again over options not yet known on at least one requirement and shown not to work on none, and its choice is provisional (`<option>, subject to OQ-<n>`), with the open question and the risk stated. An option is eligible in a pass only when it survives the disqualify rules, the structural condition of a rule that can choose it holds, and its coverage state fits the pass; an option held only by a structural condition waiting on an unanswered input stays in the record with that question (`not selected: <input> not answered (OQ-<n>)`; one whose condition does not hold is `not selected: <condition> not met`), and where nothing else can be chosen the record writes `unknown (OQ-<n>)`, a pending outcome. Exception-only options need coverage shown and must themselves be eligible in the proven pass, their own structural requirement included (D-P5-02 reference, Proven last resort); eligible ordinary options and a permitted tool route are considered first. A proven exception-only (last-resort) option wins over an ordinary option not yet known to work or fail: the ordinary option stays listed with its open question and is recommended once it is shown to work and its rule's structural condition holds (owner decision OD42 item 5). An ordinary option that survives the disqualify rules, is already shown to work and waits solely on the client's copy permission is not passed over: the decision waits for the answer and the last-resort option is not chosen (owner decision OD44 item 5). An ordinary option waiting on any other unanswered input takes the ordinary rules. Until a requirement is shown met, the option is never described as meeting it nor relied on as meeting it; a named customer person's written acceptance records the risk of proceeding only, and never releases a prohibition (such as a copy prohibition) or a mandatory control; going live before an ordinary requirement is shown follows the go-live waiver route with the requirement recorded as unmet (common file, section 1, Gates). Each reference gives the detail.

### D-P5-01 Choose the harness and agent decomposition

Run once per agent or use case that D-P1-03 gives to Copilot Studio; for any other platform the record is not-applicable. The record names one harness (part A) and one structure (part B); the parts are independent. Load `harness-comparison.md` when two or more harnesses survive part A.

#### Part A: Harness

Run once per agent.

**Disqualify (apply all, in order)**

- **D1.** Residency (harness feature processing): a harness or feature whose processing or storage gives `meets_requirement: no` on a facet in scope is out for that country (common file, section 2). A KSA workload placed in a UAE region is `leaves-the-country` for KSA (common file, section 2 item 4). The Customer Conversation harness is listed for UAE North only ({{F:F-PP-207}}) with every facet unknown ({{F:F-PP-377}}), so where no placement is known its KSA verdict is `unknown` and `meets_requirement: open`, not `no`.
- **D2.** Geography availability: a harness that a dated supported-geography list stating that it is complete does not include for the environment geography (D-F7-02) is out, a confirmed `no`, re-opened when the list changes. Customer Conversation harness, listed as available only in the geographies in its table: {{F:F-PP-499}}. On a list that does not say it is complete, an unlisted geography is not confirmed, not a `no` (owner decision OD40: an unknown never removes an option): the harness stays with an open question and a selection resting on it is provisional (`<option>, subject to OQ-<n>`; common file, section 1). The product availability page creates no residency commitment ({{F:F-PP-229}}), so availability is never read as residency.
- **D3.** Preview: a harness or feature documented as preview is out unless a named person at the customer has accepted the preview risk in writing (D-F5-02; common file, section 8). A preview feature leaves the design; the harness itself is removed only when it is documented as preview or the design cannot work without that feature. Preview features: upgrading an agent to the Microsoft Copilot harness ({{F:F-PP-409}}), natural-language authoring on it ({{F:F-PP-410}}), computer use on it ({{F:F-PP-404}}). The status of each harness is an open question: the register holds only a dated blog statement that the harness, then under its previous name, was generally available ({{F:F-PP-398}}; rename: {{F:F-PP-397}}).
- **D4.** Language: a harness or model that does not support a language D-P1-07 requires for the channel is out; it does not fire when D-P1-07 says not in scope. Arabic is listed for generative answers, orchestration and user language ({{F:F-PP-460}}); no per-harness or per-model list is registered, so a harness with no language fact stays, with an open question.

**Select (first match wins)**

- **S1.** A customer-facing voice or chat agent that answers questions and resolves customers' issues: **Customer Conversation harness**.
- **S2.** A reasoning-heavy agent completing a complex multi-step business process: **Microsoft Copilot harness**.
- **S3.** A rule-based agent with predictable paths, or agent flows: **standard harness**.
- **Default.** **Standard harness**: no stated need calls for reasoning-heavy or customer-conversation behaviour; reconfirm it when the use case is detailed.

**Options**

| Option | Fit criteria | Disqualifiers |
|---|---|---|
| Standard harness | Predictable paths, topics, agent flows | A.D1 to A.D4 |
| Microsoft Copilot harness | Reasoning across steps and tools; current name per the overview page ({{F:F-PP-396}}); not in Dataverse for Teams environments ({{F:F-PP-413}}); no move back to the standard harness ({{F:F-PP-414}}) | A.D1 to A.D4 |
| Customer Conversation harness | Customer service on voice or chat; the agent is a Customer Assist Agent ({{F:F-PP-400}}) | A.D1 to A.D4 |

#### Part B: Structure

Run once per agent, after part A.

**Disqualify (apply all, in order)**

- **D1.** Residency (connections): a structure whose connections give `meets_requirement: no` on a facet in scope is out for that country (common file, section 2).
- **D2.** Connected target region: a connected agent on another platform whose host region leaves the country is out for that country; treat Fabric data agent responses as able to leave Fabric's geography unless the record shows otherwise, because they may be sent outside Fabric's compliance boundary or region ({{F:F-PP-194}}). No register record gives where a given Foundry agent is hosted (Foundry Agent Service regional availability, {{F:F-AZ-229}}, is not residency): take it from the A5 record, else to find, with an open question.
- **D3.** Preview: a connection type documented as preview is out unless a named person at the customer has accepted the preview risk in writing (D-F5-02; common file, section 8). Preview: connections to Foundry, Fabric and Microsoft 365 Agents SDK agents ({{F:F-PP-403}}); connected agents on the Microsoft Copilot harness, per a dated blog statement ({{F:F-PP-411}}).
- **D4.** Data policy: a structure whose agent-to-agent connections a D-P6-02 data policy blocks is out.

**Select (first match wins)**

- **S1.** An existing agent on another platform must be reused: **connected agents** to that platform's agents.
- **S2.** A part needs its own owner, release cycle or publication, or one agent can no longer tell its tools apart by name and description (degradation range: {{F:F-PP-442}}): **connected agents** (other Copilot Studio agents).
- **S3.** One owner and one lifecycle, but distinct sub-roles that need their own instructions: **child agents**.
- **Default.** **Single agent**.

**Options**

| Option | Fit criteria | Disqualifiers |
|---|---|---|
| Single agent | One owner, one lifecycle | B.D1 |
| Child agents | Lightweight agents inside one agent, one owner | B.D1 |
| Connected Copilot Studio agents | Own owners or releases; no nesting ({{F:F-PP-441}}); a connected agent that needs sign-in cannot be called from a Generic OAuth 2.0 main agent ({{F:F-PP-457}}) | B.D1, B.D3, B.D4 |
| Connected Foundry, Fabric data or Microsoft 365 Agents SDK agents | Reuse of an existing agent | B.D1 to B.D4 |

**Residency facts** (both parts; common file, section 2)

- UAE, standard and Microsoft Copilot harness agents: stored `unknown` (the support and compliance transfer and global-services exceptions of {{F:F-PP-031}} have no setting and no stated destination, common item 5; an open question; a named person at the customer's written acceptance naming them counts the stored requirement as met, with a second written acceptance before building or releasing on it, OD42 item 3), processed `leaves-the-country` for generative features with Move data across regions on ({{F:F-PP-030}}), and some models ignore the setting ({{F:F-PP-017}}); logged, backup-or-dr and support-access unknown ({{F:F-PP-392}}, {{F:F-PP-505}}, {{F:F-PP-506}}).
- UAE, Customer Conversation harness: every facet unknown ({{F:F-PP-377}}). Fabric data agent responses: {{F:F-PP-194}}. Foundry agents: no record gives where a given agent is hosted; Foundry Agent Service lists UAE North as a supported region ({{F:F-AZ-229}}), an availability record, not residency.
- KSA: no record gives a value; each facet is `unknown` unless a known placement outside KSA makes it `leaves-the-country`.

### Decisions in per-decision references

Load each only when its decision is taken (S3 row 7 order: D-P5-02, D-P5-03, D-P5-04, D-P5-05, D-P5-07, D-P5-06). Each holds its own inputs and missing-input handling, preceding records, rules, options, residency facts and record instructions, so a step that loads only one has what it needs:

- D-P5-02 knowledge sources and grounding, once per agent and content store: `references/copilot-studio-agents/D-P5-02.md`
- D-P5-03 tools and their authentication, parts A and B, once per tool need: `references/copilot-studio-agents/D-P5-03.md`
- D-P5-04 channels and publishing targets, once per audience population and required target: `references/copilot-studio-agents/D-P5-04.md`
- D-P5-05 agent-level controls, parts A to C: `references/copilot-studio-agents/D-P5-05.md`
- D-P5-07 generative settings: `references/copilot-studio-agents/D-P5-07.md`
- D-P5-06 Microsoft 365 Copilot extension, once per agent when a D-P5-04 record chose that channel: `references/copilot-studio-agents/D-P5-06.md`

## Residency check

Per common file section 2, UAE and KSA separately, five facets per option. Every cited record is verified, but many facets in them are `unknown`. Judge each facet from its record or a known placement: a facet in scope that is `leaves-the-country` sets the verdict and gives `meets_requirement: no`, even when other facets are unknown; `unknown` is only for a facet nothing evidences, and with no known breach it gives `meets_requirement: open` with an open question, labelled "not confirmed" (common file, sections 2, 3 and 8). A likelihood shows as "unconfirmed, likelihood only" and changes nothing.

**UAE**

- Standard and Microsoft Copilot harness agents, environment in the UAE Dataverse region: stored `unknown` (the exceptions of {{F:F-PP-031}}, support and compliance transfers ({{F:F-PP-019}}) and application name, description and logo with services that operate globally ({{F:F-PP-018}}), have no setting and no stated destination, common item 5; an open question; a written acceptance naming them by a named person at the customer is an accepted storage exception, which counts the stored requirement as met, keeps the register's configured value apart from the assessed verdict and needs a second written acceptance before building or releasing on it, OD42 item 3; no acceptance makes an unpinned region known); processed `leaves-the-country` for generative features when Move data across regions is on ({{F:F-PP-030}}, {{F:F-PP-301}}). With it off, the record states that no data is sent outside the region for the generative AI features that depend on the setting ({{F:F-PP-391}}); that establishes in-country processing for no model, integration or channel by itself: some models ignore the setting ({{F:F-PP-017}}, {{F:F-PP-220}}), OpenAI-operated models are outside in-country commitments ({{F:F-PP-216}}), and each keeps its own processed verdict. Settings: environment region, Move data across regions ({{F:F-PP-391}}), the Bing search checkbox ({{F:F-PP-197}}), the OpenAI subprocessor setting ({{F:F-PP-468}}). Dataverse data at rest: {{F:F-PP-029}} (Advanced Data Residency on all Microsoft 365 seats and the UAE region selected), whose globally stored exceptions, its table and column names ({{F:F-PP-361}}) and application name, description and logo, have no controlling setting and no stated destination (its value says the exceptions "include" these; completeness is an open question), so stored is `unknown` under item 5 until the route test holds (then an accepted storage exception, as above). No record links Copilot Studio data held in Dataverse to {{F:F-PP-029}}: that link is an inferred dependency, labelled as such, and its research question stays open and disclosed even when an acceptance also names its exceptions; the route test is applied to the established chain of verified record links, and where the placement or exception coverage of that data can be shown only through the inferred link, its stored facet stays `unknown` with the question. An acceptance names every exception of every record on the established chain (an unnamed exception blocks until it is named, OD44 item 3); the route counts the stored requirement as met also where the client's requirement expressly allows no exceptions (OD43 item 4) or comes from a regulation or sector rule (OD44 item 1, with the standing "not legal advice; confirm with the client's legal team" label).
- Logged, unknown: activity data follows each user's Exchange mailbox region ({{F:F-PP-392}}, {{F:F-PP-208}}), conversation logs included ({{F:F-PP-206}}), and Microsoft 365 storage of it can be turned off ({{F:F-PP-209}}); transcripts are Dataverse rows ({{F:F-PP-210}}), and transcript data is also kept for a limited time in Copilot Studio storage of unstated location ({{F:F-PP-393}}).
- Backup-or-dr, unknown: {{F:F-PP-505}}; runtime: {{F:F-PP-241}}; UAE self-service disaster recovery: {{F:F-PP-238}}; backup location: {{F:F-PP-254}}.
- Support-access, unknown: {{F:F-PP-506}}; access location: {{F:F-PP-205}}; Customer Lockbox scope: {{F:F-PP-244}}, {{F:F-PP-245}}, {{F:F-PP-246}}.
- Customer Conversation harness: {{F:F-PP-377}}, every facet unknown.
- Knowledge: uploaded files ({{F:F-PP-378}}), OneDrive ({{F:F-PP-379}}) and Dataverse tables ({{F:F-PP-381}}): stored `unknown` under item 5, since they carry the same unset, destination-free exceptions as {{F:F-PP-031}}, until a written acceptance names them (as above); processed unknown. SharePoint ({{F:F-PP-380}}), public websites ({{F:F-PP-382}}), real-time connectors ({{F:F-PP-383}}), Copilot connectors ({{F:F-PP-384}}) and a customer-owned index (location from A5 or A6), every facet unknown. Facts and copy behaviour: the D-P5-02 reference.
- Tools: flows ({{F:F-PP-386}}), MCP servers ({{F:F-PP-501}}), computer use ({{F:F-PP-502}}), every facet unknown; a connector endpoint takes the verdict of where its target runs, from the owning record, else unknown.
- Connected agents on another platform: Fabric data agent responses may leave Fabric's boundary ({{F:F-PP-194}}); Foundry, no hosting record (availability only, {{F:F-AZ-229}}; Bing grounding with private networking lists UAE North, {{F:F-AZ-230}}).
- The per-decision references list their own facts: knowledge (D-P5-02), tools (D-P5-03), channels (D-P5-04), Microsoft 365 Copilot (D-P5-06) and models (D-P5-07).

**KSA**

- No record gives any facet a value for Saudi Arabia: each facet is `unknown` ("not confirmed") unless a known placement outside KSA makes it `leaves-the-country`, which then decides the verdict (common file, section 2 items 4 and 7). The D-P5-04 hold-back applies to the Saudi scope until a release event of the OD13 release predicate occurs, never on a general sign-off (common file, section 1, Gates item 5); going live for Saudi data needs the criterion met on reassessed evidence, an effective authorised exception, or the separate written go-live waiver with its required fields (section 8), and an adverse answer alone releases nothing.
- The data-locations page says data for a tenant location it does not list is stored in the United States ({{F:F-PP-020}}). The register does not say whether a KSA tenant location triggers that rule, so it is not a KSA record: stored stays unknown, with an open question.
- Availability is not residency: {{F:F-PP-287}}; unlisted geography: {{F:F-PP-270}}; no residency commitment: {{F:F-PP-267}}. The standard harness model table has a Saudi Arabia column, availability only ({{F:F-PP-213}}). Azure Saudi Arabia East exists ({{F:F-AZ-097}}); no agent record names it.
- A KSA workload in a UAE environment is `leaves-the-country` for KSA (common file, section 2 item 4).

## Appraisal

Follow common file section 4. Benefit drivers: grounded and correct answers, the asking user's permissions applied, data kept in each country, human oversight, reuse of existing agents, maker governance, operational load. Usual critical path: KSA availability and residency answers, written preview acceptance, data policy changes (D-P6-02), Microsoft 365 Copilot licences, identity federation (D-A2-05).

No Copilot Credits or add-on list price is registered: write `unknown (OQ-n)` naming the price, region and unit. The licensing guides' terms are taken to apply to both countries, region not confirmed, and no credit price or rate is taken from them. Consumption drivers for D-F2-02: per-prompt features ({{F:F-PP-421}}), voice minutes ({{F:F-PP-422}}), reasoning tokens ({{F:F-PP-423}}), computer use ({{F:F-PP-424}}), preview features ({{F:F-PP-429}}), Microsoft Copilot harness authoring and testing ({{F:F-PP-431}}), the Teams channel ({{F:F-PP-427}}). Not billed: classic answers, generative answers and tenant graph grounding for Microsoft 365 Copilot licensed users in Copilot Chat, Teams or SharePoint when the agent runs as that user ({{F:F-PP-426}}); the record names no harness and no usage limit, so whether it covers a Microsoft Copilot harness agent, and any limit, is an open question. Capacity enforcement threshold, not a consumption driver: {{F:F-PP-432}}.

## Output

1. One decision record per decision, as scoped above; D-P5-01, D-P5-03 and D-P5-05 key `chosen` and `rule_fired` by part. For a decision with parts, `residency` follows the fill rule of common file section 4: per country, the worst verdict over the chosen options of the parts that have a data location; per-part verdicts go in the design sheet. A hold-back is recorded as an open question naming what is needed (a written acceptance, evidence or a licence) and an escalation (in a recommendation record, its `escalations` field; with a one-line record, which allows no other key, in the step's escalation list; common file, section 4); it never changes `residency`, which comes only from common file section 2, so a known breach stays `leaves-the-country` and `no`; a provisional choice is written `chosen: <option>, subject to OQ-n`. No record invents an option, an authentication method or a per-part not-applicable to fill a gap: the per-decision references say how a decision records "nothing survives".
2. The **agent design sheet**, one table per agent: harness, structure, knowledge sources, tools with authentication, channels, agent controls, generative settings and extension approach, each with its per-country residency verdict for the five facets and its open questions.
3. The open question list (unknown facets, unconfirmed availability, preview dependencies) for S3 step 13 and for F7 (D-F7-04).

Record fields the receivers use:

| Decision | Receivers | Fields |
|---|---|---|
| D-P5-01 | A2, F2 | `chosen` (agents and connected agents needing identities), `licence_cost`, `run_cost`, `residency` |
| D-P5-02 | A5, A6, F6 | `chosen` (sources and classes exposed), `residency` (index and query location), `depends_on` |
| D-P5-03 | A4, A2, A8 | `chosen` (tool path and authentication), `depends_on`, `residency` (endpoint region), `risk` |
| D-P5-04 | A2, F2 | `chosen` (channels and audiences), `residency`, `licence_cost`, `run_cost` |
| D-P5-05 | A8, S4 | `chosen` (authentication, sharing, maker restrictions), `risk`, `rule_fired` |
| D-P5-07 | A8, S4, F7 | `chosen` (model and provider, web search, named sources only, cross-geography use), `residency` (where prompts are processed), `risk`, `rule_fired` |
| D-P5-06 | A4, A8, F2 | `chosen` (extension approach), `residency` (Microsoft 365 Copilot processing and endpoints), `licence_cost`, `risk` |

## Done check

Common done check, then:

- [ ] Each agent has records for D-P5-01, D-P5-05 and D-P5-07, a D-P5-02 record per content store with the aggregate check done, and an escalation for any mandatory corpus left unserved; each tool need a D-P5-03 record; each audience population and required publishing target a D-P5-04 record; D-P5-06 is taken or not-applicable.
- [ ] Every preview dependency has a named person at the customer's written acceptance, or its option is out.
- [ ] The Saudi scope stays held back until a release event of the OD13 release predicate (common file, section 1, Gates item 5; a general sign-off does not count), and Saudi go-live waits for the criterion to be met on reassessed evidence, an effective authorised exception, or the separate written go-live waiver (section 8); an adverse answer alone releases nothing.
- [ ] Web search and cross-geography settings match the D-P6-03 record.
- [ ] Every provisional selection (an option not yet known on a requirement, a third-party MCP server chosen by D-P5-03 A.S7, no sharing control with enforcement unconfirmed) states its open question and risk, and is never described as meeting the unresolved requirement; a written acceptance records the risk only and releases no prohibition, mandatory control or data hold.
- [ ] Every third-party MCP server or action endpoint (D-P5-03 A.S7 and A.S8, D-P5-06 S2) receives synthetic or made-up data only, in every environment, until the handling of its actual data paths is documented and every applicable restriction is assessed affirmatively, or a confirmed exception covers it; an A.S7 server without a written acceptance is recorded as a pending candidate.

## Escalate when

Common escalations, and when:

- every harness or channel is out for a country and the use case cannot wait;
- the design depends on a preview feature with no written acceptance and no generally available alternative;
- Saudi data must go live and none of these is on file: reassessed evidence that the residency criterion is met, an effective authorised exception, or the separate written go-live waiver (common file, section 8); or the Saudi scope must be built and no release event of the OD13 release predicate has occurred (section 1, Gates item 5);
- per-user permissions must hold and no surviving source or sign-in combination is shown to apply them;
- a mandatory tool need has no tool with a valid authentication method (D-P5-03 A.D6, then the default);
- a third-party MCP server or action endpoint (D-P5-03 A.S7 or A.S8, D-P5-06 S2) must receive real client data, in any environment, and neither documented handling assessed affirmatively nor a confirmed exception is on file;
- a mandatory corpus is left unserved, or the agent's source set breaks a per-agent limit (D-P5-02 default and aggregate check);
- no surviving option meets a mandatory Microsoft 365 Copilot extension capability (D-P5-06 S4);
- sharing cannot respect the audience or class restriction under part A's provider (D-P5-05 B.D1);
- a high-risk agent keeps no generative configuration, or its generative features are held for a country (D-P5-07).

## Capability switch

Follow common file section 5. Always re-verify F-PP-031, F-PP-030, F-PP-301 and F-PP-017 (processing and storage), and the status facts behind each preview rule the design relies on.
