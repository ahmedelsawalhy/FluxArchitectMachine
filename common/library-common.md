# Library common procedures

Load this file once per task, before the first skill body. Skills do not repeat it. The appraisal template (F5) fixes the
record shape; this is its working summary.

## 1. Applying a skill's rules

1. **Disqualify (apply all, in order).** Run every disqualify rule, with the residency check (section 2), the floors
   (section 10) and the owner's hard limits (below). One that fires removes the option, for the country it names or for
   all. Name the rule in `rejected`.
2. **Select (first match wins).** Run the select rules in order. The first rule whose condition holds and whose option is
   still standing chooses that option.
3. **Default.** If no select rule chooses, take the default and say so.

**Owner hard limits** (owner decision OD39: every decision runs them, one-line records included). Read them from the
D-F5-01 rule sheet. With no rule sheet (step 1a not run, or a task outside an S3 run), ask the owner; until the
owner answers, assume none stated, label that in the record, raise an open question and treat the recommendation as
provisional (owner-approved, OD40); an owner who states none means none apply. Each limit records its measure and unit, its operator (a maximum
or a minimum), whether the boundary value is allowed, and its scope (the countries, components or decisions it binds; for
cost, the period and currency). A limit binds only the options in its scope; outside it, it is not tested and raises
nothing. D-F5-01 D10 runs each limit with every decision's disqualify rules, before the surviving options are counted and
before the full-appraisal test (section 4), so it binds a one-line record exactly as a full appraisal. A known breach is a
figure every value of which violates the limit (a range includes its lower end and not its upper end, D-F5-01 clause 5); it
removes the option, and `rejected` reads `"D-F5-01 D10: <limit> against <figure>"`. A figure that is unknown, or on another
basis than the limit (period, currency, unit), or a range that contains at least one permitted value and at least one violating value (with an inclusive maximum of six weeks, 6 to 7 weeks is such a range) leaves the option
standing with an open question (owner-approved, OD40), and a selection that rests on it is provisional (`<option>, subject to OQ-<n>`). Such an
option ranks below an otherwise equal option that is clear of the limit: a select rule or default whose condition both meet
chooses the clear one, and the other is `rejected` as `not selected: <limit> not shown to be met (OQ-<n>)`. No select rule,
default or one-line record ever chooses an option with a known breach. Only the owner changes a hard limit, on the rule
sheet; an `overrides` entry never sets one aside (section 8). Adding, changing or removing a limit re-takes D-F5-01 and
reassesses every decision it binds, one-line records and the records that depend on them included.

**Unknown facts** (owner decision OD40 item 6). An unknown or unreadable fact, or an open verdict, never removes an option.
The option stays, the record raises an open question (section 3), a selection that rests on it is provisional
(`<option>, subject to OQ-<n>`), and a named customer person may accept the risk in writing (section 8). Only a confirmed
no removes an option: a confirmed incompatibility or a confirmed prohibition. Two first-party statements that conflict make
the fact unknown, not a no. **Negative-evidence test:** a removal that rests on something being absent needs either an
explicit negative statement (for example "not available in", "not supported for"), or a list that is dated, verified,
applicable to the service, tier and configuration in question, states that it is complete, and was read with its columns
and legend intact (D2 of D-F7-02). A list that is merely silent on the item, or that does not say it is complete, or whose
columns, icons or legend did not survive extraction, leaves the option standing as unknown. A missing statement (no
documented purge path, no stated delivery date, no record of approval evidence) is likewise unknown, not a no. Skill rules
and their trigger examples that remove on an absence apply this test. **What acceptance does:** a written risk acceptance
records the residual risk and who carries it, nothing more. It never establishes a fact, a permission, a copy or retention
behaviour, a technical enforcement or a legal effect; an applicable prohibition stays binding and is set aside only through
its own exception or waiver route; and an option whose unknown is unresolved is never described as compliant, nor relied on
as satisfying the unresolved requirement, accepted or not. The one exception is an accepted storage exception (section 2
item 5, owner decision OD42 item 3): its acceptance counts the stored requirement as met, still supplies no destination and
still releases no build or release by itself. Refusing a claim is not removing an option: a rule may withhold
a calculation, a compliance or feasibility statement, or a readiness status that rests on an unknown while the option
stays. Skill rules cite this paragraph rather than restate it.

**Ranking of open items** (owner decision OD41 item 8). These are the two allowed rankings of open items, and there are
no others: (a) an option whose residency verdict for a country is open ranks below an otherwise equal option with a
confirmed `yes` for that country (D-F5-01 standing clause 1); (b) an option not shown to meet an owner hard limit (a figure
that is unknown or on another basis, or a range that crosses the limit) ranks below an otherwise equal option that is clear
of it (owner hard limits, above; OD40 item 5). No other open item ranks an option lower by itself: an unknown fact, an
unanswered client input, an open question or a provisional selection leaves the order that the select rules and the
default give. Coverage-first selection (OD39; OD41 item 5), in a decision that lists mandatory requirements before its
select rules, is not a third ranking: it is a selection precondition and fixes the order of the coverage passes. The
select rules and the default run first over the options shown to meet every mandatory requirement; only when that pass
chooses nothing do they run again over the options not yet known to meet them (none shown not to), and a choice from that
second pass is provisional. Within a pass the order is the select rules' own.

