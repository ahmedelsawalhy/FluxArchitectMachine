---
name: decisions-risks-options-appraisal
description: Use when a design step must compare options on the shared appraisal table, record each risk and assumption with a treatment and owner, or decide which decisions become ADRs and in what status.
---

# Decisions, risks and options appraisal

Load `common/library-common.md` first if this task has not loaded it. This body adds only what is specific to F5. F5 takes
three decisions at three S3 steps: D-F5-01 at step 1a (in this body), D-F5-02 at step 12 and D-F5-03 at step 13 (each in its
own per-decision reference, listed under Decisions). Load only the subsection or reference of the decision being taken.

## Inputs

These are the inputs of D-F5-01 and of the shared sections. D-F5-02 and D-F5-03 list their own inputs in their per-decision
references.

| Input | Used for | If missing |
|---|---|---|
| Owner priorities: ranked drivers, any weights, any hard limit on time, cost or another measure, with its basis | D-F5-01 D3, D7, D10, S4, S5, default, clauses 2 and 9 | Stop and ask. Never assume weights or an order. A limit whose hardness is only assumed is shown separately as an assumed limit and is not a D10 limit. |
| Trade-off priority when targets conflict (D-F4-02) | D-F5-01 D8, S1 | Assume from the owner's priorities and label it, then raise an open question; the method chosen on it is provisional and is re-taken under D8 when a D-F4-02 record exists (owner decision OD41 item 2). F4 is built after F5, so the owner supplies the order until F4 is released. |
| Outcome measures that define the benefit drivers (D-F1-02) | D-F5-01, benefit column | Ask. If absent, take the drivers from the brief and label them as assumptions. |
| Time and budget envelope (D-F1-03) | D-F5-01 clause 2 | Ask. If absent, label the envelope unknown and raise no overrun. |
| Client's prescribed evaluation method | D-F5-01 D2, D3, D9, S2, S3 | Ask. If none, use the library method and label that no client method was given. While the client has not answered, the method chosen is provisional with an open question, and a method named later re-takes D-F5-01 (D8, D9; owner decision OD41 item 2). |
| Materiality thresholds for money, and any tie-break order | D-F5-01 clauses 6 and 7 | Ask. If absent, use the proposal in clause 6, label it an assumption and count any known money difference. |
| Close-call share for time estimates, and the ADR threshold (cost with its period, currency and country; risk; reversal with its unit; dependent design decisions of later steps): per-project values for the rule sheet | Clause 5; D-F5-03 D2 (a) | Ask at step 1a. Until the owner sets a project value, use the library starting values: close call, a quarter (25%) of the wider range, labelled library default (owner decision OD39); ADR threshold, the library defaults (owner decision OD40; tuned later in the learning and maintenance process), 5% of the budget envelope, an M risk, an M-sized effort to undo, three dependent design decisions. A project value or a later change reissues the rule sheet and reassesses the appraisals and ADR dispositions it affects. |
| Surviving options per decision, with their records and options tables | D-F5-01 D1, D4, D5 and clause 9, at each appraisal | Not needed to choose the method at step 1a. At an appraisal, stop: there is nothing to appraise. |
| Residency requirement per country: `facets_in_scope`, verdict and `meets_requirement` of each option record | D-F5-01 D1, clause 1, at each appraisal | Assume nothing. Mark residency fit open. F5 runs at step 1a and F7 at step 1b, so F5 reads the option records, not D-F7-01. Facets and countries are never assumed: stop when a record has none. |
| Countries in scope and the workload in each | All decisions | Stop. |
| Cost basis: list or contract price, currency, region (D-F2-03) | D-F5-01 D5, clause 4 | Write `unknown (OQ-n)` in price cells. Never estimate. |
| Contract prices | D-F5-01 D5, clause 9 | Ask. Otherwise use register list prices and label them; otherwise `unknown (OQ-n)`. |
| Facts used in any record, with checked dates | Capability switch | Stop using a fact whose excerpt cannot be confirmed. Escalate. |

## Decisions

### D-F5-01 Choose the appraisal scoring rule and disqualifiers

Run once per engagement at S3 step 1a (after D-F4-02, in the same row), and again when the owner's priorities, the D-F4-02
record or the client's required method change, or when a ranked or scored result becomes required. Adding, changing or
removing a hard limit is a change to the owner's priorities: the method is re-taken (D8, so D3 and the others are tested
again), and every decision the limit binds is reassessed under D10, one-line records and their dependent records included. The options are six
methods. At step 1a, run D2, D3 and D6 to D9 and the select rules; S4 then tests only that the owner gave weights. A kept
rule (F) is revalidated against every rule that would remove the method it keeps: D2, D3, D6, D7 and D9 at step 1a, D4 and
D5 at each appraisal. D1, D4 and D5 are tested at each appraisal of an options table,
on that table, a kept rule (F) included, with the fallback of clause 9 (OD35 item 4, owner decision 2026-12-14). D10 runs in
every decision with that decision's own disqualify rules, one-line records included (library-common, section 1; owner
decision OD39). The standing clauses follow the Options table and apply to every method.

