> Agent-reported from vendor documentation on 2026-12-06 and 2026-12-08; not independently verified; do not treat as fact.

# Power Platform and Dynamics 365 capability inventory (checked 2026-12-06)

Sources: Microsoft Learn pages the agent reported fetching on 2026-12-06. URLs below are relative to https://learn.microsoft.com/en-us. "upd" is the page's updated_at date. Status is as stated on the page, not inferred.

**Release model caveat.** Microsoft stopped publishing release plans. The 2026 wave 1 plan (Apr-Sep 2026) is archived since Oct 2026, and the 2026 wave 2 plan URL returns 404. Current guidance is the AI at Work roadmap (aka.ms/AIatWorkRoadmap) plus "what's new" pages. The GA-deployment page now speaks of two releases a year (April, October); the October 2026 release reached UAE on 2-5 Oct 2026 (`/power-platform/admin/general-availability-deployment`, upd 2026-11-18). I could not obtain a "wave 2 headline items" list from any official page.

## Copilot Studio
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Standard harness agents (topics + generative orchestration) | GA; still the rule-based option | Topic-driven agents, NLU routing, generative fallback | Predictable scripted conversations, existing classic bots | /microsoft-copilot-studio/fundamentals-what-is-copilot-studio | 2026-11-12 |
| Microsoft Copilot harness | "Production-ready preview" Jun 2026; memory, Work IQ default, task agents GA/rolling out Oct-Nov 2026 | Reasoning-heavy agents with skills, memory, workflows | New multi-step agents; fewer scripted paths | /microsoft-copilot-studio/whats-new | 2026-12-04 |
| Customer Conversation harness | Preview (Oct 2026) | Voice/chat customer-facing agents with sub-agents and human escalation | Contact-centre style, with Dynamics 365 Contact Center | same | 2026-12-04 |
| Workflows (Copilot harness) and agent flows | Workflows: new canvas; agent flows: established format. Code node preview | Automation with AI nodes, human-in-loop | Flow steps owned by the agent team, billed in Copilot Credits | /microsoft-copilot-studio/workflows-experience/flows-overview | 2026-12-05 |
| Tools: connectors, MCP, A2A | MCP/A2A as agent tool in preview (Jul-Oct 2026); A2A connected agents GA Apr 2026; MCP and A2A publishing channels preview | Reach systems and other agents | Reuse Dataverse, Work IQ or third-party MCP servers | whats-new | 2026-12-04 |
| Knowledge sources | GA: SharePoint, OneDrive (Oct 2026), Dataverse tables, Azure SQL (Aug 2026); Fabric IQ and Foundry IQ preview | Grounding | Admin can now restrict source types per tenant | whats-new | 2026-12-04 |
| Computer use | GA May 2026 | UI automation by agent | Systems with no API | /microsoft-copilot-studio/computer-use | n/a |
| Agent governance | Entra Agent ID auto-created for every new agent from Jul 2026; Agent 365 onboarding Aug 2026; agent inventory | Identity, inventory, controls | Any production tenant | /microsoft-copilot-studio/admin-agent-inventory | n/a |
| Licensing | Copilot Credits replaced "messages" on 2025-09-01; prepaid packs, pay-as-you-go, prepurchase plan; M365 Copilot licence covers authenticated use in Microsoft surfaces | Usage-based billing | Estimate with the usage estimator first | /microsoft-copilot-studio/billing-licensing | 2026-11-17 |
| Apps in Copilot Studio | Overview page says preview; whats-new Nov 2026 says GA | Describe-to-app | Treat status as unclear (see below) | /microsoft-copilot-studio/apps-experience/apps-overview | n/a |

