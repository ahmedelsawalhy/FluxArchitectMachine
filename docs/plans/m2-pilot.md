# M2 Pilot: F5, F7, P5, A3, the S3 flow and the KB bridge: work plan (v1, for the plan gate)

Status: draft for gate P. Branch `claude/m2-pilot` (library worktree `m2-plan`); the bridge work is in a separate KB worktree (T6).
Sources: ROADMAP M2 and 4.1 to 4.3, `spec/budget.md` (section 2c, checkpoint rule), `spec/test-method.md`, `spec/kb-bridge.md`, the five pilot specs
in `spec/skills/` (owner-reviewed 2026-12-10, OD13), `docs/m1/open-questions.md`, tracker findings F-010, F-012, F-015, F-016, F-018 to F-021.

## Goal

Prove, on five representative skills, that the format, the facts pipeline, the test method and the KB bridge work, and fix the measured
figures that every later milestone relies on: cost per skill, the win margin M, load tokens per task, the S3 run ceiling, the re-check cost.
Exit (ROADMAP M2): every pilot skill beats its baseline, residency and cost verdicts are present, each measured task is inside its load budget, the
bridge is proven end to end, all four gates and the coherence review pass, tokens are inside budget.

Rule from the owner (OD14): no skill is weakened to meet a size or token budget. A skill that is over budget is reported with the reason and the
owner decides; nothing is cut to make a number pass. Size and load figures are measured and reported.

## Scope

In: the five skills with references and the three Service Bus family cards; the S3 skill (orchestrator, step table, step sub-agent protocol) tested
on the steps the pilots cover; scenarios, trigger tests, scoring tools; bridge changes K1 to K9 in the KB (owner approval for each merge);
measurements M2.7. Out: the other 24 skills and C1, C2; sector overlays; M0a quick wins; retiring any old pack; any role cutover (M7).

## Dependencies and entry check

- Entry (standard): M1 closed (done 2026-12-10, `tools-v0.2.0`), pilot specs approved (done, OD13), facts researched (T3 does it for the pilots; the 700
  verified facts of M1 are the base). Residency facts are due for re-check on 2027-02-07; the pilot facts are fetched fresh in T3.
- The KB is in production. T6 touches only a KB worktree until the owner approves a merge. Nothing in this plan merges, pins, restarts or dispatches
  against the scheduled checkout without the owner's explicit approval in the current conversation.
- Models: Sonnet researches, drafts, builds tools and KB code; Opus drafts the decision rules of F7, P5 and S3 (A-4) and reviews every gate (high effort);
  Haiku does mechanical checks and M2.7 re-checks. The main thread is the only committer.

## Review Focus (what a reviewer should try to break)

1. **Runner reliability.** The Read-only agent type summarised the task instead of answering in 1 of 6 trial runs. The harness must detect an answer
   with no decision record, repeat it, and count the repeat in the cost.
2. **Leakage between drafter, scenarios and grader.** The drafter must not read scenarios or expected answers; the facts extract is identical in both
   conditions; grading is blind and shuffled with the seed recorded.
3. **Scenarios that cannot separate a skill from an unaided model (F-016).** The 51 shape-only seeds are the risk. Each pilot scenario needs a
   discriminating condition and the grader's list of unsourced claims; the "without scores 90 or more" rule is applied, not waived.
4. **KB safety.** A lint error, stale role block, uncommitted or ignored file or dangling pack name stops every daily agent run. Staging follows
   `spec/kb-bridge.md` section 7; each K merge, the first pin and the real dispatch need the owner's approval.
5. **Residency honesty.** KSA has 0 of 155 verified cells. Unknown stays unknown. The shared acceptance rule (OD13) must appear identically in F5, F7, P5 and S3
   and be tested: a scenario where the architect is tempted to accept an open fact for the client must score zero if it does.
6. **Cost control.** M1 overran both tiers without a re-plan. The ledger and the checkpoint after F5 and P5 (T5) are mandatory, not advisory.
7. **Public repository hygiene.** Transcripts, raw grades and KB identifiers stay local; `scripts/scrub-check.sh` runs before every commit.

## Tasks

