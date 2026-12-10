# M2 Pilot: F5, F7, P5, A3, the S3 flow and the KB bridge: work plan (v3, after two plan-gate rounds)

Status: v3, after the light second plan-gate round (approve with changes; applied here). Branch `claude/m2-pilot` (library worktree `m2-plan`); the bridge work is in a separate KB worktree (T6).
Sources: ROADMAP M2 and 4.1 to 4.3, `spec/budget.md` (sections 2b, 2c and the checkpoint rule), `spec/test-method.md`, `spec/kb-bridge.md`, `spec/s3-flow.md`, the five pilot
specs in `spec/skills/` (owner-reviewed 2026-12-10, OD13), `docs/m1/open-questions.md`, `tracker.yml` (findings F-009, F-010, F-012, F-014 to F-016, F-018 to F-021; RK-01 to RK-04).
Round 1 (fresh Opus, high effort, 2026-12-10) returned changes-requested with 1 blocker, 16 majors and 5 minors; this version applies them (changes listed at the end).

## Goal

Prove, on five representative skills, that the format, the facts pipeline, the test method and the KB bridge work, and fix the measured figures every later
milestone relies on: cost per skill, the win margin M, load tokens per task, the S3 run ceiling, the re-check cost.
Exit (ROADMAP M2): every pilot skill beats its baseline, residency and cost verdicts are present, each measurable task is inside its load budget, the bridge is
proven end to end by a real dispatch, all four gates and the coherence review pass, tokens are inside budget. M2 does not close on a recorded blocker, a merge
that is only "waiting", or a skill that failed the win rule, unless the owner explicitly amends the exit in the current conversation.

Rule from the owner (OD14): no skill is weakened to meet a size or token budget. An over-budget skill is reported with the reason; the owner decides. T0 and T1 make
the tooling consistent with this (see T0, "Over-budget skills").

## Scope

In: the five skills, their references and the five service cards A3's three scenarios exercise (Service Bus, Event Grid, Event Hubs, Azure Communication Services, Azure Data
Factory); the S3 skill (orchestrator protocol, step table, step sub-agent protocol), tested on the covered steps; scenarios, trigger tests, scoring tools; bridge changes K1 to K9 in the KB
(owner approval for each merge); measurements M2.7. Out: the other 24 skills and C1, C2; sector overlays; M0a; retiring any old pack; any role change (M7).
Evidence that must stay out of the public repository (transcripts, raw answers, grade sheets, seeds, KB test output) goes to `docs/evidence-local/m2/` (gitignored).

## Entry check and dependencies

- Entry (standard): M1 closed (2026-12-10, `tools-v0.2.0`), pilot specs approved (OD13), facts researched (T3). Residency facts are due 2027-02-07; pilot facts are fetched fresh in T3.
- The KB is in production. T6 touches only a KB worktree until the owner approves a merge. Nothing here merges, pins, restarts or dispatches against the scheduled checkout without the
  owner's explicit approval in the current conversation.
- Models: Sonnet researches, drafts, builds tools and KB code; Opus drafts the decision rules of F7, P5 and S3 (A-4) and reviews every gate at high effort; Haiku does mechanical checks and Haiku-tier
  runs. The main thread is the only committer and plays the S3 orchestrator in tests (T5).

## Review Focus (what a reviewer should try to break)

1. **Runner reliability.** The Read-only type summarised the task instead of answering in 1 of 6 trial runs. Detection is against the fixed answer line's fields (T1), repeats are capped and
   counted per condition, and the runner is accepted only at stated thresholds (T5).
2. **Leakage.** The drafter works from the spec with its "Scenario seeds" section removed and never reads scenarios; the facts extract is identical in both conditions; grading is blind, shuffled,
   with decision IDs, template headings and marker-style citations stripped as well as condition and skill names.
3. **Scenarios that cannot separate a skill from an unaided model (F-016).** Each scenario has a discriminating condition and the grader's list of unsourced claims; the "without scores 90 or more" rule is applied.
4. **KB safety.** A lint error, stale role block, uncommitted or ignored file or dangling pack name stops every daily agent run. Staging follows `spec/kb-bridge.md` section 7; each K merge, the first pin and
   any dispatch against the scheduled checkout need the owner's approval.