## Power Apps
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Canvas apps | GA; Copilot add-ons retiring (see below) | Pixel-level, connector-rich apps | Task apps, mobile, offline-first | /power-apps/maker/canvas-apps/important-changes-deprecations | 2026-12-01 |
| Model-driven apps | GA; modern look enforced Apr 2026 | Dataverse-centred process apps; base of D365 apps | Relational data, security, process-heavy | /power-apps/maker/model-driven-apps/model-driven-app-overview | n/a |
| Code apps | Page does not label preview; GA wave 1 items shipped (CLI GA 31 Jul 2026). Gaps: no Git integration, no Secure Implicit Connections, not in Power Apps for Windows | Custom React/Vue web apps hosted and governed by Power Platform | Pro-dev UI control with managed-platform governance | /power-apps/developer/code-apps/overview | 2026-11-19 |
| Generative pages | GA in model-driven apps (Apr 2, 2026); connectors, custom API, App Insights, GitHub model link are preview; in-browser authoring only US, UK, AU, SG | AI-generated React pages | Bespoke page inside a model-driven app; external codegen tools preferred | /power-apps/maker/model-driven-apps/generative-pages | 2026-12-01 |
| Plans (Plan Designer) | GA, on by default | Generate Dataverse, apps, flows, agents from a brief | Early scoping | /power-apps/maker/plan-designer/plan-designer | 2026-11-18 |
| M365 Copilot in model-driven apps | GA 13 Apr 2026; canvas version preview | Replaces Copilot chat | Dynamics and model-driven users | wave 1 plan (archived) | 2026-09-03 |
| "Generative forms" | Not found. Closest: Copilot form fill, smart paste (GA 15 Apr 2026) | n/a | n/a | n/a | n/a |

## Power Pages
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Power Pages | GA | External-facing sites on Dataverse | Customer, partner, citizen portals | /power-pages/introduction | 2026-08-31 |
| Server-side logic | GA 6 Apr 2026 | Secure server code | Replace client-side workarounds | wave 1 plan | 2026-09-03 |
| Web role + Dataverse security role merge | Preview Jul 2026, GA planned Nov 2026 | Unified authorisation | Plan migration | wave 1 plan | 2026-09-03 |

## Power Automate
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Cloud flows | GA; Copilot in designer retired 30 Nov 2026 | Connector automation | Integration and approvals | /power-automate/getting-started | 2026-12-02 |
| Desktop flows (RPA) | GA; version control GA May 2026 | UI automation on Windows | Legacy desktop apps; compare with Copilot Studio computer use | wave 1 plan | 2026-09-03 |
| Process mining | Object-centric GA 5 Jun 2026 | Process discovery | Prioritise automation | wave 1 plan | 2026-09-03 |
| Agent flows | See Copilot Studio | n/a | n/a | n/a | n/a |

## Dataverse
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Security model | GA: business units, roles, row and column security | Access control | Default choice | /power-apps/maker/data-platform/data-platform-intro | 2026-12-02 |
| Elastic tables | Doc has no preview label (bulk operation messages still labelled preview) | Cosmos-backed high-volume, TTL, JSON | Telemetry, logs; not transactional data | /power-apps/maker/data-platform/create-edit-elastic-tables | 2026-09-18 |
| Virtual tables | GA | External data without copy | Read external data live; no row security, no audit | /power-apps/maker/data-platform/create-edit-virtual-entities | 2026-09-10 |
| MCP server | Tool surface changed (search split into search/search_data); search_data billed in Copilot Credits | Agent access to Dataverse | Agents needing one environment | /power-apps/maker/data-platform/data-platform-mcp | 2026-11-13 |
| Dataverse for Teams | Deprecated; creation ends 15 Nov 2026, suspension 15 Sep 2027, removal 30 Oct 2027 | n/a | Upgrade to Dataverse | /power-apps/teams/overview-data-platform | 2026-10-16 |
| Git integration | GitHub support preview 31 Aug 2026; code apps unsupported | Source control for solutions | Dev environments only | /power-platform/alm/git-integration/overview | 2026-08-24 |

Plug-ins, search and capacity: I did not fetch these pages; no status claimed.

## Business skills, Work IQ and AI Builder
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Business skills | Exists. Dataverse feature, solution-aware, versioned; launch blog 1 May 2026. Page shows no preview label | Natural-language process instructions for agents | Same process across Copilot, Copilot Studio, coding agents | /power-apps/maker/data-platform/data-platform-business-skills | 2026-11-17 |
| Business Applications in Work IQ | Core is not labelled preview; ERP and Cowork are preview. "Dataverse intelligence (preview)" setting renamed Work IQ | Business-data context for Copilot | M365 Copilot users reasoning over D365 data | /power-apps/maker/data-platform/business-applications-work-iq | 2026-11-17 |
| AI Builder | Still documented; prebuilt document models GA; text generation, image description preview; no 2026 retirement seen | Prebuilt and custom models | Document extraction in flows | /ai-builder/overview | 2026-01-15 |

