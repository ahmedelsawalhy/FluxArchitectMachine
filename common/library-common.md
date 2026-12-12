# Library common procedures

Load this file once per task, before the first skill body. Skills do not repeat it. The appraisal template (F5) fixes the
record shape; this is its working summary.

## 1. Applying a skill's rules

1. **Disqualify (apply all, in order).** Run every disqualify rule. One that fires removes the option, for the country it
   names or for all. Name the rule in `rejected`.
2. **Select (first match wins).** Run the select rules in order. The first rule whose condition holds and whose option is
   still standing chooses that option.
3. **Default.** If no select rule chooses, take the default and say so.

`rule_fired` is the select rule (S1, S2 ...) or `default`; for a decision written in parts it is one per part (section 4).
If every option, or the default, is disqualified, escalate.

## 2. Residency check

Run it for every option still standing, before the appraisal, including for a one-line record.

1. Take from F7, per country: the classification, the requirement, the **facets in scope** (D-F7-01: those the
   requirement covers, for example stored and processed) and the region (D-F7-02). Never assume them; if missing, stop.
2. Judge the UAE and KSA separately, one row each, even when both share a deployment.
3. Give each of the five facets (stored, processed, logged, backup-or-dr, support-access) one value from the option's
   residency fact. Record all five, even those out of scope.
4. **Anything outside the country is `leaves-the-country`**: a region in the other country, a geography or data zone
   spanning more than one country, or a global service. A KSA workload in a UAE region leaves KSA, and the reverse.
5. `in-country-with-exceptions`: in the country except for named exceptions, each with its controlling setting (for
   example a geo-replication target). An exception no recorded setting keeps in is `leaves-the-country`.
6. An option with no residency fact is `unknown` on every facet, with one open question.
   A register facet that is `unknown` may carry a `likelihood` (the assistant's judgement, with the page or record it rests on). Show it as
   "unconfirmed, likelihood only" beside the open question. It never changes the value, the verdict or `meets_requirement`, and it is never an answer.
7. **Verdict** per country is the worst value among the facets in scope, worst first: `leaves-the-country`, `unknown`,
   `in-country-with-exceptions`, `in-country`. Facets out of scope are recorded but do not count.
8. **meets_requirement** per country is `yes`, `no` or `open` (with an open question), judged on the facets in scope only.
9. **D1 of every decision:** an option with `meets_requirement: no` for a country is out for that country.

A country with no workload is written `not-in-scope` in place of its residency entry and its costs.

## 3. Unknown values

Write `unknown (OQ-<n>)`. Never leave a cell blank or write "TBD", "probably" or a guess. Each open question states the
question, who can answer it, what it blocks and when it is needed. `n/a` needs a reason.

## 4. Appraisal and record

**Full appraisal** (options table and recommendation record) only when two or more options survive the disqualify rules and
differ materially: in benefit, effort, risk, a country's verdict or `meets_requirement`, or a cost difference that F5's
scoring rule (D-F5-01) counts. Otherwise write the one-line record.

- `benefit`: H, M or L against the decision's drivers, then the drivers met.
- `effort`: a size from the effort scale (XS to XL), marked "(assumption)" until M2.
- `time`: elapsed weeks as a range, marked "(assumption)", naming the critical-path item.
- `run_cost`, `licence_cost`: per country. Each is a register fact marker with quantity and period,
  `owner-contract: <reference>` (the owner's amount, currency, unit and date), or `unknown (OQ-<n>)`. Nothing else.
- `risk`: H, M or L and the main risk.
- `depends_on`: decisions whose records this one used, only from earlier S3 steps or earlier in the same skill.

**Decision record:**

```yaml
decision: D-XX-00
chosen: <option>                 # decision with parts: {A: <option>, B: <option>}
rejected: [{option: <option>, reason: "<D rule | not selected | appraisal>: <one line>"}]   # decision with parts: add part: <letter>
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
```

**Decision with parts** (`spec/skill-format.md` section 5): the record is still one record. `chosen` and `rule_fired` hold
one entry per part, keyed by the part letter, for example `rule_fired: {A: S2, B: default}`; a rejected option names its part.
A not-applicable decision with parts takes a single `not-applicable` in `chosen` and in `rule_fired`, not one per part.

**One-line form:** the same fields as one YAML flow mapping, `{decision: ..., chosen: ..., ..., open_questions: []}`. The
recommendation record adds the appraisal template's ADR fields.

## 5. Capability switch

- **If you can fetch:** confirm each cited fact's excerpt is still at its source URL, and note the date. Always do this for
  residency facts the decision relies on. If the excerpt is gone or contradicted, stop using the fact and escalate.
- **If you cannot fetch:** cite each fact with its checked date and write "not re-verified in this run".

## 6. Common done check

- [ ] Every input has a value, a labelled assumption or an open question.
- [ ] `rule_fired` is set (one per part for a decision with parts); each rejected option has its reason.
- [ ] One residency row per option per country, five facets each, no blank cell.
- [ ] Every record field is filled; every price is a marker, `owner-contract` or `unknown (OQ-n)`.
- [ ] No status, limit, price, date or residency behaviour without a fact marker.
- [ ] `depends_on` names only earlier decisions.

## 7. Common escalations

- An option breaks a country's requirement and no other option fits.
- A verdict is `unknown` on a facet in scope and the design cannot wait.
- A fact the decision depends on is unverified, illustrative or past its re-check date.
- Contract prices are needed to choose between options.

## 8. Acceptance and waivers

An unknown or unconfirmed residency fact gets the verdict "not confirmed" (recorded as unknown). Only a named person at the customer
can accept it, in writing, for that country, stating the date and exactly what is accepted; more generally, only a named
person at the customer, in writing, can accept a risk, an assumption kept as a labelled assumption, an unconfirmed
residency fact or a preview feature, or waive or override a criterion or rule, and the solution architect, the build team,
the vendor and the delivery lead never can (owning or treating a risk is not the same as accepting it); the solution
architect may accept an ADR itself (status accepted), but a risk, an unconfirmed residency fact, a preview feature, a waiver
or an override that the ADR records still needs a named person at the customer to accept it in writing. An acceptance
covers only the facts it names, and is re-checked when Microsoft confirms or changes a named fact or its re-check date
passes.

Where two first-party pages give different values for one fact, the value stays unknown and both pages are shown.

A named person at the customer may accept in writing the risk of using a preview feature in production, stating the date, the exact
scope and, where it applies, the country; without that acceptance a preview feature is not recommended for production.

A client may waive an unmet go-live or test-exit criterion, a skipped or failed rehearsal, or an unmet hypercare exit
criterion, including a residency criterion, when a named person at the customer gives the waiver in writing with its date, its exact
scope and a re-check date; the solution architect never waives for the client.
