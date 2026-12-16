# PP + Azure architecture skills library: vision and roadmap (v3, draft for owner approval)

Status: reviewed twice by Opus (design and plan gate, rounds 1 and 2; round 2: approve with changes, applied here). Approved by the
owner on 2026-12-08; M0, M0b and M1 (inventory, baseline, specs) are closed; M2 is in progress. OD29 (2026-12-13) inserts M2b, the architect method layer, after M2 (section 4) and adds R17 and R18. This repository is public: no client or engagement names, local paths or internal tool
details are tracked here.
Standing instructions are in section 1 and are checked at every gate. Evidence is in `audit/` and `research/`
(scratchpad copies; they move into the repository at M0).

## 0. Vision and success measures

A compact, verified library of **decision skills** that lets an agent decide how to build a Power Platform,
Dynamics 365 (customer engagement and platform apps; ERP and finance applications are out of scope, see the non-goals) and Azure solution, for work mostly in the UAE and KSA. It covers the whole SDLC and the non-technical side of
architecture (value, governance, adoption, risk, responsible AI, cost). A few specialist agents compose the skills.

Measures (all tested, not asserted):
- **Cheap:** a typical single-country task loads at most about 8k tokens of skill text, a two-country task at most about
  11.5k (the solution architect pays about 41k today).
  "Typical" is defined by the scenario tasks of M0 and measured at every milestone.
- **True:** every volatile fact has a first-party Microsoft source, a verbatim excerpt, a date and a re-check date. Open
  questions are recorded as open, never filled by guesswork.
- **Executable:** every skill produces a defined output and carries a check an agent can run.
- **Useful:** a skill ships only if agents using it beat agents without it on the same scenarios (decision quality,
  trade-offs stated, residency verdict stated).

Non-goals: mirroring Microsoft documentation; project facts inside skills; skills for products the owner does not architect. **ERP and finance applications are out of scope (OD29 item 2)**: designing, configuring, sizing or licensing Dynamics 365 Finance, Supply Chain Management, Business Central and any other strict ERP or finance-specific platform. The Dynamics 365 customer engagement apps stay in scope. In scope: the Power Platform and Azure side of working with an ERP or finance system (integration patterns, including the Dataverse side of dual-write or virtual tables; payments through a payment service provider; messaging; data export; e-invoicing as an integration service) and Power Platform and Dataverse apps that work with finance data. Borderline products ruled by OD30 item 1 on the platform rule (out if it runs on the Finance and Operations platform, in if it runs on Dataverse alone), after verification from first-party pages: Dynamics 365 Commerce and Human Resources are out; Dynamics 365 Project Operations is out entirely, every deployment (OD32, 2026-12-13, which widened the platform-rule result: Core is a Dataverse-only deployment but the owner put the whole product out).

## 1. Standing requirements (the matrix keys; never dropped until the roadmap is finished)

| ID | Requirement |
|---|---|
| R1 | Audit existing packs for impractical, over-engineered or no-value parts |
| R2 | Fill gaps in PP and Azure: Copilot Studio, Foundry, Service Bus, APIM, business skills (business analysis enough for an architect, see S2), generative pages, Code Apps, other Azure services (R14) |
| R3 | A complete library across the full SDLC for PP + Azure architecture |
| R4 | Include Microsoft's non-technology architecture guidance, shaped by its technology |
| R5 | A top-down roadmap (vision, one level per part, subsets) detailed enough to follow and report against |
| R6 | Efficient: cheap to load |
| R7 | True: every fact and guideline validated, assumptions stated |
| R8 | Executable by agents, not a knowledge base for its own sake |
| R9 | Opus reviews design, plan, implementation and release at every checkpoint, plus a full coherence review at milestones |
| R10 | Haiku and Sonnet where they fit; Opus for non-review work only if warranted |
| R11 | UAE and KSA data residency accounted for in every related detail (for example which AI models keep data in-country) |
| R12 | Benefit, effort/time and cost weighed in every decision |
| R13 | Skills are written so an agent can decide how to build a solution (decision aids) |
| R14 | Cover the Azure services a PP/D365 architect meets |
| R15 | Separate repository in native skill format; the owner's existing knowledge-base pipeline (the KB) reads it |
| R16 | Remember these instructions until the roadmap is complete |
| R17 | An agent starting from a customer's raw notes follows the architect's phases, and a trace check shows every architecturally significant and Must requirement linked to a component and a decision (OD29) |
| R18 | The library learns from owner-reviewed project outputs and from old projects through a gated, tested, owner-approved loop that never moves client data into the public repository (OD29) |

## 2. Design of the library

