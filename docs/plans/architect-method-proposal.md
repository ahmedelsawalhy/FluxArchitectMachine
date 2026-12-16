# Architect method layer: proposal for owner decision (version 4)

Status note (2026-12-14): the owner approved version 4 with the changes recorded in OD29 (2026-12-13); that is the approved baseline, and
ROADMAP.md M2b follows it. Later owner decisions are cited where they apply (OD30, OD39) and govern over this text. Section 8 keeps the
original recommendations as history; choices not yet answered there, and the points marked open for gate D, are decided at gate D of M2b.1.
The original status line follows. Status: proposal, not approved. Nothing in ROADMAP.md, the catalogue or the specs has been changed by it. Reviewed by an independent
Opus twice (design gate: round 1 rework with one blocker; round 2 approve with changes, no blocker, 11 major). Versions 3 and 4 apply both
and add the owner's learning requirement (section 3.8) and the third review's changes. Written 2026-12-12 after the owner's note that the library must capture how an
architect works, not only what the technology can do. The owner could not list recurring designs, so the library researches them
(section 3.3) and learns from projects (section 3.8).

Evidence kept local, not tracked: a gap analysis of this repository; a standards review (TOGAF, ISO/IEC/IEEE 42010 and 29148, SEI ADD 3.0
and ATAM, BABOK, Success by Design, the Azure and Power Platform Well-Architected Frameworks, Azure Architecture Center, arc42, C4, MADR,
Anthropic's guidance on agent skills, studies of language models doing architecture); a Microsoft solution-archetype review; a review of
how agent skill libraries and organisations learn from experience. Primary texts for TOGAF, the ISO standards, BABOK and INCOSE were
behind logins or returned errors; claims about them rest on secondary sources and are labelled so.

## 1. The question and the answer

Does the roadmap capture the architecture process, make technology choices from requirements efficiently, and let an agent navigate the
library without reading it all? **Partly. Five of six areas are partial and end-to-end proof is absent; within requirement-to-technology,
solution archetypes are absent.**

| # | Missing | Consequence today |
|---|---|---|
| G1 | Requirement identity and traceability; no notion of architecturally significant requirements (ASRs) | A decision cannot say which requirement it serves; nothing proves every driver was designed for |
| G2 | Solution archetypes (absent) | The portal, payments and integration examples exist nowhere; each task rebuilds them from rules |
| G3 | An owner for cutting the solution into components | P1's first decision runs per component but nothing produces the components |
| G4 | A workload model and sizing | Tier and licence rules need peak figures no step derives |
| G5 | A process model around S3 and proportionality | The same steps and full depth for a 400-user approvals app and a two-country citizen platform |
| G6 | An entry router between phases, and an end-to-end test (absent) | An agent picks from 31 catalogue lines; every scenario tests one to three decisions from fixtures |
| G7 | **Learning** (new, from the owner): reviewed project outputs cannot improve the library | Every lesson from a project is lost unless someone edits a skill by hand |

Smaller gaps, each with an owner here: the override record (template v1.3, 3.6); unreachable-target and post-readiness loops (D-S3-02,
3.2); payments (floor and C1, C2 items, 3.4 and 3.6); the data inventory (S2 record, 3.4); F4 targets running before residency (stay at
step 1a and are re-taken after 1b, 3.4); nothing triggers S5 from S3 (S0's route, 3.2); "large corpus" as an untested signal (an S2 input,
M2b.1); who runs the F4 review (open, M2b.1).

## 2. The process, and where each part runs

Every framework reviewed runs the same spine: frame, elicit, specify, pick out the few requirements that shape the architecture and
quantify them, evaluate options, decide and record, review, govern, hand over. They differ in weight and in who owns each artefact, not in
order, but they iterate (ADD cycles over drivers; requirements and architecture co-evolve). Microsoft's Well-Architected architect-role
pages are the closest match to the owner's description: Listen, Probe, Clarify, Evaluate, Recommend; treat analyst documents as requests,
not requirements; avoid over-engineering; keep an append-only decision log; name who signed off. Success by Design has five phases
(Discover, Initiate, Implement, Prepare, Operate); its worked example has the architect recommend and the steering committee decide.

The rows below are **phases of work**, views over existing skills, not new dispatch units. "Runs in" says where the work happens.

| Phase of work | Purpose | Runs in | Gate |
|---|---|---|---|
| 0 Frame | Who decides; what is in scope | S0 intake check on names; D-F1-01, D-F1-03, D-F3-01 stay in S3 rows 1a and 1c | Sponsor, decision-maker and design authority named; countries and data classes stated or open questions |
| 1 Elicit | Capture what was said, without solving | S2 | Notes confirmed back to the customer |
| 2 Specify | Requests become requirements | S2 (D-S2-01) | Mechanical quality checks pass; a person confirms correct, feasible, necessary; baseline agreed in writing by the customer's product owner |
| 3 Drivers | Which requirements shape the architecture, with numbers | S3 row 1a: F4 (D-F4-01 extended, new D-F4-05), S2 workload record | Every ASR measurable, prioritised, owned; targets agreed by the business owner; unknowns are assumptions with a named confirmer |
| 4 Shape | Components and starting pattern | S3 new row 1e | Every Must requirement served by a component |
| 5 Decide | One decision per open choice | S3 rows 2 onward: P, A, X1, F skills | Residency, floors, budget gates |
| 6 Describe | Make the design implementable | S3 (D-S3-03) | Complete for the decisions taken |
| 7 Agree | Customer decides; overrides recorded | S3 step 12 and 13: F5 (D-F5-02, D-F5-03) | ADRs accepted under D-F5-03; every risk, assumption, waiver and override accepted in writing by a named customer person (common file section 8) |
| 8 Review | Find risks before build | S3 step 13: F4 (D-F4-04), D-S3-04 | Per-country readiness verdict; high-risk unverified assumptions covered by a proof of concept or a written acceptance |
| 9 to 11 Build, release, operate | Govern change, cut over, hand over | S4, S5, S6; change route in D-S3-02 | Go-live readiness passed |
| 12 Close and learn (new) | Capture what the owner agreed should change in the library | S0 close, then the library loop (3.8) | Lesson log reviewed with the owner |

Phases 2 to 5 iterate; the re-entry causes are in 3.2.

## 3. Design

The principle: **one owner per decision** (catalogue invariant). The layer adds one thin skill, a few decisions inside existing skills, and
contracts in the common file and the appraisal template. It adds no second conductor, no second owner of quality targets, and no decision
that can be decided away.

### 3.1 The engagement record (a contract, not a skill)

State kept outside the model's head. The evidence is not that structured state cures model failures (one study found it matched chat on
design quality and helped users find missing requirements); it is that explicit, checkable constraints and worked examples catch what models
miss. The record is a set of typed files. **Each file is the artefact of exactly one owning decision; other copies are written from it**:
requirements, workload and data inventory (D-S2-01), quality scenarios `QAS-nn` (D-F4-01), the ASR set and the `asr` flag (D-F4-05),
components (D-S3-05), archetype (D-S3-06), decision records with `satisfies` (each decision), risk, assumption and acceptance log (D-F5-02),
open questions, the engagement ledger, and the lesson log (3.8).

