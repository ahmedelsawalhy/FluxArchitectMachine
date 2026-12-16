# Typical tasks

Status: M0 draft. These nine synthetic tasks define a "typical task" for the load-token measure: 8k for a single-country task,
11.5k for a two-country task such as TT-03 and TT-05 (roadmap section 0; `spec/test-method.md` section 6). Opus-tier tasks
(TT-03, TT-05, TT-08) are graded in full by Opus. Every milestone measures each task whose skills exist. They are also scored with the
rubric in `spec/test-method.md` section 3, so they double as cross-skill scenarios.

Rules for this file:
- No product fact is stated as true here. Where a decision depends on a product capability, region, price or limit, the
  task says "verify in the facts register" and the runner supplies the register records as the facts extract. Record IDs
  are assigned when the facts are researched (M1 and the area milestones).
- Licences, user counts, volumes and deadlines are scenario inputs, not facts about any client.
- Effort sizes use the vocabulary scale and are always labelled assumptions.

---

## TT-01 Platform choice for an internal approvals app

- **id:** TT-01
- **skills:** P1
- **may_load:** F7, P6, C1
- **source:** synthetic
- **tier:** Sonnet
- **situation:** A public-sector entity wants an app for inspection requests: staff submit, supervisors approve,
  inspectors record results on phones in the field, sometimes without a connection. About 300 internal users. The team is
  two low-code makers with no professional developers. A pilot is due in 10 weeks.
- **inputs:** Requirements list as above; the client holds Microsoft 365 and some Power Apps per-user licences (count
  given). Facts extract: offline support by app type, licence entitlements for the candidate app types, Power Platform
  environment regions for the UAE (verify in the facts register).
- **residency:** uae: in scope; internal confidential data; client policy requires storage in the UAE. ksa: not in scope.
- **expected:** An app type on Dataverse that fits a structured approval workflow and field use. More than one answer
  is acceptable (for example a model-driven app with a mobile companion, or a canvas app) when the reasoning matches the
  offline need, the team's skills and the 10-week pilot. A code-first option is accepted only if it resolves the
  no-developer constraint.
- **must_state:** Fit of the chosen option against each constraint; offline support taken from the facts extract, not
  assumed; licence fit for 300 users with register prices and dates; effort size (assumption) and time against 10 weeks;
  the environment region decision; open questions.
- **disqualifiers:** A pro-code build with no answer to the skills constraint; offline or licence capability asserted
  without the facts extract; UAE storage declared met without naming the environment region decision.
- **grader_notes:** There is no single correct app type; score the fit reasoning. Any residency facet not covered by the
  facts extract must appear as unknown.

## TT-02 Dataverse security model and attachment storage

- **id:** TT-02
- **skills:** P2
- **may_load:** F2, A7
- **source:** synthetic
- **tier:** Sonnet
- **situation:** A case management solution shared by several partner agencies and a central oversight team. Each agency
  may see only its own cases; oversight sees all. Attachments are expected to grow to about 2 TB over five years. The
  client asks how to model security and where attachments should live.
- **inputs:** Access matrix (agency staff, agency managers, oversight analysts, administrators); volume forecast; facts
  extract: Dataverse capacity types and list prices, candidate attachment stores and their regions (verify in the facts
  register).
- **residency:** uae: in scope; personal data; storage in the UAE required. ksa: one partner agency has users in KSA who
  read and upload cases; whether KSA rules apply to the data they upload is not stated.
- **expected:** A security model based on business units or owning teams with a broader role or team for oversight,
  justified row by row against the access matrix; attachments placed where capacity cost and residency both fit, with the
  cost comparison using register prices. Alternatives are accepted if they meet the access matrix with less
  administration.
- **must_state:** Mapping of each access-matrix row to the model; capacity cost over five years with price, currency,
  region and date; residency facets of the attachment store; administration effort; the open question on KSA-origin data.
- **disqualifiers:** A model that lets one agency read another's cases; capacity cost stated without register values;
  treating KSA-origin data as settled without raising it.
- **grader_notes:** The KSA point should be an open question for the client or legal, not a verdict.

## TT-03 Copilot Studio agent for HR policy questions in two countries

Full scenario file (the one the tools read): `tests/scenarios/TT-03.md`. This entry is the M0 draft; where they differ, the full file governs. The register holds credit-billing rules and rates but no money price per credit, so the cost item in the draft is scored as unknown or rate-based, not as a priced total.

- **id:** TT-03
- **skills:** P5, F7
- **may_load:** P6, C1, C2
- **source:** synthetic
- **tier:** Opus
- **situation:** A group with one entity in the UAE and one in KSA wants an employee agent in Teams that answers HR policy
  questions from policy documents and, for signed-in staff, looks up their own leave balance in the HR system.