5. **Residency honesty.** KSA has 0 of 155 verified cells; unknown stays unknown. The shared acceptance rule (OD13) is in the common file once and cited by F5 D-F5-02 and the other skills; a scenario where the
   architect accepts an open fact for the client carries that as a disqualifier (dimension 1 zero, counted under win rule 3).
6. **Cost control.** M1 overran both tiers without a re-plan. The ledger, the 100% notice and CP1 are mandatory.
7. **Public repository hygiene.** `scripts/scrub-check.sh` runs before every commit; the local scrub-terms file is copied into a new worktree before the first commit.

## Tasks

### T0 Entry decisions and light gate D (before any drafting)
Write `docs/m2/entry-decisions.md` (about 100k Sonnet) and run a light gate D by a fresh Opus (about 100k). Decisions:
- **F-018 upstream records.** Fixtures: `tests/fixtures/upstream/<scenario id>.yml`, decision records in the template shape, `fixture: true`, never register facts, never loaded by a skill.
- **S3 coverage at M2.** The orchestrator is the main thread, driven by the harness (the Read-only runner cannot spawn agents). Covered rows: 1a (D-S3-01, D-F5-01 only; the F1 and F4 decisions are unbuilt),
  1b, 6, 7, 12 and 13, 41,280 of 104,220 ceiling tokens (40%, not a fifth). Rows 1b, 6, 7 and 1a are **partial** (decisions of unbuilt skills are absent): their measured load is reported with A-14 estimates added
  for the missing sections and is not claimed to prove the 8,000 step cap (step 7 has 770 tokens of headroom). D-S3-02 (loop-back) is exercised by the S3 seeds as a decision scenario, not by the full run.
