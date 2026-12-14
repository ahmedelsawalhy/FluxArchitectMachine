# Harness comparison

Reference of P5 (Copilot Studio and agents). D-P5-01 part A loads it when two or more harnesses survive its disqualify rules; D-P5-07 reads the model section. It owns no decision and adds no rule: the rules are in the skill body and the D-P5-07 reference. Every status, limit and residency value is a register fact.

## Names

The harnesses overview page uses the name Microsoft Copilot harness ({{F:F-PP-396}}). The licensing page still uses the previous name beside the current one ({{F:F-PP-394}}, {{F:F-PP-395}}); the rename is in a dated blog editors note ({{F:F-PP-397}}), and its date is not established. An agent on the Customer Conversation harness is called a Customer Assist Agent ({{F:F-PP-400}}).

## Harnesses side by side

| Aspect | Standard harness | Microsoft Copilot harness | Customer Conversation harness |
|---|---|---|---|
| Purpose (the spec's harness purposes; not register facts) | Rule-based agents with predictable paths, agent flows | Reasoning-heavy, multi-step work | Customer service on voice or chat |
| Geographies | As Copilot Studio ({{F:F-PP-031}}) | As Copilot Studio ({{F:F-PP-031}}) | Only the listed geographies ({{F:F-PP-499}}); UAE North only, Saudi Arabia not listed ({{F:F-PP-207}}) |
| Status | Not registered: open question | Dated blog statement, under the previous name, that it was generally available ({{F:F-PP-398}}): open question | Not registered: open question |
| Computer use | {{F:F-PP-404}} | {{F:F-PP-404}} | Not registered |
| Connected agents | Not registered | Preview, per a dated blog statement ({{F:F-PP-411}}) | Not registered |
| MCP servers and workflows as tools | Not registered | Generally available, per a dated blog statement ({{F:F-PP-412}}) | Not registered |
| Moving between harnesses | Upgrade to the Microsoft Copilot harness: {{F:F-PP-409}} | No move back ({{F:F-PP-414}}) | Not registered |
| Environment limits | None registered | Not in Dataverse for Teams environments ({{F:F-PP-413}}) | None registered |
| Authoring | Topics and flows | Natural-language authoring: {{F:F-PP-410}} | Not registered |
| Credits for authoring and testing | {{F:F-PP-430}} | {{F:F-PP-431}} | Not stated |
| Microsoft 365 Copilot licensed users | Not stated | Not stated | Not stated |
| Maker licence | Not registered here | {{F:F-PP-477}} | Not registered |

A cell marked "not registered" or "not stated" is an open question for the record, never a "no". Two statements name no harness: connections to Foundry, Fabric and Microsoft 365 Agents SDK agents are public preview ({{F:F-PP-403}}); and the no-charge statement for Microsoft 365 Copilot licensed users ({{F:F-PP-426}}), so whether it covers each harness is an open question. The test chat statement is from a page on standard harness agents and covers neither flows nor prompts ({{F:F-PP-430}}); the Microsoft Copilot harness differs ({{F:F-PP-431}}).

## Model processing by harness

D-P5-07 uses this section; residency verdicts follow the common file, section 2.

- Standard harness model table: Saudi Arabia is a region column and the UAE is not ({{F:F-PP-213}}). The record gives only the column header, no processing location.
- Cross-geo tag in the model tables: data might be processed outside the region ({{F:F-PP-389}}).
- Some models process outside the environment geography even with cross-geography movement restricted ({{F:F-PP-017}}); the Move data across regions setting does not bind every model ({{F:F-PP-220}}).
- OpenAI-operated GPT models: outside in-country commitments ({{F:F-PP-216}}); usable only with the OpenAI subprocessor setting on ({{F:F-PP-468}}).
- SpaceXAI and Mistral models run as independent processors under their own terms ({{F:F-PP-467}}); the Anthropic provider setting is on by default outside the EU/EFTA and the United Kingdom ({{F:F-PP-219}}); two admin steps enable a provider ({{F:F-PP-469}}).
- In-country capacity: only GPT-5 Chat, in specific countries; the page does not name the UAE or Saudi Arabia ({{F:F-PP-217}}).
- Experimental models: data might be processed and stored outside the geography ({{F:F-PP-390}}).
- Microsoft Copilot harness retirements: {{F:F-PP-464}}, {{F:F-PP-465}}, {{F:F-PP-466}}. Re-check before naming a model in a record.

## Open questions this reference carries

- Status of each harness (preview or generally available) and of child agents.
- Which harness publishes to which channel (D-P5-04 D7).
- Which languages, including Arabic and right-to-left, each harness and model supports (D-P5-01 A.D4).
- Where each harness processes prompts in a UAE and a KSA environment, and which models serve them.