## Admin and ALM
| Name | Status | Purpose | Choose when | URL | upd |
|---|---|---|---|---|---|
| Managed Environments | GA; entitlement of standalone licences | Governance bundle | Production and shared environments | /power-platform/admin/managed-environment-overview | 2026-10-16 |
| Data policies | Renamed from DLP; Copilot Studio virtual connectors moving to separate rules; ACP excludes virtual connectors | Connector guardrails | Always | /power-platform/admin/wp-data-loss-prevention | 2026-10-16 |
| Pipelines | GA; from Oct 2026 unmanaged targets are blocked after a 30-day notice | In-product deployment | Default ALM | /power-platform/alm/pipelines | 2026-11-07 |
| CoE Starter Kit | No longer maintained; no issue triage | Legacy governance | Use admin center Inventory, Usage, Monitor, Actions | /power-platform/guidance/coe/starter-kit | 2026-08-29 |
| ALM Accelerator | Deprecated (search result quoting Learn; the page itself did not load) | Advanced ALM | Pipelines plus GitHub/Azure DevOps | /power-platform/guidance/alm-accelerator/overview | n/a |

## Dynamics 365
| Name | Status | One-line | URL | upd |
|---|---|---|---|---|
| Sales, Customer Service, Field Service, Customer Insights, Contact Center | GA apps; many agents (Sales Qualification, Close, Research; Knowledge Management; Quality Evaluation) | Model-driven apps on Dataverse with agents | /dynamics365/copilot/ai-get-started | 2026-11-25 |
| Finance, Supply Chain, Business Central | Agent management and Immersive Home are production-ready preview; ERP in Work IQ preview | ERP, with F&O needing data integration to reach Dataverse | same | 2026-11-25 |
| Customer Insights - Data | GA; Fabric OneLake and Delta sources | Unified customer profiles | /dynamics365/customer-insights/data/get-started | 2026-08-25 |

## Things I could not confirm
- Any official 2026 wave 2 headline list; the plan no longer exists.
- Whether Copilot Studio "apps" is GA or preview (pages disagree).
- Code apps GA status (no label on overview).
- Plug-in, Dataverse search and capacity pages; Power Apps Premium or Dataverse capacity terms.
- ALM Accelerator page content and any removal date.
- Any AI Builder retirement in the last 18 months.
- Customer Insights renames in 2026.
- Business skills GA date and licensing; Work IQ licence terms.

## Renamed or retired in the last 18 months
- Messages to Copilot Credits (1 Sep 2025).
- "Dataverse intelligence (preview)" to Work IQ setting (Nov 2026 page).
- Standard harness vs Microsoft Copilot harness (a Learn URL still says "github-copilot"; a billing page says "GitHub Copilot harness").
- DLP to data policies.
- Dataverse for Teams: deprecated, dates above.
- Unmanaged developer environments: creation ends 15 Nov 2026, suspension 15 Dec 2026, deletion 15 Jan 2027.
- Canvas Ideas, formula generation, Copilot rename controls: removed 11 Dec 2026.
- Copilot in flow designer and describe-to-design: 30 Nov 2026.
- Power Automate mobile app: removed 31 Aug 2026.
- Test Engine: deprecated Apr 2026; use Playwright.
- Classic model-driven look: gone Apr 2026.
- CoE Starter Kit: unmaintained (page 2026-05-07).
- Power Pages: AI form fill, Copilot code gen, @powerpages deprecated Nov 2026; Web API wildcard removed 14 Sep 2026.
- Copilot chat in model-driven apps replaced by M365 Copilot (Jan 2026).
- WhatsApp via Azure Communication Services: no new agents after 23 Oct 2026.
- Create app from image or Figma: ended 21 Oct 2025.
- BYOK support ended 6 Jan 2026.