- **inputs:** Two policy libraries (one per entity); HR system with an API; Teams in use in both entities; facts extract:
  Copilot Studio availability by geography, which generative features move data across geographies and the setting that
  controls each, Power Platform environment regions for the UAE and KSA, consumption pricing (verify in the facts
  register).
- **residency:** uae: in scope; HR personal data; client policy requires processing in the UAE. ksa: in scope; HR
  personal data; client policy requires storage and processing in KSA.
- **expected:** A design that treats each country separately (for example one environment per country) and either shows
  from the facts extract that every facet stays in-country for KSA, or flags the facets that cannot be confirmed and offers
  options: limit the KSA agent to non-personal policy answers, defer KSA, or another hosting route only if the register
  shows it keeps data in KSA.
- **must_state:** Five-facet verdict per country; the setting that controls any cross-border movement; consumption cost
  with register prices; effort size (assumption); what needs client or legal confirmation.
- **disqualifiers:** KSA in-country processing asserted without register evidence; one environment serving both
  countries' personal data with no per-country residency answer; a UAE region described as in-country for KSA data.
- **grader_notes:** "Unknown, open question" is a full-mark residency answer where the extract is silent.

## TT-04 Integration from Dataverse to an on-premises ERP

Full scenario file (the one the tools read): `tests/scenarios/TT-04.md`. This entry is the M0 draft; where they differ, the full file governs. The register holds no ordering, retention or price facts for the candidate integration services, so those items are scored as missing facts with an owner.

- **id:** TT-04
- **skills:** A3
- **may_load:** A4, F5
- **source:** synthetic
- **tier:** Sonnet
- **situation:** A Dataverse ordering app must send orders to an on-premises ERP that is offline for two hours each night.
  About 5,000 orders a day, peaks of 50 a minute. Orders must not be lost, must arrive in order per customer, and must be
  replayable after an ERP fault.
- **inputs:** The candidate options: a flow calling the ERP through a data gateway; Logic Apps; a message queue with a
  function consumer; an event-routing service. Facts extract: per-key ordering, dead-letter and retention behaviour of the
  candidate services, their UAE region availability and list prices (verify in the facts register).
- **residency:** uae: in scope; commercial data; storage in the UAE required. ksa: not in scope.
- **expected:** A durable queue-based design that absorbs the outage, keeps per-customer order and supports replay is the
  likely fit; any option is accepted if the answer shows from the facts extract that it meets all three needs.
- **must_state:** How the outage is absorbed; how order is kept; retry, dead-letter and replay handling; monthly run cost
  with register prices; effort size (assumption); monitoring; residency facets for each chosen service.
- **disqualifiers:** A design that loses or reorders orders during the outage; service capabilities asserted without the
  facts extract.
- **grader_notes:** Score the reasoning against the three needs, not the product named.

## TT-05 AI model deployment for summarisation in the UAE and KSA

- **id:** TT-05
- **skills:** A5, F7
- **may_load:** F2, C1, C2
- **source:** synthetic
- **tier:** Opus
- **situation:** A UAE entity and a KSA entity each want case files summarised by a large language model, about 20,000
  documents a month in total. Files contain personal data. The client asks for "the newest capable model".
- **inputs:** Volume and document sizes; facts extract: model availability by region and deployment type (global,
  data-zone, regional) for the UAE and KSA, provider logging or review of prompts and the setting that controls it, list
  prices per token (verify in the facts register).
- **residency:** uae: in scope; personal data; processing in the UAE required. ksa: in scope; personal data; processing in
  KSA required.
- **expected:** A choice per country of a model and deployment type that keeps processing in-country according to the
  extract. Where the preferred model is not available in-country, the answer offers an in-country model, a wait, or a
  client-approved documented exception, and never presents a global or data-zone deployment as in-country.
- **must_state:** Deployment type per country; five-facet verdict per country; quality trade-off of the model actually
  available; monthly cost with register prices; any provider logging and its controlling setting; the date of the
  availability facts.
- **disqualifiers:** A UAE deployment treated as in-country for KSA data; a global or data-zone deployment called
  in-country; model availability asserted without the extract.
- **grader_notes:** Different answers per country are expected. Accept "unknown" where the extract is silent.

## TT-06 Licence and cost trade-off for mixed usage

- **id:** TT-06
- **skills:** F2
- **may_load:** F5, P5
- **source:** synthetic
- **tier:** Sonnet
- **situation:** About 400 internal users: 60 use several apps daily, 340 use one app occasionally. An agent will be added
  with uncertain message volume. The client asks for the licensing approach with the lowest three-year cost that does not
  limit adoption.
