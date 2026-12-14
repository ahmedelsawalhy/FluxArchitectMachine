# Appraisal table, price cells and rule sheet

Loaded by D-F5-01, and by a design step that needs the shared options table. This is the run-time form of the appraisal
template (version 1.3). It holds shapes and fill rules only; the rules of choice are in the skill body.

## Options table

One row per option that survived the disqualify rules. List each disqualified option under the table with the rule that
removed it. Show all seven columns (D-F5-01 clause 3).

| Column | Fill with |
|---|---|
| Benefit | H, M or L against the decision's named drivers, then the drivers met. Judge against drivers, not product features. How many drivers make H, M or L is an open question: list the drivers met so a reviewer can check the letter. |
| Build effort | A size from the effort scale below, then "(assumption)" until the scale is calibrated, then a short basis. Split an XL option where possible. |
| Time to deliver | Elapsed weeks as a range with its midpoint beside it, for example "3 to 6 weeks (midpoint 4.5)", then "(assumption)", naming the critical-path item (licence purchase, region access, security review). Effort and time differ: two person-weeks may take six weeks. |
| Run cost, licence cost | Per country, UAE and KSA side by side, from price cells only. Show unit price x quantity = monthly figure. Never add figures in different currencies. A country with no workload reads `not-in-scope`. |
| Risk | H, M or L and the main risk in a few words (delivery, operational, vendor status, skills). |
| Residency fit | The per-country verdicts from the residency table, UAE and KSA separately. |

Effort and time are delivery estimates (library-common, section 4): the customer never accepts them. A customer or
third-party action on the critical path is an assumption, dependency or risk under its own rule, not part of the estimate.

Comparing two options (clauses 5 and 6 of D-F5-01). A material difference in any row but time calls for the full appraisal
(appraisal template v1.3; library-common, section 4):

| Column | The options differ materially when |
|---|---|
| Benefit, risk | The letters differ |
| Effort | The sizes differ by at least one step |
| Time | Not a trigger on its own: template v1.3 does not list time. Time is still shown and compared within an appraisal, by midpoint (Calculations) |
| Residency | A country's verdict or `meets_requirement` differs |
| Money | The difference is above the owner's threshold; with no threshold set (labelled assumption), any known difference counts |

## Calculations

The spec fixes the methods but not all of their arithmetic. The time reading below is the owner's (OD36 item 2, 2026-12-14);
the others are minimal readings, listed as departures to confirm with the owner. Work per country (clause 8) and compare
only options that survived the disqualify rules.

**Direction of each column.** Benefit: H is best. Risk: L is best. Effort: the smaller size is best. Time: the earlier
midpoint is best (below). Money: the lower figure is best, compared only within one currency and one country.

**Time (clause 5).** Under methods (A) to (C), and (F) keeping one of them, rank each estimate on its midpoint, (lower end
+ upper end) / 2, and show the range beside it. Test equality first: equal midpoints tie. For unequal midpoints, the earlier
ranks first, and the two are a **close call** when their midpoints differ by no more than the close-call share of the wider
range (the upper end minus the lower end of the wider of the two). Overlap alone never creates a tie. A range includes its
lower end but not its upper end, so two ranges overlap only when each starts before the other ends: 3 to 6 and 6 to 9 weeks
do not overlap. A single figure is a point, never an empty range: its midpoint is the figure, it overlaps any range that
contains it, and it is a close call when within the share. The share starts at a quarter (25%) of the wider range, a library
starting value proposed for owner review and tuned later through the learning and maintenance process (owner decision OD39); a
per-project value the owner sets on the rule sheet, asked at step 1a, replaces it. Example with the starting value: 4 to 8
weeks (midpoint 6) and 5 to 9 weeks (midpoint 7) differ by 1 week, which is no more than a quarter of the wider range (4
weeks, so 1 week): a close call, the earlier first. 4 to 8 and 5.5 to 9.5 weeks (midpoints 6 and 7.5) differ by 1.5 weeks:
not a close call, although they overlap. A close call keeps its rank. Mark it "close" in the options table and in
`rationale`, with both ranges; under method (A), also state how the two options compare on the next ordered driver, so the
owner can see what the close call decides. Under (D) and (E), keep the client's prescribed time calculation and show the
midpoint and any close call beside it. The midpoint is a display that template v1.3 section 1 does not list (a note for the
next gate D).