### T0 Entry decisions and light gate D (before any drafting)
Resolve four carried findings in `docs/m2/entry-decisions.md`, then a light gate D by a fresh Opus (about 100k).
- **F-018 upstream records.** Pilots need records from skills built later (P5: D-P1-03, D-P6-02, D-P6-03; F7: D-F6-01). Supply them as **fixtures**:
  `tests/fixtures/upstream/<scenario id>.yml`, decision records in the template shape, marked `fixture: true`, never register facts and never loaded
  by a skill. The M2 S3 run covers steps 1b, 6 and 7 and the F5, F7 and S3 decisions of steps 12 and 13 (F5 D-F5-02 and D-F5-03, F7 D-F7-03 and
  D-F7-04, S3 D-S3-03 and D-S3-04); every other step is `not built` in the table and fed by fixtures.
- **F-019 card list.** One list in `inventory/matrix.yml`, cited by the specs. A decision loads at most three cards (rule L12). M2 builds the three cards
  A3's D-A3-03 loads (Service Bus, Event Grid, Event Hubs); A3's other cards, and A5 and A7's, are built at M5.
- **F-020 feeds.** Define Feeds as "informs, plus loop-back". List the order breaches that touch the five pilots and fix those; breaches in other
  skills are fixed at their milestone. The two gaps (data-flow mapping, support-access facet) each get an owner: recommended F7, inside D-F7-01.
- **Worked scenario shape.** Settle the scenario file layout and the fixed answer line per the test method, with the OD13 acceptance rule in `must_state`.
Done when: the file exists, the catalogue count and lint are unchanged or changed by an explicit, reviewed edit, and the light gate D passes.

### T1 Tooling `tools-v0.3.0` (TDD, alongside T2 and T3)
New `tools/library/scenarios.py` and CLI commands, with tests, in the order the pipeline needs them:
`scenario-prep` (assemble the with and without prompts from a scenario, the fixed answer line, the facts extract and the skill load list; record the
load list and estimated load tokens); `scenario-collect` (store an answer under a run ID, detect an answer with no decision record, mark it a repeat);
`scenario-grade-sheet` (shuffle answers per pass with a recorded seed, strip condition and skill names); `scenario-score` (run scores, scenario means,
M = max(10, 2 SE), win rule 1 to 3, the not-worth-keeping checks 1 to 4, Sonnet and Opus calibration, mean absolute and signed differences);
`trigger-sheet` and `trigger-score` (20 prompts per skill, pass 9 of 10 positives and at most 1 negative). Also close the F-021 minors, run the F-010 plugin
relative-path test with a session-only plugin directory, and add a false-positive log for lint (needed by M2.7).
Load tokens are estimated at 1.5 per word (A-7) and checked against agent-reported totals on one with-and-without pair; the difference is recorded as
an assumption check, not hidden. Done when: tests green, lint and specs unchanged, the commands run on a dry scenario with a stub answer.

### T2 Scenarios, fixtures and trigger prompts (agents that are not the skill's drafter)
Scenarios from the 15 seeds in `spec/skills/` (three per pilot, all owner-reviewed): three scenarios for F7, P5 and S3 (residency-check skills) and two for F5 and A3, 13 in all, an average of 2.6 that fits the 15-answers-per-skill budget; the seeds the owner named to keep (F5 seed 1, F7 seed 1, P5 seed 2, A3 seed 3) are among those written, and the unwritten seeds stay in the specs. Each scenario is written, with `expected`, `must_state`, `disqualifiers` and `grader_notes`, plus fixtures for upstream records, plus the full
TT-03 and TT-04 files (the only typical tasks whose skills exist at M2; the other seven are reported "not measurable yet"). Each scenario carries a
discriminating condition and the list of claims the grader must treat as unsourced. Scenarios are synthetic unless the owner supplies a task to anonymise
(owner decision 5; the anonymisation check applies). 100 trigger prompts, 60 of them near misses owned by a neighbouring skill. A separate agent reads
the finished scenarios for leakage. Done when: every scenario has all fields, fixtures validate, and a dry `scenario-prep` works for each.

