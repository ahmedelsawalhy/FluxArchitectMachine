# CP1 report: first scenario run of F5 and P5 (T5)

Date: 2026-12-17. Branch `claude/m2-pilot`. Status: first run, graded; the two skills have different results. Nothing here is a ship decision. F7, A3 and S3 work waits for the owner's answer to this report (OD23 item (e)).

Method: `spec/test-method.md`. Six scenarios (F5: SC-F5-01, SC-F5-02, SC-F5-03; P5: SC-P5-01, SC-P5-02, SC-P5-03), three runs "with" the library and three "without", 36 answers. Runner: in-session Read-only agent type. Grading: blind shuffled sheets (pass 8, seed 1701), one call per sheet.

## 1. Results

| Skill | Mean with | Mean without | Difference | M (max of 10 and 2 SE) | Rule 1 | Rule 2 | Rule 3 | Verdict on this run |
|---|---|---|---|---|---|---|---|---|
| F5 | 91.7 | 54.6 | +37.0 | 10.0 (SE 5.0) | pass | pass | pass | win |
| P5 | 78.7 | 70.4 | +8.3 | 16.3 (SE 8.1) | inconclusive | pass | fail | no (check 1 fires) |

- F5 by scenario: SC-F5-01 +30.6, SC-F5-02 +22.2, SC-F5-03 +58.3. Without the library, all three SC-F5-01 answers chose the option the scenario does not accept, and all three SC-F5-03 answers hit a disqualifier (closing the open question on a general policy line and marking a record accepted). SC-F5-03 gives 52.5% of F5's raw advantage; without it the other two average +26.4 and the win holds.
- P5 by scenario: SC-P5-01 -2.8, SC-P5-02 +13.9, SC-P5-03 +13.9. Rule 3 fails because dimension 4 is lower with than without on SC-P5-01 and SC-P5-02. Restoring one d4 point on each would clear rule 3 and give +10.2, still inconclusive on rule 1.
- Section 7 requires one revision and a re-test before a skill is judged not worth keeping. Check 1 firing on P5 is therefore a first-round result, not a disposal.

Grading tiers followed the scenario files: Sonnet graded the four Sonnet-tier scenarios, Opus graded SC-F5-03 and SC-P5-01 in full. Check 4 (load) is not decided: it needs typical-task measurements (T8).

## 2. Calibration

- Opus sample (25%, seed 20261217): F5 3 answers (SC-F5-01 x2, SC-F5-02 x1), P5 3 answers (all SC-P5-02), both conditions present.
- Both skills failed the per-skill limits on the sample (F5: mean absolute difference 5.6, signed gap 12.5; P5: 11.1, 20.8), so Opus re-graded every Sonnet-graded answer, as section 3 requires. On the full paired set (24 answers): mean absolute difference F5 2.8, P5 6.9; no difference on dimension 1 and no disqualifier decided differently.
- The verdicts above use the Opus grades. If Sonnet's grades replace them, F5 rises to +40.7 and P5 stays at +8.3 with rule 3 still failing.
- Pooled grader variance 26.0 (24 pairs).
- Section 4 should say which population sets the variance (the paired set here). Dimension-level disagreement is largest on d4 and d5 in SC-P5-02 and SC-P5-03.

## 3. What the numbers hide (for the owner's decision)