- **Data handling.** The record inherits S2's rule (when handling rules for the source are unknown, nothing is processed outside the client's
  own environment) and is classified under D-F6-01 like any client data. It holds acceptors' names and nothing else personal. It lives in
  the customer's or the KB's engagement area, never in the library snapshot, KB instruction folders or this repository; its link to KB
  engagement context packs is a bridge design item (a new K row, owner approval under `spec/kb-bridge.md`). The same K row covers how
  owner-confirmed lessons are exported from KB engagement records to the library's maintainer; library work never edits the KB.
- **Slices.** The schema defines slices (by component, `asr`, requirement type, country); a step receives at most ten records, so a large
  register is sliced, not passed whole.
- **Unattended runs** (KB daily runs cannot ask) write open questions and stop at intake; they never infer countries or data classes and never create lesson-log entries (they record an open question for the next owner review).
- **Trace check**, a plugin script that reads only the record. It fails when an ASR or Must requirement has no component and decision, when a
  decision cites nothing (not-applicable records are exempt; platform-hygiene decisions may cite `satisfies: [derived: D-xx]` or a floor), or
  when a scenario has no acceptance hook (D-S4-02). Graders sample citation validity so a token citation cannot pass.

### 3.2 Conductor: S0 is a thin router; depth and loops stay in S3

**S0, Run an architecture engagement**, owns one decision, **D-S0-01 the engagement route**: engagement type (new build, extend, migrate,
rescue) and which of **S1 to S6 run, in what order**. Its unit of dispatch and of the engagement ledger is the **phase (S1 to S6)**, not the
rows of section 2. It holds no domain rules; its route table is a reference; it is the entry for engagements only (a single-decision task
still routes from the catalogue line). Its intake record has fixed fields: sponsor, decision-maker, design authority, countries, data classes,
audience, sector, engagement type, source documents and their handling rules.

**Dispatch.** S0 to a phase to S3's step agents is three levels. The M2 plan records that its read-only runner cannot spawn agents, and the
claim that sub-agents cannot spawn sub-agents is not verified here. M2b.1 starts with a **spike** on the consuming harnesses (Claude Code and
the KB dispatcher). Fallback if nesting fails: S0 runs in the main thread and S3's orchestrator runs inside S0's context (S3's body and step
table as a reference), dispatching step agents itself. L12 (two other skills per skill) is met either way because route tables are references.

Within design, S3 owns and gains:

- **Profile and route plan (D-S3-01).** D-S3-01 gains rules, not only option sets. At step 1a it decides the profile from the S2 record's
  labelled values (audience, data the client labels sensitive, payments, AI for external users, countries, sector). **Any exclusion trigger
  that is unknown excludes lite.** Lite is excluded when any holds: external or anonymous audience; personal or classified data above the
  client's internal class; payments; AI acting for external users; two countries; a regulated-sector overlay. D-S3-01 is re-taken under its
  existing option (e) after 1b (the D-F6-01 class) and after 1e (archetype and cards), and the route plan is **versioned** at each re-take. The
  proof-of-concept list belongs to the re-take after the ASR decision.
- **Standard depth** (undefined in S3 today, its open question 2) is an M2b.1 deliverable: it drops from full the options table where two
  options survive but differ only on effort or time, and keeps one-line rejected reasons. **Lite = standard depth for must-have decisions and
  outline for later or non-must-have scope (S3 as today), no step sub-agents.** D-S3-01 D1 (steps 1a to 1d, 2, 9, 12, 13 always run), D5 (no
  outline for must-have scope) and D-S3-04 D4 (the F4 review verdict) are unchanged. The F4 review runs at standard depth with every pillar in
  the D-F4-03 set covered, so D-F4-04 can return V2. Hard-to-reverse decisions (D-F7-02, D-F7-05, D-P6-05, D-P1-01, D-P1-04, D-A2-01) are
  never outline in a design run; in S1's outline route they are labelled drafts that discovery re-takes.
- **Paper test before M2b.3**: case (b) is routed through lite and compared with today's not-applicable result (not with full depth
  everywhere). The target is lite at most one third of the tokens of the same case at standard depth, tested in the proof on the matched
  lite pair (section 5; OD39 item 13, and the matched pair approved by the owner as the one-third test, OD40, 2026-12-14; this version
  first stated it against full depth).
- **Loop-backs (D-S3-02)** gain causes: unreachable quality target, archetype rejected, fit-gap changes the cut, requirement change after
  readiness, fact change. Each marks downstream records stale. The archetype-rejected cause is exempt from D5's escalation after two
  loop-backs (re-run 1e with the next candidate; after two candidates, proceed with no archetype).
- **Changes to s3-flow and test-method**: row 1e; floor-bound decisions never not-applicable (3.4); single-context runs for lite; an
  entry-path load measure (section 5).

### 3.3 Shape: component cut and archetypes (S3 row 1e)

A new S3 row **1e**, after 1d and before step 2, so residency, team skills and guardrails are known first. Two new S3 decisions: **D-S3-05
the component cut** (the grain P1 needs; each component carries `internet_facing`, `card_data_scope`, the stores it holds) and **D-S3-06 the
archetype and capability modules**. The archetype choice is added to D-F5-03 D2 as an ADR trigger (M2b.0).

**Research done.** No published frequency of solution types exists, so the library cannot rank archetypes by how common they are and says so.
Microsoft publishes 44 Power Platform reference architectures and 14 solution ideas; agents, document processing, integration and external
portals make up most of them. Priority below uses three stated tests: publication density, harm from a wrong choice, and how many other cards
depend on it. No numeric threshold was found in the pages read for Power Automate against Logic Apps, Dataverse against Azure SQL or Cosmos DB,
when an API gateway is needed, or AI Builder against Document Intelligence; any number for these would be library-set and held only as a
practice item (3.8), never as a verified fact and never in a card. It does publish exact, dated figures for Power Automate limits (the per-flow request limits move to per-user in a
phased rollout from April 2027), Dataverse service protection, Service Bus tiers, APIM tiers, Functions plans, Copilot Studio quotas and Power
Pages payments; these go in the facts register with dates.

Cards are fixed-shape references (S3 references, loaded only for a matched engagement) in three tiers, plus a facts layer:

1. **Solution archetypes** (first set, evidence in hand): external self-service portal with back-office processing (B2B and regulatory
   variants); internal workflow and approvals (the usual landing for legacy modernisation); integration hub with reliable messaging (ERP
   integration included); agent over enterprise knowledge (Copilot Studio, Foundry, Microsoft 365 Copilot extension); document intake and
   processing; ERP alongside Power Platform (Finance and Operations; in scope only if the owner says so). **Deferred to a focused research
   pass** (product guidance not yet researched): case management on Dynamics 365 Customer Service, CRM and sales, field service, contact
   centre, analytics landing, business app over an existing system of record.
2. **Capability modules**, attached to drivers: payments, document upload and malware scanning, notifications, external identity sign-in,
   eventing and outbox, private networking, national-identity sign-in and electronic signature and trust services (regional); SMS sender-ID registration sits inside the notifications module.