### 2.1 Loading tiers
1. **Catalogue line** per skill: name plus description sentence (at most 40 words, about 60 tokens), always visible.
2. **Skill body**, at most about 1,200 words.
3. **References** (comparison tables, question banks), loaded only when a step names them. A stage skill is expected to load at most two other
   skills and three references. The reference figure is advisory: lint warns above it, load tokens are measured and reported, and no content is cut to fit (owner decision OD15).
4. **Cards**: a card is a fixed-shape reference of 150 to 250 words (for example an Azure service card), loaded only when a step
   names it; it counts within the three (advisory) references.
5. A shared **common file** (about 900 words, advisory: it now holds the acceptance and waiver rules, is measured and reported, and is not shortened to fit, OD22) loads once per task and is not one of the three references.

### 2.2 A skill is a decision aid
Frontmatter has `name` and `description` only (the description is the catalogue line). The other fields live in a sidecar, `skill.meta.yml`, next to `SKILL.md`: the **decisions it owns**, its inputs, outputs, assumptions, fact IDs, Microsoft source, owner and review date. The linter reads the sidecar; it is never shipped.
Body, in this order:
1. **Inputs** needed, with what to do when one is missing (ask, assume and label, or stop).
2. **Decisions**: for each, a decision tree or rules, options with fit criteria and disqualifiers.
3. **Residency check** (mandatory in every design skill: all P and A skills, X1, S3, S5; the F skills point to F7): classify the data; judge each option per country (UAE and KSA
   separately) on five facets: where data is stored, processed and logged, the backup or disaster-recovery location, and support
   access. Each facet takes one value: in-country, in-country-with-exceptions, leaves-the-country or unknown. Unknown is an open
   question, never an assumption.
4. **Appraisal**: one shared table with benefit, build effort, time to deliver, run cost, licence cost, risk, residency fit.
   Effort is a T-shirt size labelled as an assumption; prices come from the facts register with region and date.
5. **Output**: a recommendation record (feeds an ADR) and the artefact template.
6. **Done check**: a checklist the agent can run. **Escalate when**: conditions that need the owner.
7. **Capability switch**: if you can fetch, re-verify listed facts; otherwise cite the fact with its checked date.

A **decision catalogue** maps every decision to the one skill that owns it (prevents gaps and overlaps; index for reviews).
Skill **S3 "Design a solution"** is the top-level flow: constraints (residency, licences, team skills, time), platform choice
(P1), then identity, data, integration, AI, hosting, security, operations and ALM in order, ending with a cost-benefit
roll-up and ADRs. It is a routing table that passes short decision records, never whole skill bodies.

### 2.3 Facts register
`facts/<area>.yml`, one record per fact: id (`F-<AREA>-<NNN>`; areas FND, PP, AZ, ALM, DLV, CTX), claim, value, source with a **source type** (`microsoft`: Learn or another Microsoft
publication, including PDFs; `official-issuer`: a UAE or KSA regulator or government publication, ranked above law-firm or
press pages; `standard`), URL, accessed date, 25-word-or-fewer verbatim excerpt, status (verified, assumption, unverified), volatility class
(stable: yearly; semi-stable: 180 days; volatile: 90 days; residency: 60 days). Residency is its own fact kind: every service,
feature or model has a residency fact with a required per-country record (UAE and KSA regions available, where data is stored,
processed and logged, backup or disaster-recovery location, support access, model deployment type (global, data zone, regional),
cross-border exceptions and the setting that controls each), and the linter checks that every named service has one.
- Skills mark facts explicitly (`{{F:id}}`); a build step renders value plus checked date into the skill so an agent reads one file.
- An expired fact is a warning day to day and a failure at release. Re-checks group by URL and use the excerpt as a
  presence test. Facts are researched in the milestone that needs them, not up front.
- Skills never state a status, limit, price or date outside the register, nor a product name that changed in the last 24 months:
  old names are rejected and current names used, through the alias map (it lists old and new names; the linter checks against it).
- List prices are stored with currency, region and date; contract prices are an owner input. Residency facts are re-checked
  when a skill uses them, not only on the 60-day cycle.
- The source skill and its rendered copy cannot drift: the linter rejects edits to rendered files. Whether the plugin format
  accepts frontmatter fields beyond `name` and `description` stays open until M0b.1; the sidecar design does not depend on it.

### 2.4 Proving a skill is worth having
Each skill has two to four scenario tasks (anonymised owner tasks and synthetic ones). Each runs at least three times per condition,
with and without the skill. The consuming tier (the model that will use the skill) runs the task and a different model grades against
a fixed rubric (recommendation quality, trade-offs stated, residency verdict, no invented facts). The same facts extract goes to
both conditions. Ship only if the skill beats the baseline by the win margin, which has a starting value set in M0.4 and is fixed in M2. Each description also gets a trigger test.
Measured tokens per task are recorded.