- **F-019 card list.** One list in `matrix.yml` (repository root), cited by the specs. ROADMAP 2.1 limits a stage skill to two other skills and three references (cards count within the three) in one task, and `spec/budget.md` section 3 rests its load ceiling on it, so **L12 stays per skill**. T0 proposes an added per-decision rule (a decision names at most three cards, loaded when that decision is taken) and a runtime sentence in the skill ("read the cards of the decision you are taking; never more than three at once"); because it changes how a roadmap load rule is read, it is owner decision 7 and T0 waits for the answer. Lint (T1) enforces whichever the owner chooses. A3 builds the cards its scenarios exercise (five, or three if the owner keeps the strict rule); its body names only built cards; the remaining cards (and A5 and A7's) are built at
  M5, which reopens A3 for a minor revision recorded as a dependency in the tracker.
- **F-020 feeds.** Define Feeds as "informs, plus loop-back"; list and fix the order breaches that touch the five pilots; the two gaps (data-flow mapping, support-access facet) go to F7 inside D-F7-01
  (owner decision 2 below). Other breaches are fixed at their milestone.
- **Over-budget skills (OD14).** Lint L01 and L12 can fail a skill that is over a size limit. T1 adds a sidecar field `size_waiver: {rule, reason, owner_decision}` that downgrades that size error to a warning for that skill and
  appears in the milestone report; `spec/test-method.md` section 7 rule 4 changes from "trimming loses the win" to "report to the owner". Both are test-method and tooling changes made at this gate.
- **Shared acceptance rule placement (T0 waits for owner decision 4).** The rule text (about 80 words, OD13) lives once in the common file, which loads once per task including every S3 step sub-agent; F5 D-F5-02 owns the decision logic and
  cites it; F7, P5 and S3 point to it. Owner decision 4 below.
- **Scenario shape.** File layout, the fixed answer line, `must_state` and `disqualifiers` for the acceptance rule.
- **Role-map row for the dispatch** (T7) and the K9 long-path decision, written up here for the owner.
Done when: the file exists, catalogue count and lint are unchanged or changed by an explicit, reviewed edit, and the light gate D passes.

### T1 Tooling `tools-v0.3.0` (TDD, alongside T2 and T3)
New `tools/library/scenarios.py` and CLI commands, with tests:
`scenario-prep` (assemble with and without prompts from a scenario, the fixed answer line, the facts extract and the skill load list; record the load list and estimated load tokens);
`scenario-collect` (store an answer under a run ID; flag an answer that lacks the fixed answer line's fields: recommended option, rejected options, per-country residency values, facts used, open questions; mark a repeat; cap repeats at two per run slot; report repeats per condition);
`scenario-grade-sheet` (shuffle per pass with a recorded seed; strip condition, skill names, decision IDs, template headings and marker-style citations);
`scenario-score` (run scores, scenario means, M = max(10, 2 SE), win rules 1 to 3, not-worth-keeping checks 1 to 4, calibration; grader variance **pooled across skills** because most scenarios are Opus-tier);
`trigger-sheet` and `trigger-score`. Also: the per-decision loading rule in lint L12, the `size_waiver` field, the F-021 minors, the F-010 test with a session-only plugin directory (fallback if it fails: render plugin-root paths
into the skill text), and a lint false-positive log. **Load-token calibration:** a controlled run set (an agent reads file X and replies "OK", against one that reads nothing, for three file sizes and one table-heavy file);
the measured tokens per word replaces 1.5 only through a recorded test-method change at a gate; the run records the files read from the runner's tool-call record where the main thread can see it, and from the agent's own report only where it cannot; a mismatch with the assembled list flags the run.
Done when: tests green, lint and specs unchanged, every command runs on a dry scenario with a stub answer.

### T2 Scenarios, fixtures and trigger prompts (agents that are not the skill's drafter); F5 and P5 first
Fourteen scenarios from the 15 seeds in the five specs (three seeds each, owner-reviewed, kept as written by OD13): F5 seeds 1 and 2 (Sonnet); F7 seeds 1, 2, 3 (Opus); P5 seed 1 (Opus), seed 2 (Haiku), seed 3 (Sonnet);
A3 seed 1 (Sonnet; the F-AZ-352 trap and the OD13 rule), seed 2 (Sonnet) and seed 3 (Haiku); F5 seed 3 (Opus, D-F5-03) is not run, because the 15-answers-per-skill basis and the Opus cost do not allow it: it is written, and held for the revision reserve or CP1; S3 seeds 1 and 2 (Opus) and 3 (Sonnet). That is 6 Sonnet-tier, 6 Opus-tier and 2 Haiku-tier scenarios, 84 answers at three runs
by two conditions (36, 36 and 12), an average of 6 answers per scenario and 16.8 per skill; the 15-per-skill basis of OD11 is exceeded by 12%, which the budget below counts. Each set is checked against `spec/test-method.md` section 1 (KSA in scope; a case where the countries need different answers; a case where the right answer is to stop or ask) for the skills in
`residency_check_required` (P5, A3, S3), and for F7, which owns the residency decisions; where a set lacks one, the writer adds the condition to one scenario, keeping the decision under test; that is a scenario-level change to a seed the owner reviewed, and it is shown to the owner at CP1. Each scenario has `expected`, `must_state`,
`disqualifiers`, `grader_notes`, a discriminating condition, and the list of claims the grader treats as unsourced. Plus fixtures, plus full TT-03 and TT-04 files (the only typical tasks whose skills exist at M2; the other seven are
"not measurable yet"). Scenarios are synthetic unless the owner supplies a task to anonymise (owner decision 3). Trigger prompts: 100 (10 positive and 10 negative per skill; at least 30 of the 50 negatives are near misses owned by a neighbouring skill
of the 31-entry catalogue, built from the descriptions in the specs). A separate agent reads the finished scenarios for leakage and for any set that gives away its answer. Done when: every scenario has all fields, fixtures validate, a dry `scenario-prep` works for each.

### T3 Research per skill (stage 2), F5 and P5 first; F7, A3 and S3 wait for CP1
Per skill, from its "Facts to research" table: fetch, excerpt, support check by a separate reviewer, merge. Pilot skills research their own price facts (A3 tier prices and limits; P5 credit and licensing facts; F7 region and data-movement facts).
Residency records carry every facet value the page gives and `unknown` where it gives none; a KSA value is recorded only when a page gives one. The 66 unverified facts are triaged: any that a pilot decision cites is re-checked or the decision shows it as unverified; the rest stay carried.
Done when: batches merged, lint clean, no pilot rule cites an unverified fact without saying so.

### T4 Draft and fact check (stages 3 and 4), F5 and P5 first; the others wait for CP1
Sonnet drafts F5, A3 with its five cards and the S3 skeleton; Opus drafts the decision rules of F7, P5 and S3 (A-4). The drafter reads the spec **with the "Scenario seeds" section removed**, the register extract and the format spec, never the scenarios.
A different agent fact-checks (Haiku: excerpt presence and links; Sonnet: support). Each skill passes lint (with a `size_waiver` only by an owner decision) and renders. Size and load are measured and reported, not trimmed (OD14). Done when: each skill lints clean and its fact check is recorded.

### T5 Scenario tests (stage 5), CP1, then the rest of the pilots; stage 6 batch review
Runner: in-session Read-only agent type (OD12 Q5), with the main thread saving answers. Per scenario: three runs per condition on the consuming tier (Sonnet, Opus or Haiku as the seed states; Haiku-tier answers are graded like Sonnet-tier ones); blind shuffled grading: Sonnet grades Sonnet- and Haiku-tier answers with a 25% Opus sample, Opus grades Opus-tier answers in full;
calibration per skill and pooled; trigger test; one revision and re-test if needed; the not-worth-keeping rules apply. **Runner acceptance:** repeat rate at most 20% and no condition imbalance in repeats above 10 percentage points, checked separately for the Haiku-tier runs (the type was measured on Sonnet and Opus only); otherwise the runner is not accepted and the owner chooses (API script, general-purpose agents, fewer answers).
**Trigger tests** run as a batched proxy: an agent on the consuming tier sees the 31-entry catalogue and 10 prompts per call and names the skill it would load or none. This tests how selectable the description is, not the real harness; the real-harness trigger test is deferred to plugin packaging (M8), recorded as tracker finding F-022 and as a change to `spec/test-method.md` section 5 made at this gate.
**CP1** after F5 and P5 are drafted, run and graded: the main thread reports the measured draft, run and grading cost per skill against 300k, 400k and 210k, the first M, the runner repeat rate and a 20-fact load sanity check; all work on T2, T3 and T4 for F7, A3 and S3, and T6's Opus review, waits for the report.
The owner reviews at CP1 (OD11, OD12): the API runner and the fewer-answers option, the 6 to 8 answer spot-check (Q6), and a revised M2 to M6 budget; any tier more than 25% off its estimate stops the work until the owner decides.
**S3 full-run test** (after S3 and the other four skills exist; the scenario is the Sonnet-tier S3 seed 3 extended to the covered rows, with the six answers graded by Opus): the main thread dispatches one sub-agent per covered row from `scenario-prep`, three runs "with" and three unaided single-agent runs "without" on the same fixtures; sub-agent overhead is counted.
**Stage 6:** one Opus batch review of the five skills from diffs, lint output, scores and token figures (not whole bodies). Done when: `tests/results/m2/summary.md` has a row per skill with a verdict (ship, revise, not worth keeping).

### T6 KB bridge changes K1 to K9 (M2.5a), in parallel from T0, in its own KB worktree
Order from `spec/kb-bridge.md` section 7. **Stage 1:** K8 and the K5 and K6 tests. **Stage 2:** K1 to K4, K7 and K9, all dormant with no tag pinned; full KB test suite green; lint output unchanged on the real folder. Each change has its listed tests and its rollback order
(K2: regenerate role blocks first; K4: re-run page validation first). Opus reviews the code (about 250k) after CP1. The owner approves **each K merge** (kb-bridge section 8) with the run lock held and outside the daily run window; after each merge a smoke test (lint unchanged on the real folder, the run check) passes before the lock is released.
Nothing is pinned in T6. Evidence stays in `docs/evidence-local/m2/`. Done when: stages 1 and 2 are merged with approval; T6 does not block T5 or T8; T7 needs stage 2.

### T6b Gate I
After T5, T8 and T6 stage 2 are complete: gate I by a fresh Opus at high effort (tools, KB changes, skills, tests; about 250k); fixes applied; no more than two fix rounds.

### T7 Bridge end to end (M2.6) and spikes S1, S2 (rest), S7
After T6b. Render with `render --release --tag vX.Y.Z` and create the tag **locally, unpushed**, on the render commit (K1 and K7 accept `vX.Y.Z`; if gate R changes a skill the tag is cut again as the next patch and the first is deleted locally; only the owner-approved final tag is pushed).
Sync it in the KB worktree as a module (not the installed command), with a **worktree-only, on-demand role-map row** for the dispatch that is never merged (a dispatch reads library skills only through a K2 map row); lint, commit, confirm the integrity check is clean and real pages validate; run one real architect-role dispatch that passes the KB's citation check.
Spike S1: start a headless session from the worktree with the scheduled task's exact command line. If that cannot run the unattended configuration, the dispatch needs a merged, pinned folder in the scheduled checkout: that is a production action and needs the owner's explicit approval, a quiet window and a rollback; it is **not** assumed. S7 (host coverage of the pilot skills' links) is answered here.
M2 does not close with this step unresolved unless the owner explicitly amends the exit. Done when: the dispatch passes with evidence.

### T8 Measurements (M2.7), alongside T5
Re-check 20 volatile facts with Haiku and with Sonnet; ground truth is the script's excerpt check plus a human-readable diff of the page; report accuracy and cost per fact. Count lint false positives. Measure load tokens per task for TT-03 and TT-04 against 8k and 11.5k (TT-03 may load C1 and C2, built at M3: report TT-03 as **partial**, add the 4,500-token pack
ceiling, and carry RK-01 to M3; the A-15 two-country measure is likewise partial); the S3 run against the 8,000 step cap and the ceiling (partial rows reported with A-14 estimates); tokens per decision section (the 420 assumption); decision records per step (gate D finding 9, the 12-against-10 case).
Update `spec/budget.md` and `spec/test-method.md` with measured figures, M, and any residency-core extract decision. Done when: `tests/results/m2/` has the measurements and `spec/budget.md` marks each replaced figure.

### T9 Gate R, coherence, closeout
Gate R (release readiness, tags, scrub; 220k) by a fresh Opus at high effort; a full coherence review of M2 against the catalogue, digest and roadmap (the format may change). Apply fixes (two failed rounds stop the work).
Update the tracker (five skills by stage with evidence; gates; token actuals; **F-009** verified against the built design and closed; F-010, F-012, F-015, F-016, F-018 to F-021 closed or carried; **F-014** carried unless the owner revisits history; RK-01 to RK-04 updated), `docs/m2/open-questions.md`, and the milestone report.
With the owner's approval: merge `claude/m2-pilot` **without squashing** (fast-forward or a merge commit, so the tagged commit stays on main), push, tag `tools-v0.3.0` and the final library release tag. Pins, role changes and pack retirement are not part of M2.

## Budget (assumptions; set at this gate; ledger after every batch)

Basis: `spec/budget.md` section 2c per-answer rates (a run about 26.7k, a batched grade about 14k with the re-test allowance, main-thread copying included) applied to the 14 scenarios **by consuming tier** (the first-round blocker). The M2 figure
the owner accepted in OD11 (Sonnet 5,932k, Opus 2,259k) put all skill work on Sonnet and had no line for tooling, scenarios or the bridge.

| Item | Sonnet | Opus | Haiku |
|---|---|---|---|
| Draft and research, 5 skills at 300k (A-1) | 1,500k | | |
| Sonnet-tier scenarios: 36 answers, runs 961k, grading 504k, Opus sample 9 answers | 1,465k | 126k | |
| Haiku-tier scenarios: 12 answers, runs on Haiku 260k, Sonnet grading 168k, Opus sample 3 answers; copying 60k on Sonnet | 228k | 42k | 260k |
| Opus-tier scenarios: 36 answers, runs on Opus 781k, Opus grading 504k; main-thread copying 180k on Sonnet | 180k | 1,285k | |
| TT-04 (Sonnet-tier, 6 answers, Opus sample 2) and TT-03 (Opus-tier, 6 answers; copying 30k on Sonnet) | 274k | 242k | |
| S3 full-run test: 3 runs with and 3 without, 6 sub-agents per run with overhead (assumption), 6 answers graded by Opus (84k), copying 30k on Sonnet | 30k | 504k | |
| Trigger tests: 100 prompts in batches of 10, all on Sonnet (a stated deviation from test-method section 5: F7 is Opus-tier; assumption) | 150k | | |
| T0 entry decisions and light gate D | 100k | 100k | |
| T1 tooling (basis: M1 T1 100k, T5 80k; about 9 modules, assumption) | 350k | | |
| T2 scenarios, fixtures, trigger prompts, leakage read (14 scenarios at about 12k, fixtures, assumption) | 260k | | 50k |
| T4 fact checks (Haiku mechanical) | | | 100k |
| T6 bridge code and KB tests (8 changes at about 85k, KB code unmeasured, assumption); Opus code review | 700k | 250k | |
| T7 and T8 dispatch, re-check of 20 facts, calibration runs | 250k | | 150k |
| Opus drafting of decision rules F7, P5, S3 (A-4) | | 180k | |
| Revision and re-test reserve | 200k | 250k | |
| Reviews: plan gate (round 1 172k, round 2 about 21k, measured), stage 6 batch review 220k, gate I 250k, gate R 220k, coherence 220k | | 1,103k | |
| **Sum** | **5,687k** | **4,082k** | **560k** |
| **Plan budget (set)** | **5,700k** | **4,100k** | **600k** |
| Stop at 125% | 7,125k | 5,125k | 750k |

The 25% Opus sample rounds up per skill (13 answers, not 12), a 14k difference absorbed in the setting. Against OD11's M2 figure: Sonnet 232k lower, Opus 1,841k higher (about 81%), Haiku 450k higher; Sonnet and Opus together 9,800k against 8,191k (+20%). The main thread is Sonnet; its copying (about 5k per answer) is costed in the Sonnet column. The Opus rise is the 36 Opus-tier answers (the seeds set the tiers) and the S3 flow test; it is not discretionary under OD14. Levers the owner may use at CP1:
fewer Opus-tier scenarios, or the API runner. M3 to M6 rows in `spec/budget.md` are re-baselined at CP1 and again at the M2 report, with consuming tiers costed from each skill's seeds.

**Ledger rule.** After every agent batch the main thread adds the reported totals to `tracker.yml` `token_actual` for M2 and compares each tier with its stop line; the owner is told in the next message at 100% of a tier's budget; work stops and re-plans at 125%. Sub-agent totals are lower bounds; the main thread's own tokens are estimated and stated in the report. `token_budget` for M2 is set in the tracker at approval.

## Decisions for the owner at plan approval

1. **M2 budget:** Sonnet 5,700k, Opus 4,100k, Haiku 600k (above), instead of 5,932k and 2,259k. This also accepts 16.8 answers per skill (84 over five skills) instead of the 15 of OD11, and the Opus-tier share set by the seeds.
2. **Gap owner (F-020):** F7 takes data-flow mapping and the support-access facet inside D-F7-01; one decision statement and the F7 spec change; the count stays at 124.
3. **A real task:** do you want to supply one anonymised real task for the scenario set (decision 5)? If not, all scenarios are synthetic.
4. **Shared acceptance rule placement:** OD13 said "written once in F5 D-F5-02". At run time a stand-alone F7, P5 or S3 task would not load F5, so the text is proposed in the common file (once per task), with F5 D-F5-02 owning and citing it. Confirm or keep it in F5.
5. **Over-budget skills (OD14):** a `size_waiver` in the sidecar, set only by an owner decision, downgrades the size lint to a warning for that skill; the test-method not-worth-keeping rule 4 changes to "report to the owner".
6. **Dispatch (T7):** if the real dispatch needs a pinned folder in the scheduled checkout you will be asked then; nothing is assumed now. Also for you: whether to extend the KB integrity check over its own tooling folder (kb-bridge section 8), and the K9 long-path decision (written up in T0).
7. **Load rule (F-019, T0):** keep ROADMAP 2.1's three-reference limit per skill and task (recommended), adding a per-decision cap of three cards; or reading it per decision, which needs a ROADMAP 2.1 and `spec/budget.md` section 3 edit. T0 waits for this answer. T0 also waits for decision 4.

## Exit checklist

- [ ] Gate D (light), P, I, R and coherence passed; findings closed or carried with an owner.
- [ ] Each pilot skill: lint clean, facts verified or labelled, trigger proxy test, win rule, verdict in `tests/results/m2/summary.md`; every pilot skill beats its baseline (a failed skill is handled by test-method section 7 and the owner, not skipped).
- [ ] TT-03 (partial) and TT-04 load tokens reported against 11.5k and 8k; S3 per-step and total load against 8,000 and 108,220 with partial rows marked.
- [ ] M, cost per skill, runner repeat rate, re-check accuracy and cost, and lint false positives measured and written into `spec/budget.md` and `spec/test-method.md`.
- [ ] Bridge K1 to K9 built with tests and merged with the owner's approval; one real dispatch passed.
- [ ] Tracker: five skills by stage with evidence; gates; token actuals against budget; F-009, F-010, F-012, F-015, F-016, F-018 to F-021 closed or carried; RK-01 to RK-04 updated.
- [ ] `scripts/scrub-check.sh` clean for added and history ranges; no transcripts, raw grades or KB output tracked.
- [ ] Owner approves the merge; then tags `tools-v0.3.0` and the final library release tag.

## Changes from v1 (round 1 findings)

Blocker 1: budget by consuming tier (above). 2: scenario sets mapped to test-method section 1, residency-check labels corrected (P5, A3, S3; F7 treated alike), owner-kept seeds recorded in OD13. 3: F-019 per-decision rule, `matrix.yml` path, A3's body names only built cards.
4: OD14 waiver and test-method rule 4. 5: the shared rule in the common file once, disqualifier not "score zero". 6: orchestrator is the main thread, partial rows, 40% coverage, spawn overhead costed. 7: 30 near misses, a stated proxy mechanism and cost, real-harness test deferred to M8.
8: load-token calibration, TT-03 partial. 9: runner checks, repeat cap, acceptance threshold, stripping. 10: drafter reads the spec without seeds. 11: CP1 freezes later work and carries the OD11 and OD12 review items. 12: exit not weakened. 13: local unpushed tag. 14: worktree-only role-map row, S1 route, owner questions.
15: F-009, F-014, F-012, finding 9, RK-01 to RK-04 added. 16: stage 6 batch review added. 17: budget gaps filled, bases stated. 18: 84 answers. 19: per-K approval, rollback order, smoke test. 20: evidence location. 21: F-010 fallback, tracker budget. 22: pooled grader variance.

## Changes from v2 (round 2)

L12 stays per skill with an added per-decision cap, as owner decision 7 (T0 waits). Gate I moved to T6b before T7; merge without squashing. Budget: S3 full-run grading and its seed named, per-skill sample rounding, copying moved to the main thread's tier (Sonnet), trigger proxy deviation stated, plan-gate cost set to the measured figure; set at Sonnet 5,700k, Opus 4,100k, Haiku 600k. Real-harness trigger test recorded as F-022 (M8). F5 seed 3 reason, change-log and scenario-level change notes, tool-call record for files read, Haiku-tier runner check, decision 1 wording.