### T3 Research per skill (pipeline stage 2), F5 and P5 first
Per skill, from the "Facts to research" table of the spec: fetch, excerpt, support check by a separate reviewer, merge. Pilot skills research their own
price facts (A3 tier prices and limits; P5 credit and licensing facts; F7 region and data-movement facts). Residency records are written with every facet value
the page gives and `unknown` where it gives none; a KSA value is recorded only when a page gives one. The 66 unverified facts are triaged: any that a pilot
decision cites is re-checked or the decision shows it as unverified; the rest stay carried. Done when: batches merged, `cli lint` clean, no pilot rule cites
an unverified fact without saying so.

### T4 Draft and fact check (stages 3 and 4), F5 and P5 first
Sonnet drafts F5 and the S3 skeleton, A3 and the three cards; Opus drafts the decision rules of F7, P5 and S3 (A-4). The drafter reads the spec, the
register extract and the format spec, not the scenarios. A different agent fact-checks (Haiku: excerpt presence and links; Sonnet: support). Each skill
passes `cli lint` and renders. Size and load are measured and reported, not trimmed (OD14). Done when: each skill lints clean and its fact check is recorded.

### T5 Scenario tests (stage 5) and checkpoint CP1
Runner: in-session Read-only agent type, as decided (OD12 Q5). For each skill: 3 runs per condition per scenario on the consuming tier; blind shuffled
grading (Sonnet grades Sonnet-tier answers, Opus grades a 25% sample, calibration per skill; Opus grades Opus-tier scenarios in full); trigger test; one
revision and re-test if needed; the not-worth-keeping rules apply. **CP1** after F5 and P5 are drafted, run and graded: the main thread reports the measured
draft, run and grading cost per skill against 300k, 400k and 210k, the first estimate of M, and the runner's repeat rate; any tier more than 25% from the
estimate stops the work and goes to the owner with a revised M2 to M6 budget before F7, A3 and S3 proceed. The owner also spot-checks 6 to 8 pilot answers
here (OD12 Q6) to measure agreement with the grader. Done when: `tests/results/m2/summary.md` has a row per skill with a verdict (ship, revise, not worth keeping).

### T6 KB bridge changes K1 to K9 (M2.5a), in parallel from T0, in its own KB worktree
Order from `spec/kb-bridge.md` section 7. **Stage 1:** K8 (reference check extended), the K5 and K6 tests. **Stage 2:** K1 to K4, K7 and K9, all dormant with no tag
pinned; full KB test suite green and lint output unchanged on the real folder. Each change has the tests listed in the design. Opus reviews the code (about 250k). The owner
approves each stage before it merges into the scheduled checkout, with the run lock held and outside the daily run window. Nothing is pinned in T6. Done when: stages 1 and 2 are
approved and merged, or ready and waiting for approval with the evidence listed. T6 does not block T5 or T8; T7 needs stage 2.

