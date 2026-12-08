# Appraisal and recommendation record (F5 template, frozen)

Version 1.2, frozen at M0 (1.1: one record shape shared with S3, the one-line form, and the residency rule that anything
outside the country leaves it; 1.2: the verdict counts only the facets in scope for the requirement). Every design decision in every skill uses this template, so decisions can be compared and
rolled up by S3. A change needs a gate D review and a new version number. Names come from `spec/vocabulary.yml`; fact rules
from `spec/facts-schema.md`. The working summary that skills load at run time is `common/library-common.md`; where the two
disagree, this template wins and the common file is corrected.

The appraisal weighs benefit against effort, time and cost, and states residency per country. It is filled after the
decision rules have narrowed the options and the residency check has been run.

**When the full appraisal is needed.** Fill the options table (section 1) and the recommendation record (section 5.3) only
when two or more options survive the disqualify rules and they differ materially: in benefit, build effort, risk, a
country's verdict or `meets_requirement`, or a cost difference that F5's scoring rule (D-F5-01) counts. Otherwise the
decision ends with the one-line record (section 5.2). The residency check (section 3) is run in both cases.

## 1. Options table

One row per option that survived the disqualify rules. Disqualified options are listed under the table with the rule that
disqualified them.

| Option | Benefit | Build effort | Time to deliver | Run cost | Licence cost | Risk | Residency fit |
|---|---|---|---|---|---|---|---|
| *name* | H / M / L: drivers met | XS to XL (assumption): basis | weeks, range (assumption): critical-path item | UAE and KSA: price cell × quantity per month | UAE and KSA: price cell or "none needed": fact | H / M / L: main risk | UAE: verdict; KSA: verdict |

How to fill each column:

- **Benefit**: High, Medium or Low against the decision drivers named in the record, followed by the drivers the option meets.
  Benefit is judged against the drivers, not against product features.
- **Build effort**: a size from `effort_scale` in the vocabulary (XS up to 2 person-days, S 3 to 10 person-days, M 2 to 6
  person-weeks, L 6 to 12 person-weeks, XL more than 12 person-weeks; split XL options if possible). Always followed by
  "(assumption)" until M2 calibrates the scale, then a short basis.
- **Time to deliver**: elapsed weeks as a range, labelled as an assumption, naming the item on the critical path (licence
  purchase, region access, security review). Effort and time differ: two person-weeks may take six weeks to deliver.
- **Run cost** and **Licence cost**: given per country, because prices depend on each country's region. Built only from
  price cells (section 2). Show the arithmetic: unit price × quantity = monthly figure. Never add figures in different
  currencies; show them side by side. A country with no workload is written "not in scope".
- **Risk**: High, Medium or Low and the main risk in a few words (delivery, operational, vendor status, skills).
- **Residency fit**: the per-country verdicts from section 3, UAE and KSA separately, even if the workload is in one country
  (write "not in scope" for a country with no workload).

## 2. Price cells

A price in a cell is one of three things, and nothing else:

1. **List price from the register**: the marker `{{F:F-<AREA>-<NNN>}}` of a `list-price` fact. Rendered, it shows amount,
   currency, unit, region, as-of date, fact ID and checked date. The quantity and arithmetic sit next to it.
2. **Owner input**: "contract price, owner input, <amount> <currency> <unit>, given <date>". Contract prices are never stored in
   the register; they come from the owner for the engagement.
3. **Unknown**: `unknown (OQ-<n>)`, with the open question in the record: which price, which region, which unit.

A number with no fact or owner input behind it is invalid, however likely it looks. A free or included item is still a fact
("included in <licence>" with a marker).

## 3. Residency fit per country

For each option, one row per country. Facet values are the vocabulary residency values, taken from the option's residency
fact; the fact ID goes in the last column. All five facets are recorded; only the facets in scope decide.

| Option | Country | Stored | Processed | Logged | Backup or DR | Support access | Facets in scope | Verdict | Meets requirement | Fact |
|---|---|---|---|---|---|---|---|---|---|---|

- Anything outside the country is `leaves-the-country`: a region in the other country, a Microsoft geography or data zone
  spanning more than one country, or a global service. A KSA workload placed in a UAE region is `leaves-the-country` for
  KSA, and the reverse.
- `in-country-with-exceptions` means the data stays in the country except for named exceptions, each recorded with the
  setting that controls it.
- **Facets in scope** are the facets the country's requirement covers, as D-F7-01 sets them for the data class (for example
  stored and processed, and perhaps logged). They are never assumed; if D-F7-01 does not state them, stop and ask.
- **Verdict** is the worst value among the facets in scope, in this order from worst: `leaves-the-country`, `unknown`,
  `in-country-with-exceptions`, `in-country`. A facet out of scope is recorded but does not change the verdict.
- **Meets requirement** is yes, no or open, against the requirement F7 set for that country's data (for example "must stay in
  the country" or "in the country, listed exceptions allowed"), judged on the facets in scope only. Open always carries an
  open question. `no` disqualifies the option for that country (rule D1). A country with no workload is written
  `not-in-scope` in place of its residency entry and its costs.
