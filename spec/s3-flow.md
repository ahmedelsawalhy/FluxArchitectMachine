# S3 "Design a solution": flow outline

Status: locked at M1.3 (taxonomy lock); the final flow is built in M6. Amended under owner decision OD42 item 2
(2026-12-16): the step 13 entry condition admits a country whose own D-F1-04 verdict is proceed when the other country's
re-scope is country-confined. Amended under owner decisions OD42 item 3, OD43 items 3 and 4 and OD44 items 3 and 4
(2026-12-16): the "Late client acceptance" loop-back; the "Later-step answer" loop-back closes an open residency item
that a later step's record answers. Decision IDs are from
`spec/decision-catalogue.md`; skill IDs from `spec/vocabulary.yml`.

S3 is a routing table. Each step runs as one sub-agent that loads the common file once and the decision sections its row
names, takes those decisions, and returns short decision records. S3 keeps only the records.

## Steps

Entry to S3: a requirements record from S2 (D-S2-01, D-S2-03) or, failing that, the brief with gaps labelled. These two are
the only entry records.

| # | Step | Owning skill: decisions | Entry condition |
|---|---|---|---|
| 1a | Framing, targets and appraisal rule | F1: D-F1-01, D-F1-02, D-F1-03; S3: D-S3-01; F4: D-F4-01, D-F4-02; F5: D-F5-01 | Requirements record |
| 1b | Data governance and residency per country | F6: D-F6-01, D-F6-02, D-F6-03; F7: D-F7-06, D-F7-01, D-F7-05, D-F7-02 (reads C1, C2, sector overlay) | Countries in scope named |
| 1c | Operating model, team and cost basis | F3: D-F3-01, D-F3-02, D-F3-03; F2: D-F2-03 | Team, partner and agreements known or labelled unknown |
| 1d | Security baseline and platform guardrails | A8: D-A8-04, D-A8-01; P6: D-P6-05, D-P6-02, D-P6-06, D-P6-03 | 1a to 1c records |
| 2 | Platform choice | P1: D-P1-01 to D-P1-07; F2: D-F2-01 | Step 1 records |
| 3 | Identity | A2: D-A2-01 to D-A2-05; P3: D-P3-01 | Step 2 records |
| 4 | Data | P2: D-P2-01 to D-P2-04, D-P2-07, D-P2-08, D-P2-09, D-P2-05, D-P2-06; A7: D-A7-02; A6: D-A6-01 to D-A6-04; P3: D-P3-02 | D-P1-04 |
| 5 | Networking and connectivity | A1: D-A1-01, D-A1-02, D-A1-03 | Systems to reach listed in the requirements record |
| 6 | Integration | A3: D-A3-01 to D-A3-06; P4: D-P4-01, D-P4-02, D-P4-05, D-P4-03; A4: D-A4-01, D-A4-04 | Interfaces listed in the requirements record |
| 7 | AI | A5: D-A5-01 to D-A5-05; P5: D-P5-01 to D-P5-05, D-P5-07, D-P5-06; A4: D-A4-02, D-A4-03; P4: D-P4-04 | D-P1-03 names an AI use case |
| 8 | Hosting | P3: D-P3-03, D-P3-04; A1: D-A1-04; A7: D-A7-01, D-A7-03; P6: D-P6-01, D-P6-04 | Components from steps 2 to 7 |
| 9 | Security | A8: D-A8-02, D-A8-03 | Steps 3 to 8 records |
| 10 | Operations and resilience | A9: D-A9-01 to D-A9-04 | Steps 4 to 9 records |
| 11 | ALM | X1: D-X1-01 to D-X1-05 | D-P6-01, D-A1-01 |
| 12 | Cost-benefit roll-up | F2: D-F2-02, D-F2-04, D-F2-05; F5: D-F5-02; F1: D-F1-04 | Every applicable step has a record |
| 13 | ADRs, review and readiness | F5: D-F5-03; F7: D-F7-03, D-F7-04; F4: D-F4-03, D-F4-04; S3: D-S3-03, D-S3-04 | D-F1-04 is proceed, overall or for a country whose other country's verdict is a country-confined re-scope (F1 D-F1-04 scope; owner decision OD42 item 2); the row then runs over the whole design and the held country's dependent scope stays held (D-S3-04 option (c)) |