**Method (A), rank on drivers.** Compare the options on the owner's first driver. Where they tie on it (same letter, same
size, equal time midpoints, equal money), compare on the next driver in the owner's strict order; a close call on time is
not a tie. Use only the drivers the owner
ordered strictly. A tie after the last ordered driver goes to the owner with the trade-off stated (clause 7).

**Method (B), weighted ordinal score.** Score only columns the owner weighted, each country on its own. In each column rank the
options and give n points to the best of n options, n minus 1 to the next, down to 1 (time by midpoint; a close call keeps
its order and is flagged); options tied in a column each take the points of the best position they share. Weighted score = the sum of weight x points. The highest score ranks first. A score is
ordinal: compare it only within the country and the option set it came from, never as a measure of size. Equal scores tie and
go to the owner (clause 7). A column the owner did not weight is shown, not scored.

**Method (C), table without a total.** Recommend an option only if it is no worse than every other option on every column
(time by midpoint, with any close call flagged).
Where two options are equal on every column, they tie and go to the owner. Where no option is no worse on every column, the
options are incomparable: recommend none, state the trade-off in `rationale` and ask the owner which drivers rank first.

**Fallback at an appraisal (clause 9).** Before scoring under (B), or (F) keeping (B), test D4 and D5 on this options table.
When one fires, this appraisal uses (A) if the owner gave a strict order for at least the top two drivers, otherwise (C);
the design decision's record states in `rationale` the method actually used and why. The rule sheet is not changed. When
the fallback is (C) and the owner, the client or the design authority requires a ranked result (D6), escalate: ask the owner
for a strict order, the missing value or a method.

**Currencies.** Method (B) compares money only in one currency. D5 allows a conversion source, but the spec does not define
one; until the owner names one, D5 applies. A converted value is comparable only with its conversion source, rate basis
(rate and direction) and date stated beside it; without them the converted cost stays unknown and D4 applies.

## Effort scale

An assumption until it is calibrated against measured effort. The label marks calibration only: it never makes an estimate
an assumption that a customer must accept.

| Size | Meaning |
|---|---|
| XS | Up to 2 person-days. A configuration change or one small component; no new integration. |
| S | 3 to 10 person-days. One component or integration of a known type, built by one person. |
| M | 2 to 6 person-weeks. Several components or one new integration pattern; a small team. |
| L | 6 to 12 person-weeks. A subsystem with several integrations, or a pattern new to the team. |
| XL | More than 12 person-weeks. Split it into smaller options before appraisal if possible. |

## Price cells

A price in a cell is one of three things, and nothing else:

1. **List price from the register**: the marker of a `list-price` fact, with the quantity and arithmetic beside it. Form:
   marker x quantity and unit from the owner = monthly figure in the marker's currency. Example, for a UAE workload:
   {{F:F-AZ-359}} x the owner's monthly volume in that unit = the monthly figure. A KSA workload uses the register's list price
   for that service and meter in a Saudi Arabia region where one exists, with the same arithmetic; where the register has
   none for that service and meter, it reads `unknown (OQ-n)`. A region record is not a price.
2. **Owner input**: `owner-contract: <reference>`, pointing to "contract price, owner input, amount, currency, unit, given
   date". Contract prices are never stored in the register.
3. **Unknown**: `unknown (OQ-n)`, with the open question naming the price, the region and the unit.

A number with no fact or owner input behind it is invalid, however likely it looks. A free or included item is still a fact
("included in a named licence", with a marker).

## Residency fit table

One row per option per country, copied from the option record (library-common, section 2). Record all five facets; only the
facets in scope decide.

| Option | Country | Stored | Processed | Logged | Backup or DR | Support access | Facets in scope | Verdict | Meets requirement | Fact |
|---|---|---|---|---|---|---|---|---|---|---|

An option with no residency fact is `unknown` on every facet, with one open question. A country with no workload reads
`not-in-scope`.