3. **Engagement types** (classifier, not a card): new, extend, migrate (Customer Engagement on premises to online), rescue, legacy modernisation.
4. **Switch facts**, not cards: the volatile limits that decide Power Automate against Logic Apps, Functions or Service Bus; Service Bus
   Standard against Premium; APIM tier; compute; Dataverse data store; Power Pages capacity and licensing; Copilot Studio against Foundry; app
   type. They live in the facts register and are rendered into the owning decision's rule (D-A3-02 D7 and S4, D-A3-03 D5, D-A3-04 and the
   like). A card lists scale-sensitive decisions, the workload fields each reads and the fact IDs involved, **never a band or switch value**.

**First five cards to build (M2b.3)**, chosen because the proof cases need them: external portal, internal workflow, integration hub, agent
over knowledge, payments module. A UAE and KSA research pass was done on official sources where they could be read. Items already in the facts register are checked against it; new
items are candidates for the facts pipeline and for C1 and C2, not yet facts, and every legal reading is labelled "not legal advice, confirm". No
government publishes which solution types are most common; commonality rests on mandatory shared services and reform programmes. What shapes the
cards: (1) the regional modules every public-service portal touches are national identity sign-in (UAE PASS in the UAE; Nafath in Saudi Arabia,
from secondary sources with no developer documentation found; Absher, integration route unknown), government payment rails and payment-services
regulation (UAE central bank rules; SADAD and SAMA rules), electronic signature and trust services, SMS sender-ID registration with the operators,
Arabic and right-to-left design, and named accessibility standards; (2) integration goes over national government service buses, not point to point,
so the integration-hub card names them; a standalone portal may not be allowed where a unified front door or platform approval applies (portal
card); Dubai clients may rely on a certificate (DESC) whose published scope does not state Power Platform or Copilot; the UAE federal data law
reportedly excludes government data while the Saudi personal data law applies to public entities (secondary sources); (3) **residency is the
sharpest regional constraint.** Power Platform and Dynamics 365 list no Saudi geography (verified in the register). The Azure regions list shows
Saudi Arabia East; whether it is marked preview is read differently by two checks (a verified register record and this research), so it goes to the
facts pipeline for a re-check. The UAE has UAE North, a restricted UAE Central, its own Dynamics 365 and Power Platform geography and Microsoft 365
in-country commitments. Whether Saudi government data must stay in the Kingdom rests on secondary summaries of the communications regulator's
cloud rules and on a national data office rule not yet read, and may depend on the data's classification; the two current national cybersecurity
control sets removed the old "host inside the Kingdom" subcontrols; a draft amendment to the personal data law would require in-Kingdom storage for
all controllers (consultation closed 5 November 2026, not adopted). That is a legal interpretation for the client's legal function; (4) for Power
Platform environments in the UAE, generative AI features use Azure OpenAI hosted in the United States once the "move data across regions" consent is
given, data moved cannot be moved back, and Copilot Studio models may process outside the region even when restricted; on Azure, GPT-family chat
models run inside UAE North only under Regional Provisioned Managed deployments (page of 19 October 2026), Global deployments may process anywhere,
and no Middle East data zone exists; (5) a federal AI and Data Authority was approved on 14 June 2026 according to secondary sources, so who now
owns UAE PASS and the federal data law is unverified; (6) Saudi contact-centre services need a registration and a data-location declaration with the
communications regulator. Several official Saudi pages could not be read (access refused), so items resting on them are secondary.

Rules: one archetype per component plus modules; where two cards propose different defaults for a shared building block, neither wins and the
owning decision decides. A card holds: signals that apply and signals that do not (checked first); a **shortlist** of two candidates plus
"none"; the building blocks it pre-wires, each pointing at its owning decision; floors it interacts with; residency questions; effort and
cost drivers by name, never figures; pitfalls; a Microsoft source per building block (a Microsoft solution idea is cited where one exists); one
synthetic worked example. No Microsoft reference architecture was found that combines portal, payments, upload scanning, case management and
an agent; where a card composes parts, it says the composition is the library's own.

