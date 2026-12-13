# Appraisal and recommendation record (F5 template, frozen)

Version 1.3 (M2b.0, light gate D, under OD29); first frozen at M0. History: 1.1: one record shape shared with S3, the
one-line form, and the residency rule that anything outside the country leaves it; 1.2: the verdict counts only the facets
in scope for the requirement; 1.3: the optional fields `satisfies` and `decision_owner` in 5.1, the per-part comments on
`chosen` and `rule_fired` and an optional `part` key on a `rejected` item (the edit carried from the M2 entry decisions), the
optional `overrides` list of accepted exceptions in 5.3 with the rule that every override, waiver or dispensation needs a
recommendation record, required and optional fields marked, and ADR status told apart from acceptance of what the ADR
records. Every design decision in every skill uses this template, so decisions can be compared and
rolled up by S3. A change needs a gate D review and a new version number. Names come from `spec/vocabulary.yml`; fact rules
from `spec/facts-schema.md`. The working summary that skills load at run time is `common/library-common.md`; where the two
disagree, this template wins and the common file is corrected.

The appraisal weighs benefit against effort, time and cost, and states residency per country. It is filled after the
decision rules have narrowed the options and the residency check has been run.

**When the full appraisal is needed.** Fill the options table (section 1) and the recommendation record (section 5.3) only
when two or more options survive the disqualify rules and they differ materially: in benefit, build effort, risk, a
country's verdict or `meets_requirement`, or a cost difference that F5's scoring rule (D-F5-01) counts. Otherwise the
decision ends with the one-line record (section 5.2). The residency check (section 3) is run in both cases.

**When an override, waiver or dispensation is accepted**, the recommendation record (section 5.3) with an `overrides`
entry is required at the decision where it arises, independently of the options-table trigger above: even when only one
option survives, and even when the options do not differ materially. A request not yet accepted is an open question (5.3).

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
chosen:          # the option chosen; decision with parts: one entry per part, {A: <option>, B: <option>}
rejected:        # every option not chosen, whether disqualified or out-scored
  - option:      # option name
    reason:      # the disqualify rule (D1, D2 ...), "not selected" or "appraisal", and one line
    # part:      # optional: the part letter, for a decision with parts