**Disqualify (apply all, in order)**

- **D1.** Residency (input: `meets_requirement` of each option record, at each appraisal). A design option whose result breaks
  D-F7-01 for a country in scope is out for that country, under every method. Clause 1 says how `open` is treated.
- **D2.** Residency gate on the method. Remove (D), and (F) keeping (D), when the client's method has no pass or fail residency test, because a
  score could then offset `meets_requirement: no` for a country in scope.
- **D3.** Hard limits. Remove (D), and (F) keeping (D), when the owner states a hard limit on time, cost or another measure
  that the client's method does not enforce as a pass or fail limit, because it scores the limit softly or omits it.
- **D4.** Unknown is never scored (at each appraisal, on its options table; clause 9). Remove (B), and (F) when the rule it
  keeps is (B), for that appraisal when any weighted column is unknown for any surviving option in a country being compared,
  because a neutral score would be a guess.
- **D5.** No money across currencies (at each appraisal, on its options table; clause 9). Remove (B), and (F) when the rule it
  keeps is (B), for that appraisal when the cost columns to be weighed are in different currencies and no conversion source
  exists. A converted value is comparable only with its conversion source, rate basis and date stated; otherwise that cost
  stays unknown and D4 applies.
- **D6.** Ranked output required. Remove (C), and (F) keeping (C), when the owner, the client or the design authority requires a ranked or scored
  result on file.
- **D7.** No strict order. Remove (A), and (F) keeping (A), when the owner's drivers have no strict order for at least the top two.
- **D8.** Stale rule. Remove (F) when the owner's priorities (a hard limit added, changed or removed included), the D-F4-02
  record or the client's method changed since the rule was agreed, or no rule was agreed.
- **D9.** No client method. Remove (D) and (E), and (F) keeping either, when the client confirms it prescribes no evaluation
  method: each only applies a prescribed method. While the client has not answered whether it prescribes one, D9 does not
  fire: (D) and (E) stay listed, pending, with an open question, and are not selected while no method text exists to apply
  (S2 and S3 need a prescribed method); the method chosen meanwhile is provisional, and D-F5-01 is re-taken under D8 when the
  client names a method (owner decision OD41 item 2).
- **D10.** Owner hard limits (input: every hard limit on the rule sheet, time, cost or another measure, each with its unit,
  operator (maximum or minimum), whether the boundary value is allowed, and scope; owner decision OD39). A design option with
  a known breach of a hard limit is out, in every decision in the limit's scope and under every method. Only a limit
  expressly established as hard (set by the owner on the rule sheet) reaches D10 and clause 2: a limit whose hardness is an
  assumption (for example a D-F1-03 constraint whose hardness the client has not answered, which F1 shows as a provisional
  limit) is shown on the rule sheet separately, as an assumed limit with its open question, and neither removes nor ranks an
  option (owner decision OD41 item 2). D10 runs with that
  decision's own disqualify rules, before the surviving options are counted and before the full-appraisal test (clause 6),
  so it binds a one-line record as it binds a full appraisal (library-common, section 1). A known breach is a figure every
  value of which violates the limit (a range includes its lower end and not its upper end): against a maximum of 6 weeks,
  8 to 10 weeks is a breach; against a minimum of 100 transactions a second, 60 to 90 is. A figure that is unknown or on
  another basis than the limit (period, currency, unit), or a range that contains at least one permitted value and at least one violating value (5 to 7 weeks; 6 to 7 weeks
  against an inclusive maximum of 6; 90 to 120 transactions), stays with an open question, a selection that rests on it is provisional, and it ranks below an
  otherwise equal option clear of the limit: a select rule or default whose condition both meet chooses the clear one
  (owner-approved, OD40). With no hard limits given, ask the owner once; until answered, assume none stated, label it,
  raise an open question and treat the recommendation as provisional (library-common, section 1; owner-approved, OD40).
  `rejected` reads `"D-F5-01 D10: <limit> against <figure>"`. Only the owner changes a limit, on the rule sheet (D8); an
  `overrides` entry never sets one aside.

If D2 to D9 leave no method that a select rule or the default can take (for example no client method, no weights, no strict
order, and D6 removes (C)), escalate: ask the owner for a ranked order, weights or a method.