**Containment of a wrong archetype.** Decisions run their rules on requirements and records, never on a card's default; each record notes the
card's default and whether it agreed. A rejected archetype loops back (3.2). A decoy case is in the proof. Harm cases tested: platform
anchoring (Power Pages against Azure custom, Copilot Studio against Foundry), a default with no in-country option, a payment path at volume, an
external audience treated as internal, a data platform where a report would do, and a priced pre-sales outline on the wrong card. Every card and
example passes the test-method anonymisation check (scrub list, a separate agent's re-identification read, owner approval) and states patterns,
never client facts.

### 3.4 Drivers, workload, floors, proportionality

- **ASRs and quality scenarios in F4.** D-F4-01's target form extends to the six-part scenario with requirement links. A new decision,
  **D-F4-05 ASR confirmation**, makes the architect confirm which requirements are architecturally significant (analyst documents are inputs).
  **D-F4-01, D-F4-02 and D-F5-01 stay at step 1a** (D-F7-02 reads D-F4-01, D-F4-02 reads D-F4-01, D-F5-01 reads D-F4-02, and the step order rule
  is lint-enforced). Residency fields stay open at 1a; D-F4-01 D1 fires on the re-take after 1b under D-S3-01 option (e) (provisional) and at
  step 13. This answers F4's open question 1 and moves nothing. D-F4-05 sits in row 1a after D-F4-01.
- **Workload model and data inventory in the S2 record.** Every figure is **stated, derived or unknown**. A derived figure shows its method and
  every ratio, is a labelled assumption with a named confirmer, and goes to D-F5-02, where accepting it needs written acceptance (OD23 a). Derived
  figures may drive tier and licence options as labelled assumptions; they never become D-F4-01 targets (D3 and D9 unchanged: no invented
  performance or scale figure). D-S3-04 lists each unaccepted derived figure as a readiness condition. Existing stops stay. S2's input rule "no
  default volumes" becomes "derived figures with stated ratios, labelled; no default volumes". The S2 record also carries the **data inventory**
  (data sets, store, personal-data flag, owner, volume, client sensitivity label) as an output of D-S2-01, which D-F6-01 reads; this answers OD21 (5)
  for that gap.
- **Sizing is a computation inside the deciding decision, never a separate decision**: licence and capacity including Power Pages capacity
  (D-F2-01, D-F2-02; P3 reads them), compute and store tiers (D-A7-03), messaging tier (D-A3-03); model throughput extends D-A5-02 or adds one named
  A5 decision; the search service tier is owned by D-A7-03 or D-P2-08, decided at M2b.1.
- **Floors** sit in the common file beside residency and apply to every decision as a disqualify rule. A floor depends on data class and
  audience, never on archetype, and is a **query over named fields**, so the record schema (M2b.1) adds them:

  | Floor | Fields the schema adds |
  |---|---|
  | Every user population has an identity record with a stated authentication strength (D-A2-02) | `auth_strength` from a fixed value list, per population |
  | Every data store names encryption at rest and key management (D-A8-02) | a store list (from D-P1-04, D-P2-07, D-A7-02) with a per-store entry in the D-A8-02 record |
  | Every component holding classified data has audit logging judged (D-A8-03, D-A9-01) | per-component `audit` citing the record; "judged" means `logged` is in `facets_in_scope` or an out-of-scope reason is given |
  | Every data store has a backup and recovery record (D-A9-03), Dataverse included | per-store entry |
  | Every internet-facing endpoint has an edge record, portals a Power Pages exposure record (D-A1-04, D-P3-03) | `internet_facing` on components |
  | A public audience has an accessibility standard named or an open question (D-F4-01 D6) | `audience` on the requirement register |
  | No card data stored, processed or logged outside a payment provider's hosted page or tokenisation | `payments` flag and `card_data_scope` per component |

  **A floor-bound decision is never not-applicable while its floor's condition holds** (an addition to D-S3-01 D1 and to the "steps that do not
  apply" list in s3-flow; today that list drops the A1, A7 and A9 decisions when there are no Azure components). The trace tool runs a floor
  check. Waiving a floor uses the existing written-waiver route, never a profile.
- **Proportionality** is the profile (3.2) plus a rule against unrequested capability: every component cites a requirement or a floor, or the
  trace check flags it as unrequested.

### 3.5 Analyst interface and pre-sales

- **User to system requirements.** M2b.1 specifies: requirement types mapped to the standard types (BABOK: business, stakeholder, solution,
  transition; ISO: stakeholder and system requirements) with library labels; a derivation rule (each system requirement cites the requirement
  it serves, `derived_from`); a review mode when an analyst exists (S2 reviews and probes; every analyst statement enters as stated, with its
  source, not confirmed); a solution-bias check (a product named with no constraint source becomes a question). "Notes mode" is dropped: D-S2-01
  already turns notes into requirements.
- **Pre-sales (S1).** An outline route for tenders: quick S2, shape at outline depth (component cut, archetype shortlist, residency position per
  country, "not confirmed"), feeding D-S1-02 and D-S1-03. Cards carry effort drivers by name; historical actuals are owner input; the outline is
  retaken in discovery, as D-S1-03 provides.

### 3.6 The customer's word, proof of concept, estate, change, payments

- **Override record** (appraisal template v1.3, additive optional fields): option recommended, option chosen, named customer acceptor and role,
  evidence, residual risk, compensating controls, expiry or review date. The agent is never the acceptor. An override of a legal or regulatory
  constraint is flagged for confirmation by the client's legal function (not legal advice); the written-waiver rule (OD19 3, OD22 9) is unchanged;
  the architect may accept an ADR, and only risks, assumptions, waivers and overrides need a named customer person (OD23 b).
- **Proof of concept** is a "mitigate" option in D-F5-02 (scope, success measure, owner, date, records it re-opens) and a "PoC pending" condition
  in D-S3-04. The route plan lists PoCs for ASRs whose feasibility rests on an unverified fact (for example the KSA facets, none verified today).
- **Existing estate and change.** Extend, migrate and rescue engagements require a current-state record (systems, interfaces, licences, existing
  ADRs); existing ADRs load as candidates for supersession (D-F5-03). A **dispensation** is an override subtype with an expiry, **granted in
  writing by a named person at the customer who holds design-authority rights in the D-F3-01 record; a design authority that includes the vendor
  or partner grants nothing on the customer's behalf** (common file section 8). After readiness, a change request finds its impact through
  `depends_on` and `satisfies`, supersedes ADRs and retakes readiness (D-S3-02).
- **Payments.** The card-data floor (3.4); C1 and C2 items on payment-services rules from official issuers, labelled "not legal advice, confirm",
  scheduled with C1 and C2; the payments module card points to both.

### 3.7 Navigation and tokens

Path: catalogue line (always) to S0 and the common file to the phase and its sliced inputs; cards, tables and facts load only when the route plan
names them. Anthropic's guidance and the studies reviewed favour small focused skills loaded on demand with checking scripts; this follows them.
Nothing is trimmed (OD15, OD22). Arithmetic for an engagement entry: common file 1,331 words today (about 2,000 tokens at the budget's 1.5 per word,
about 3,100 at the measured 2.36), growing with the floors section and the record contract (assume 400 to 800 words); S0 body (assume 800 to 1,200
words); the 32-line catalogue (29 skills, 2 packs and S0; about 2,000 to 3,200 tokens). That gives roughly 5,700 to 10,900 tokens before phase work. Under the dispatch fallback (3.2), S3's body and step table also load into S0's
context, so the entry measure covers both paths and the figure is re-checked in M2b.1 after the spike.
`spec/test-method.md` section 6 fails a typical task above 8,800 load tokens and a two-country task above 12,650, so M2b.1 proposes, at a gate, a
**separate measure for the engagement entry path** and keeps the 8,800 figure for the single-decision path; the choice is the owner's (decision 5).
A per-step handoff figure (advisory) is added to the test method and the budget.

### 3.8 Learning: the library adapts from reviewed projects (new, from the owner)

The owner's requirement: while the skills work in a project's context and produce output, the owner reviews and discusses it, they agree, and the
library creates, updates, refines or revises skills, processes, stages, steps and cards as if it were learning and adapting. **Design principle
(supported by the evidence): agents draft, a tested process and the owner decide.** In a controlled benchmark (SkillsBench) curated skills raised
the average pass rate from 33.9% to 50.5%, while skills the agents wrote for themselves scored 8 to 11.5 points below no skill at all, and compact
skills beat comprehensive ones. Other documented risks: stored mistakes get copied; repeatedly rewriting a context wears away detail; memory can be
poisoned through stored lessons; lessons get identified and never learned. So the loop is gated, tested and owner-approved, and it never writes
engagement text into the public repository.

**Refined by the owner on 2026-12-13 (OD29).** Agents write what they would have done, their findings and their lessons into one **central
lessons register** (a private store, append-only, with the source, context, materials and the information the maintainer needs to apply each entry);
the **owner runs the maintainer** to apply them; and the maintainer, or another agent, can also learn from **old projects**, list what it found and ask
for the owner's feedback. The detailed design is `docs/plans/learning-loop-design.md`; where it differs from the table below (for example the owner
starting the maintainer, and the register being the single funnel for every source), 3.8 governs until the owner approves the design document at gate D of M2b.1, recorded as an owner decision.