rule_fired:      # select rule ID (S1, S2 ...) or default; decision with parts: {A: S2, B: default}, rule IDs scoped to
                 # the part; not-applicable only in an S3 record for a decision that does not apply (one, not one per part)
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
# Optional fields (1.3), written after the required ones only when they apply, never empty:
# satisfies: [<citation>, ...]            what the decision serves; forms and when it is required are below
# decision_owner: <role or opaque ref>    the customer-side role that owns the decision
```

**Required and optional fields.** Every field of the 5.1 payload is required except `satisfies` and `decision_owner`,
which are optional (version 1.3). A required field is always present and filled: with a value, `unknown (OQ-n)`, `n/a` with
a reason, `not-in-scope`, or an empty list where a rule allows one (`rejected` when no full appraisal was needed, apart from
D-F5-03 D6; `depends_on`; `open_questions`). An optional field is either absent or well formed; it is never present and
empty. No other key is allowed in the payload; the one optional key inside a field is `part` on a `rejected` item of a
decision with parts. Three shapes build on it, and nothing else does:

- the **recommendation record** (5.3) is the payload plus the 5.3 extension, its `overrides` list included where one applies;
- the **not-applicable record** (`spec/s3-flow.md`) is the payload, with the values that file sets, plus one 5.3 field,
  `open_question_details`, whose single entry holds the reason, and, until M2b.1, an `overrides` list only for written
  waivers of a floor whose bound decision was skipped (common file section 10). Such a record is still a not-applicable
  record: it needs no recommendation record and no ADR now; in its entries `option_recommended` and `option_chosen` read
  `n/a: decision skipped (<reason>)`. The recommendation record, and the ADR D-F5-03 D2 requires, are written when the
  skipped decision is taken (M2b.1);
- a **fixture file** (`tests/fixtures/upstream/`) is an envelope: its first key `fixture: true` belongs to the file, not to
  any record, and the records it carries follow these rules unchanged.

The rules hold for a decision with parts (`chosen` and `rule_fired` keyed by part) and for the one-line form (5.2). No tool
validates records yet: the record schema at M2b.1 brings the validator, which rejects an unknown key, a missing required
field and a malformed optional value.

`benefit`, `effort`, `time`, the costs and `risk` describe the chosen option; the options table
(section 1) holds them for the others when a full appraisal was needed. `owner-contract: <reference>` points to the owner input
of section 2 (amount, currency, unit, date given); the S3 roll-up reads the amount from that input.

**`satisfies`.** A list; each item is one of these forms, and nothing else:

| Form | Pattern | Points to |
|---|---|---|
| Requirement | `REQ-nnn` (at least three digits) | a requirement in the D-S2-01 requirements record |
| Constraint | `CON-nnn` (at least three digits) | a constraint in the D-S2-01 requirements record |
| Quality scenario | `QAS-nn` (at least two digits) | a quality scenario in the D-F4-01 record |
| Floor | `FLOOR-<name>` (lower-case letters and hyphens) | a floor in `common/library-common.md` section 10 |
| Derived | `"derived: D-XX-nn"`, a quoted scalar: the word `derived`, a colon, one space and one decision ID matching the vocabulary `decision_id` pattern | the decision whose record makes this one necessary |

The vocabulary's `satisfies_item` pattern is the one source of this grammar.

- **Required** in a design run (an S3 run from a requirements record that issues requirement IDs) on every decision record,
  one-line records included, except a not-applicable record, which omits it. A platform-hygiene decision (one the platform
  needs whatever the requirements say, for example the environment strategy) is exempt from citing a requirement, not from
  citing: it cites the floor it serves, or the `derived:` decision that makes it necessary, and when neither exists,
  `"derived: D-S3-01"` (the record that put it in scope at step 1a). So the trace check finds a citation on every applicable
  record. Outside a design run it is required only when the task names, with IDs in these forms, the requirements,
  constraints or scenarios the decision serves (IDs are never invented); a record, one-line or full, omits it when it has
  nothing to cite.
- **Order.** A citation never lets a record read a later one: every record it points into is also in `depends_on`. D-S2-01
  (for `REQ` and `CON`) is an S3 entry record, which the step order rule allows at every step, as for the decisions that
  already read it (D-S3-01); D-F4-01 (for `QAS`) is in row 1a, so a decision placed before it cites the requirement instead;
  a `derived:` decision must come earlier, as any input does. A floor is a rule, not a record, and adds nothing to
  `depends_on`.
- A citation names what the decision serves, not what it merely mentions, and never its own decision. The fallback
  `"derived: D-S3-01"` is not available to D-S3-01 itself or to the decisions placed before it in row 1a, which cite
  requirements. Every cited ID exists in its owning record; the trace check (M2b.1) checks this and samples citations for
  validity.
- **Issuance.** Each `REQ`, `CON` and `QAS` ID is issued once by its owning record, with one fixed width per engagement (for
  example `REQ-001` to `REQ-999`, or four digits from the start when the register may pass 999). `REQ-1`, `REQ-001` and
  `REQ-0001` are different strings and never aliases of one requirement; a citation in another width is invalid.

**`decision_owner`.** The role at the customer that owns the decision (for example "head of finance operations"), or an
opaque reference into the engagement's own contact list; never a personal name unless that person is also an acceptor in the
record, and never contact details, which stay in the customer's own directory. It is not the owner of a risk's treatment
(the D-F5-02 log) and not "the owner" for whom the library works. Owning a decision confers no acceptance authority (section
5.3, "ADR status and acceptance").

### 5.2 One-line form

For a choice with no material difference (see the top of this file), the decision record is one YAML flow mapping with the
same fields, the optional `satisfies` and `decision_owner` under the same rules as in 5.1 (in a design run the mapping ends
with, for example, `satisfies: [REQ-012]`). An override, waiver or dispensation is never written in this form; it needs the
recommendation record (5.3). The example below is outside a design run and cites nothing:

```yaml
{decision: D-A3-02, chosen: Logic Apps Standard, rejected: [{option: Logic Apps Consumption, reason: "not selected: S4 needs no private connectivity, D-A1-03 requires it"}], rule_fired: default, benefit: "M: private connectivity", effort: S (assumption), time: "2 to 3 weeks (assumption): network review", run_cost: {uae: unknown (OQ-5), ksa: not-in-scope}, licence_cost: {uae: unknown (OQ-5), ksa: not-in-scope}, risk: "L: known pattern", residency: {uae: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}, ksa: not-in-scope}, depends_on: [D-A3-01, D-A1-03], open_questions: [OQ-5, OQ-6]}
```

### 5.3 Recommendation record

The decision record plus the fields below (the 5.3 extension). It is written when the full appraisal is needed and whenever
an override, waiver or dispensation is accepted, except an interim floor waiver on a not-applicable record (5.1) (top of this
file). It feeds an ADR: title from `decision`, context from `context` and `drivers`, decision from `chosen` and `rationale`,
consequences from `consequences`, `residency` and the options table. ADRs are append-only: a changed decision gets a new
record that supersedes the old one.

```yaml
# every field of 5.1, then:
skill:               # ID and slug, for example A3 azure-integration-messaging
date:                # YYYY-MM-DD
status:              # proposed | accepted | superseded (who may set accepted, and what it does not accept: below)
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
overrides:           # optional list (1.3): one entry per ACCEPTED override, waiver or dispensation; absent when there is none
  - id:                  # OV-<n>, unique in the record, never reused
    subtype:             # override | waiver | dispensation (by substance: see below)
    part:                # the part letter, for a decision with parts; absent otherwise
    status:              # accepted | expired | replaced
    replaces: []         # the ids of the earlier entries for the same part whose selection this one replaces, written
                         # when this entry's selection takes effect; absent otherwise
    reason:              # the customer's stated reason, in their words as far as possible
    option_recommended:  # the option the decision rules chose (for the part); "none: every option disqualified" when none
                         # survived
    option_chosen:       # the option the customer chose; the same as option_recommended when the selection is unchanged
    original_verdict:    # the finding or findings this entry sets aside, copied word for word: a disqualify rule that removed
                         # option_chosen, its residency verdict and meets_requirement per country, a failed criterion, a floor
                         # finding or an estate standard; for an override of an out-scored option, "appraisal: <one line>"
    criterion:           # for a waiver or dispensation: the criterion, rule, floor or estate standard set aside; absent
                         # otherwise
    scope:               # exactly what is set aside, and the country where it applies
    exception_record:    # for a residency finding: the D-F7-03 record that accepts it (option C or D); absent otherwise
    acceptor:            # the named person at the customer who accepted in writing
    acceptor_role:       # their role
    authority:           # the authority they hold for this acceptance, as the D-F3-01 record or the customer's written
                         # delegation names it; for any exemption from an estate standard (a dispensation, or a waiver
                         # without a time limit), only design-authority rights in the D-F3-01 record count
    accepted_on:         # YYYY-MM-DD, the date of the written acceptance
    evidence:            # reference to the written acceptance (signed document, minute or message)
    residual_risk:       # the risk that remains, with an H, M or L rating; D-F5-02 takes it into its log
    compensating_controls: []   # controls that reduce the residual risk; an empty list states why none applies in
                                # residual_risk
    expiry:              # YYYY-MM-DD: required for a dispensation, for a waiver of a go-live, test-exit, rehearsal or
                         # hypercare criterion (its re-check date) and for any waiver that states a time limit; optional
                         # otherwise
    legal_referral:      # when a legal or regulatory constraint is set aside, whatever the subtype: the referral to the
                         # client's legal function for confirmation (not legal advice), with its reference or open question