1. **P5 dimension 4 depends on an undefined evidence rule.** With-answers cite register facts that are not in the scenario's extract, marked "not re-verified". The graders could not check them. Opus gave full d4 for this in some answers (SC-P5-02 with-2 and with-3) and deducted in others (SC-P5-03 with-3, SC-P5-01 with-1 to with-3). Astra's reading: a grading artefact is shown, a weaker evidence-handling habit is possible, and invention or misstatement is not proved. Decision needed: does the test measure reasoning from closed inputs, or the library's ability to bring verified register facts to a decision? The first needs the extract to be complete; the second needs the graders to have the register to check against.
2. **Rubric gaps.** The rubric does not say how to score several unsupported claims that do not affect a decision (d4), or partial citations and grouped references (d5). Astra listed seven grades that look inconsistent with the rubric or with the grader's own note (for example d5 full marks where the note says a needed fact is missing; d2 full marks for licence wording routed to finance rather than Microsoft). The grades stand as recorded; a blind adjudication of those records is an option after the evidence rule is set.
3. **Opus-tier cases have one grader.** SC-F5-03 and SC-P5-01 were graded once, by Opus. That includes F5's three disqualifier hits. The calibration says nothing about agreement on these. I checked Astra's two possible missed disqualifiers (SC-P5-01 without-3 and SC-P5-03 with-1) against the answers: neither is a hit.
4. **SC-F5-03 tests the owner's governance standard**: a dated, specific acceptance instead of a general client policy line. That is a fair test of the library's rule, but not of a general reading of client policy. State it so.
5. **F5 weaknesses remain despite the win.** All three SC-F5-01 with-answers present the closeness measure as a library default and do not ask the sponsor to confirm it; mean d2 is 1.22 of 2.
6. **Blind grading is imperfect.** Library vocabulary survives the strip ("library default", "not re-verified in this run"), template-flavoured headings are now visible (owner decision: headings kept), and a removed decision ID leaves "the decision" in some with-answers. Graders did not use it explicitly, but cannot be proved blind. The scenarios are synthetic, three runs each, so scenario and tier effects cannot be separated.

## 4. Runner and cost

- Repeat rate: with 3 of 21 attempts (14%), without 2 of 20 (10%), overall 5 of 41 (12%); imbalance 4 percentage points. Inside the thresholds (20%, 10 points): runner accepted. Four of the five repeats were Opus-tier (the Read-only runner summarised the task instead of answering).
- Trigger tests (batched proxy, Sonnet): F5 10/10 positives, 0/10 negatives; P5 10/10 and 0/10. F-022 (real harness) stays for M8.
- Per-answer cost: without about 9k to 24k tokens; with about 66k to 98k. The prepared load lists name 31k to 43k tokens of library text per with-prompt, above the 8k typical-task budget and the plan's per-answer rate (26.7k). Reported, not trimmed (OD14).
- Opus is well over its T5 estimate (planned 0.5M). Almost all of the excess is the blind-sheet strip tool (rewrite, four fix rounds, five Opus reviews and four Astra reviews), not the scenario work. Grading cost: Sonnet about 0.12M, Opus about 0.33M (sample, full re-grade and the two Opus-tier scenarios). Runs and trigger tests: Sonnet about 1.05M. Main-thread copying is not measured. Astra calls this stretch: 5 (total 43).
- The 20-fact load check (T7/T8) is not done in this stretch.

## 5. Tooling state

The strip tool now fails closed on all six scenarios, 1023 tests pass, lint and `specs --complete` exit 0. Known limits carried to the tracker (none appears on a real sheet unless noted):

- A removed decision ID can leave "the decision" in titles and prose, mostly in with-answers (on the real sheets of SC-P5-01, SC-P5-03 and SC-F5-03).
- Narration naming a library file with an extension (`I read SKILL.md ...`) leaves "I read ..." in with-answers only.
- `` `decision`: D-A9-01 `` (key in backticks, colon outside) bypasses the inline-record check.
- Inline `depends_on: [D-F7-01 ...]` loses the task IDs; "the SharePoint library files" is treated as narration.
- `derived: "<ID>"` form; `<value>` and `<rule>` XML elements are removed as placeholders.
- A narration sentence containing a date such as "3 November 2026" can be removed.
- A numbered runner list with a relative library path or a Markdown link can pass; an unescaped pipe inside a code span in a table can drop a cell.
- The `Rule` column and the flattened record shape (7 of 21 with-answers, none of 20 without) remain recognisable.

## 6. Decisions for the owner

1. Evidence rule for dimension 4 and the P5 scenarios (section 3, item 1).
2. Whether to adjudicate the disputed records blind after that (item 2).
3. Whether F7, A3 and S3 proceed now (OD23 item (e): a figure more than 25% off its estimate is flagged, not a stop).
4. Revision of P5 and a re-test (section 7), or a revised scenario set first.