A row is one sub-agent. It takes the decisions in the order shown and receives the earlier records its decisions read. Outside the table: D-S3-02 (loop-back) can be taken at any step, and F7 takes D-F7-03 whenever
a loop-back needs an exception or an open request asks to set aside a residency finding (appraisal template 5.3), when a
compliant option exists as well as when none does; D-S2-02, D-F3-04 and the S1, S4, S5 and S6 decisions belong to other
phases.

Every step judges its options against D-F7-01 and D-F7-02 for each country separately. Anything outside the country is
`leaves-the-country`, so a KSA workload in a UAE region leaves the country; a solution serving both countries needs a
verdict for each.

### Step order rule

**A decision's inputs come only from earlier steps.** Each decision ID in a decision's key inputs (catalogue) or in its
record's `depends_on` must be an entry record or appear earlier in this table: in an earlier row, or earlier in the same
row. A breach is a design error, not a loop-back. Lint check: expand each row into its ordered list ("X to Y" means every
ID between); fail on any input that is neither an entry record nor earlier, on a skill absent from the vocabulary, and on a
decision placed in no row, in two rows, or in a row and the outside list.

## Decision record

Each decision returns the decision record of `spec/appraisal-template.md` section 5.1, with exactly its field names and
shapes: every required field, the optional fields `satisfies` and `decision_owner` where the template's rules call for them,
and no other key; the template wins on any difference. The full options table is drawn up only when two or more options
differ materially; otherwise `rejected` may be empty, but every other required field is filled. In a design run `satisfies`
is required on every record except a not-applicable one, and each record it cites is in `depends_on`, so the step order rule
below holds for it too (D-S2-01 is an entry record).

```yaml
decision: D-A3-03
chosen: <option>                  # decision with parts: {A: <option>, B: <option>}
rejected: [{option: <option>, reason: "<D rule | not selected | appraisal>: <one line>"}]   # decision with parts: add part: <letter>
rule_fired: <S rule id | default>   # decision with parts: {A: S2, B: default}, one entry per part
benefit: "<H|M|L>: <drivers met>"
effort: <XS|S|M|L|XL> (assumption)   # vocabulary effort_scale; an assumption until M2
time: "<low to high weeks> (assumption): <critical path>"
run_cost: {uae: <cost>, ksa: <cost>}
licence_cost: {uae: <cost>, ksa: <cost>}
risk: "<H|M|L>: <main risk>"
residency:
  uae: {facets_in_scope: [<facets>], verdict: <residency value>, meets_requirement: <yes|no|open>}
  ksa: {facets_in_scope: [<facets>], verdict: <residency value>, meets_requirement: <yes|no|open>}
depends_on: [<decision IDs from earlier steps>]
open_questions: [<OQ-n>]          # ids only; the details are in open_question_details
# optional (template 5.1), only when they apply, never empty:
# satisfies: [<REQ-nnn | CON-nnn | QAS-nn | FLOOR-name | "derived: D-XX-nn">]; decision_owner: <role or opaque reference>
```

Costs are per country because prices depend on each country's region. A country with no workload is `not-in-scope` in the
cost and residency fields. A `<cost>` is a register fact marker with quantity and period (`{{F:F-<AREA>-<NNN>}} x 4 per
month`), `owner-contract: <reference>`, or `unknown (OQ-<n>)`; never an estimate. `facets_in_scope` comes from D-F7-01; `verdict`
is the worst value among them; `unknown` is an open question with an owner. `open_questions` lists ids only; their details are in `open_question_details`
(template 5.3), which S3 collects into one list. `depends_on` lists only records actually used, so loop-backs are traceable.

**Step 12 roll-up**, computed from the records:

- Cost per country: the sums of `run_cost` and `licence_cost`. Any `unknown` makes a total incomplete; it then lists the
  open questions instead of a figure.