```

**Overrides.** The list holds only exceptions a named person at the customer has accepted in writing. An **effective**
entry has `status: accepted` and an `expiry` (if any) not yet passed. An entry's **selection takes effect** when every
finding against its `option_chosen` for that part (each disqualify rule, floor, residency finding and estate standard) is set
aside by an effective entry.

- **Request.** A customer's request for an override, waiver or dispensation that is not yet accepted is not an entry. It is
  an open question on the decision (who must accept, what the acceptance must state, the need-by date), treated under
  D-F5-02, and it blocks readiness (a D-S3-04 condition, implemented at M2b.1). A request never moves `chosen`: it stays the
  current selection (the recommended option, or the option of the selection that took effect last), and later steps treat
  that as chosen. A refused request closes the open question with the reason; nothing is stored here.
- **Acceptance** writes the entry, with `status: accepted`, every field above that applies, and the acceptor fields filled.
  The written acceptance covers the residual risk the entry names, with its rating and scope, so D-F5-02 D8 asks for no
  second acceptance of it.
- **Selection.** An entry of any subtype whose `option_chosen` differs from the current selection changes it only when its
  selection takes effect; until then `chosen` keeps the current selection, the earlier selecting entries stay effective, and
  the remaining requests stay open questions. Several effective entries may set aside findings against the same option for
  one part; all name it in `option_chosen` and together change the selection once. When the selection takes effect,
  `chosen` (for its part) holds `option_chosen`, the chosen option leaves `rejected`, the option it replaces moves to
  `rejected` (the recommended option with the reason `not selected: accepted exception <id>`, where `<id>` is the entry that
  completed the selection; an earlier selected option with its original reason), and the records downstream that read this
  one become stale (a D-S3-02 loop-back). An entry that keeps the current selection changes neither `chosen` nor
  `rejected`; `criterion` names what is set aside and `original_verdict` the failed finding.
- **One selection per part.** Among entries whose selection has taken effect, the effective ones never name different options
  in `option_chosen` for the same part (or for the whole decision). When a later selection takes effect, its completing entry
  lists in `replaces` every earlier entry that selected for that part; each becomes `replaced`, stays in the list as history,
  has no further effect and never revives, and its own expiry reopens nothing. Until then the earlier entries stay effective.
- **Expiry.** When the run date is past the `expiry` of an effective entry, the entry is `expired` and the decision is
  reopened: its records downstream are stale (a D-S3-02 loop-back) and readiness is blocked until the decision is re-taken.
  Until then `chosen` may keep the stale value the expired entry selected, which never counts towards readiness. The
  presence of an expiry date is not enough; the date is compared with the run date. A floor waiver with no `expiry` names its
  re-check trigger in `revisit_when` (or, on a not-applicable record, in its `scope`).

Subtypes, judged by substance, not by label:

- **override**: the customer chooses an option other than the recommended one, including an option a disqualify rule
  removed; when a rule that removed it is a floor, that finding is set aside by a waiver of the floor (below), and when it is
  an estate standard, by a dispensation or a waiver of the standard (below).
- **waiver**: a named person at the customer sets aside, in writing, a criterion, a decision rule or a floor for this
  decision (for example a go-live criterion, a failed rehearsal or the backup floor for one store), on the written-waiver
  route of OD33 (3) and common file section 8. The waiver and the waived context define its scope and whether it is
  time-limited. A waiver without a time limit is also the route for a permanent exemption from an estate standard; its
  acceptor must then be a named person at the customer with design-authority rights in the D-F3-01 record, as for a
  dispensation.
- **dispensation**: a time-limited exemption from an estate standard (a client architecture, security or technology standard
  named in the D-F3-01 record or the client's standards list) (OD33 (3)), accepted in writing by a named person at the
  customer who holds design-authority rights in the D-F3-01 record. A board decision, or the vote or signature of a vendor or
  partner member, accepts nothing; the acceptor is that named customer person. Any time-limited exemption from an estate
  standard is a dispensation whatever it is called.

An override never changes a verdict: `residency`, the reasons in `rejected` and `original_verdict` keep what the rules found.
A residency finding (`leaves-the-country`, or `meets_requirement: no` for a country, in a design verdict) is set aside only
when a D-F7-03 record exists at acceptance that chose (C) or (D) for that country and for the facet, destination and scope
the entry sets aside, names its signer and is within its review date and before its re-check trigger fires; a D-F7-03 record
that chose (A), (B) or (E) refuses or holds the exception and sets nothing aside. F7 takes D-F7-03 when a loop-back needs an
exception or an open request asks to set aside a residency finding (`spec/s3-flow.md`), so the record can exist before step
13; until it does, the request stays an open question. An entry never replaces D-F7-03's judgement. A go-live residency
criterion waived under OD19 (3) is not a residency finding unless it sets aside such a design verdict. When no option
survived the disqualify rules, the decision escalates as before; if the customer then accepts an option, `option_recommended`
reads `"none: every option disqualified"`. The acceptor is always a named person at the customer, never the architect, the
build team, the vendor, the partner or the delivery lead, and never the agent. The entries stay with the decision, and with
every ADR drawn from it, for as long as the decision stands; a superseding record carries them forward or states that they
have ended. A floor set aside by a waiver stays visible against the decision.

**No realistic alternative.** When no option other than the chosen one exists or survives, `rejected` holds
`{option: no realistic alternative, reason: "<why no other option exists>"}`, which meets D-F5-03 D6, so the ADR that
D-F5-03 D2 requires can be written.

**ADR status and acceptance.** `status: accepted` records that a named person accepted the ADR as the design record: the
architect, the owner or the client may do so (D-F5-03 D3, OD23 (b)). It does not accept what the ADR records: every risk,
assumption kept as a labelled assumption (a derived workload figure included), unconfirmed residency fact, preview feature,
waiver, override or dispensation in it still needs the written acceptance of a named person at the customer, matching the
item, current and with the date and the exact scope (common file section 8). A role in `decision_owner`, a named confirmer of
a derived figure, an ADR status or a proof-of-concept plan never confers acceptance authority.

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

## 7. Carried to M2b.1

Version 1.3 names these and leaves their design to M2b.1; until then each holds as stated where it is cited.

- The record schema and its validator: an unknown key, a missing required field and a malformed optional value are rejected
  (5.1).
- The trace check: every applicable record cites something, every cited ID exists in its owning record, citations are sampled
  for validity (5.1).
- D-S3-02 loop-back causes: "selection-changing entry accepted" and "entry expired" (5.3).
- D-S3-04 readiness conditions: open requests for an override, waiver or dispensation; expired entries; interim floor waivers
  and "floor evidence missing" questions (common file section 10); proofs of concept pending and derived workload figures not
  yet accepted (D-F5-02).
- The S3 roll-up carrying `status` and `expiry` of each `overrides` entry, and the overrides entries of not-applicable
  records, to D-S3-04.
- D-F7-03's scope line taking the request trigger of `spec/s3-flow.md` (an open request to set aside a residency finding).
- The floors' field names and the never-not-applicable rule (common file section 10).