### T7 Bridge end to end (M2.6), only after T5 and T6 stage 2
Render a release candidate `v0.1.0` (`render --release --tag`), sync it in the KB worktree as a module (not the installed command), lint, commit, confirm the
integrity check is clean and real pages validate, then run one real architect-role dispatch that passes the KB's citation check. **Open question for the plan gate:** the design
notes that an unattended-configuration dispatch cannot be started from a worktree (spike S1). T7 first finds out how a dispatch can be started from the worktree; if it cannot, the
dispatch needs a merged, pinned folder in the scheduled checkout, which is a production action and needs the owner's explicit approval, a quiet window and a rollback (sync the
previous tag, or revert). Spike S7 (host coverage of the pilot skills' links) is answered here. Done when: the dispatch passes, or the blocker and the approval request are written up.

### T8 Measurements (M2.7), alongside T5
Re-check 20 volatile facts with Haiku and with Sonnet; ground truth is the script's excerpt check plus a human-readable diff of the page; report accuracy and cost per
fact. Count lint false positives from the log. Measure load tokens per task (TT-03, TT-04) against 8k and 11.5k; measure the S3 run on steps 1b, 6, 7, 12 and 13
against the step caps and the per-step ceiling; measure tokens per decision section (the 420 assumption) and the two-country load (A-15). Update `spec/budget.md`
and `spec/test-method.md` with the measured figures, M, and any decision to use a residency-core extract. Done when: a measurements section is in `tests/results/m2/`
and the assumption table in `spec/budget.md` marks each replaced figure.

### T9 Gates I and R, coherence, closeout
Gate I (code, tools, KB changes, skills, tests) and gate R (release readiness, tags, scrub) by fresh Opus at high effort; a coherence review of M2 against the catalogue, the
digest and the roadmap (the format may change, so this one is full). Apply fixes (two failed rounds stop the work). Update the tracker, `docs/m2/open-questions.md`
and the budget report. With the owner's approval: merge `claude/m2-pilot`, push, tag `tools-v0.3.0` and the library release `v0.1.0`. Pins, role changes and any pack retirement are
not part of M2.

## Budget (assumptions; set at this gate; ledger after every batch)

`spec/budget.md` section 2c gives M2 Sonnet 5,932k and Opus 2,259k. That figure assumed a full typical-task round (54 answers) and had no line for tooling,
scenario writing or the bridge. Only two typical tasks are measurable at M2, so that line falls, and the missing lines are added.

| Item | Sonnet | Opus | Haiku |
|---|---|---|---|
| Five skills: draft and research 300k, runs 400k, grading 210k (Opus sample 56k) | 4,550k | 280k | |
| S3 runs on the covered steps (section 2a, a fifth of the flow) | 187k | | |
| Typical tasks TT-03 (Opus-tier, graded in full) and TT-04: 12 answers and their runs | 200k | 200k | |
| T0 entry decisions and light gate D | 100k | 100k | |
| T1 tooling | 350k | | |
| T2 scenarios, fixtures, trigger prompts, leakage read | 260k | | 50k |
| T6 bridge code and KB tests | 700k | 250k (code review) | |
| T7 and T8 end to end, measurements | 250k | | 100k |
| Opus drafting of decision rules F7, P5, S3 (A-4) | | 180k | |
| Reviews: gates I and R, coherence, plan gate (this gate) at 220k each | | 880k | |
| **Plan budget** | **6,597k, set at 6,600k** | **1,890k, set at 1,900k** | **150k** |
| Stop at 125% | 8,250k | 2,375k | 188k |

This is 668k Sonnet (11%) above the figure the owner accepted for M2 (OD11) and 359k Opus below it; the owner approves the new M2 figure with this plan. The M3 to M6 rows in `spec/budget.md`
are re-baselined at CP1 and again at the M2 report.

**Ledger rule.** After every agent batch the main thread adds the reported totals to `tracker.yml` `token_actual` for M2 and compares each tier with its stop line. The owner is told in the next
message at 100% of a tier's budget; work stops and re-plans at 125%. Totals from sub-agents are lower bounds; the main thread's own tokens are counted by an estimate stated in the report.

## Decisions for the owner at plan approval

1. **M2 budget:** Sonnet 6,600k, Opus 1,900k, Haiku 150k (above) instead of the 5,932k and 2,259k of section 2c.
2. **Gap owner (F-020):** F7 takes data-flow mapping and the support-access facet inside D-F7-01. This edits one decision statement in the catalogue and the F7 spec; the count stays at 124.
3. **A real task:** do you want to supply one anonymised real task for the scenario set (decision 5)? If not, all scenarios are synthetic.
4. **Dispatch (T7):** if a real dispatch needs a pinned folder in the scheduled checkout, you will be asked then; nothing is assumed now.

## Exit checklist

- [ ] Gate D (light), P, I, R and coherence passed; findings closed or carried with an owner.
- [ ] Each pilot skill: lint clean, facts verified or labelled, trigger test, win rule, verdict recorded in `tests/results/m2/summary.md`; none released that failed the win rule.
- [ ] TT-03 and TT-04 load tokens reported against 8k and 11.5k; S3 per-step and total load reported against 8,000 and 108,220.
- [ ] M, cost per skill, runner repeat rate, re-check accuracy and cost, and lint false positives measured and written into `spec/budget.md` and `spec/test-method.md`.
- [ ] Bridge K1 to K9 built with tests; each merge approved by the owner or recorded as waiting; one real dispatch passed or the blocker recorded.
- [ ] Tracker: five skills by stage with evidence; M2 gates; token actuals against budget; F-010, F-012, F-015, F-016, F-018 to F-021 closed or carried.
- [ ] `scripts/scrub-check.sh` clean for added and history ranges; no transcripts or raw grades tracked.
- [ ] Owner approves the merge; then tags `tools-v0.3.0` and `v0.1.0`.