**Unanswered client inputs** (owner decision OD41 item 2). A missing client answer never removes an option. It raises an
open question (section 3), a selection that rests on it is provisional (`<option>, subject to OQ-<n>`), and a named
customer person may accept the risk in writing (section 8). Where a skill needs a value to carry on (for example a risk
tier, a data class, a support model or an existing tool), it may take a default, written in the record as a labelled
assumption, kept provisional and replaced when the client answers; the assumption never removes an option, and a rule
whose removal would rest only on it does not fire. A protective default (the most sensitive class, the highest risk tier,
the strictest case) may add controls, checks or open questions to the options that stand; it never takes an option away.
A default may pick the provisional starting design, but it never makes another option ineligible: an option the default
did not pick stays selectable by its own select rules, and a rule that reads "not selected on the assumption" is a removal
in another form and does not fire. A select rule whose own condition needs the missing value shown (for example a stated
skill) does not fire while it is unknown; that is the rule's condition, not a removal.

**Gates** (owner decision OD41 item 2; the owner's answer of 2026-12-15). Five things are kept apart, and a missing answer
or a written acceptance affects each in its own way.

1. *Keeping a candidate.* An option stays in the record while its question is open (above). A gate never removes a design
   option.
2. *Factual claims.* A claim of fact (a compliance or feasibility statement, a certification, a measurement or score, a
   residency verdict, a copy or retention behaviour, a proven restore or rollback) is made only on evidence. While the
   evidence is missing the record withholds the claim and says so. A written acceptance never supplies a measurement, never
   makes a claim true and never changes an evidence state: unknown stays unknown, unproven stays unproven, and the option is
   never described as compliant nor relied on as meeting the unresolved requirement. The one exception is the accepted
   storage exception of section 2 item 5, which counts the stored requirement as met without supplying a destination.
3. *Accepting residual risk.* A named customer person may accept in writing the risk of going ahead with a provisional
   selection (section 8). The acceptance keeps the option and its provisional recommendation and records the risk and who
   carries it; it changes nothing else.
4. *Giving a status despite an unmet criterion.* A status that rests on criteria (a "ready for build", "proceed" or "go"
   status, a test exit, an ADR's accepted status) is given when the criteria are met, or, for a criterion that is not, under
   a written acceptance or waiver by a named customer person that names it (section 8; for a go-live, test-exit, rehearsal
   or hypercare criterion, the waiver route). The record keeps the criterion as unmet and says which route was used. A
   prohibition stays binding and is set aside only through its own exception or waiver route. **Stale product evidence**
   (owner decision OD42 item 4): a record or an ADR that rests on product evidence past its re-check date is accepted only
   under an explicit written acceptance by a named customer person that states the evidence is stale (an unverified or illustrative fact is not covered: it is re-checked or replaced first, owner answer, OD42 item 10); the evidence stays
   marked stale in the record and is never shown as current, and a general acceptance or sign-off that does not say so does
   not count (D-F5-03 D5, D-F1-04 D9).
5. *Authorising an action.* This item governs the actions listed below and no others. Each is held back until its
   question is answered (the spend bullet names its one exception), and a written acceptance never releases it otherwise.
   An answer releases the action only when, assessed again against the requirement it settles (residency, permissions,
   the client's policy, processing restrictions), it shows the action allowed; an adverse answer releases nothing and is a
   confirmed no (above). A prohibition that may apply is set aside only by a confirmed exception through its own route.
   Not item 5 actions, and kept on their own routes (each a status under item 4; neither releases data to a third party,
   and spend for the scope still follows the spend bullet below):
   - *The OD13 route and the D-F5-02 S3 hold-back* (owner decision OD42 item 2). Scope for a country that rests on a
     first-party service whose terms are documented and whose residency fact is unconfirmed may be built while the question
     stays open once a named customer person has given a specific written acceptance of the residency risk itself: one
     that names the residency item (the service, the country and the facet left open) and accepts building while it stays
     open. A general sign-off (of a design, a plan, a decision log or a set of risks) does not count. A D-F5-02 S3
     hold-back on a country's dependent scope is released the same way, by such a specific acceptance of the residency
     item it holds back, whether the acceptance was on file before S3 fired or arrives after; a confirmed answer, or a
     confirmed exception (an effective D-F7-03 (C) or (D) record, section 8), also releases it; a reassessment or a change
     of treatment alone never does. A release leaves the fact unconfirmed, the question open and the residency verdict as
     section 2 derives it, and an item 5 action inside the released scope still follows its own bullet. The other
     country's scope proceeds on its own record whatever the held country's state: a hold-back on one country never holds
     the other.
   - *Building or releasing on an accepted storage exception* (section 2 item 5): a second written acceptance.
   The held-back actions, and what releases each:
   - disposing of records, or loading production-derived data into a rehearsal or test: an answer;
   - sending real client data (personal or not), in any environment (development, test, pilot or production), to any
     third-party tool (MCP) server whose handling of that data is undocumented, new or already in use, or to any new
     third-party processor, until its handling of that data is documented and assessed: documented handling of the actual
     data paths with an assessment that every applicable restriction (residency, permissions, access, retention and
     processing restrictions) is met, or a confirmed exception. A relevant handling fact that is still unknown keeps the
     hold. Until then the server or processor receives synthetic or made-up data only (owner answers of 2026-12-15 and
     2026-12-16);
   - committing spend that rests on an open residency answer (a licence, capacity, reservation or other purchase): a named
     customer person's written acceptance may release a commitment that is truly cancellable, region-tied or not, with the
     risk stated in the record. Truly cancellable means it can be cancelled without cost or penalty under the contract
     terms. Any other commitment is irreversible: it waits for the answer or a confirmed exception, and an acceptance alone
     never releases it (owner decision OD42 item 6, changing the owner answer of 2026-12-16);
   - exposing data anonymously or publicly while its class is not confirmed: confirmation that the data may be made public,
     or a confirmed exception to the applicable restriction;
   - counting a restore that has not been timed as a proven rollback (a claim under item 2 that releases a cutover): only a
     successful timed rehearsal within the available window. Going ahead without one follows the go-criteria and waiver
     route (item 4) and records the criterion as unmet.

A gate never describes an option as compliant when it is not shown to be. A rule's "or a named customer person accepts in
writing" keeps an option, a provisional recommendation or a status under item 3 or 4; it never releases an item 5 action
(beyond a truly cancellable spend commitment) or makes an item 2 claim.

`rule_fired` is the select rule (S1, S2 ...) or `default`, or `unknown (OQ-<n>)` when nothing is chosen (below); for a
decision written in parts it is one per part (section 4).
Escalate when the disqualify rules leave no option (for a country or a part), or when no select rule chooses and the default
is disqualified. A disqualified default does not matter when a select rule has chosen a surviving option. A decision that
chooses nothing writes `unknown (OQ-<n>)` in `chosen` and `rule_fired`, the open question naming what would let it choose,
with the escalation; nothing is invented to fill the gap. This is a clarification, not a new record form: template 5.1's
general rule allows `unknown (OQ-n)` in any required field, `rule_fired` included, beside the select rule and `default`
values the vocabulary lists.

## 2. Residency check

Run it for every option still standing, before the appraisal, including for a one-line record.

1. Take from F7, per country: the classification, the requirement, the **facets in scope** (D-F7-01: those the
   requirement covers, for example stored and processed) and the region (D-F7-02). Never assume them; if missing, stop.
2. Judge the UAE and KSA separately, one row each, even when both share a deployment (owner decision OD41 item 1). For a
   shared region, environment, workspace or tenant location, keep three questions apart:
   - (a) *Each country's facet verdict*, per facet in scope for that country, on evidence of where that facet's data is. A
     facet's location is never inferred from where the shared resource sits: it needs a record (or a `see_fact` chain)
     that connects that facet to that location; without one the facet is `unknown`.
   - (b) *Whether the shared configuration is feasible.* It is out for a country only where a confirmed location fails
     that country's applicable requirement on a facet in scope for it. It is out for both only where two applicable
     requirements demonstrably cannot both be met: evidence shows that the data paths must use the same physical location
     and the two countries require mutually exclusive locations. Different facets conflict only then, and a facet in scope
     for one country is never by itself a reason to remove the shared configuration for both. An unknown placement leaves
     it standing with an open verdict (section 1).
   - (c) *Whether the option stays available to each country as a separate deployment.* A shared configuration that fails
     does not remove the option for a country whose own deployment passes. Only an option that cannot be split (it can
     only serve both countries from one location) goes with its shared configuration.

   A joint selection (one configuration serving both countries) needs compatible results in both country records: neither
   record shows a confirmed failure, and an open verdict in either makes the joint selection provisional. A country whose
   standalone option is valid keeps it when the joint configuration fails. Regression cases for skills that apply this
   item, with the expected outcome: a workspace or environment in the UAE serving both countries, only UAE stored in scope
   (no automatic rejection; the KSA row is judged on its own facets); the same with a confirmed UAE location that fails a
   KSA facet in scope (out for the KSA only; the UAE keeps it, and the KSA keeps a separate deployment); placement of a
   facet unknown (stands, verdict open, selection provisional); different facets for the two countries with independent
   locations shown (both judged separately, no conflict); the same facet in scope for both countries with no evidence that
   their data must share one location (each country judged on its own facets, no automatic rejection); the same facet or
   different facets where evidence shows that both countries' data paths must use one physical location and the two
   requirements are mutually exclusive (out for both as a shared configuration, each country keeps a separate
   deployment).
3. Give each of the five facets (stored, processed, logged, backup-or-dr, support-access) one value from the option's
   residency fact. Record all five, even those out of scope.
4. **Anything outside the country is `leaves-the-country`**: a region in the other country, a geography or data zone
   spanning more than one country, or a global service. A KSA workload in a UAE region leaves KSA, and the reverse. A
   Power Platform or Dynamics 365 placement that the configuration does not pin to a datacenter region (Advanced Data
   Residency on all Microsoft 365 seats and the region selected) is not a placement spanning several countries but an
   unknown one: the platform puts the data in one region of the macro region, which is in no one country, and the
   configuration does not say which. The region name gives the facet no in-country value, and the facet is `unknown`
   (with a likelihood where the register gives one). A known placement outside the country is `leaves-the-country` as
   above, and so is an unpinned one only where evidence that passes the negative-evidence test (section 1) shows that no
   region of that macro region is in the country (owner note of 2026-12-16, `spec/facts-schema.md`).
5. `in-country-with-exceptions`: in the country except for named exceptions, each with its controlling setting (for
   example a geo-replication target). An exception whose stated destination is outside the country, and that no recorded setting applied in the design keeps
   in, is `leaves-the-country`. An exception with no recorded controlling setting and no stated destination (for example
   "global, no destination stated") makes that facet `unknown`, not `leaves-the-country`; a named customer person may
   accept it in writing (section 8). An exception whose recorded setting the design does not apply, and whose destination is not stated, is likewise
   `unknown`. A client rule that accepts exceptions in general (for example "the exceptions Microsoft lists") accepts
   nothing, and the facet keeps the value this section derives (`unknown` for an exception with no setting and no stated
   destination); an acceptance counts only when it is written and names the specific exceptions, the named customer person
   and the date.
   **Accepted storage exceptions** (owner decision OD42 item 3, which replaces, for this case only, the earlier reading
   that the facet stays `unknown` after acceptance). Where the stored facet is in the country on evidence except for
   known, documented exceptions that have no controlling setting and no stated destination, and a counted acceptance names
   every one of them, the stored facet takes `in-country-with-exceptions`, those exceptions are listed as accepted with
   their destination "not stated", and the stored requirement counts as met for that country (`meets_requirement` as
   item 8 derives it from the facets in scope). Building or releasing anything that relies on that facet needs a second
   written acceptance by a named customer person, separate from the first, that names the same exceptions and accepts
   building or releasing with them; until it is on file the record says the build or release is held. The configured
   value in the register (for example F-PP-029's `in-country-with-exceptions`) and the assessed verdict in the record are
   kept apart: the record states the value it assessed and that it rests on the named acceptance, and never copies the
   register value into the verdict. Every other case keeps the value this section derives, accepted or not. Acceptance
   never turns an unknown location into a known one: a facet whose location nobody knows stays `unknown` (section 3), and
   so do an exception on a facet other than stored and an exception whose recorded setting the design does not apply
   (whether the same route covers those is held for the owner); a known destination outside the country stays
   `leaves-the-country`. Item 4 applies to a service that is itself global, not to a documented exception to an otherwise
   in-country facet.
6. An option with no residency fact is `unknown` on every facet, with one open question.
   A register facet that is `unknown` may carry a `likelihood` (the assistant's judgement, with the page or record it rests on). Show it as
   "unconfirmed, likelihood only" beside the open question. It never changes the value, the verdict or `meets_requirement`, and it is never an answer.
7. **Verdict** per country is the worst value among the facets in scope, worst first: `leaves-the-country`, `unknown`,
   `in-country-with-exceptions`, `in-country`. Facets out of scope are recorded but do not count.
8. **meets_requirement** per country is `yes`, `no` or `open` (with an open question), judged on the facets in scope only.
9. **D1 of every decision:** an option with `meets_requirement: no` for a country is out for that country.

A country with no workload is written `not-in-scope` in place of its residency entry and its costs; a decision that hosts
nothing writes `n/a: <reason>` instead (section 4). The floors (section 10) apply beside this check.

## 3. Unknown values

Write `unknown (OQ-<n>)`. Never leave a cell blank or write "TBD", "probably" or a guess. Each open question states the
question, who can answer it, what it blocks and when it is needed. `n/a` needs a reason.

## 4. Appraisal and record

**Full appraisal** (options table and recommendation record) only when two or more options survive the disqualify rules
(the residency check, floors and owner hard limits included, section 1) and differ materially: in benefit, effort, risk, a country's verdict or `meets_requirement`, or a cost difference that F5's
scoring rule (D-F5-01) counts. Otherwise write the one-line record. An accepted override, waiver or dispensation needs the
recommendation record with an `overrides` entry (an interim floor waiver on a not-applicable record excepted, section 10); a
request is an open question (section 8).

- `benefit`: H, M or L against the decision's drivers, then the drivers met.
- `effort`: a size from the effort scale (XS to XL), marked "(assumption)" until M2.
- `time`: elapsed weeks as a range, marked "(assumption)", naming the critical-path item.
- **Delivery estimates** (OD37, OD38; other files point here). Only `effort` and `time` are delivery estimates: the
  implementing development team's estimate of the build effort, or the elapsed delivery time, of a design option or
  treatment action. The development team (section 8's build team), its development manager and the project manager are on
  the delivery side, never the customer. Assess effort and time separately: each is provisional until the development
  manager confirms and accepts it (a confirmation that withholds acceptance leaves it provisional) and the project manager
  approves it. Record each confirmation and acceptance and each approval when given, with role, name, date and the estimate
  it covers, and keep partial evidence; a revised estimate is provisional again unless both approvals explicitly cover the
  revision. A recommendation record states in `rationale` each estimate's approval state as it stands when the record is
  issued; a later confirmation, approval or revision never amends an issued record and is not a change under D-F5-03 S3,
  and is kept in the development team's planning or estimating record. That record, citing the decision ID, also holds the
  evidence for a one-line record, which has no key for it. A revision that changes the chosen option, a verdict or a fact goes
  through S3. The customer is never asked to accept an effort or time figure; it accepts only the overall plan and keeps its
  section 8 acceptances. Classify separately, under its owning rule and with its acceptance rule, anything an estimate rests
  on that the customer or a third party must provide or confirm (an assumption, dependency, constraint, risk or open
  question), and every derived workload figure (section 9), runtime duration, service performance, recovery target,
  commercial figure and externally imposed date: none is a delivery estimate, and approving the estimate accepts none of
  them. "(assumption)" on the two fields is the calibration label until the effort scale is calibrated; it never makes a
  delivery estimate an assumption under section 8. A provisional effort or time estimate only flags an open item for the
  development manager and the project manager (owner decision OD39): it is not one of the design's open questions and never
  blocks an ADR being accepted or the design being ready for build (D-S3-04), and D-F5-01's hard limits (section 1) apply to it whatever its approval state. The development manager's and project manager's names may be recorded as an acceptor's are
  (section 9, personal data); this gives them, and a project manager who is also the delivery lead, no acceptance authority
  under section 8.
- `run_cost`, `licence_cost`: per country. Each is a register fact marker with quantity and period,
  `owner-contract: <reference>` (the owner's amount, currency, unit and date), or `unknown (OQ-<n>)`. Nothing else, except
  for a decision that hosts nothing (below).
- **A decision that hosts nothing** (a method or administrative decision whose options neither hold data nor carry a price,
  for example the appraisal scoring rule or the ADR disposition) writes `n/a: <reason>` per country in `run_cost`,
  `licence_cost` and `residency`, for example `residency: {uae: "n/a: method decision, hosts nothing", ksa: "n/a: method
  decision, hosts nothing"}`. The reason is required. The test is per record and per field: a cost field takes a price cell when the record's chosen option has a priced action (for example a D-F5-02 mitigation that buys a service), and `residency` takes the normal per-country entry when its skill copies the residency of the record the decision concerns (D-F5-02 for a residency item). A decision whose options can hold data never writes `n/a` in `residency`.
- `risk`: H, M or L and the main risk.
- `depends_on`: decisions whose records this one used, only from earlier S3 steps or earlier in the same skill.
- `satisfies` (optional): what the decision serves: `REQ-nnn` or `CON-nnn` (D-S2-01 record), `QAS-nn` (D-F4-01 record),
  `FLOOR-<name>` (section 10) or the quoted `"derived: D-XX-nn"` (the decision that makes this one necessary). Required in a
  design run (an S3 run whose requirements record issues IDs) on every record but a not-applicable one. A platform-hygiene
  decision is exempt from citing a requirement, not from citing: it cites its floor or `derived:` decision, else
  `"derived: D-S3-01"` (never its own decision). Outside a design run it is required only when the task names requirement,
  constraint or scenario IDs the decision serves; IDs are never invented. Every record cited is also in `depends_on`
  (D-S2-01 is an S3 entry record; before D-F4-01, cite the requirement, not the scenario).
- `decision_owner` (optional): the customer-side role owning the decision, or an opaque reference; never a personal name
  unless that person is an acceptor.

**Decision record:**

```yaml
decision: D-XX-00
chosen: <option>                 # decision with parts: {A: <option>, B: <option>}
rejected: [{option: <option>, reason: "<D rule | not selected | appraisal>: <one line>"}]   # decision with parts: add part: <letter> (optional key)
rule_fired: <S rule | default>   # decision with parts: {A: S2, B: default}
benefit: "<H|M|L>: <drivers met>"
effort: <XS-XL> (assumption)
time: "<n to m weeks> (assumption): <critical path>"
run_cost: {uae: "<marker | owner-contract: ref | unknown (OQ-n)>", ksa: <same>}
licence_cost: {uae: <same>, ksa: <same>}
risk: "<H|M|L>: <main risk>"
residency:
  uae: {facets_in_scope: [<facets>], verdict: <value>, meets_requirement: <yes|no|open>}
  ksa: {facets_in_scope: [<facets>], verdict: <value>, meets_requirement: <yes|no|open>}
depends_on: [<decision ids>]
open_questions: [<OQ ids>]
# optional, only when they apply: satisfies: [<citations>]; decision_owner: <role or opaque reference>
```

Every field is required except the two optional ones, which are absent or well formed, never empty; no other key is
allowed. This holds for parts and one-line records; a not-applicable record adds only `open_question_details` with its reason
(`spec/s3-flow.md`) and, until M2b.1, `overrides` entries for interim floor waivers (section 10), and a fixture file's
`fixture: true` belongs to the file, not to a record.

**Decision with parts** (`spec/skill-format.md` section 5): the record is still one record. `chosen` and `rule_fired` hold
one entry per part, keyed by the part letter, for example `rule_fired: {A: S2, B: default}`; a rejected option names its
part in the optional key `part`. `residency` keeps one entry per country: the aggregate over the parts' chosen options under
section 2, worst value first, with `facets_in_scope` from D-F7-01 (a known `leaves-the-country` in any part decides; `unknown`
stands only for facets no fact evidences; `meets_requirement` likewise, `no` before `open` before `yes`). A part that touches
no hosted data adds nothing. With or without parts, a country held back is recorded as an open question
naming what is needed and an escalation (section 7); `residency` stays as section 2 derives it and a hold-back never changes it. A provisional choice is written `<option>, subject to OQ-<n>` in
`chosen`.
A not-applicable decision with parts takes a single `not-applicable` in `chosen` and in `rule_fired`, not one per part.

**One-line form:** the same fields as one YAML flow mapping, `{decision: ..., chosen: ..., ..., open_questions: []}`.

**Recommendation record** (never one-line; rationale in template 5.3): every decision record field, then `skill` (ID and
slug), `date` (YYYY-MM-DD), `status` (proposed, accepted or superseded; section 8), `supersedes` (earlier record or `none`),
`context` (two or three sentences), `drivers` (in priority order), `rationale`, `facts` (IDs with checked dates),
`assumptions` (each labelled), `open_question_details` (one per `open_questions` ID: `id`, `question`, `answer_from`,
`blocks`, `needed_by`), `consequences`, `revisit_when`, `escalations`, and `overrides` only when an exception is accepted.
An `overrides` entry (fields in section 8) always has `id` (`OV-<n>`, never reused), `subtype`, `status`, `reason`,
`option_recommended` (`"none: every option disqualified"` when none survived), `option_chosen`, `original_verdict`, `scope`,
`acceptor`, `acceptor_role`, `authority`, `accepted_on`, `evidence`, `residual_risk` (with H, M or L) and
`compensating_controls` (an empty list says why in `residual_risk`). It has the rest only when they apply: `part` (decision
with parts); `replaces` (when its selection takes effect, naming the earlier selecting entries for that part); `criterion`
(waiver or dispensation); `exception_record` (residency finding); `expiry` (required for a dispensation, a waiver of a
go-live, test-exit, rehearsal or hypercare criterion, or a waiver with a stated time limit, optional otherwise; a floor waiver
without one names its re-check trigger in `revisit_when`, or in `scope` on a not-applicable record); `legal_referral` (a
legal or regulatory constraint set aside). On an interim floor waiver both option fields read
`n/a: decision skipped (<reason>)`.

## 5. Capability switch

- **If you can fetch:** confirm each cited fact's excerpt is still at its source URL, and note the date. Always do this for
  residency facts the decision relies on. If the excerpt is gone or contradicted, stop using the fact and escalate.
- **If you cannot fetch:** cite each fact with its checked date and write "not re-verified in this run".

## 6. Common done check

- [ ] Every input has a value, a labelled assumption or an open question.
- [ ] `rule_fired` is set (one per part for a decision with parts); each rejected option has its reason.
- [ ] One residency row per option per country, five facets each, no blank cell (a decision that hosts nothing:
  `n/a: <reason>` per country instead).
- [ ] Required record fields filled, optional ones absent or well formed, no other key; in a design run `satisfies` is set
  on every record but a not-applicable one; every price is a marker, `owner-contract`, `unknown (OQ-n)` or, for a decision
  that hosts nothing, `n/a: <reason>`.
- [ ] No status, limit, price, date or residency behaviour without a fact marker.
- [ ] `depends_on` names only earlier decisions.
- [ ] Every owner hard limit was tested with the disqualify rules, one-line records included; no chosen option has a known
  breach, and a selection that rests on an unknown or crossing figure is marked provisional.

## 7. Common escalations

- An option breaks a country's requirement and no other option fits.
- A verdict is `unknown` on a facet in scope and the design cannot wait.
- A fact the decision depends on is unverified, illustrative or past its re-check date.
- Contract prices are needed to choose between options.

## 8. Acceptance and waivers

An unknown or unconfirmed residency fact gets the verdict "not confirmed" (recorded as unknown); an accepted storage
exception (section 2 item 5) is the one case where a counted acceptance changes the stored facet. Only a named person at the
customer can accept it, in writing, for that country, stating the date and exactly what is accepted; more generally, only a
named person at the customer, in writing, can accept a risk, an assumption kept as a labelled assumption (never a delivery
estimate, section 4), an unconfirmed
residency fact or a preview feature, or waive or override a criterion or rule, and the solution architect, the build team,
the vendor and the delivery lead never can (owning or treating a risk is not the same as accepting it); the solution
architect may accept an ADR itself (status accepted), but a risk, an assumption (a derived figure included; a delivery
estimate is none, section 4), an unconfirmed
residency fact, a preview feature, a waiver, an override or a dispensation that the ADR records or relies on still needs a
named person at the customer to accept it in writing, and that acceptance must match the item and be current. An acceptance
covers only the facts it names (a general rule accepting exceptions names none; section 2, item 5), and is re-checked when Microsoft confirms or changes a named fact or its re-check date
passes.

Where two first-party pages give different values for one fact, the value stays unknown and both pages are shown.

A named person at the customer may accept in writing the risk of using a preview feature in production, stating the date, the exact
scope and, where it applies, the country; without that acceptance a preview feature is not recommended for production.

A client may waive an unmet go-live or test-exit criterion, a skipped or failed rehearsal, or an unmet hypercare exit
criterion, including a residency criterion, when a named person at the customer gives the waiver in writing with its date, its exact
scope and a re-check date; the solution architect never waives for the client.

Every accepted override, waiver or dispensation is one entry of the recommendation record's `overrides` list (appraisal
template 5.3), at the decision where it arises; a decision may carry several, each authorised on its own. An entry holds
`id`, `subtype`, `part`, `status` (accepted, expired or replaced), `replaces`, `reason`, `option_recommended`,
`option_chosen`, `original_verdict` (the findings set aside, copied word for word: an override never changes a verdict),
`criterion`, `scope`, `exception_record`, `acceptor`, `acceptor_role`, `authority`, `accepted_on`, `evidence`,
`residual_risk` (which D-F5-02 takes into its log; the written acceptance covers it), `compensating_controls`, `expiry` and
`legal_referral`. An effective entry is accepted and not past its expiry. An entry's selection takes effect when every
finding against its option for that part is set aside by an effective entry.

- A request not yet accepted is an open question on the decision, never an entry, and blocks readiness; it never moves
  `chosen`, which stays the current selection. A refused request closes the open question with the reason.
- A selection changes only when it takes effect (several entries may name the same option); then `chosen` holds it, the
  option it replaces moves to `rejected` (the recommended one as `not selected: accepted exception <id>`) and downstream
  records are stale. Until then the earlier selecting entries stay effective; when it takes effect, its completing entry
  lists them in `replaces` and each becomes `replaced`, never revives and reopens nothing when its own expiry passes.
- When the run date passes the `expiry` of an effective entry it is `expired` and the decision is reopened; `chosen` may keep
  the stale value until the decision is re-taken, never counting towards readiness.
- A residency finding is set aside only by a D-F7-03 record, existing at acceptance, that chose (C) or (D) for that country,
  facet, destination and scope, names its signer, and is within its review date and before its re-check trigger fires
  (`exception_record`).
- A floor, or an option a floor removed, is set aside by a written waiver from a named person at the customer (OD33 (3)); the
  waiver and its context define its scope and whether it is time-limited, and a stated time limit is its `expiry`. A
  time-limited exemption from an estate standard is a dispensation (OD33 (3)); one without a time limit is a waiver. Either
  is accepted in writing by a named person at the customer with design-authority rights in the D-F3-01 record; a board
  decision, or a vendor or partner member's vote or signature, accepts nothing. Setting aside any legal or regulatory
  constraint, whatever the subtype, is referred to the client's legal function for confirmation (not legal advice).
- A set-aside rule or floor stays visible against its decision while the decision stands.

A role in `decision_owner`, a confirmer of a derived figure, an ADR status or a proof-of-concept plan never confers
acceptance authority.

## 9. Engagement record

An engagement's state lives outside the model in typed files, each the artefact of exactly one owning decision: requirements
(`REQ-nnn`), constraints (`CON-nnn`), workload and data inventory, D-S2-01; quality scenarios (`QAS-nn`) with their
availability, recovery and performance targets, D-F4-01; the ASR set and `asr` flag, D-F4-05; components, D-S3-05; archetype
and capability modules, D-S3-06 (these three designed at M2b.1); decision records with `satisfies`, each decision; the risk,
assumption and acceptance log, D-F5-02. A step appends only to its own decision's file; any other copy is written from the
owner's file, never edited where copied. The record also holds the open-question register and the engagement ledger (phases
run, release tag, practice IDs), and from M2b.1 the lesson log; their owners, placement and the KB bridge are set at M2b.1.

- **Slices:** a step receives at most ten records; a larger set goes as slices (by component, `asr`, requirement type or
  country), never whole.
- **Handling:** when the source material's handling rules are unknown, nothing is processed outside the client's own
  environment. The record is client data, classified under D-F6-01, and never sits in the library repository, its snapshot
  or the KB instruction folders.
- **Personal data:** two kinds of personal name and nothing else: acceptors' names, and the names of the development
  manager and the project manager, who are people recorded with their confirmations, acceptances and approvals of delivery
  estimates (section 4) and only there; this changes no customer acceptance rule (section 8). `decision_owner` and every
  other confirmer (for example of a derived figure) is a role or an opaque reference, never a personal name unless that
  person is an acceptor; contact details stay in the customer's own directory.
- **Unattended runs** write open questions and stop at intake; they never infer countries or data classes and never create
  lesson-log entries (they record an open question for the next owner review).

**Workload figures** (D-S2-01 record), each with its unit and time window: users per population; peak concurrency; peak
periods; transaction or message rates; payload sizes (typical, largest); burst or peak factor; message retention or replay
window; fan-out (consumers or subscriptions per message); request amplification (calls or actions per business transaction);
execution concurrency and duration per run; entity backlog (items waiting at peak); data volumes; growth over a stated
period. Each is **stated** (source and date), **derived** (a labelled assumption with a confirmer, accepted only under
D-F5-02; the derivation names its inputs and shows every ratio, for example a peak rate from a daily volume, a peak-hour
share and a burst factor) or **unknown** (`unknown (OQ-n)`). A rule compares known figures with its limits, alone or combined
in matching units and windows and by processing model (for example requests = rate x amplification; a consuming queue does
not accumulate rate x retention), labelled an estimate where demand is not exact: a breach that known figures show still
disqualifies, a comparison that needs an unknown figure becomes an open question, and a selection that depends on it is
marked provisional. No default volume is written in. Availability, recovery and performance targets come only from D-F4-01. A
derived figure may drive tier and licence options as a labelled assumption; copying or accepting it never makes it a D-F4-01
target.

## 10. Floors

Beside the residency check, while a floor's condition holds, an option that fails it is disqualified and the bound decision
must give the record it requires. Floors depend on audience and data class, never on an archetype; field names come with the
record schema at M2b.1, and until then a floor is checked on the bound decision's record. Conditions read the D-S2-01 record
and the records named.

- `FLOOR-identity` (D-A2-02). Condition: the requirements record names at least one user population. Every population has
  an identity record with a stated authentication strength.
- `FLOOR-encryption` (D-A8-02). Condition: the design holds a data store (the stores of D-P1-04, D-P2-07 and D-A7-02). Every
  store names encryption at rest and key management.
- `FLOOR-audit` (D-A8-03, D-A9-01). Condition: a component holds data that D-F6-01 classifies above the client's lowest
  (public) class. Each such component has its own audit judgement citing its record; `logged` in `facets_in_scope` alone does
  not meet it.
- `FLOOR-backup` (D-A9-03). Condition: the design holds a data store, Dataverse included. Every store has a backup and
  recovery record.
- `FLOOR-edge` (D-A1-04, D-P3-03). Condition: a component is internet-facing. There is an endpoint inventory and an edge
  record per endpoint; a portal has a Power Pages exposure record.
- `FLOOR-accessibility` (D-F4-01 D6). Condition: the audience includes the public. An accessibility standard is named, or an
  open question.
- `FLOOR-card-data`. Condition: the requirements record has payments in scope. No card data is stored, processed or logged
  (logs, telemetry and failure paths included) outside a payment provider's hosted page or tokenisation. D-A8-04 states the
  condition as a baseline control; the check also binds D-A9-01 (telemetry) and the failure-path decisions such as D-A3-04
  (dead-letter content) and flow run history; the owning decision is settled at M2b.1.

A floor-bound decision is never not-applicable while its condition holds; this takes effect when the S3 flow amendment passes
gate D at M2b.1. Until then `spec/s3-flow.md` "Steps that do not apply" stands, and when it skips a floor-bound decision
whose condition holds, the run records "floor evidence missing: <floor ID>" as an open question for D-S3-04, never as passed.
It is resolved only by the floor's record or a written waiver, never by accepting the open question; such a waiver is an
`overrides` entry on the skipped decision's not-applicable record (its option fields read `n/a: decision skipped (<reason>)`), which the
roll-up lists for D-S3-04; it needs no recommendation record or ADR until the skipped decision is taken at M2b.1. Unknown
applicability (for example whether a component is internet-facing) stays an open question. A floor is set aside only by a
written waiver from a named person at the customer (section 8, OD33 (3)), never by a profile or a depth; a waiver with a
stated time limit carries `expiry`, one without names its re-check trigger, and the waiver stays visible against the
decision. Candidates for M2b.1, not yet floors: least-privilege authorisation and privileged access; workload identities and
secrets; transport encryption; Power Platform connector and data-loss-prevention governance; retention and deletion.