- Effort: records per size. Time: the longest `depends_on` chain, adding low and high `time`.
- Benefit against cost: records with benefit L and effort L or XL go to D-F2-05 and D-F1-04.
- Risk: every H `risk` and open question goes to D-F5-02.
- Residency: `meets_requirement: no` is a disqualifier; `open` never removes an option (owner decision OD40): the option
  stands with its open question, a named customer person may accept the risk in writing (common file section 8), and the
  open item goes to D-F7-04 and D-S3-04.

## When the flow loops back

S3 takes D-S3-02 when a step finds a disqualifier that an earlier record caused.

- **Residency.** Every option a step has is `meets_requirement: no` for one country, judged on its facets in scope. S3 follows `depends_on` to the earliest cause, usually D-F7-05, D-F7-02, D-P1-01, D-P1-03 or D-A5-01,
  and re-runs that step without the disqualified option. If no compliant option exists, F7 takes D-F7-03 and a named client owner accepts the exception in writing (common file section 8).
- **Budget.** The roll-up exceeds the D-F1-03 envelope: S3 re-runs the step holding the largest cost item with its
  next-best option, or F1 re-scopes (D-F1-04).
- **Policy gap.** A step selects a connector or an AI feature that the step 1d policy does not allow (D-P6-02 deny by default; D-P6-06 cross-tenant connections off unless named; D-P6-03 AI and cross-border features off unless enabled):
  S3 re-opens D-P6-02, D-P6-03 or D-P6-06 with the addition and re-runs only the records that cite the re-opened decision, from the step that selected the addition. An addition that moves data
  across a country border is a residency exception: F7 takes D-F7-03 and a named client owner accepts the exception in writing (common file section 8) before the setting is enabled.
- **Late fact change.** Every record citing the fact in a cost field, or naming a service it covers, is re-opened.
- **Late client acceptance.** A written client acceptance that bears on a residency verdict or hold is a client input,
  not a register fact, so the late fact change rule does not cover it: a first or second acceptance of accepted storage
  exceptions (common file section 2, item 5), or a qualifying acceptance under the OD13 release predicate (common file
  section 1, Gates item 5). When such an acceptance arrives after the decisions that would read it have run, or is withdrawn, or
  stops being current (common file section 8: its review date passes or a re-check trigger fires), S3 assesses that acceptance on
  its own and re-opens the decisions it bears on. What the acceptance covers is limited to its own country; the
  reassessment is not: S3 re-opens the decisions it bears on for that country and, where a re-opened record is a shared
  dependency that another country's records rely on (a shared environment, store or component), every record of the
  other country downstream of it, and re-runs the records downstream of them that cite them, in step order. From the
  moment the acceptance arrives, is withdrawn or stops being current, no earlier readiness result (D-S3-04) that read an
  affected record is relied on until it is re-taken. If, after the re-run, step 13 no longer meets its entry condition
  (for example D-F1-04 now gives an engagement-wide re-scope), S3 records that the earlier readiness result cannot be
  relied on pending a new run in which step 13 is admitted. No record gains a `depends_on` on a later step: each
  re-opened decision reads the acceptance as a client input at its own step, as if it had been on file, and F7 records
  the storage result under D-F7-03 when step 13 runs or runs again. Going live is not released by any of these
  acceptances; it keeps its own route (common file section 8, go-live waiver). The decisions re-opened:
  - a first storage acceptance: D-F7-05 and D-F7-02 (step 1b) and every step record whose stored facet rests on the
    exceptions it names, whose residency check reads it as client evidence on file; then D-F5-02 (the hold it ends or
    that returns), D-F1-04 (D6 and S4) and, where step 13 runs, D-F7-03 ((F) or the default), D-F7-04 and D-S3-04;
  - a second storage acceptance: no facet is reassessed, because the first acceptance still counts the stored
    requirement as met; D-F5-02 (the outstanding action condition it carries clears, or returns on withdrawal);
    D-F7-03 records it, or the build or release held again with its outstanding action condition, and D-F7-04 and
    D-S3-04 are re-taken. It covers building, releasing or both only as it states: an acceptance of building is never
    read as one of releasing;
  - a qualifying acceptance: D-F5-02 (the hold-back it releases or that returns), D-F1-04 for that country and, where
    step 13 runs, D-F7-03 (the cover status of an (E) record whose exception it names) and D-F7-04, and D-S3-04; no
    facet, verdict or `meets_requirement` changes.
