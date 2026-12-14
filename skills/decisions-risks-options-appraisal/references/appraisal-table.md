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
| Time to deliver | Elapsed weeks as a range, "(assumption)", naming the critical-path item (licence purchase, region access, security review). Effort and time differ: two person-weeks may take six weeks. |
| Run cost, licence cost | Per country, UAE and KSA side by side, from price cells only. Show unit price x quantity = monthly figure. Never add figures in different currencies. A country with no workload reads `not-in-scope`. |
| Risk | H, M or L and the main risk in a few words (delivery, operational, vendor status, skills). |
| Residency fit | The per-country verdicts from the residency table, UAE and KSA separately. |

Comparing two options (clauses 5 and 6 of D-F5-01). A material difference in any row but time calls for the full appraisal
(appraisal template v1.3; library-common, section 4):

| Column | The options differ materially when |
|---|---|
| Benefit, risk | The letters differ |
| Effort | The sizes differ by at least one step |
| Time | Not a trigger on its own: template v1.3 does not list time. Ranges that do not overlap are still shown and compared within an appraisal |
| Residency | A country's verdict or `meets_requirement` differs |
| Money | The difference is above the owner's threshold; with no threshold set (labelled assumption), any known difference counts |

## Calculations

The spec fixes the methods but not their arithmetic. These are the minimal readings, listed as departures to confirm with the
owner. Work per country (clause 8) and compare only options that survived the disqualify rules.

**Direction of each column.** Benefit: H is best. Risk: L is best. Effort: the smaller size is best. Time: an earlier range
is best; overlapping ranges tie. Money: the lower figure is best, compared only within one currency and one country.

**Method (A), rank on drivers.** Compare the options on the owner's first driver. Where they tie on it (same letter, same
size, overlapping ranges, equal money), compare on the next driver in the owner's strict order. Use only the drivers the owner
ordered strictly. A tie after the last ordered driver goes to the owner with the trade-off stated (clause 7).

**Method (B), weighted ordinal score.** Score only columns the owner weighted, each country on its own. In each column rank the
options and give n points to the best of n options, n minus 1 to the next, down to 1; options tied in a column each take the
points of the best position they share. Weighted score = the sum of weight x points. The highest score ranks first. A score is
ordinal: compare it only within the country and the option set it came from, never as a measure of size. Equal scores tie and
go to the owner (clause 7). A column the owner did not weight is shown, not scored.

**Method (C), table without a total.** Recommend an option only if it is no worse than every other option on every column.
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

An assumption until it is calibrated against measured effort.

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
| Disqualifiers | The D1 residency gate on every design option; standing clauses 1 and 2 of D-F5-01 (how `open` ranks, a known hard-limit breach); for method (E), the library gates that run before the client's scorecard. Point to the clauses, do not restate them |
| Ranked drivers or weights | The owner's order (method A), the owner's weights (method B), or "none: table only" (method C). For method (B), also the owner's strict order of at least the top two drivers, or "no strict order", which decides the clause 9 fallback |
| Hard limits | Time and cost limits the owner states, each marked hard or soft |
| Materiality thresholds | Money threshold and tie-break order, or "not set: any known money difference counts", labelled an assumption |
| Unknown | "Never scored (D4, D5, tested at each appraisal on its own options table): an unknown weighted column, or weighted cost columns in different currencies with no conversion source, removes the weighted score for that appraisal, which then uses (A) if the owner gave a strict order, otherwise (C), as clause 9 says; when that fallback is (C) and a ranked result is required (D6), escalate; a comparison that needs an unknown figure becomes an open question. The sheet itself is not changed" |
| Effort scale | The table above, labelled an assumption |
| Priorities source | The owner's statement, or the D-F4-02 record once F4 exists; label an owner-supplied order |
| Re-run when | A change to the owner's priorities, the D-F4-02 record or the client's method, or a ranked or scored result newly required |