### 2.5 The KB bridge (designed in M0, proven in M2)
The KB pins a tagged release of the library and copies a built snapshot into a guarded KB folder (a `library sync --ref vX` command in the KB tooling; not `skills sync`, which would be confused with the KB's own playbook folder).
The snapshot goes to a guarded library folder in the KB, beside (not inside) the folder of old packs and not the KB's top-level skills folder, which holds the run playbook. A KB-side map (role to skill,
load level) replaces the pack `roles`/`load` fields. the citation-host allow-list reads its hosts from the
facts register. The KB's pack lint accepts the new format. The KB's existing agents path already covers the library folder, so the hazards are an
ignored snapshot path, an uncommitted sync and non-LF line endings. Retirements need a dangling-name check beyond the role files, and the
citation-host allow-list must not go empty (an empty list disables the check). Because the KB's run check stops every
agent run on any lint error, each of these KB changes needs KB tests, review in a worktree and the owner's approval (WP M2.5a).
Old packs retire milestone by milestone, with a disposition table. Context packs for engagement facts stay in the KB.

## 3. Skill catalogue (29 skills, 2 core context packs)

Each skill is named by the decisions it makes. Level-2 specs for every skill are written in M1.4, from the template defined in M0.3.

**Foundations (7)**, Microsoft source in brackets
- F1 Framing, vision and business case: scope, outcomes, value, stakeholders [CAF Foundation, WAF architect role]
- F2 Cost, licensing and capacity: licence posture, capacity, FinOps, regional price [FinOps, licensing guides]
- F3 Governance, operating model and adoption: decision rights, CoE or platform team, support model, skills, change [Power Platform adoption guidance, Dynamics 365 Implementation Guide, Agents maturity model]
- F4 Quality attributes and Well-Architected review: targets, trade-offs, pillar review method and verdict (S3 gives the overall design readiness) [WAF and Power Platform WAF pillar sets]
- F5 Decisions, risks and options appraisal: the shared appraisal and ADR template, risk and assumption method
- F6 Responsible AI and data governance: classification, Purview, AI risk controls [Responsible AI, Purview]
- F7 Residency and sovereignty (new): classify, map flows, region and geography per country, evidence of residency (A5 keeps the model deployment type)