**Two sides.** The **engagement side** (part of the architect's work, in the private engagement record) captures lessons. The **library side** is a
**maintainer workflow** in the library's own tooling and M9, not an architect skill, so it never enters the architect's token path.

| Step | Where | Who | Artefact | Exit |
|---|---|---|---|---|
| 1 Capture | Engagement record | Architect agent drafts; owner confirms in the review session | **Lesson log entry**: trigger (owner correction, resolved disagreement, gate finding, test failure), what the library said, what was agreed, whose view (owner, customer or both), the skill, decision or card involved, an evidence pointer. At the end of each review session the agent shows the list of the owner's comments with a classification (accepted; corrected in this output only; corrected in the library); the owner confirms the list in the same session | Owner confirmed; status `observation`; phase 12 compares the confirmed list with the log |
| 2 Triage | Library side | Maintainer agent, reading only owner-confirmed lessons exported under the KB bridge K row | Class: engagement fact (stays in the engagement record; **the maintainer writes nothing to the KB**); candidate fact (to the facts pipeline for first-party verification); legal or regulatory reading (to the facts pipeline and C1 or C2, labelled not legal advice; never a lesson); customer override, waiver or dispensation (an engagement fact, unless the owner states the library's rule was wrong); general lesson; duplicate (linked to the earlier lesson as corroboration; it adds a known use only when it comes from a later independent engagement with an outcome a person states, under the known-use rule in the ladder below; a duplicate from the producing engagement never adds one). The producing engagement is recorded as the lesson's first known use (OD40) | Owner may reject; else `candidate` |
| 3 Generalise | Boundary | Maintainer agent | Generalised statement, then the test-method anonymisation check: the engagement's names go on the local scrub list, the scrub check runs, a separate agent reads only the generalised text and tries to name the client, and the owner approves the text | Passes all three; **nothing is committed before this passes** |
| 4 Propose | Local branch `claude/…` in the library | Maintainer agent | **Change proposal record (CPR)**, written only from the generalised statement and pointing to the private lesson by an opaque local reference: the one owning skill or decision, change class, diff, rationale, evidence level, known uses (with the number marked not independent beside the count, OD43 item 6), conflicts found, new scenario, expected effect, rollback. The scrub check runs before every commit. **A loop branch is pushed only with the owner's approval; review can be local** | One owner; no conflict with the facts register |
| 5 Verify | Test harness | The test-method runner on the consuming tier, a different grader, never Haiku, scores only returned to the maintainer; a fresh Opus reviews | New scenario flips to pass; previous version and no-skill baseline; the **held-out set** (untracked under the evidence folder, outside the maintainer's worktree, written by a non-drafting agent and approved by the owner); token and size delta; leak scan; Opus gate verdict. Tolerance: the test-method win margin for the new scenario, zero per-scenario regressions for high-risk changes. CPRs are verified in batches per release so one suite run serves several | Beats baseline; no regression beyond tolerance |
| 6 Approve | Owner | Owner only | Approval of the merge; a push for a public pull request needs it too | Agent never approves its own change |
| 7 Release | Library | Owner approves the merge and the tag | Version bump, changelog linking the CPR | Merged and tagged |
| 8 Monitor | Later engagements | Architect agent records; maintainer reviews | The **engagement ledger records the library release tag and the practice IDs applied, per phase** (a record of application, never a known use: the library applying its own advice never counts); outcome notes against the lesson, where a later independent engagement with an outcome a person states adds a known use; revalidation queue | Reaches `established` only through known uses that meet the ladder's known-use rule (the producing engagement's first known use plus later independent ones; OD40); or is downvoted, superseded or retired |

**Releases and engagements already run.** An engagement in flight stays on its release tag unless the owner re-pins it; a re-pin runs D-S3-02's
fact-change cause and marks affected records stale. When a high-risk change supersedes a rule, the CPR lists past engagements that applied the old
rule (from private records) and the owner decides whether to tell those customers. Finished engagements are never edited.

**What can be learned**, by change class. **Low risk (agent may propose; owner still approves the merge):** a new elicitation question, a pitfall
or warning, a worked example, a wording fix, a trigger-description tweak with a trigger test. **Medium:** a new step, a reordered step, a new card or
variant, a split skill. **High:** a changed rule, default or recommendation; an added or removed option; a changed threshold; anything about
residency, security, compliance or licensing; anything touching the facts register; moving decision ownership; retiring a skill. High-risk changes
need the evidence in the ladder or a first-party source, an explicit owner risk acknowledgement in the CPR, and the full suite. A change that moves
decision ownership or touches the catalogue, s3-flow, the common file, the test method, the lint rules or the skill format passes **light gate D**
(with its catalogue ripple) and the owner's approval is recorded as an owner decision in the tracker. **Changes to the loop itself, the gates, the
held-out set or the tolerances are owner decisions and never part of a CPR.**

**Practice-derived content has its own register.** Facts stay facts: a lesson never edits a verified fact and never creates one; it opens research
through the facts pipeline. Everything else a lesson adds that states a library-set design threshold, default or calibration (for example when a
payment path moves from a flow to a queue with a function) is a **practice item**. The skill format forbids a skill to state a limit or threshold in
its own words, so practice items live in a **separate practice register** (`practice/<area>.yml`: id, statement, owning
decision, level, known uses (with the number marked not independent beside the count, OD43 item 6), `revalidate_by`,
supersedes or superseded by, `rests_on` verified fact IDs only), never in the facts register. A skill cites one with a practice
marker (`{{P:<id>}}`) inside the owning decision's rule, **never in a card**; the render prints the label
("practice-derived, level 2, two uses (one not independent), revalidate by …"; the bracket appears only when a use is so
marked). The changes this needs, all through gate D and costed in decision 8: one sentence in `spec/skill-format.md` section 4 (a
library-set design threshold may appear only through a practice marker, and a product status, limit, price, date or residency behaviour never);
a sidecar field `practice_ids` (schema change); a new lint rule (L20) that each marker resolves, that level, count and date are present, that the
level meets the minimum for the change class, and that an expired `revalidate_by` warns daily and errors at release (as L07 does for facts); the
render label; and loop diffs that touch source files only, with the built output regenerated (L10). Practice items keep the
12-month `revalidate_by` (the starting threshold of decision 8) and L20 checks it; lessons have no such date and are
reviewed on change (OD41 item 4). Both are intended and they are different kinds of record: a lesson is the engagement-side
record of what was learned, a practice item is published library content a skill relies on (owner decision OD42 item 8).

**Ladder.** Levels: 0 observation (private only); 1 candidate (generalised, one known use, owner-agreed; may ship low-risk changes); 2
**established** (two known uses, or one plus a first-party source, with a measured gain; medium-risk changes); 3 standard (three known uses, or a
first-party source, plus the owner's decision; high-risk changes). "First-party source" means a `verified` register record, never `assumption` or
`unverified`; "independent" means different customers at the least. The same architect reviewing their own work may
count as the review, with a written note that it was not independent, and the record is marked not independent (owner
decision OD42 item 9, settling OD30 4d). A lesson or known use so marked still counts toward the levels, and the mark is
shown beside the count (owner decision OD43 item 6); the mark concerns the review, while "independent" above concerns
the engagements (different customers at the least), a separate test. The learning-loop design, section 4 step 6, holds
the one point still open: whether the OD30 counting detail applies to projects led by the same architect. A **known use** is the only thing every count above counts (OD39 item
10 and OD40, 2026-12-14): the engagement that produced the lesson counts once, as its first known use, so level 1 is reachable from it; each
later independent engagement with an outcome a person states adds one more; the library applying its own advice never counts. So a second
report from the producing engagement, a ledger record that a practice item was applied (step 8), a person reporting that an agent applied it,
a synthetic proof run and a retrospective replay or a failed real design are never known uses by themselves: they are corroborating or
counterfactual evidence, recorded beside the count and never added to it. Precedence: an owner-confirmed lesson that originates from a
failed real design (a class C finding of the retrospective, learning-loop design step 3) earns its first known use from the engagement that
produced it, as any producing engagement does; the replay adds nothing. Deprecated, superseded and retired states keep a pointer to the replacement; the ladder names
go into `spec/vocabulary.yml` (the level is called "established", not "accepted", to avoid customer acceptance and ADR status). The thresholds are a
proposal, not an industry standard; the owner may set a level by explicit decision, recorded as an owner decision that overrides the
threshold and leaves the known-use count unchanged. The owner's agreement is the
authority; the ladder is the guard against one project's preference becoming a rule for all.

**Guards.** Two-record rule (the private lesson never moves; only the generalisation crosses); a regression scenario for every established
lesson, kept as a separate regression suite from the two to four release scenarios per skill (a test-method change at a gate); diffs only, never
regenerating a whole skill; one owner per lesson, with open proposals reviewed at each engagement close; a size and token delta in every report;
unrepeated observations stay private in the lesson log under review on change (OD41 item 4); **a missed `revalidate_by` on a practice item is a lint warning, an error at release, shows the label
"revalidation overdue" and opens a CPR; public content changes only by owner-approved merge**; a **per-release consolidation CPR** (merge
duplicates, retire superseded items) and an advisory warning on the number of practice items per decision, because compact skills beat
comprehensive ones; a fresh Opus reviewer with no authoring context; a lint that no decision has two owners. The agent never approves its own
change, edits gate or test definitions in the same proposal as the skill change they test, copies engagement text into the repository, or writes to
the KB.

**Measures** (reported per release): lessons captured per engagement, share reaching level 2 within a set period, share of
practice items whose `revalidate_by` passed with no new known use (lessons do not expire, OD41 item 4; OD42 item 8),
median time from observation to release, rollbacks; per proposal, the pass rate on the new scenario, the held-out delta, per-scenario regressions
and the token and size delta. A rising rollback rate, or rising tokens with no pass-rate gain, slows the loop.

**Running cost** (estimates from the repository's budget: a run 11k to 24k tokens, a grade about 8.5k): one proposal on one skill, three scenarios,
three conditions (no skill, previous, new), three runs is 27 answers, about 0.5M to 0.9M plus an Opus review of about 150k; a full-suite run for a
high-risk change over about twenty scenarios is about 3.5M to 6M; batching per release spreads it. M9 has no budget today; the owner accepts a loop
line in decision 8, to be costed at M9's plan gate.

**Scope of the first build (M2b):** the lesson-log file in the engagement-record schema, the CPR schema, the practice register and marker with L20,
the anonymisation and leak checks, the held-out set and runner arrangement, the maintainer checklist. The first real use is the method proof and the
owner's review of a sample of it (one with-layer answer per case). M9 runs the loop continuously.

## 4. Ownership reconciliation and what changes

| ID or element | Owner | S3 row | Existing decision touched | Resolution |
|---|---|---|---|---|
| D-S0-01 engagement route | S0 | S0 | none | new; thin |
| D-S3-01 profile, route plan | S3 | 1a, re-take after 1b and 1e | itself | gains rules |
| D-S3-02 loop-backs, change route | S3 | any | itself | gains causes |
| D-S3-05 component cut | S3 | 1e | D-P1-01 reads it | new; feeds P1 |
| D-S3-06 archetype and modules | S3 | 1e | decisions it pre-wires | new; hypothesis only |
| D-F4-05 ASR confirmation | F4 | 1a after D-F4-01 | none | new |
| D-F4-01 scenarios | F4 | 1a | itself | extends |
| Workload, data inventory | S2 (D-S2-01 record) | n/a | D-F4-01 D9, D-F5-02, D-F6-01 | record sections |
| Sizing | D-F2-01, D-F2-02, D-A7-03, D-A3-03, D-A5-02 or one named A5 decision | their rows | themselves | computation inside the decision |
| Floors | common file | all | D-A8-04 and others | rules; floor-bound decisions never not-applicable |
| Override, dispensation, PoC | D-F5-02, D-F5-03, template v1.3 | 12, 13 | themselves | extend |
| Readiness conditions | D-S3-04 | 13 | itself | extends |
| Record, trace and floor checks, lesson log | schema, common file, plugin scripts | n/a | none | contract and tooling |
| Learning loop | library tooling and M9 | n/a | none | maintainer workflow |

**Key inputs of the new decisions:** D-S0-01, the intake record; D-S3-05, D-S2-01 requirements, D-F1-03 scope, D-F7-02 region and D-F6-01 classes;
D-S3-06, D-S3-05, D-F7-02, D-F3-02 team skills, D-F1-03 and the route plan; D-F4-05, D-S2-01 and D-F4-01. The search-tier owner (D-A7-03 or
D-P2-08) is decided at M2b.1.

**Four or five new decisions** (D-S0-01, D-S3-05, D-S3-06, D-F4-05, and one A5 decision if D-A5-02 cannot absorb throughput) and the extensions
listed. New skill: S0 only (29 to 30; catalogue lines 31 to 32). Vocabulary: skill and decision ID patterns accept only F1-7, P1-6, A1-9, X1, S1-6, so
S0 and the new decisions need a pattern change at gate D (no letter-suffixed IDs); the milestone list and the pipeline stage ID pattern reject "M2b"
(add it, or number the milestone without a suffix); the process rows are called "phases of work" and the S0 ledger the "engagement ledger" to avoid
the pipeline term "stage". Other ripple: the matrix, the catalogue count, the trigger test (S0 against S3; S2 against F4; row 1e against P1), S3's
run-ceiling arithmetic (a new row), F4 and S3 sizes (advisory, OD14), and the template: appraisal template 5.1 says "every field is required" and
s3-flow requires "exactly its field names", the record handoff figure and run ceiling grow, and the blind-grading strip list in the scenario tool
would reveal `satisfies` or `owner`; M2b.0 handles all three. Stage 8's typed findings are not adopted; D-F4-04's vocabulary stays.

Both new requirements are added to `matrix.yml` and to the M8 exit (ROADMAP M8 closes R1 to R16 only).

**R17 (matrix):** an agent starting from a customer's raw notes follows the phases, and the trace check shows every ASR and Must requirement
linked to a component and a decision. Evidence: the M2b method proof and the M6 end-to-end exit.
**R18 (matrix, new):** the library learns from owner-reviewed project outputs through a gated, tested, owner-approved loop that never moves client
data into the public repository. Evidence: the lesson-loop checks in M2b and the first accepted proposal.

## 5. Proof

Split by what exists:

- **M2b method proof.** Steps downstream of the method use fixture records marked `fixture: true`, as M2 does. Checks: requirement register
  quality (mechanical), ASR set, workload model with derivations, component cut, archetype shortlist and fit result, route plan and depth, trace
  completeness for decisions that exist, floors, the token path, and lesson capture, which uses only a sample: the owner reviews one with-layer answer per case (the OD12 spot-check pattern) and corrections to
  those answers are the first loop run. **Three arms**: no library;
  library without the method layer; library with it. **Eight cases**: (a) UAE public-sector-adjacent portal with case management, uploads and
  payments (the portal card's back-office variant covers case management at proof depth; national identity sign-in is covered by that card),
  with an injected requirement change after readiness; (b) 400-user internal approvals app; (c) agent over a large policy set with UAE and
  KSA residency, with an injected customer override; (d) Customer Engagement migration with ERP integration, with an injected fact change; (e) a
  stop-and-ask case (notes name no countries or data classes); (f) an analyst document carrying solution bias ("we need Power Pages"); (g) a decoy
  where the obvious archetype is wrong; (h) an archetype whose default has no KSA option. Notes are synthetic by default.
- **Grading.** An end-to-end answer line recorded as a test-method change at a gate; Opus tier consumers and Opus grading of every answer (the
  Sonnet-tier sample rule does not fit this judgement); trace, floors, per-country residency and tokens as deterministic checks outside the graded
  rubric; the one-third figure (lite tokens divided by standard-depth tokens for the same case inputs, on the matched lite pair below; this
  pair is the one-third test, owner-approved, OD40, 2026-12-14), proportionality (b against a, a descriptive measure only, not the test of that figure) and the sensitivity pair (tight against generous
  budget) **computed** across answers (components, decisions, depth, tokens), not graded. Haiku never runs or grades a scenario (OD25).
- **Extra proof runs, approved (OD39 item 13, 2026-12-14; recorded for M2b.1 gate D).** An independent expected-requirements list per case,
  so the R17 trace check scores against it and not only against the requirements the run extracted itself; a matched lite pair (one case
  at lite and at standard depth) for the at-most-a-third-of-the-cost figure, which the owner approved as the one-third test (OD40,
  2026-12-14); and the sensitivity pair as runs of their own. Cost, an
  estimate: about 0.35M to 0.7M tokens for the two pairs, on the basis of three extra graded runs per pair (six, outside the 72 in section
  6), which assumes the other half of each pair reuses runs already among the 72; if neither half is reused, twelve runs cost about 0.7M to
  1.4M. M2b.2 confirms the basis. The expected-requirements lists are extra and small, not costed here. With the net new 13.4M to 22.3M
  (section 6), the total is about 13.75M to 23.0M: inside the 13M to 22M range, as the owner approved, unless the upper end is reached;
  the approved range is not changed.
- **Full notes-to-ADRs run** is an exit criterion of **M6**, re-run at M4 and M5 on the steps then built. At M2b most step skills (P1, P2, P3,
  A2, A7, F1, F2) do not exist, so a whole-design test there would mostly measure unaided work.

## 6. Sequence

| Step | Output | Gate |
|---|---|---|
| **M2b.0 Record contract and F5, A3 deltas** (before F5, F7 and A3 are drafted) | Template v1.3 (additive optional fields `satisfies`, `owner`, override block; side effects on "every field required", the record handoff figure and the blind-grading strip list); common-file read and append contract; the workload field list; D-F5-02 PoC mitigate fields and derived-figure acceptance; D-F5-03 D2 archetype trigger, dispensation subtype, supersession; D-A3-02 and D-A3-03 key-input change; floors skeleton | Light gate D |
| M2 closes | F5, F7, P5, A3 and the KB bridge (M2.5a to M2.7); **S3 moves to M2b; F4 moves from M3 and S2 from M6 into M2b**; the M2 exit is amended | Gate R |
| M2b.1 Design | **Dispatch spike first**; process model and record schema with the floor fields and the lesson-log file; S0 and its intake record; S3 row 1e, D-S3-01 rules, standard depth, D1 amendment; F4 extensions; S2 workload, data inventory and analyst interface; floors; card format; new decisions in the catalogue; vocabulary changes; answer line; entry measure; entry and exit criteria | Opus design review |
| M2b.2 Plan | Phases of work, per-skill pipeline (ROADMAP 4.1), tooling, evals first, cost table | Opus plan review |
| M2b.3 Build | S0, S3, F4, S2; five cards (portal, workflow, integration hub, agent over knowledge, payments); trace and floor checks, route validator, harness; learning loop v1 (CPR schema, practice register and marker, L20, anonymisation and leak checks, held-out set and runner arrangement, maintainer checklist); trigger tests with near misses; card fact research | Opus implementation review |
| M2b.4 Prove | Method proof (section 5) and the first loop run | Coherence review, gate R |
| M2b.5 Re-baseline | Remaining cards (focused research for the deferred archetypes); M3 plan updated | Owner approval |

C1, C2 and F6 can run in parallel with M2b (research-heavy, little overlap; payment and regional items added), which waives the standard entry
rule that the previous milestone has closed. F1 and F2 wait for M2b.1. Effect on the pilot: F5 and A3 are drafted against M2b.0; F7 and P5 are
unaffected beyond card hooks; S3 is re-specified and SC-S3-01 to 03 are re-checked. Drafting tier: Opus for S0 routing, the S3 decisions and card
rules; Sonnet for references and tooling (ROADMAP 4.1).

**Cost** (an estimate under OD22, not a commitment; per-run figures from the repository's budget: a method-output run is about 50k to 100k tokens, a
grade about 8.5k to 18k). Gross: design 0.8M to 1.5M; M2b.0 0.6M to 1.0M; S0, S3, F4, S2 and tooling about 5M to 6M; five cards 0.7M to 1.1M;
learning loop v1 with the practice register, marker and lint 0.9M to 1.5M; gates about 1.2M Opus; proof (8 cases, 3 arms, 3 runs, 72 runs) 4.2M to
8.5M (the extra runs approved by OD39 item 13 sit outside the 72 and these totals: section 5); M2b.5, the focused research and cards for the six deferred archetypes, 1.5M to 3M. **Gross about 14.9M to 23.8M.** F4 and S2 are moved, not
added (about 1.5M), so **net new about 13.4M to 22.3M**. Running the loop afterwards is a separate cost (3.8), costed at M9's plan gate. M2 has run
at about 2.2 to 2.3 times its estimate, but that figure includes about 14.2M of spec regeneration approved outside the M2 budget table, so no
like-for-like ratio is claimed; treat the upper end as the more likely, not as a forecast. Cheaper variants exist (fewer cases or runs, for example the four main cases with the injected events inside them); their totals
are recomputed if one is chosen. **The owner approved the range of 13M to 22M tokens (OD30 item 3).** Recommendation: the
eight-case, three-run design, because the stop-and-ask, analyst-bias, decoy and KSA-default cases are the ones that catch what an unaided model
gets wrong.

## 7. Risks and honest limits

- The archetypes are the library's own composed patterns. Microsoft publishes none as a unit, and no frequency data exists, so priority is reasoned
  not measured; the owner's review of each card, and later the learning loop, are what turn plausible patterns into tested ones.
- A bigger front end can become a heavier process. Lite has a stated target (at most a third of the same case at standard depth, tested on the matched
  lite pair, OD39 item 13 and OD40) checked on paper before build; if the pair shows lite costing nearly as much as standard depth, the profile
  design has failed.
- Limits, tiers and prices change; they stay in the facts register with dates, and a card names the fact, never the number. Power Pages pack size
  and price, Azure AD B2C commercial status, Dataverse capacity per licence and the general-availability status of Power Pages payments are not
  verified yet.
- Several primary standards texts were not readable; M2b.1 re-checks ISO 29148, BABOK and TOGAF points from public pages or sources the owner supplies.
- The UAE and KSA findings above rest partly on secondary sources where official Saudi pages refused automated access; they are research candidates for the facts pipeline, and the residency conclusions for Saudi government work need legal confirmation.
- The learning loop's thresholds (known uses, revalidation period) are proposals; how data protection law treats a de-identified lesson in the UAE
  and KSA is not verified and is a question for the client's legal function.
- This changes owner-reviewed S3 rules through gate D (D-S3-01 rules, D1's never-not-applicable addition, the s3-flow list), changes F4's and S2's
  milestones, and is not small.

## 8. Decisions needed from the owner (each with a recommendation)

1. **Direction, R17 and R18** (both added to the matrix and the M8 exit). Recommend: approve. Blocks everything below.
2. **M2b.0, widened** (record contract plus the F5 and A3 deltas); F5, F7 and A3 are drafted after it. Recommend: approve; it is about 0.6M to 1.0M and
   removes double drafting.
3. **Changes to owner-reviewed rules, through gate D:** D-S3-01 gains rules (unknown trigger excludes lite; profile re-taken after 1b and 1e; standard
   depth); D1 amended so floor-bound decisions are never not-applicable; row 1e added; D-S3-02 causes; D-F5-03 D2 archetype trigger; D-A3-02 and
   D-A3-03 key inputs; D-F4-05 added; S2's no-default-volumes input; vocabulary patterns; the test-method answer line and entry measure; the D-F4-01
   six-part scenario form; D-S3-04 readiness conditions (PoC pending, unaccepted derived figures); single-context lite runs; the hard-to-reverse
   never-outline rule; the common-file floors section and record contract; template 5.1 "every field is required"; the practice register changes
   (skill-format section 4, sidecar `practice_ids`, lint L20, render label, vocabulary ladder names); the regression suite as a test-method change;
   the search-tier owner. Recommend: approve as a named list. Recorded by the owner for gate D (OD39 item 8, 2026-12-14): ready for build
   is judged per country; D-S3-04 D6 applies per country, and a residency finding set aside by an effective, signed D-F7-03 exception
   counts as met, with the exception listed.
4. **Milestones:** S3 leaves M2 for M2b; F4 moves from M3 and S2 from M6 into M2b; the M2 exit is amended; C1, C2 and F6 start before M2b closes.
   Recommend: approve.
5. **Entry-path token measure.** A separate measure for an engagement entry (the single-decision path keeps 8,800). Recommend: approve at M2b.1.
6. **Proof design and cost:** eight cases, three arms, three runs, Opus tier and grading; net new about 13.4M to 22.3M tokens; full run at M6.
   Recommend: approve; cheaper variants are in section 6.
7. **Archetype scope:** Finance and Operations in or out; whether the deferred archetypes (case management, CRM, field service, contact centre,
   analytics landing, business app over an existing system) get a focused research pass in M2b.5 or earlier; whether anonymised pattern cards may sit
   in the public repository. Recommend: research them in M2b.5, cards public after the anonymisation check; Finance and Operations your call.
8. **Learning loop:** approve the loop (section 3.8); the autonomy boundary (agent drafts; you approve every merge, tag and push); the practice
   register (separate from the facts register) and its format changes; the starting thresholds (known uses 1, 2, 3; revalidation 12 months) or your
   own; the held-out set arrangement; and an M9 loop line, about 0.5M to 0.9M per single-skill proposal and 3.5M to 6M for a full-suite high-risk one,
   batched per release and costed at M9's plan gate. Recommend: approve with the starting thresholds.
9. **Review ritual:** when you review an output, the agent records each of your comments as one of: accepted, corrected in this output only, or
   corrected in the library; only the last enters the lesson log. Recommend: approve.
10. **Engagement record placement and the KB bridge row** (approval under `spec/kb-bridge.md`), including how owner-confirmed lessons are exported
    from KB engagement records to the maintainer; decided at M2b.1, not now.
11. **T4:** F5, F7 and A3 resume after M2b.0; S3 waits for M2b.1. Recommend that.

### 8.1 Item 6 sweep: kept classes (answered, OD41 item 2)

Owner decision OD40 item 6 (an unknown fact never removes an option; common file section 1) was applied to facts about
products, services and tenant state and to client facts that can be checked. Two classes still act on an unknown and were
kept unchanged:

- **Gate rules on a readiness claim** (F1 D-F1-04 D2, D6 and D9; F5 D-F5-03 D4 and D5; S3 D-S3-04 options (b) and (c);
  S4 D-S4-02; F4 D-F4-04 D2; S1 D-S1-03; S6 D-S6-01 D15, borderline). They stop a record claiming "ready", "proceed" or
  "accepted" while an unknown is open and not accepted in writing; they do not remove a design option, and a named
  customer person can still accept the open item (common file section 8).
- **Labelled protective defaults for an unanswered client input** (P1 Inputs: strictest delivery case, most sensitive
  class, high risk, preview barred; P5 Inputs and references: high risk and most sensitive class; A4 Inputs: highest risk
  tier; A8 Inputs and S6: highest class). They are labelled assumptions about the client's own requirements, and the
  weaker value could under-protect data nobody has classified yet.

Answered by owner decision OD41 item 2 (2026-12-15): keep options open everywhere. A missing client answer never removes an
option: it raises a question, makes the choice provisional, and a named customer person can accept the risk in writing. A
default still needed to carry on is labelled as an assumption and kept provisional, and no option is removed on it. A gate
removes no option; what releases it depends on what it holds back (below). Each skill re-judges its own rules of both
classes and lists what changed.

Narrowed by the owner's answers of 2026-12-15 and 2026-12-16 after the OD41 reviews: the common file's gate rule (section 1,
Gates) keeps apart keeping a candidate, a factual claim, accepting residual risk, giving a status despite an unmet criterion
and authorising an action. A claim (a score, a certification, a compliance statement, a proven restore) is made only on
evidence; a status (ready, proceed, go, test exit, an ADR's accepted status) may be given despite an unmet criterion only
through a written acceptance or waiver that names it, the criterion staying unmet. A written acceptance keeps the option and
its provisional recommendation and records the risk; it never supplies evidence or makes a claim true, and it never
releases sending real client data, in any environment, to a new third-party processor or tool (MCP) server whose handling is
not documented and assessed (synthetic or made-up data only until then or a confirmed exception), anonymous exposure of data
whose class is unconfirmed, counting an untimed restore as a proven rollback (only a successful timed rehearsal), or an
irreversible or region-bound purchase while a residency answer is open (only a reversible commitment, with its risk
stated). D-F5-02 S3 now holds an open-verdict option or scope back with its open question instead of designing it out,
released only by the answer or a confirmed exception, and the other country may proceed.

Changed by owner decision OD42 (2026-12-16; the common file, section 1, Gates, and section 2 item 5 hold each rule once):
the S3 hold-back is also released by a specific written acceptance of the residency risk itself (the OD13 route), never
by a general sign-off, a reassessment or a change of treatment alone (item 2); an acceptance that names known stored
exceptions with no controlling setting and no stated destination counts the stored requirement as met, and building or
releasing on it needs a second written acceptance (item 3); a record or ADR may be accepted on stale product evidence only
under an explicit written acceptance that states the evidence is stale, which stays marked stale (item 4); and a written
acceptance may release a truly cancellable spend commitment, region-tied or not, while an irreversible purchase still
waits (item 6; truly cancellable means cancellation without cost or penalty under the contract terms).

### 8.2 Status labels (owner-approved, OD41 item 3)

The status-label method is owner-approved (OD41 item 3, 2026-12-15): a register record's status reads `Current` when the
scan of the whole page finds no relevant notice; the wording is kept and no record changes. The scan wording was widened at
the OD40 review to: early access, prerelease, experimental, beta, Frontier, limited availability, private preview,
invitation only, not generally available, end of support, end of life, EOL, sunset, discontinued, withdrawn, no longer
maintained, no longer supported, existing customers only, closed to new customers, legacy, classic, superseded, replaced
by, renamed, formerly, migrate to, new investments, next generation, will be replaced and previously.