- **Client-stated site record.** A client-stated site record (common file section 2, item 3 (c); owner decision OD45) is
  a client input, not a register fact, so the late fact change rule does not cover it. The event is any of: a statement
  recorded after the decisions that would read it have run; a statement replaced by a new one; a statement made invalid
  by a re-ask trigger (the site, its configuration or its ownership changes, or a later answer or source contradicts it;
  a change to the whole site invalidates every statement under it). From the moment of the event, no verdict, selection
  or readiness result (D-S3-04) that rests on an affected statement is relied on until it is re-taken. S3 re-opens
  D-F7-05 (step 1b) and every step record whose path or facet value rests on the statement (for example D-S5-04 and
  D-S5-02), then D-F5-02 (a hold-back the record released, or one that returns), D-F1-04 for each affected country and,
  where step 13 runs, D-F7-04 and D-S3-04. The reassessment covers every country whose records use the affected
  configuration (a shared site, store or component included) and re-runs the records downstream of the re-opened ones
  that cite them, in step order. The earlier statement stays in the inventory with its validity state (replaced or
  invalid), the reason and the date, and each re-taken record shows the earlier evidence and why it no longer holds. No
  record gains a `depends_on` on a later step: each re-opened decision reads the inventory as a client input at its own
  step.
- **Later-step answer.** When a later step's record settles a placement that an earlier record left open with an open
  question naming that later decision (P5 D-P5-03 part A D1 and P3 D-P3-04 D1 name D-A7-01, which chooses the back-end
  or API host at step 8), S3 re-takes the earlier record's residency check after that step, for that data path only,
  taking the host and region from the later record as the configuration (common file section 2 item 3 (a)), and closes
  or keeps the open question on what that check finds. No record gains a `depends_on` on the later step, as under "Late
  client acceptance". S3 then re-runs the records downstream of the earlier record that cite it, in step order.
- Re-runs touch only steps downstream of the re-opened decision. After two loop-backs on the same disqualifier, S3 stops
  and escalates to the owner.

## Steps that do not apply

For each decision D-S3-01 marks not applicable, S3 writes a record with `chosen: not-applicable` and
`rule_fired: not-applicable`, and loads no skill. `benefit`, `effort`, `time` and `risk` are `n/a`; costs and both
residency entries are `not-in-scope`; `open_questions` is empty; the optional `satisfies` and `decision_owner` are
omitted. The reason is the single entry in `open_question_details`
(`id: not-applicable`, `question` stating why). A not-applicable decision written in parts takes a single `not-applicable`
in `chosen` and in `rule_fired`, not one per part. Until M2b.1 a not-applicable record may also carry an `overrides`
entry for a written waiver of a floor whose bound decision was skipped (common file section 10). The roll-up skips these
records, except that it lists every such waiver for D-S3-04. Typical cases:

- No AI use case: step 7 is dropped; D-P6-03 in step 1d still runs, because AI features can be on by default.
- No Azure components: Azure decisions in A1, A7 and A9 are dropped, except D-A1-03 when on-premises systems are reached.
- No Dataverse: P2 is dropped. No Azure stores: D-A7-02. No analytics: A6. No Dynamics 365: D-P1-05.
- No external users: P3 and D-A2-05 are dropped.

Steps 1a to 1d, 2, 9 and 12 always run. Step 13 is mandatory whenever its entry condition holds and D-S3-01 never drops
it; when the condition does not hold, no readiness result is issued. Residency (step 1b) is never dropped.

## Load-token rule

S3 passes records, never skill bodies or the full requirements text. A step's sub-agent loads the common file once and,
per decision in its row, only that decision's section (body subsection or per-decision reference) and any reference or card
it names. Budgets: `spec/test-method.md` section 6; run ceiling arithmetic: `spec/budget.md` section 3.