**Select (first match wins)**

- **S1.** A re-run with nothing changed: choose (F).
- **S2.** The client prescribes a method that has a pass or fail residency test and honours the owner's hard limits: choose (D).
- **S3.** The client prescribes a method that D2 or D3 removed: choose (E), so the gates run before the client's scorecard and
  leave it unchanged.
- **S4.** The owner gave weights: choose (B). Whether every weighted column is known, in one currency, for every surviving
  option is tested at each appraisal (clause 9), not at step 1a.
- **S5.** The owner gave a strict order for at least the top two drivers: choose (A).
- **Default.** (C), because with no prescribed method, no weights and no strict order a combined result cannot be justified.
  Show the table and the gate result, limit the recommendation to dominance and ask the owner which drivers rank first. The
  default applies only when the owner has given priorities; with none at all, stop and ask, and never assume an order or
  weights.

**Options**

| Option | Fit criteria | Disqualifiers |
|---|---|---|
| (A) Gate, then rank on the owner's ranked drivers | Strict order for at least the top two drivers; no combined number | D7 |
| (B) Gate, then weighted ordinal score per country | Owner weights; at each appraisal, every weighted column known and in one currency (clause 9) | D4; D5 |
| (C) Gate, then unweighted table, no total | No method, weights or strict order; recommends only an option no worse on every column | D6 |
| (D) Client's method as written | Method with a pass or fail residency test that honours the owner's hard limits | D2; D3; D9 |
| (E) Client's method with the library gates in front | Method that D2 or D3 removed as written; gates run first, scorecard unchanged | D9 |
| (F) Keep the rule already agreed | Re-run with priorities, D-F4-02 record and client's method unchanged, and the kept method still standing | D2 to D7 and D9 when they would remove the method it keeps; D8 |

**Standing clauses (every method)**

1. A design option with `meets_requirement: no` for a country in scope is out for that country. Where one indivisible
   deployment would serve both countries, that shared configuration is out, since it cannot meet that country's
   requirement; the option stays available to the other country as a separate deployment where that country's own record
   passes, and a joint selection needs compatible results in both countries' records (library-common, section 2, item 2).
   `open` is neither yes nor no: the option stays, ranks below an otherwise equal option with yes for
   that country, carries its open question and is never called compliant.
2. A known breach of an owner hard limit removes the option (D10, in every decision, one-line records included). An unknown
   figure, a figure on another basis or a range that crosses the limit stays, with an open question, and ranks below an
   otherwise equal option clear of the limit (D10).

   Clauses 1 and 2 are the only two allowed rankings of an open item (owner decision OD41 item 8, with OD40 item 5 for
   clause 2; library-common, section 1). Any other unknown, open question or missing answer leaves an option standing with
   no rank of its own.
3. All seven columns are always shown. A column with no difference says so. An XL option is split before scoring where it can
   be.
4. Money comes only from price cells and is shown per country, side by side. A total with any unknown is incomplete. Nothing
   is summed across currencies or countries.
5. Effort and time are delivery estimates (library-common, section 4; OD37, OD38): labelled "(assumption)" until the
   effort scale is calibrated, provisional until approved as section 4 says, never accepted by the customer, and not
   assumptions for D-F5-02 or D-F5-03. D10, clause 2 and D3 apply hard limits whatever their approval state. Effort is compared
   by size step. Under (A) to (C),
   and (F) keeping one of them, time is ranked on the midpoint of each estimate, with the range shown beside it (OD36 item
   2). Test equality first: equal midpoints tie. For unequal midpoints the earlier ranks first, and two estimates whose
   midpoints differ by no more than the close-call share of the wider range are flagged as a close call, which keeps its
   rank. The share starts at a quarter (25%) of the wider range, a library default the owner approved and
   tuned later (owner decision OD39); a per-project value the owner sets on the rule sheet replaces it. Overlap alone never
   creates a tie. A range includes its lower end but not its upper end, so a range that ends where another starts does not
   overlap it; a single figure is a point that overlaps any range containing it. Under (D) and (E) keep the client's time
   calculation and show the midpoint and any close call beside it. A change to the close-call share reissues the rule sheet
   and the appraisals that compared time are reassessed. `appraisal-table.md` gives the arithmetic.
6. For the full-appraisal trigger (appraisal template v1.3; library-common, section 4), options differ materially when
   benefit or risk letters differ, effort sizes differ by at least one step, a country's verdict or `meets_requirement`
   differs, or money differs by more than the owner's threshold (a proposal, labelled an assumption; with no threshold set,
   any known money difference counts). A difference in time alone is not a trigger, because template v1.3 does not list time;
   time ranges are still shown and compared within an appraisal. D1 and D10 run before the surviving options are counted,
   so the one-line path never selects an option that breaks residency or an owner hard limit.