- If an option has no residency fact, every facet is `unknown` and one open question covers the option.

## 4. Writing an unknown

Write `unknown (OQ-<n>)` in the cell. Never leave a cell blank, and never write "TBD", "probably", "should be fine" or a
guess. Each open question in the record states: the question, who can answer it (owner, client, legal, Microsoft), what it
blocks, and by when it is needed. "n/a" is allowed only with a reason ("n/a: no licence needed for this option, see
{{F:F-<AREA>-<NNN>}}").

## 5. Records

There is one record shape. The **decision record** (5.1) is what every decision returns and what S3 passes between steps.
The **recommendation record** (5.3) is the decision record plus the ADR fields, so the decision record is a strict subset of
it with the same field names. S3 uses the decision record unchanged.

### 5.1 Decision record

```yaml
decision:        # decision ID from spec/decision-catalogue.md, for example D-A3-03
chosen:          # the option chosen
rejected:        # every option not chosen, whether disqualified or out-scored
  - option:      # option name
    reason:      # the disqualify rule (D1, D2 ...), "not selected" or "appraisal", and one line
rule_fired:      # select rule ID (S1, S2 ...) or default; not-applicable only in an S3 record for a decision that does not apply
benefit:         # H | M | L: drivers met (section 1)
effort:          # vocabulary effort_scale size, followed by "(assumption)" until M2
time:            # elapsed weeks as a range, "(assumption)": critical-path item
run_cost:        # per country, because prices depend on the region; each value is one of:
                 # register fact marker with quantity and period | owner-contract: <reference> | unknown (OQ-n)
  uae:
  ksa:             # a country with no workload is written not-in-scope
licence_cost:    # as run_cost, per country
  uae:
  ksa:
risk:            # H | M | L: main risk
residency:       # per country; a country with no workload is written not-in-scope
  uae: { facets_in_scope: [], verdict: , meets_requirement: }   # facets_in_scope from D-F7-01; verdict: worst value
  ksa: { facets_in_scope: [], verdict: , meets_requirement: }   # among them; meets_requirement: yes | no | open, on them only
depends_on: []   # decision IDs whose records this one used: only from earlier S3 steps or earlier in the same skill
open_questions: []   # OQ ids; each is defined in open_question_details (5.3) or in the S3 run's question list
```

Every field is required. `benefit`, `effort`, `time`, the costs and `risk` describe the chosen option; the options table
(section 1) holds them for the others when a full appraisal was needed. `owner-contract: <reference>` points to the owner input
of section 2 (amount, currency, unit, date given); the S3 roll-up reads the amount from that input.

### 5.2 One-line form

For a choice with no material difference (see the top of this file), the decision record is one YAML flow mapping with the
same fields:

```yaml
{decision: D-A3-02, chosen: Logic Apps Standard, rejected: [{option: Logic Apps Consumption, reason: "not selected: S4 needs no private connectivity, D-A1-03 requires it"}], rule_fired: default, benefit: "M: private connectivity", effort: S (assumption), time: "2 to 3 weeks (assumption): network review", run_cost: {uae: unknown (OQ-5), ksa: not-in-scope}, licence_cost: {uae: unknown (OQ-5), ksa: not-in-scope}, risk: "L: known pattern", residency: {uae: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}, ksa: not-in-scope}, depends_on: [D-A3-01, D-A1-03], open_questions: [OQ-5, OQ-6]}
```

### 5.3 Recommendation record

The decision record plus the fields below. It feeds an ADR: title from `decision`, context from `context` and `drivers`,
decision from `chosen` and `rationale`, consequences from `consequences`, `residency` and the options table. ADRs are
append-only: a changed decision gets a new record that supersedes the old one.

```yaml
# every field of 5.1, then:
skill:               # ID and slug, for example A3 azure-integration-messaging
date:                # YYYY-MM-DD
status:              # proposed | accepted | superseded (accepted only by the owner or client)
supersedes:          # earlier record, or none
context:             # two or three sentences
drivers: []          # what the decision must achieve, in priority order
rationale:           # benefit against effort, time and cost, in two or three sentences
facts: []            # fact IDs cited, with checked dates
assumptions: []      # each labelled, each checkable
open_question_details: []   # id, question, answer_from, blocks, needed_by; one per id in open_questions (S3 adds the not-applicable reason)
consequences: []     # what follows, good and bad
revisit_when: []     # conditions that reopen the decision
escalations: []      # items that need the owner now
```

## 6. Worked mini example

Uses the example facts in `facts/examples/`. F-AZ-002 is an **illustrative** record, not a finding; real residency values come
from M1.2. Decision: messaging service between Power Platform and Azure for invoice approvals raised in Dataverse and posted to
a finance system, with workloads in the UAE and in KSA. D-F7-01 puts stored and processed in scope in both countries (an
example). In the skeleton, D2 removed Event Grid (invoices must be processed in order, and its ordering fact
{{F:F-AZ-003}} says order is not guaranteed); Event Hubs was not selected; S3 fired (business records, one confirmed
consumer: a queue). The team proposed a second consumer, so the topic is appraised too; the two differ in benefit and
effort, so the full appraisal applies.

| Option | Benefit | Build effort | Time to deliver | Run cost | Licence cost | Risk | Residency fit |
|---|---|---|---|---|---|---|---|
| Service Bus queue | H: once-only, ordered, dead-letter handling | S (assumption): one queue, one consumer | 2 to 4 weeks (assumption): network review | UAE: unknown (OQ-2); KSA: unknown (OQ-2) | UAE: unknown (OQ-3); KSA: unknown (OQ-3) | L: status {{F:F-AZ-001}} | UAE: in-country; KSA: unknown |
| Service Bus topic | M: serves a second consumer nobody has confirmed | M (assumption): subscriptions and filters per consumer | 3 to 5 weeks (assumption): network review | UAE: unknown (OQ-2); KSA: unknown (OQ-2) | UAE: unknown (OQ-3); KSA: unknown (OQ-3) | M: an unused subscription to run | UAE: in-country; KSA: unknown |

Disqualified: Event Grid topic (D2: ordering not guaranteed, {{F:F-AZ-003}}). Not selected: Event Hubs (S2 needs a stream
replayed from a point in time; invoices are not one).

| Option | Country | Stored | Processed | Logged | Backup or DR | Support access | Facets in scope | Verdict | Meets requirement | Fact |
|---|---|---|---|---|---|---|---|---|---|---|
| Service Bus queue | UAE | in-country | in-country | unknown | in-country-with-exceptions (geo-replication secondary region) | unknown | stored, processed | in-country | yes | F-AZ-002 |
| Service Bus queue | KSA | unknown | unknown | unknown | unknown | unknown | stored, processed | unknown | open | F-AZ-002 |
| Service Bus topic | UAE | in-country | in-country | unknown | in-country-with-exceptions (geo-replication secondary region) | unknown | stored, processed | in-country | yes | F-AZ-002 |
| Service Bus topic | KSA | unknown | unknown | unknown | unknown | unknown | stored, processed | unknown | open | F-AZ-002 |

The UAE logged and support-access values stay `unknown` and are recorded, but they are out of scope here, so they do not
change the UAE verdict.

```yaml
decision: D-A3-03
chosen: Service Bus queue, one namespace per country, subject to OQ-4
rejected:
  - { option: Event Grid topic, reason: "D2: invoices must be processed in order; ordering not guaranteed ({{F:F-AZ-003}})" }
  - { option: Event Hubs, reason: "not selected: S2 needs a replayable stream; invoices are not one" }
  - { option: Service Bus topic, reason: "appraisal: more effort for a consumer nobody has confirmed" }
rule_fired: S3
benefit: "H: no lost or duplicated invoices, ordering, dead-letter handling"
effort: S (assumption)
time: "2 to 4 weeks (assumption): network review"
run_cost: {uae: unknown (OQ-2), ksa: unknown (OQ-2)}
licence_cost: {uae: unknown (OQ-3), ksa: unknown (OQ-3)}
risk: "L: status {{F:F-AZ-001}}"
residency:
  uae: { facets_in_scope: [stored, processed], verdict: in-country, meets_requirement: "yes" }
  ksa: { facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open }
depends_on: [D-A3-01, D-F7-01]
open_questions: [OQ-2, OQ-3, OQ-4]
skill: A3 azure-integration-messaging
date: 2026-12-08
status: proposed
supersedes: none
context: Invoices approved in Dataverse must reach the finance system once each, in order. Workloads run in the UAE and KSA.
drivers: [no lost or duplicated invoices, per-country residency, low run cost]
rationale: Highest benefit for the least effort (S); a topic adds work for a consumer nobody has confirmed. Costs are open.
facts: ["F-AZ-001 checked 2026-12-08", "F-AZ-002 checked 2026-12-08 (illustrative)", "F-AZ-003 checked 2026-12-08 (illustrative)"]
assumptions: ["Effort sizes are assumptions until M2 calibration"]
open_question_details:
  - { id: OQ-2, question: "List prices for Service Bus in UAE and KSA regions", answer_from: register research, blocks: run cost, needed_by: design review }
  - { id: OQ-3, question: "Any licence needed beyond the Azure subscription", answer_from: register research, blocks: licence cost, needed_by: design review }
  - { id: OQ-4, question: "Is Service Bus offered in a KSA region, and where are its logs held", answer_from: Microsoft documentation, blocks: KSA verdict, needed_by: before build }
consequences: [Two namespaces to operate, one per country]
revisit_when: [OQ-4 answered, a second consumer confirmed, ordering no longer required]
escalations: [KSA residency open; the owner decides whether design may continue for KSA]
```