## Mapping drivers to pillars

Map a benefit driver to a Well-Architected pillar where one fits, so a trade-off reads in the vocabulary the client already
knows. Azure pillars: {{F:F-FND-005}}. For Power Platform the register gives only part of the pillar set: {{F:F-FND-007}} Map to
a Power Platform pillar only where a register record names it. Trade-off wording: {{F:F-FND-006}} A driver with no pillar stays
as the owner worded it.

## Appraisal rule sheet

One sheet per engagement, written by D-F5-01 and re-issued when the rule is re-run. Every design skill and S3 read it.

| Field | Content |
|---|---|
| Method | Letter and name of the chosen method, the select rule that fired, and the date; for (F), the method it keeps, with that method's drivers, weights, strict-order flag and fallback carried over unchanged |
| Client method | Reference to the prescribed method, or "none given" |
| Disqualifiers | The D1 residency gate and the D10 hard-limit gate on every design option, both run with each decision's own disqualify rules, one-line records included; standing clauses 1 and 2 of D-F5-01 (how `open` ranks, a known hard-limit breach); for method (E), the library gates that run before the client's scorecard. Point to the rules and clauses, do not restate them |
| Ranked drivers or weights | The owner's order (method A), the owner's weights (method B), or "none: table only" (method C). For method (B), also the owner's strict order of at least the top two drivers, or "no strict order", which decides the clause 9 fallback |
| Hard limits | Time, cost and other limits the owner states, each marked hard or soft; for each hard limit its measure and unit, operator (maximum or minimum), whether the boundary value is allowed, and scope (countries, components or decisions it binds; for cost, the period and currency). D10 tests every hard limit in every decision in its scope, one-line records included. Only the owner changes a limit; adding, changing or removing one re-takes D-F5-01 (D8) and reassesses every decision it binds, one-line records and their dependent records included |
| Materiality thresholds | Money threshold and tie-break order, or "not set: any known money difference counts", labelled an assumption |
| Close-call share | The share of the wider time range within which two unequal midpoints are a close call (clause 5): the owner's project value, or "25% (library starting value, proposed for owner review)" until the owner sets one |
| ADR threshold | The value of each D-F5-03 D2 (a) measure, with its basis: the owner's project value, or the library starting value, labelled "proposed for owner review" (owner decision OD39): cost, the chosen option's money at stake against 5% of the budget envelope (D-F1-03) that covers the country (its allocation, or the shared envelope where there is none), over the envelope's period, in its currency, each country on its own; risk, M; reversal, an undo sized M or larger on the effort scale (the development team's estimate, else the architect's, labelled (assumption)); effect on other decisions, three design decisions of later S3 steps resting on it (F5's own records never count). Ask whether the owner sets a project value for any measure, and on which basis (cost: one-off, monthly or yearly, currency, country; reversal: effort size or elapsed weeks). An unknown measure, or a cost not on the threshold's basis (an unknown envelope included), is an open question |
| Unknown | "Never scored (D4, D5, tested at each appraisal on its own options table): an unknown weighted column, or weighted cost columns in different currencies with no conversion source, removes the weighted score for that appraisal, which then uses (A) if the owner gave a strict order, otherwise (C), as clause 9 says; when that fallback is (C) and a ranked result is required (D6), escalate; a comparison that needs an unknown figure becomes an open question. The sheet itself is not changed" |
| Effort scale | The table above, labelled an assumption |
| Priorities source | The owner's statement, or the D-F4-02 record once F4 exists; label an owner-supplied order |
| Re-run when | A change to the owner's priorities, the D-F4-02 record or the client's method, or a ranked or scored result newly required. A hard limit added, changed or removed is a change to the owner's priorities: re-take D-F5-01 (D8 removes (F), so D3 and the other method rules are tested again) and reassess under D10 every decision the limit binds, one-line records and their dependent records included. Reissue the sheet, without re-taking D-F5-01, when the owner sets a project value in place of a starting value, or changes the close-call share or an ADR threshold value, or when the library's starting values change; then reassess the appraisals that compared time and the D-F5-03 dispositions the change affects |