7. No tie-break is assumed. A tie goes to the owner with the trade-off stated.
8. When the countries need different options, score and rank per country.
9. At each appraisal of an options table, test D1, D4 and D5 on that table. When D4 or D5 removes the method on the rule sheet
   ((B), or (F) keeping (B)), that appraisal uses (A) if the owner gave a strict order for at least the top two drivers,
   otherwise (C). The design decision's record states in `rationale` the method actually used and why. The rule sheet and
   the D-F5-01 record are unchanged. When the fallback is (C) and D6 requires a ranked result, escalate as above.

Load `appraisal-table.md` when this decision is taken, and when a design step needs the options table, price cells or the
rule sheet. Record: library-common, section 4. `chosen` is the method letter and name chosen at step 1a; for (F) it names the
method it keeps, for example `(F) keep the agreed rule: (B) weighted score`. `rule_fired` is the select rule or `default`; each
rejected method names its D rule or `not selected`. Under (F) the rule sheet keeps the underlying method, its ranked drivers,
weights, strict-order flag and fallback unchanged. A fallback under clause 9 is written in
the design decision's record, never in this one. `residency` reads `n/a: method decision, no hosted option` for each country
and the cost fields `n/a: method decision, not priced` (the form library-common, section 4 allows for a decision that hosts
nothing). `satisfies`, in a design run: `"derived: D-S3-01"` (D-F5-01 follows D-S3-01 in row 1a), with D-S3-01 in
`depends_on`. `benefit`, `effort` and `time` read `n/a: method record`, and `risk` reads `n/a: method record` unless the owner
names a risk of the method itself. D-F4-02 goes in `depends_on` only when a D-F4-02 record exists; otherwise label the owner-supplied order and
leave it out.

### Decisions in per-decision references

Load each only when its decision is taken, with `common/library-common.md`. Each stands alone: its inputs, the records it
needs, its residency handling and its record instructions are in the file.

- D-F5-02 treatment and owner of each risk and assumption, at S3 step 12: `references/decisions-risks-options-appraisal/D-F5-02.md`
- D-F5-03 which decisions become ADRs, and their status, at S3 step 13: `references/decisions-risks-options-appraisal/D-F5-03.md`

## Residency check

F5 carries no residency check of its own: it points to F7 residency-sovereignty. Confirm that each option record carries the
section 2 check (five facets per country, verdict, `meets_requirement`). Copy it, never recompute it; a record without it is an
open question for its owning skill.

- Verdicts, `facets_in_scope` and `meets_requirement` are copied from the option records of the design skills and F7, UAE and
  KSA separately. F5 never sets or assumes them. Library-common, section 2, item 4 says what leaves a country.
- A KSA value appears only where an option record gives one. Otherwise it is `unknown` with an open question, and D-F5-02
  carries it as a risk with a named owner, never as an assumption. The KSA scope that depends on it is held back until it is
  answered, a confirmed exception covers it, or a named client owner gives a specific written acceptance of the residency
  risk itself, never a general sign-off (D-F5-02 S2, S3; library-common, section 1, Gates item 5, the OD13 route).
- A client rule that accepts exceptions in general (for example "the exceptions Microsoft lists") is no acceptance: an
  exception with no controlling setting and no stated destination leaves its facet `unknown` and the country open
  (library-common, section 2, item 5). An acceptance counts only when it names the specific exceptions, the named customer
  person and the date (OD36 item 1). It accepts an unknown fact; it never changes the facet value derived under section 2,
  the verdict or `meets_requirement`, except an accepted storage exception, which counts the stored requirement as met and
  needs a second written acceptance before anything relying on it is built or released (section 2, item 5; OD42 item 3).
  Acceptance never turns an unknown location into a known one. It counts only in the rules that test for a current, matching acceptance: D-F5-02 D2,
  D7 and D8 (which then leave accept standing), S1 and S4 to S6 (which need one) and S2 and S3 (which need none on file);
  D-F5-03 D3 and D4 (each acceptance clears only the items it names) and so S2.
- D1 of D-F5-01 applies to every facet in scope. A known `leaves-the-country` result keeps precedence over `unknown`
  (library-common, section 2, item 7); `unknown` is only for a facet no record evidences. A facet in scope that is `unknown`
  becomes a D-F5-02 risk. Backup-or-dr is bounded by D-F4-01 and D-A9-02 and is not decided here.
  Support-access has no owning decision yet (an open question in the F7 spec).