**Power Platform (6)**
- P1 Platform and app selection: canvas, model-driven, Code Apps, generative pages, Pages, Automate, Copilot Studio versus Foundry or Azure custom; language and localisation (Arabic and right-to-left)
- P2 Dataverse design: model, security, extensibility, elastic and virtual tables, search, capacity; where documents and content live (SharePoint or Microsoft 365, Dataverse, Azure Storage)
- P3 Power Pages and external apps: identity, permissions, anonymous access (the edge and WAF decision is A1's)
- P4 Power Automate and process automation: flow type, limits, governance (AI Builder reference)
- P5 Copilot Studio and agents: harness choice, knowledge, tools and MCP, channels, Microsoft 365 Copilot extensibility (declarative agents), governance (the Dataverse business skills feature for agents is a reference here; to verify in P5's research)
- P6 Administration and platform governance: environment strategy, Managed Environments, data policies, tenant settings (the geography per country is set by F7)

**Azure (9)**, decision skills plus service cards in `references/azure-services/<service>.md` (each: use for, avoid when, Power Platform connection path, residency summary, fact IDs)
- A1 Landing zone, networking, edge and Power Platform connectivity (Front Door and WAF)
- A2 Identity (Entra ID, External ID, managed identities, Agent ID)
- A3 Integration and messaging (Service Bus, Event Grid, Event Hubs, Logic Apps, Functions, Data Factory; notification services for email, SMS and voice)
- A4 API management and AI gateway (APIM, MCP exposure)
- A5 Foundry and AI platform (Foundry, Azure OpenAI, Foundry IQ, Content Safety; models by region and deployment type)
- A6 Data and analytics (Fabric, Power BI, Link, Purview catalogue)
- A7 Application hosting and data stores (App Service, Container Apps, SQL, Cosmos DB, Storage)
- A8 Security and threat modelling (Key Vault, Defender, Sentinel, cloud security benchmark)
- A9 Observability, operations and resilience (Monitor, App Insights, DR inside the geography)

**Cross-cutting (1):** X1 ALM and DevOps (solutions, pipelines, source control, IaC)

**Delivery, on the Success by Design phases (6)**
- S1 Pre-sales and proposal: tender reading, proposal shaping, estimation (in scope, confirmed by the owner)
- S2 Discovery, requirements and fit-gap, including business analysis enough for an architect: understand business documents, infer processes and requirements from vague or obscure notes, decide with incomplete requirements, and write a quick requirements document from scattered notes and poor requirement documents when no analyst is available (not in-depth BA; Dynamics 365 fit-gap is a reference here)
- S3 Design a solution (top-level flow, documentation, design readiness verdict; the pillar review method is F4's; views are a reference)
- S4 Test and acceptance
- S5 Data and platform migration (generic reference for Customer Engagement on-premises to online)
- S6 Release, cutover, hypercare and operate

**Core context packs:** C1 UAE, C2 KSA, covering all sectors (federal and emirate-level or KSA national and sector regulators; residency rules,
government cloud policy, personal data protection, sector rules such as banking and finance, health, telecom, energy, education and
government). Core rules sit in C1 and C2; sector overlays are references loaded only when the engagement's sector needs them. Every item carries issuer, date, source
and "not legal advice; confirm with the client's legal team" where it cannot be confirmed.

Named products matrix (kept in `matrix.yml`): Copilot Studio P5; Foundry A5; Service Bus A3; APIM A4; business skills (analysis) S2; the Dataverse business skills feature is a P5
reference; generative pages and Code Apps P1; every Azure service in the owner's list has a card.

## 4. Roadmap

Gates at **every** milestone: **D** design, **P** plan, **I** implementation, **R** release, each by a fresh Opus without the
drafting context (light version when the milestone is small), then a **coherence review** by Opus at milestone end. M0 includes its own milestone-end coherence review and its own budget
(`spec/budget.md`), tracked in the same way (budgets are estimates; no spend limit, OD22). Reviewers read
catalogue, decision catalogue, diffs, lint output, test scores and token measurements, and sample skill bodies within a token
budget. A milestone closes only when its exit criteria hold and the tracker shows no open items. Two failed fix rounds stop the
work for a re-plan. Release of anything the KB runs in production needs the owner's explicit approval.

**Standard entry and exit for M1 to M7.** Entry: the previous milestone has closed (M1's entry is "M0b closed", since M1 produces
the specs; OD29 waives it for M2b.0, and for C1, C2 and F6 in M3), this milestone's skill specs are approved and its facts are researched. Exit: every skill released with evidence (lint clean, facts verified, scenario scores beat the
baseline), disposition rows closed for the packs it replaces, all four gates and the coherence review passed, tokens reported against budget.

Effort labels (S, M, L) are planning assumptions, replaced by measured figures at M2. M0 starts first. The owner decided that the KB
quick wins are not rushed (see M0a).

### M0a KB load baseline and quick wins (deferred by the owner: build it right, not first; touches production)
Decision (owner, 2026-12-06): M0a is not first. Only M0a.1 (measuring) runs early, as the baseline. M0a.2 to M0a.4 are done together with
the bridge (M2.5a) and the cutover (M7), so the KB's packs change once, properly, and through a reviewed worktree. The cost of waiting:
the daily KB runs keep their current token load until then.
Goal: cut daily token cost with no content rewrite. Corrected against the KB code by Opus round 2.
- M0a.1 Measure tokens per role before, and run one architect-role dispatch as the before-sample for verifier findings.
- M0a.2 Demote to on-demand loading the two packs that the architect role loads on every dispatch and rarely needs (about 11.6k tokens
  saved). The owner decides whether to demote three more of the same kind. Two further packs are already on demand or used only by
  the verifier, so they change nothing. The two packs that the business analyst role always loads are decided with audit C in hand.
- M0a.3 Run the KB's role-file sync so the generated skills blocks in the role files match the packs (a stale block stops every agent
  run); fix the defects in the shared rules text that the packs rely on, without changing behaviour.
- M0a.4 Measure after; run tests, the KB pack check and page validation; repeat the architect-role dispatch and compare verifier findings
  (tests cannot show whether demoting those packs lowers page quality).
- Entry (M0a.2 to M0a.4): M2.5a under way. Exit: tokens before and after reported, tests green, verifier comparison reported, gates
  D, P, I, R passed, owner approves the merge. Models: Sonnet edits and measures; Opus reviews. Worktree `claude/skill-load-wins`.

### M0 Design (size M; first)
- M0.1 Skill format spec (section 2.2) with a worked skeleton, and the F5 appraisal and ADR template frozen.
- M0.2 Facts schema (residency record, source types, excerpt, volatility, alias map).
- M0.3 Decision catalogue and the S3 flow outline (provisional taxonomy).
- M0.4 Test method: scenario sets, three runs per condition, win margin, grader rubric, token measurement, S3 budget per decision step and in total.
- M0.5 Bridge design (section 2.5), including the KB code changes list.
- M0.6 `tracker.yml`, `matrix.yml` (R1 to R16 and named products to skills), disposition table for the 34 packs, cost budget by tier.
- Owner inputs: all received (section 6).
- Entry: roadmap approved. Exit: deliverables reviewed, owner answers recorded, gates D and P passed. Models: Opus drafts the format and
  method (judgement); Sonnet writes tracker and matrix; fresh Opus reviews.

### M0b Tooling (size M; after M0)
- M0b.1 Repository scaffold (git, worktrees, plugin packaging; check what the plugin format accepts in frontmatter beyond `name` and `description`).
- M0b.2 Render build and linters: structure and size budget, `{{F:id}}` markers, alias-map names, link check, expiry (warn, fail at release),
  trigger description, edits to rendered files.
- M0b.3 Bridge spike: can dispatched KB agents read a copied folder, and how do the write guard, integrity checks (an ignored snapshot path,
  an uncommitted sync, non-LF line endings), the dangling-name check on retirements and the citation-host allow-list (it must not go empty) behave.
- M0b.4 Trial of the test method on two existing packs (gives the baseline) and scripts added to the owner's shared Scripts folder with its index updated.
- Exit: tools tested, spike findings reported, gates I and R passed. Models: Sonnet builds; fresh Opus reviews.

### M1 Inventory, residency baseline, taxonomy lock and specs (size M)
- M1.1 Names and status inventory of every catalogue product (names only).
- M1.2 UAE and KSA baseline: Power Platform geography, Dataverse and Copilot Studio data movement, Foundry and Azure OpenAI deployment types by
  region (UAE and KSA), Microsoft 365 Copilot and other AI features' processing location, region availability of each Azure service in the
  catalogue. Also verify sovereign or partner offerings per country, the national digital identity schemes, tenant-level data
  location and the data location of each Dynamics 365 module. Output `residency-baseline.md`, every item verified or open, fact
  count reported (to size the 60-day re-check load; re-checks group by Microsoft's per-product residency pages).
- M1.3 Taxonomy lock. Decisions to make here: which skill owns Arabic and right-to-left language support and localisation; which owns
  SharePoint or Microsoft 365 versus Dataverse for documents and content; which owns Microsoft 365 Copilot extensibility (declarative
  agents); which owns notification services (email, SMS, voice); and the section 3 scope wording that conflicts with the decision
  catalogue: region per country belongs to F7, edge and WAF to A1, and design review is split between F4 (method) and S3 (the review itself).
- M1.4 Level-2 spec for each of the 29 skills (decisions owned, inputs, outputs, sources to check, scenario tasks), after the lock.
- Exit: baseline reviewed, open questions listed for the owner, specs approved. Models: Sonnet research and verification; Opus review.

### M1a Pre-sales to estimate chain (size S; a sub-stage of M1 added on the owner's instruction of 2026-12-16; M1 stays closed)
Plan: `docs/plans/presales-estimate-chain.md`. The library reads a tender and shapes a proposal (S1) but has no work breakdown, no re-estimate after the
architecture exists and no record of what changed against the proposal estimate. M1a adds the missing parts to the S1 spec and the catalogue:
- A work breakdown decision for the response (proposed D-S1-04): packages with deliverables, country, dependencies, links to the assumptions and
  exclusions, a status (firm, provisional, held for a country, excluded) and a standard package set that includes the non-build delivery work.
- Re-baseline points after discovery and after design, with a variance table per package and country (added, removed, resized, status changed, the
  cause and the contingency line consumed). D-S3-04 and the S3 step 12 hand-off feed S1 with effort, time and dependencies.
- Tender input handling in S1: document form, version, addendum and language; no rule fires on a clause the agent could not read reliably;
  the tender's own requirement sheet; the governing language; tender ceilings and mandatory dates tested against the estimate.
- A clarification in the common file (section 4): who owns the estimate at bid stage, when no implementing team exists yet.
- Placement: the policy answers first (nine owner questions in the plan, among them who may accept exclusions during a tender); the catalogue row,
  the D-S3-04 feeds and the common-file clarification as one assured batch inside M2b.1 (gate D catalogue change list); the S3 hooks designed in M2b.1
  and built in M2b.3; the S1 skill drafted and tested in M6.
- Exit: the S1 spec and the catalogue row reviewed by one fresh Opus and one Astra opinion on the same package, no blocker or major open; the plan's
  owner questions answered. Estimate (analysis, a planning figure): about 1.2M to 2.2M Opus tokens, 0.15M to 0.3M Sonnet tokens, 2 to 3 Astra calls.

### M2 Pilot: F5, F7, P5, A3 and the bridge (size L; the S3 flow moved to M2b, OD29)
Proves format, facts pipeline, tests and the KB bridge on representative skills. Pilot skills research their own price facts.
- M2.1 to M2.5 Pipeline (4.1) for F5, F7, P5 and A3. F5, F7 and A3 are drafted after M2b.0 (the record contract and the F5 and A3 deltas).
- M2.5a KB-side bridge code, each with KB tests and owner approval: the KB's pack check, the citation-host allow-list from the register, packet paths,
  the dangling-name check for retired packs (beyond the role files), tests that the integrity check covers the library folder (the existing
  agents path already does), the new `library sync` command.
- M2.6 Bridge end to end: a real architect-role dispatch that passes the KB's citation check.
- M2.7 Measure: re-check cost and accuracy on 20 volatile facts (Haiku against Sonnet), linter false positives, tokens per task.
- Exit: every pilot skill (F5, F7, P5, A3) beats its baseline, residency and cost verdicts present, each task under budget, bridge proven. Full coherence
  review; the format may change. The S3 flow is built and tested in M2b.

### M2b Architect method layer (size L; inserted by OD29, 2026-12-13, after M2 and before M3)
Design: `docs/plans/architect-method-proposal.md` (version 4, approved with the changes recorded in OD29) and `docs/plans/learning-loop-design.md` (the lessons register, the owner-run maintainer and learning from old projects; for owner approval at gate D of M2b.1). It adds the engagement router S0, the
engagement record and trace check, S3's shape row 1e (component cut and archetype), F4's drivers extension, S2's workload and analyst interface,
floors, the practice register, the central lessons register with the owner-run maintainer (the learning loop, including learning from old
projects) and an end-to-end method proof. S3, F4 and S2 are built here (moved from M2, M3 and M6).
- M2b.0 Record contract and the F5 and A3 deltas: appraisal template v1.3, the common-file contract, the workload field list, D-F5-02 and D-F5-03
  changes, the D-A3-02 and D-A3-03 key-input change, the floors skeleton (light gate D). Runs before F5, F7 and A3 are drafted.
- M2b.1 Design: dispatch spike first; process model and record schema; S0; S3 row 1e and the D-S3-01 rules; F4 and S2 changes; floors;
  practice register and lint L20; lessons register and maintainer design; the test-method answer line and the separate entry-path token measure; the
  engagement record placement and the KB bridge row; the search-tier owner; card format; catalogue and vocabulary changes (gate D); the M1a
  catalogue row, the D-S3-04 feeds to S1, the S3 step 12 hand-off hooks and the common-file clarification on the bid-stage estimate owner (M1a).
  Recorded for gate D by the owner (OD39, 2026-12-14), not built yet: (1) ready for build is judged per country: D-S3-04 D6 applies per
  country, and a residency finding set aside by an effective, signed D-F7-03 exception counts as met, with the exception listed (item 8);
  (2) extra proof runs approved: an independent expected-requirements list per case for the R17 trace check, a matched lite pair (one case
  at lite and at standard depth) for the at-most-a-third-of-the-cost figure, and the sensitivity pair (tight against generous budget). The
  matched lite and standard-depth pair is the one-third test, owner-approved (OD40, 2026-12-14); case b against case a stays a descriptive
  measure only. Known uses (OD40): the engagement that produced a lesson counts once as its first known use, later independent engagements
  with an outcome a person states add more, and the library applying its own advice never counts (proposal 3.8). The
  two pairs cost about 0.35M to 0.7M tokens (an estimate: six extra graded runs; the lists are extra and small), inside the 13M to 22M range
  unless the upper end is reached: with the net new 13.4M to 22.3M the total is about 13.75M to 23.0M (proposal sections 5 and 6) (item 13).
- M2b.2 Plan; M2b.3 Build (S0, S3, F4, S2, five cards, trace and floor checks, route validator, harness, learning loop v1, the S3 hooks for the M1a re-estimate and the shared source-intake reference reused from S2); M2b.4 Prove (eight cases,
  three arms, Opus tier and grading); M2b.5 Re-baseline (remaining cards, focused research for the deferred archetypes, M3 plan updated).
- Entry: M2b.0 starts on OD29 and runs inside M2's timeline, before F5, F7 and A3 are drafted, and closes on a light gate D. M2b.1 onwards: M2 closed (F5, F7, P5, A3, the bridge). C1, C2 and F6 may run in parallel (the standard entry rule is waived for them).
- Exit: the with-layer arm beats the no-library arm and the library-without-layer arm on the graded answer line by the test-method win margin (eight cases, three runs, Opus-tier consumers and grading); the deterministic trace, floor, per-country residency and token checks pass; the one-third figure is tested on the matched lite pair (the same case at lite costs at most a third of its tokens at standard depth; OD39 item 13, the pair owner-approved as the one-third test by OD40), and case b against case a is reported as a separate descriptive measure, not as that test; S0, S3, F4 and S2 released with evidence, learning loop v1 run once on
  the owner-reviewed sample, all four gates and the coherence review passed, M3 plan re-baselined, owner approval. Models: Opus drafts the S0 routing, the
  S3 decisions and the card rules; Sonnet builds references and tooling; Opus-tier consumers and Opus grading for the proof. Estimate (OD22):
  net new work about 13M to 22M tokens.

### M3 Foundations and context packs: F1 to F3, F6, C1, C2 and sector overlays (size L; F4 moved to M2b, OD29)
C1 and C2 items are labelled "not legal advice; confirm with the client's legal team" and use `official-issuer` sources.
Licensing source folder (OD23, 2026-12-11): ready for F2 and the licence-dependent decisions. It holds the Dynamics 365, Power Platform, Copilot Studio and Copilot Credits guides and the Dynamics 365 and Power Platform decks, all printed December 2026, a Finance and Operations security-role FAQ (March 2026; not used, ERP and finance applications are out of scope, OD29), a How to buy sheet, and the Microsoft 365 Enterprise guide (February 2024, no newer PDF found); the April 2026 guides are kept as superseded. Every licence fact states its edition date (standing rule SR2); a newer edition found at M3 is added and the old one kept. The Dynamics 365 licence option in D-F2-01 is added at M3 (OD22 item 7).
### M4 Power Platform: P1 to P4, P6 (size L)
### M5 Azure: A1, A2, A4 to A9 and all service cards (size L; extra exit check: each named service has a card and at least one rule that selects it)
### M6 Delivery and ALM: X1, S1, S4, S5, S6, final S3 flow (size L; S2 moved to M2b, OD29; the full notes-to-ADRs run is an exit criterion here)
Exit includes: the full notes-to-ADRs run (R17) passes the trace and floor checks; M4 and M5 re-run it on the steps then built and report the result (OD29). S1 is drafted and tested here with the M1a additions (work breakdown, re-baseline with a variance table, tender input handling); a tender-to-re-baselined-estimate run is an exit criterion beside R17.
Each of M3 to M6: research that milestone's facts then, build skills by the pipeline, retire the packs they replace, report tracker
status, gate verdicts, tokens against budget and risks.

### M7 Specialist agents and KB cutover (size M)
Role files of at most about 500 words (purpose, core and on-demand skills, handoffs, outputs): discovery analyst, solution architect,
integration architect, AI architect, security architect, ALM and release engineer, reviewer. Finish the KB map and retire the remaining
old packs. Before the cutover approval, and before every later pin, the pinned release passes release-mode lint (no expired fact; run with
`--today` set to the approval date), and
KB lint (K1) warns once the manifest's `earliest_recheck_by` has passed (OD39 item 11, 2026-12-14; requirement and test in `spec/kb-bridge.md`
K1 and section 8). The M7 and M8 order stays. Exit: a full KB dispatch per role passes the KB checks; token cost per role reported; owner
approves the cutover.

### M8 Release (size M)
Full fact sweep (everything past its re-check date re-verified), measured token report, usage guide, plugin packaging, final coherence
review, requirements matrix closed (R1 to R18 each mapped to evidence). Owner approves publication.

### M9 Maintain (ongoing)
Scheduled re-check script (parameterised, indexed in the shared Scripts folder), monthly what's-new review of Microsoft pages, a re-release rule
(any change to a volatile fact releases a patch version with Opus review of the diff). The owner runs the lessons-register maintainer
(OD29): it applies owner-reviewed lessons as change proposals through the loop's gates; its running cost is set at M9's plan gate.

### 4.1 Per-skill pipeline (stage IDs `<milestone>.<skill>.<stage>`)
1. **Spec** (from M1.4): Sonnet. 2. **Research** into the facts register: Sonnet with web access. 3. **Draft**: Sonnet; Opus for the
decision rules of P1, P5, A5, F7 and S3. 4. **Fact check** by a different agent: Haiku for excerpt-presence and link checks, Sonnet for
whether a source supports a claim. 5. **Scenario test** with and without the skill: the consuming tier runs the task (it may be Opus when the solution architect is the
consumer) and a different model grades it; the same facts extract goes to both conditions; the win margin is the M0.4 starting value until M2 fixes it. 6. **Opus batch review** (all skills of the batch). 7. **Release** to the tracker.

### 4.2 Cost control (assumption, replaced by measurement at M2)
About 300k Sonnet tokens per skill (research, draft, fact check, tests), 29 skills; about 150k Opus tokens per review, and about 50 reviews
(four gates plus a coherence review across 11 milestones, lighter for small ones; OD29 inserts M2b, whose review allocation is set at its P gate): order of 9M Sonnet and 7.5M Opus tokens (about 50 reviews at about 150k), plus scenario
tests on the consuming tier. Not yet counted: context packs C1 and C2 count as about two extra skill-equivalents, the S3 second pass
as about one, scenario tests on the Opus tier are unbudgeted until M2, and M9 has no review allocation yet (set at its P gate). Grading (Sonnet grades Sonnet-tier scenarios with a 25% Opus sample; Opus grades Opus-tier scenarios such as TT-03, TT-05 and TT-08 in full: about 3.9M Sonnet and 1.3M Opus) and the S3 test runs (about 1.2M Sonnet) are costed in `spec/budget.md`. **Projected totals: about 14.7M Sonnet (13.5M without S3 test runs), 9.8M Opus and 1.1M Haiku**, well above the order of magnitude above; the owner acknowledges this or cuts scope. They are driven by 300k Sonnet per skill, 150k Opus per review and 6.5k per grade, all assumptions re-measured in M2. The 8k
single-country and 11.5k two-country targets depend on measured scenarios, because the structural caps alone allow about 15k. Budget is split by tier and by milestone; S3 runs **one sub-agent per step**, which loads the common file once and only the decision sections in its row; its run ceiling is 114,160 tokens (estimate, re-measured at the first checkpoint; arithmetic in `spec/budget.md`). Reviews batch skills and read diffs, lint and scores, not whole bodies. Haiku does mechanical checks. Budgets are estimates, not limits (OD22): there is no stop line, no spend notice
and no ask-before-spending rule. The ledger and `tracker.yml` `token_actual` are updated after every agent batch and reported to the
owner, and the 8,000-token step cap, the run ceiling and the S3 load checks are warnings that are measured and reported, with no skill trimmed
to fit. The owner's global stop-loss and production-approval rules are not changed by this. Every milestone report states actual against budget.

### 4.3 Risks carried by this plan
KB lint and integrity coupling (a slip in M0a or the bridge halts every KB agent run: worktree, tests, owner approval); residency fact
volume on a 60-day cycle (counted in M1); legal exposure from C1 and C2 (labelling, official sources, owner or legal confirmation);
source and rendered copies drifting apart (linter); S3 becoming the most expensive task (per-step budget). Two risks are measured in M2, not settled in M0: a full S3 run may exceed its 114,160-token ceiling (the 420 tokens per decision section is an assumption), and two-country tasks may exceed their 11.5k median, in which case each context pack is loaded as a residency-core extract (decided on M2 measurements).

## 5. Reporting and tracking
`tracker.yml` is the source of truth (skill by stage, status, evidence link). After every gate I report: milestone, what closed,
gate verdicts and findings, tokens against budget, open owner decisions, and what comes next. Nothing is marked done without
its evidence.

## 6. Assumptions and open points
Assumptions (to be verified, none treated as fact): the research notes are unverified until the M1 and per-milestone fact checks;
the effort and token figures are estimates; "the old CAF Adopt and Organize material now lives elsewhere" is an inference, not a
finding; residency behaviour of every AI and Power Platform feature is unknown until M1.

Owner decisions (all received 2026-12-06):
1. S1 Pre-sales and proposal: in.
2. Business skills: business analysis enough for an architect, inside S2 (scope as written in S2).
3. UAE and KSA scope: all sectors. Who confirms regulatory items: assumed to be the owner or the client's legal team, since items are
   labelled "not legal advice; confirm" (assumption, not stated by the owner).
4. Order: M0a is not first; build it right (see M0a). M0 Design starts first.
5. Scenario tasks: anonymised real tasks may be used (client names and identifying details removed before use).
6. Repository: FluxArchitectMachine, public, on the owner's GitHub (owner decision 2026-12-08). Concrete KB details stay local and untracked.

Later owner decisions (OD7 grading cost, OD8 scrub rule, OD9 reduced trial, OD10 re-baseline of M2 to M6, OD28 and OD29 the architect method layer) are recorded with their dates in `tracker.yml` (`owner_decisions`).
