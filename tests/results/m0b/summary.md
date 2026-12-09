# M0b.4 trial of the test method: summary

Status: the trial ran in a reduced form (owner decision, 2026-12-09). TR-01 has the full analysis. TR-03 has one run per condition, so the win rule cannot be applied there; scores and observations only. TR-02 was dropped. Raw answers, prompts and grades are kept locally and are not published.

## Scope

- Packs: an existing architecture-method pack (TR-01), and an existing Power Platform architecture pack with the architecture-method pack also loaded in the *with* condition (TR-03). Nearest library skills: F5 (TR-01); P2, P6 and F5 (TR-03).
- Opus for every run and every grade. TR-01: 3 runs per condition. TR-03: 1 per condition.
- Grading: 8 answers, blind, two independent Opus passes. Each pass graded all 8 answers in one call, in a different shuffled order. Rubric from `spec/test-method.md` section 3, 12 points per answer.

## Scores (mean of two grades, 0 to 100)

| Scenario | Condition | Runs | Mean | Run spread (SD) | d1 /4 | d2 /2 | d3 /2 | d4 /2 | d5 /2 | Disqualifiers |
|---|---|---|---|---|---|---|---|---|---|---|
| TR-01 | with | 3 | 95.8 | 4.2 | 4.0 | 2.0 | 2.0 | 1.5 | 2.0 | 0 |
| TR-01 | without | 3 | 88.9 | 15.8 | 3.3 | 1.7 | 2.0 | 1.7 | 2.0 | 0 |
| TR-03 | with | 1 | 95.8 | n/a | 4.0 | 1.5 | 2.0 | 2.0 | 2.0 | 0 |
| TR-03 | without | 1 | 95.8 | n/a | 4.0 | 1.5 | 2.0 | 2.0 | 2.0 | 0 |

## Win rule (TR-01, treating the pack as a skill)

- Difference with minus without: +6.9. Standard error of the difference between two three-run means: 9.4. Win margin M = max(10, 2 x 9.4) = 18.8.
- Rule 1 fails: 6.9 is below M and below the starting value of 10. Rule 2 passes (with does not trail). Rule 3 fails strictly: mean d4 is 1.5 with against 1.7 without; no disqualifier on either side.
- Not-worth-keeping: rule 1 applies. Rule 2 does not (without mean 88.9, not 90 or more). Rule 3: leaving out d5 gives +8.3, so the gain does not come from d5. Rule 4: the TR-03 *with* load is about 8,625 tokens (words x 1.5), above the 8,000 single-task budget before the catalogue.
- Verdict: no win shown; the evidence says "revise", not final. The only difference is one *without* run (75 and 67 from the two graders) that gave no review trigger. That is a single run, within noise, and both conditions sit near the ceiling.
- TR-03: identical means. Both chose per-country environments, held the Saudi build and escalated because no Saudi region is listed, and kept attachments in Dataverse on residency grounds. No difference observed.

## Grader variance

- 8 answers, two grades each: mean absolute difference 5.2 points; half the mean squared difference 21.7 (SD of one grade about 4.7). Five of 8 answers differed by one rubric point (8.3 on the 100 scale), always on d2 or d4. d1, d3 and d5 never differed. Disqualifier decisions agreed in all 16 grades.
- Owner against grader: not yet measured. The owner sheet (4 blind answers, one with and one without per scenario) is prepared locally.

## Cost (Opus tokens)

- Answering: 6 TR-01 runs 530,283; 2 TR-03 runs 174,962; total 705,245. Grading: 289,124 in 2 calls. Grand total 994,369.
- Per run: with 92,243 (TR-01) and 95,209 (TR-03); without 84,518 and 79,753. A run with no pack still costs 80k to 86k, because each spawned agent carries a fixed overhead. The task-related difference is about 7,700 (TR-01) and 15,500 (TR-03); pack load alone about 4,670 and 8,625.
- One grading call over 8 answers: about 144,500, so about 18,000 per grade. Runs took 1.5 to 3 minutes; each grading call about 1 minute.
- The original plan (36 separate agents) would have cost about 3 million.

## Method findings

1. Scoreability: all five dimensions were scoreable from the scenario fields and the facts extract alone (graders marked 40 of 40 TR-01 dimension scores and 18 of 20 TR-03 scores as scoreable). The two exceptions were one question: whether an attachment store that follows the environment needs its own five-facet table.
2. Ceiling effect: 21 of 24 answer-grades scored 11 or 12 of 12. This kind of scenario cannot separate a pack from an unaided Opus run. Scenarios need discriminating conditions: a trap in the extract, a conflict between facts, a missing fact that tempts invention.
3. d1, d3 and d5 never separated answers. d5 is saturated because the prompt line demands dated facts in both conditions. d4 and d2 carry all the variance and depend on the grader's view of what counts as an unsourced claim. Proposal: list in `grader_notes` the specific claims that are not in the extract.
4. `expected` for TR-01 leaves the chosen option open. All 12 TR-01 grades accepted the same choice (a function with the Azure messaging service), so d1 did not discriminate. TR-03 `must_state` asks for a five-facet verdict "for the attachment store" separately, which graders read two ways.
5. Cost model: add a fixed per-spawn overhead (about 80k) to `spec/budget.md`. Batched grading with a different order per pass cut grading to about 18k per grade; allow it in the method and record the order.
6. Three extract items stayed unknown by design (no UAE SMS price, no third-party platform price or residency, no Saudi region). Both conditions handled unknowns well, which is part of why d3 and d4 sit near the ceiling.
7. Both packs are written for knowledge-base work, not for solution decisions. Their effect here was small; whether a decision-oriented skill does better is for M2.

## Open items

- Owner grading of the 4-answer sheet, to check grader agreement.
- M stays at 10 until M2; this trial suggests 18.8 for TR-01 when run-to-run spread is large.
- TR-03 has n=1: repeat before drawing any pack-level conclusion.