- F5 holds no residency fact of its own and no controlling setting: the option record names them. The ADR log and the risk
  register are engagement data (library-common, section 9) and can hold acceptor names, commercial references and control
  weaknesses. Their classification under D-F6-01, storage requirement and residency facets are left to the owning decisions
  (an open question for F6 and F7).

## Appraisal

Follow library-common, section 4. The options table, price cells and residency fit table are in `appraisal-table.md`. F5's own
records are usually one-line records: a method, a treatment or an ADR result rarely differs materially in effort or cost. Their
cost fields read `n/a: <reason>` where the options are not priced services (library-common, section 4), and a price cell where
a treatment has a priced action. Residency in a D-F5-01 record reads `n/a: method decision, no hosted option` per country; in
a D-F5-02 or D-F5-03 record it follows the Record section of that decision's reference. `benefit`, `effort` and `time` read
`n/a: <method | disposition> record` in D-F5-01 and D-F5-03 records; a D-F5-02 record writes `n/a` only where the treatment
has no delivery measure, and records effort, time and benefit for a substantive treatment action. `risk` is the item's rating
and main risk in a D-F5-02 record, otherwise `n/a` with its reason.

- Benefit drivers: a result two reviewers can reproduce; no unknown scored as a number; the residency gate before any ranking;
  every risk owned; each item that needs customer acceptance under library-common, section 8 traced to a named customer
  person (delivery estimates excluded, their approval state reported); ADRs a reader can reopen.
- Usual critical path: the owner's ranked order, weights or method; written acceptances from named customer people; answers
  from Microsoft or the client's legal function; calibration of the effort scale.

## Output

1. One decision record per decision: D-F5-01 once per engagement, D-F5-02 once per item, D-F5-03 once per step record and
   once per earlier ADR that S1 of D-F5-03 supersedes. `satisfies` and `decision_owner` follow library-common, section 4.
2. The **appraisal pack**: the options table and per-country residency table (`appraisal-table.md`), and the ADR log of
   recommendation records, with an `overrides` entry wherever an override, waiver or dispensation occurs (`adr-template.md`).
3. The **appraisal rule sheet** from D-F5-01: method (for (F), the method it keeps), disqualifiers, ranked drivers or
   weights, whether the owner gave a strict order, hard limits (time, cost or another measure, each with its basis, which
   D10 tests in every decision), materiality thresholds, the close-call share for time and the ADR threshold that D-F5-03
   reads (each the owner's project value or the library starting value, labelled library default for both the
   close-call share and the ADR threshold, OD39 and OD40), how unknown is handled (with the clause 9 fallback and its D6 escalation), effort scale.
4. The **risk and assumption register** (`risk-register.md`): owner, treatment, rating, trigger, due date and status; for a
   proof of concept its scope, success measure, owner, date and the records it re-opens; for a derived figure its method,
   ratios, confirmer and acceptance state.

Feeds, by record field:

- D-F5-01 to every design skill and S3: the scoring rule, disqualifier list and effort scale; `chosen`, `rule_fired`,
  `depends_on`, and from the recommendation record the drivers and assumptions (ranked drivers, weights, hard limits,
  thresholds).
- D-F5-02 to F1, S3, S6 and A6, and D-F5-03 to S3 and S6: the fields listed in each per-decision reference.

## Done check

Common done check, then:

- [ ] D-F5-01: the rule sheet names the method, disqualifiers, drivers or weights, hard limits, thresholds and how unknown is
  handled; no unknown is scored; all seven columns are shown; time is ranked on midpoints under (A) to (C) with each range
  shown, equal midpoints tied and close calls flagged, never tied by overlap alone; nothing is summed across currencies or countries.
- [ ] Every decision tested the owner's hard limits (D10) with its disqualify rules, one-line records included.
- [ ] Every appraisal under a weighted rule tested D4 and D5 on its own options table, and a design record that fell back
  under clause 9 states the method actually used in `rationale`.
- [ ] D-F5-02 and D-F5-03: the done checks in their per-decision references.

## Escalate when

Common escalations, and when:

- D2 to D9 of D-F5-01 leave no method that a select rule or the default can take, or a clause 9 fallback to (C) meets a
  required ranked result (ask the owner for a ranked order, weights or a method);
- a known breach of an owner hard limit leaves no option;
- two options tie after the rules (the tie goes to the owner with the trade-off stated);
- a D-F5-02 or D-F5-03 escalation listed in its per-decision reference applies.

## Capability switch

Follow library-common, section 5. Always re-verify F-FND-001 to F-FND-004 before an ADR enters the client's log, and every
fact a record cites under D-F5-03 D5.