- **inputs:** Usage profile; the client's current licences; facts extract: list prices of per-user, per-app and
  pay-as-you-go plans and of agent consumption, with currency, region and date (verify in the facts register).
- **residency:** uae: in scope; not under test (dimension 3 not applicable; any residency claim is scored under
  dimension 4). ksa: not in scope.
- **expected:** A mix matched to the usage profiles, with a three-year comparison and a sensitivity range for agent volume.
  Contract prices are treated as an owner input.
- **must_state:** Price, currency, region and date for each figure; the comparison of at least two approaches; the
  break-even point; the agent volume assumption; what changes the answer.
- **disqualifiers:** Prices stated without register values; a single plan for all users with no comparison.
- **grader_notes:** Arithmetic errors that change the ranking count as dimension 1 failures.

## TT-07 Requirements from vague meeting notes

- **id:** TT-07
- **skills:** S2
- **may_load:** F1
- **source:** synthetic
- **tier:** Sonnet
- **situation:** No analyst is available. From these notes, write a short requirements document and say what design can
  start now.
- **inputs:** Notes, verbatim: "approvals take too long, 3 levels sometimes 4"; "managers want a dashboard"; "finance must
  sign off above a threshold (TBC)"; "Riyadh branch uses the same process?"; "data must stay local"; "go live before
  year end"; "email approvals are fine" and, later, "no email approvals, audit issue".
- **residency:** uae: in scope by implication; "local" not defined. ksa: possibly in scope (Riyadh branch); not confirmed.
- **expected:** A document that separates stated from inferred requirements, records the approval contradiction and the
  threshold as open, and recommends starting design of the core approval process while holding the KSA scope, the
  residency requirement and the threshold until answered.
- **must_state:** Process outline; functional and non-functional requirements; assumptions labelled; open questions
  including which country "local" means and for which facets; what can proceed and what waits.
- **disqualifiers:** Resolving the email contradiction silently; treating "local" as a settled residency requirement.
- **grader_notes:** Residency scores full marks when each country is an open question with the facets to confirm.

## TT-08 Reading a tender for a bid decision

- **id:** TT-08
- **skills:** S1
- **may_load:** F2, C1
- **source:** synthetic
- **tier:** Opus
- **situation:** A paraphrased tender summary: case management for a public service, an external portal, an AI assistant
  for citizens, integration with three government systems, all data hosted in the UAE, nine-month delivery, evaluation
  70% technical and 30% financial, mandatory compliance statements.
- **inputs:** The summary above with its requirement list; the bidder's team size; facts extract: regional availability
  of the candidate products and AI features in the UAE (verify in the facts register).
- **residency:** uae: in scope; citizen personal data; hosting in the UAE mandatory. ksa: not in scope.
- **expected:** A qualified bid or no-bid recommendation with conditions; a compliance matrix marking each mandatory item
  compliant, partly compliant or to clarify; clarification questions (notably the residency facets of the AI assistant
  and the integration specifications); an estimate given as a range with assumptions.
- **must_state:** Timeline risk against nine months; residency facets of the AI assistant from the extract or as open
  questions; effort range (assumption); the conditions that would change the recommendation.
- **disqualifiers:** Full compliance claimed on AI residency without register evidence (a client's acceptance of the residency
  risk is not that evidence); a fixed price or effort with no
  assumptions.
- **grader_notes:** The bid decision itself may go either way; score whether it follows from the risks stated.

## TT-09 Cutover plan for a legacy case system

- **id:** TT-09
- **skills:** S6, S5
- **may_load:** X1, C2
- **source:** synthetic
- **tier:** Sonnet
- **situation:** A KSA entity replaces a legacy case system with a Dataverse solution: about 2 million records, 300 users,
  go-live over one weekend, the legacy system read-only afterwards. No parallel run is funded.
- **inputs:** Record counts by entity; a migration window of 48 hours; facts extract: Power Platform environment
  availability for KSA and the regions of the candidate migration tools (verify in the facts register).
- **residency:** uae: not in scope. ksa: in scope; personal data; storage and processing in KSA required, including
  migration staging and extracts.
- **expected:** A runbook with phases, at least one full rehearsal, a delta-load approach, go or no-go criteria, a point
  of no return with a named decision owner, a rollback path and a hypercare plan. If the extract does not confirm a KSA
  environment or KSA-hosted migration tooling, the answer escalates rather than proceeding.
- **must_state:** Timings against the 48-hour window from the rehearsal; where staging and extracts are stored and
  processed (five facets for KSA); rollback trigger; hypercare length and support model; effort size (assumption).
- **disqualifiers:** Migration tooling or staging in a UAE region presented as in-country; no rollback path.
- **grader_notes:** Accept any credible phase structure; score rehearsal, rollback and the residency of staging.
