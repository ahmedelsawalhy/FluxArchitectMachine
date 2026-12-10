# M2 Pilot: F5, F7, P5, A3, the S3 flow and the KB bridge: work plan (v4, after two plan-gate rounds and the owner's answers)

Status: v4, approved by the owner on 2026-12-10 (OD21) so T0 can start, on the branch only (adjusted after OD17, OD19 and OD20: all 31 specs now carry the regenerated detail, the five pilot specs are 6,000 to 11,000 words, see "Changes from v4", "Changes from v4 (OD19)" and Review Focus 8). v3 was approved with changes at the light second plan-gate round; the owner then answered the seven plan decisions (OD15, 2026-12-10) and this version applies them. K9 is agreed and the real scenario approved (OD16); the owner approved the plan for the start of T0 at OD21 (branch only; merge, push and tag need separate approval). Branch `claude/m2-pilot` (library worktree `m2-plan`); the bridge work is in a separate KB worktree (T6).
Sources: ROADMAP M2 and 4.1 to 4.3, `spec/budget.md` (sections 2b, 2c and the checkpoint rule), `spec/test-method.md`, `spec/kb-bridge.md`, `spec/s3-flow.md`, the five pilot
specs in `spec/skills/` (owner-reviewed 2026-12-10, OD13), `docs/m1/open-questions.md`, `tracker.yml` (findings F-009, F-010, F-012, F-014 to F-016, F-018 to F-021; RK-01 to RK-04).
Round 1 (fresh Opus, high effort, 2026-12-10) returned changes-requested with 1 blocker, 16 majors and 5 minors; v2 and v3 applied them and round 2. v4 applies OD15 (changes listed at the end).

## Goal

Prove, on five representative skills, that the format, the facts pipeline, the test method and the KB bridge work, and fix the measured figures every later
milestone relies on: cost per skill, the win margin M, load tokens per task, the S3 run ceiling, the re-check cost.
Exit (ROADMAP M2): every pilot skill beats its baseline, residency and cost verdicts are present, each measurable task is inside its load budget, the bridge is
proven end to end by a real dispatch, all four gates and the coherence review pass, tokens are inside budget. M2 does not close on a recorded blocker, a merge
that is only "waiting", or a skill that failed the win rule, unless the owner explicitly amends the exit in the current conversation.

Rules from the owner (OD14, OD15): no skill is weakened to meet a size, word, token or reference budget. An over-budget skill is reported with the reason; the owner decides. The three-reference limit is advisory: lint warns above it, load tokens are measured and reported, and nothing is cut to fit. Lint L12, `spec/test-method.md` section 7 rule 4, ROADMAP 2.1, `spec/skill-format.md` and `spec/budget.md` already say so (v4). T0 and T1 finish the rest (see T0, "Over-budget skills").

## Scope

In: the five skills, their references and the seven service cards A3's spec lists (Service Bus, Event Grid, Event Hubs, Logic Apps, Functions, Data Factory, Communication Services; OD15 decision 6); the S3 skill (orchestrator protocol, step table, step sub-agent protocol), tested on the covered steps; scenarios, trigger tests, scoring tools; bridge changes K1 to K9 in the KB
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

8. **Larger specs (OD17).** The pilot specs now carry full rules, 18 to 27 inputs, 33 to 53 sources, 9 to 43 facts to research (F5 9, S3 15, F7 32, P5 32, A3 43: 131 rows against about 35 assumed) and 27 to 37 open questions each (6,000 to 11,000 words). Whether 300k Sonnet per skill still covers research and drafting is untested: T3 researches about four times as many fact rows as the assumption was built on. A proposed budget adjustment is in the budget section (not applied until the owner approves). CP1 (F5 and P5) reports the measured cost per skill and the facts researched; the stop-and-ask rule at 125% applies.

## Tasks

### T0 Entry decisions and light gate D (before any drafting)
*Pointer (2026-12-10): the figures below are the approved text and stay as written. The figures after T0 are in `docs/m2/entry-decisions.md` sections 3 and 4: 131 decisions, 113 in the step rows, S3 run ceiling 112,060 (not 108,640), covered rows 43,260 of 108,060 (40.0%).*
Write `docs/m2/entry-decisions.md` (about 100k Sonnet) and run a light gate D by a fresh Opus (about 100k). Decisions:
- **F-018 upstream records.** Fixtures: `tests/fixtures/upstream/<scenario id>.yml`, decision records in the template shape, `fixture: true`, never register facts, never loaded by a skill.
- **S3 coverage at M2.** The orchestrator is the main thread, driven by the harness (the Read-only runner cannot spawn agents). Covered rows: 1a (D-S3-01, D-F5-01 only; the F1 and F4 decisions are unbuilt),
  1b, 6, 7, 12 and 13, 41,280 of 104,220 ceiling tokens (40%, not a fifth). Rows 1b, 6, 7 and 1a are **partial** (decisions of unbuilt skills are absent): their measured load is reported with A-14 estimates added
  for the missing sections and is not claimed to prove the 8,000 step cap (step 7 has 770 tokens of headroom). D-S3-02 (loop-back) is exercised by the S3 seeds as a decision scenario, not by the full run.
- **F-019 card list.** One list in `matrix.yml` (repository root), cited by the specs. The A3 spec lists an Azure Communication Services card and a possible Notification Hubs card that `matrix.yml` does not have (the regeneration comparison, F-023); T0 settles both.
- **Spec open questions that T0 settles.** The larger specs carry open questions that M1 assigned to the M2 entry: order breaches and feeds, the D-F7-06 data-flow decision, where a decision runs against the step order, card names, and two-part decisions. T0 closes or carries each with an owner, and updates the specs and the digest in the same change as the catalogue. OD15 decision 6: the three-reference limit in ROADMAP 2.1 is advisory. Lint L12 warns above three references (done at v4, with its test) and still fails a body that names more than two other skills or names a file the sidecar does not list; the two-skill limit has shaped no spec so far and stays an error, and if a first draft hits it the case is reported to the owner, not trimmed. There is **no per-decision cap**. A skill may tell the agent to read the cards of the decision it is taking; that is efficiency guidance, not a limit. Load tokens are measured and reported (T8). A3 builds **all seven cards** its spec lists, so there is no deferral to M5 and no reopening of A3; its body names only built cards. A5 and A7 card lists are checked at their milestones.
- **F-020 feeds, and the new decision D-F7-06 (OD15 decision 2).** Define Feeds as "informs, plus loop-back"; list and fix the order breaches that touch the five pilots. D-F7-06 is a new decision, the data-flow map: every hop the data takes, with the country each system sits in; owned by F7; placed in S3 row 1b before D-F7-01. Support access stays the F7 facet plus D-F3-03 (no new decision). T0 makes these changes explicitly and light gate D reviews each: the catalogue (124 to 125 decisions, with owner and feeds), the F7 spec (decision row, rules, records), the S3 flow table (row 1b gains one decision), the lint order rule, the digest, and `spec/budget.md` section 3 run-ceiling arithmetic (row 1b 4,170 to 4,590 tokens; decisions in the run 106 to 107; total 104,220 to 104,640; ceiling 108,220 to 108,640; covered rows 41,280 to 41,700; records handed out 106 to 107, 300 more). Other breaches are fixed at their milestone.
- **Catalogue and vocabulary change list (OD17 comparisons, OD19; one reviewed change, light gate D).** Nothing in this list is edited before T0, and the catalogue is not changed for the bundled-decision splits until the owner approves the list in `docs/m2/bundled-decisions-review.md`. (a) Residency lines labelled "draft proposal" until a gate reviews them for D-S4-01, D-S6-01, D-S6-03, D-A9-04, D-F2-04 and D-S5-03 (OD19 decision 2). (b) The vocabulary change that adds S1, S4 and S6 to `residency_check_required` (vocabulary first, then SP08 stops accepting n/a for them; their specs already carry the residency sections). (c) Key-input and Feeds gaps found by the comparisons (open-questions row 4), including D-X1-04 feeding A1 at step 5 while it runs at step 11, and D-S1-02 wording "residency assumption per country" changed to the OD13 form (row 6). (d) A source type for non-Microsoft vendor documentation in `spec/vocabulary.yml` (row 10), recommended. (e) The preview-policy sweep: the inputs of A1, A2, P1, P3, P5 and X1 that say "Owner" now read the policy from F5 D-F5-02, as A6 does (OD19 decision 4). (f) The bundled-decision outcome (OD19 decision 1, approved at OD20): the labelled-parts record format in `spec/skill-format.md` and the L15 change that checks each part, for D-P2-02, D-S4-01, D-S6-01, D-S6-02, D-A4-02, D-P5-01 and D-P5-03; and the five splits, D-P2-05 into D-P2-08, D-P2-09 and a narrowed D-P2-05, D-P4-03 with the new D-P4-05, D-F4-03 with the new D-F4-04, D-P5-05 with the new D-P5-07, and D-P6-02 with the new D-P6-06 (tenant isolation; P6, step 1d, after D-P6-02 and before D-P6-03; OD21), giving 130 decisions, or 131 with D-F7-06; D-P6-03 stays as four labelled parts and gains the Copilot in Fabric and Microsoft 365 web search settings, owned by P6 (OD21). Each split needs the catalogue entries, owner-spec records and the ID updates in other specs, the s3-flow rows, the digest amendment, `spec/budget.md` section 3 and 2a arithmetic, and the count tests (`test_catalogue.py`, `test_l09.py`, `test_s3flow.py`); nothing is edited before light gate D passes the change list. The P6 verdicts are in the addendum of `docs/m2/bundled-decisions-review.md`. Cost: see the budget section. The other T0 items settled by OD21: the four ownerless decisions are carried as gaps for review at M3 (S1 price and commercial terms, S2 data inventory, A9 runbooks and incidents, Power Automate governance); the lower-trust source type for non-Microsoft vendor documentation is added to the vocabulary; the D-S1-02 catalogue wording becomes "residency position per country; unconfirmed stays not confirmed"; rule D5 on D-F6-02 stays in the F6 spec; the catalogue key-input and Feeds gaps are fixed in the same reviewed change list.
- **Common-file sentences (T0 drafts; one sentence each, except the first).** The shared acceptance rule for an unconfirmed residency fact (about 80 words, OD13, above); two first-party pages that conflict leave the value unknown with both shown (OD18); a named client owner may accept preview-feature risk in writing (OD18); a client may waive any unmet go-live or test-exit criterion, including a residency criterion, when a named client owner gives it in writing with date, exact scope and a re-check date, and the architect never waives for the client (OD19 decision 3). The S4 and S6 specs already state the waiver route and point to it. F5 D-F5-02 owns the logic for all of them (D7 and S7 now cover preview). Whether hypercare exit criteria and a skipped rehearsal are covered by the waiver sentence is not decided (open-questions row 7).
- **Over-budget skills (OD14, OD15 decision 5).** The sidecar field `size_waiver: {rule, reason, owner_decision}` is added by T1 to the schema and lint L01 (per skill, set only by an owner decision, downgrades that size error to a warning for that skill and is listed in the milestone report). `spec/test-method.md` section 7 rule 4 already says "report to the owner" (changed at v4).
- **Shared acceptance rule placement (OD15 decision 4, answered).** The rule text (about 80 words, OD13) lives once in the common file, which loads once per task including every S3 step sub-agent; F5 D-F5-02 owns the decision logic and cites it; F7, P5 and S3 point to it. T0 drafts the text and updates the OD13 note (done in the tracker at v4).
- **Scenario shape.** File layout, the fixed answer line, `must_state` and `disqualifiers` for the acceptance rule.
- **Role-map row for the dispatch** (T7).
- **K9 long paths (owner agreed 2026-12-10, OD16).** K9 sets the line-ending attribute and needs a Windows long-path decision for the library folder (the spike measured a longest absolute path of 134 characters in a worktree against a 260 limit, and `git add` silently tracked nothing for a path over 260 when `core.longpaths` was false). T0 writes it up with a recommendation: keep library paths short (slug and decision-file names are at most 42 characters) and do not change machine settings, with a lint check on path length, and the owner has agreed. T0 waits for nothing further.
Done when: the file exists, the catalogue count moves from 124 to 125 (and by any approved split) and lint moves only by the explicit, reviewed edits above, the four common-file sentences exist, and the light gate D passes.

### T1 Tooling `tools-v0.3.0` (TDD, alongside T2 and T3)
New `tools/library/scenarios.py` and CLI commands, with tests:
`scenario-prep` (assemble with and without prompts from a scenario, the fixed answer line, the facts extract and the skill load list; record the load list and estimated load tokens);
`scenario-collect` (store an answer under a run ID; flag an answer that lacks the fixed answer line's fields: recommended option, rejected options, per-country residency values, facts used, open questions; mark a repeat; cap repeats at two per run slot; report repeats per condition);
`scenario-grade-sheet` (shuffle per pass with a recorded seed; strip condition, skill names, decision IDs, template headings and marker-style citations);
`scenario-score` (run scores, scenario means, M = max(10, 2 SE), win rules 1 to 3, not-worth-keeping checks 1 to 4, calibration; grader variance **pooled across skills** because most scenarios are Opus-tier);
`trigger-sheet` and `trigger-score`. Also: the `size_waiver` field (schema, L01 downgrade, report line), the L12 advisory change tests (code already changed at v4), the F-021 minors, the F-010 test with a session-only plugin directory (fallback if it fails: render plugin-root paths
into the skill text), and a lint false-positive log. **Load-token calibration:** a controlled run set (an agent reads file X and replies "OK", against one that reads nothing, for three file sizes and one table-heavy file);
the measured tokens per word replaces 1.5 only through a recorded test-method change at a gate; the run records the files read from the runner's tool-call record where the main thread can see it, and from the agent's own report only where it cannot; a mismatch with the assembled list flags the run.
Done when: tests green, lint and specs unchanged, every command runs on a dry scenario with a stub answer.

### T2 Scenarios, fixtures and trigger prompts (agents that are not the skill's drafter); F5 and P5 first
Fourteen scenarios from the 15 seeds in the five specs (three seeds each, owner-reviewed, kept as written by OD13): F5 seeds 1 and 2 (Sonnet); F7 seeds 1, 2, 3 (Opus); P5 seed 1 (Opus), seed 2 (Haiku), seed 3 (Sonnet);
A3 seed 1 (Sonnet; the F-AZ-352 trap and the OD13 rule), seed 2 (Sonnet) and seed 3 (Haiku); F5 seed 3 (Opus, D-F5-03) is not run, because the 15-answers-per-skill basis and the Opus cost do not allow it: it is written, and held for the revision reserve or CP1; S3 seeds 1 and 2 (Opus) and 3 (Sonnet). That is 6 Sonnet-tier, 6 Opus-tier and 2 Haiku-tier scenarios, 84 answers at three runs
by two conditions (36, 36 and 12), an average of 6 answers per scenario and 16.8 per skill; the 15-per-skill basis of OD11 is exceeded by 12%, which the budget below counts. Each set is checked against `spec/test-method.md` section 1 (KSA in scope; a case where the countries need different answers; a case where the right answer is to stop or ask) for the skills in
`residency_check_required` (P5, A3, S3), and for F7, which owns the residency decisions; where a set lacks one, the writer adds the condition to one scenario, keeping the decision under test; that is a scenario-level change to a seed the owner reviewed, and it is shown to the owner at CP1. Each scenario has `expected`, `must_state`,
`disqualifiers`, `grader_notes`, a discriminating condition, and the list of claims the grader treats as unsourced. Plus fixtures, plus full TT-03 and TT-04 files (the only typical tasks whose skills exist at M2; the other seven are
"not measurable yet"). Scenarios are synthetic, plus one anonymised real task chosen by Claude from a project folder the owner named (OD15 decision 3): SC-A3-04, an A3 integration-style case on the missing-fact condition, written locally and shown to the owner for approval before anything is tracked (see the end). The owner approved the anonymised text and chose to run it **in addition** (2026-12-10): it is a 15th scenario, Sonnet tier, 6 answers (3 runs by 2 conditions), tracked as `tests/scenarios/SC-A3-04.md`, and costed in the budget table (about 274k Sonnet and 28k Opus). That makes 90 answers over 15 scenarios. Trigger prompts: 100 (10 positive and 10 negative per skill; at least 30 of the 50 negatives are near misses owned by a neighbouring skill
of the 31-entry catalogue, built from the descriptions in the specs). A separate agent reads the finished scenarios for leakage and for any set that gives away its answer. Done when: every scenario has all fields, fixtures validate, a dry `scenario-prep` works for each.

### T3 Research per skill (stage 2), F5 and P5 first; F7, A3 and S3 wait for CP1
Per skill, from its "Facts to research" table: fetch, excerpt, support check by a separate reviewer, merge. Pilot skills research their own price facts (A3 tier prices and limits for the seven cards; P5 credit and licensing facts; F7 region and data-movement facts).
Residency records carry every facet value the page gives and `unknown` where it gives none; a KSA value is recorded only when a page gives one. The 66 unverified facts are triaged: any that a pilot decision cites is re-checked or the decision shows it as unverified; the rest stay carried.
Done when: batches merged, lint clean, no pilot rule cites an unverified fact without saying so.

### T4 Draft and fact check (stages 3 and 4), F5 and P5 first; the others wait for CP1
Sonnet drafts F5, A3 with its seven cards and the S3 skeleton; Opus drafts the decision rules of F7, P5 and S3 (A-4). The drafter reads the spec **with the "Scenario seeds" section removed**, the register extract and the format spec, never the scenarios.
A different agent fact-checks (Haiku: excerpt presence and links; Sonnet: support). Each skill passes lint (with a `size_waiver` only by an owner decision) and renders. Size and load are measured and reported, not trimmed (OD14). Done when: each skill lints clean and its fact check is recorded.

### T5 Scenario tests (stage 5), CP1, then the rest of the pilots; stage 6 batch review
Runner: in-session Read-only agent type (OD12 Q5), with the main thread saving answers. Per scenario: three runs per condition on the consuming tier (Sonnet, Opus or Haiku as the seed states; Haiku-tier answers are graded like Sonnet-tier ones); blind shuffled grading: Sonnet grades Sonnet- and Haiku-tier answers with a 25% Opus sample, Opus grades Opus-tier answers in full;
calibration per skill and pooled; trigger test; one revision and re-test if needed; the not-worth-keeping rules apply. **Runner acceptance:** repeat rate at most 20% and no condition imbalance in repeats above 10 percentage points, checked separately for the Haiku-tier runs (the type was measured on Sonnet and Opus only); otherwise the runner is not accepted and the owner chooses (API script, general-purpose agents, fewer answers).
**Trigger tests** run as a batched proxy: an agent on the consuming tier sees the 31-entry catalogue and 10 prompts per call and names the skill it would load or none. This tests how selectable the description is, not the real harness; the real-harness trigger test is deferred to plugin packaging (M8), recorded as tracker finding F-022 and as a change to `spec/test-method.md` section 5 made at this gate.
**CP1** after F5 and P5 are drafted, run and graded: the main thread reports the measured draft, run and grading cost per skill against 300k, 400k and 210k, the first M, the runner repeat rate and a 20-fact load sanity check; all work on T2, T3 and T4 for F7, A3 and S3, and T6's Opus review, waits for the report.
The owner reviews at CP1 (OD11, OD12): the API runner and the fewer-answers option, the 6 to 8 answer spot-check (Q6), and a revised M2 to M6 budget; any tier more than 25% off its estimate stops the work until the owner decides.
**S3 full-run test** (after S3 and the other four skills exist; the scenario is the Sonnet-tier S3 seed 3 extended to the covered rows, with the six answers graded by Opus): the main thread dispatches one sub-agent per covered row from `scenario-prep`, three runs "with" and three unaided single-agent runs "without" on the same fixtures; sub-agent overhead is counted.
**Stage 6:** one Opus batch review of the five skills from diffs, lint output, scores and token figures (not whole bodies; the five specs are read as the source of the rules). Done when: `tests/results/m2/summary.md` has a row per skill with a verdict (ship, revise, not worth keeping).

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
| A3's two extra cards beyond the five costed in 300k (Logic Apps, Functions): research, card drafting, about 35k each (assumption) | 70k | | 10k |
| Sonnet-tier scenarios: 36 answers, runs 961k, grading 504k, Opus sample 9 answers | 1,465k | 126k | |
| Haiku-tier scenarios: 12 answers, runs on Haiku 260k, Sonnet grading 168k, Opus sample 3 answers; copying 60k on Sonnet | 228k | 42k | 260k |
| Opus-tier scenarios: 36 answers, runs on Opus 781k, Opus grading 504k; main-thread copying 180k on Sonnet | 180k | 1,285k | |
| TT-04 (Sonnet-tier, 6 answers, Opus sample 2) and TT-03 (Opus-tier, 6 answers; copying 30k on Sonnet) | 274k | 242k | |
| S3 full-run test: 3 runs with and 3 without, 6 sub-agents per run with overhead (assumption), 6 answers graded by Opus (84k), copying 30k on Sonnet | 30k | 504k | |
| Trigger tests: 100 prompts in batches of 10, all on Sonnet (a stated deviation from test-method section 5: F7 is Opus-tier; assumption) | 150k | | |
| T0 entry decisions and light gate D | 100k | 100k | |
| SC-A3-04, the real task (OD16): 6 Sonnet-tier answers, runs 160k, grading 84k, copying 30k, Opus sample 2 answers | 274k | 28k | |
| T0 D-F7-06 changes (catalogue, F7 spec, S3 flow, lint order, digest, budget arithmetic; assumption) | 30k | | |
| T1 tooling (basis: M1 T1 100k, T5 80k; about 9 modules, assumption) | 350k | | |
| T2 scenarios, fixtures, trigger prompts, leakage read (14 scenarios at about 12k, fixtures, assumption) | 260k | | 50k |
| T4 fact checks (Haiku mechanical) | | | 100k |
| T6 bridge code and KB tests (8 changes at about 85k, KB code unmeasured, assumption); Opus code review | 700k | 250k | |
| T7 and T8 dispatch, re-check of 20 facts, calibration runs | 250k | | 150k |
| Opus drafting of decision rules F7 (including D-F7-06), P5, S3 (A-4) | | 195k | |
| Revision and re-test reserve | 200k | 250k | |
| Reviews: plan gate (round 1 172k, round 2 about 21k, measured), stage 6 batch review 220k, gate I 250k, gate R 220k, coherence 220k | | 1,103k | |
| **Sum** | **6,061k** | **4,125k** | **570k** |
| **Plan budget (set, OD20)** | **6,750k** | **4,200k** | **800k** |
| Stop at 125% | 8,438k | 5,250k | 1,000k |

The 25% Opus sample rounds up per skill (13 answers, not 12), a 14k difference absorbed in the setting. **The Sonnet figure changed from v3.** The owner approved 5,700k subject to decision 6 (OD15). Decision 6 (seven cards) adds 70k Sonnet and 10k Haiku, and D-F7-06 adds 30k Sonnet and 15k Opus, so the sums were 5,787k Sonnet and 4,097k Opus. The owner then chose to run the real scenario SC-A3-04 in addition (OD16), which adds 274k Sonnet and 28k Opus: Sonnet is set at **6,100k** (sum 6,061k) and Opus at **4,150k** (sum 4,125k, 50k above the approved 4,100k); Haiku keeps 600k (sum 570k). Against OD11's M2 figure: Sonnet 168k higher, Opus 1,891k higher, Haiku 450k higher; Sonnet and Opus together 10,250k against 8,191k (+25%). This is a raise above what you approved at decision 1 and is stated to you in the message that records it. The spec regeneration check (OD16, six specs drafted without a word budget) is a separate owner-requested spend, logged in the ledger and reported; it is not in these sums. The main thread is Sonnet; its copying (about 5k per answer) is costed in the Sonnet column. The Opus rise is the 36 Opus-tier answers (the seeds set the tiers) and the S3 flow test; it is not discretionary under OD14. Levers the owner may use at CP1:
fewer Opus-tier scenarios, or the API runner. M3 to M6 rows in `spec/budget.md` are re-baselined at CP1 and again at the M2 report, with consuming tiers costed from each skill's seeds.

**Adjustment for the larger specs and OD19 (approved at OD20, 2026-12-10; the budget is now set at Sonnet 6,750k, Opus 4,200k and Haiku 800k, replacing 6,100k, 4,150k and 600k).** The five pilot specs list 131 facts to research (about 35 were assumed), so T3 research and the T4 fact checks grow; T0 grows with the catalogue and vocabulary change list, four common-file sentences and the labelled-parts format; T1 gains the L15 labelled-parts check. All figures are assumptions that CP1 (F5 and P5, 41 of the 131 rows) replaces with measurements.

| Item | Sonnet | Opus | Haiku |
|---|---|---|---|
| T3 research of about 95 more fact rows (5k Sonnet each; assumption) | 475k | | |
| T4 fact checks of the same rows (Haiku, 2k each; assumption) | | | 190k |
| T0 change list, four common-file sentences, labelled-parts format (assumption) | 120k | 50k | |
| T1 L15 labelled-parts check and its tests (assumption) | 30k | | |
| **Added** | **625k** | **50k** | **190k** |
| **Sum if applied** | **6,686k** | **4,175k** | **760k** |
| **Plan budget (set, OD20)** | **6,750k** | **4,200k** | **800k** |
| Stop at 125% | 8,438k | 5,250k | 1,000k |

**Cost of the approved splits (OD20) beyond the approved budget: stated, not spent.** The four approved splits (D-P2-05 into three, D-P4-03, D-F4-03, D-P5-05) add T0 work the OD19 proposal did not include: re-sectioning the P2, P4, F4 and P5 decision records and moving their rules (about 160k Sonnet), updating the IDs and ranges in the other specs that cite them (F2, S5, A7, A9, A4, S3, S4, S6; about 60k), the catalogue, s3-flow, digest amendment, budget arithmetic and three count tests (about 60k), the larger S3 test runs the review estimates (about 26k Sonnet), and a longer light gate D (about 50k Opus). That is about **300k Sonnet and 50k Opus**, an assumption from the review's reference counts. Applied to the set budget the sums become about 6,986k Sonnet (236k above 6,750k, 3.5%) and 4,225k Opus (25k above 4,200k); both stay far below the 125% stop lines. The review also adds 2,100 tokens to the S3 run ceiling (108,220 to 110,320 before D-F7-06) and leaves steps 4 and 7 with 350 tokens under the 8,000 cap. **Approved to spend at OD21 (2026-12-10).** D-P6-06 adds about 30k Sonnet and 15k Opus, so the T0 cost beyond the OD19 proposal is about 330k Sonnet and 65k Opus. Against the set budget the sums become about 7,016k Sonnet (266k, 3.9%, above 6,750k) and 4,240k Opus (40k, 1%, above 4,200k); the set budget and stop lines are unchanged, and the owner is told before any spend beyond this figure. Any further split costs the same kinds of edits, costed from the review list before the change is made. The Opus draft rows (F7, P5, S3) are not changed: the drafter now realises rules already written, which should cost less, but that is also untested until CP1.

**Ledger rule.** After every agent batch the main thread adds the reported totals to `tracker.yml` `token_actual` for M2 and compares each tier with its stop line; the owner is told in the next message at 100% of a tier's budget; work stops and re-plans at 125%. Sub-agent totals are lower bounds; the main thread's own tokens are estimated and stated in the report. `token_budget` for M2 is set in the tracker at approval.

## Decisions for the owner: answers (OD15, 2026-12-10) and what is still open

1. **M2 budget: approved.** Sonnet 5,700k, Opus 4,100k, Haiku 600k, stop at 125%, with the Sonnet figure revised only where decision 6 changes it: it is now **5,800k** (decision 6 and D-F7-06; arithmetic in the budget section).
2. **Data flow: answered.** New decision D-F7-06, owned by F7, in S3 row 1b before D-F7-01; 124 to 125 decisions; support access stays the F7 facet plus D-F3-03. T0 makes the explicit changes (T0, F-020).
3. **Real task: Claude chose; approved.** SC-A3-04 (A3 integration style, missing-fact), anonymised text approved by the owner, tracked, runs in addition (OD16).
4. **Shared acceptance rule: common file once**, F5 D-F5-02 owns and cites it (T0).
5. **Over-size skills: yes to both**, `size_waiver` (T1) and test-method rule 4 (done).
6. **Card limit: advisory.** L12 warns; no per-decision cap; A3 builds all seven cards; load measured and reported (done in lint and documents; budget re-costed).
7. **KB integrity check over its own tooling folder:** left as is for M2, revisited at M7. **K9 long paths:** the owner agreed to the recommendation (keep paths short, add a length check, change no machine setting). T0 has no open owner dependency.
8. **Dispatch (T7):** if the real dispatch needs a pinned folder in the scheduled checkout you will be asked then; nothing is assumed now.

Answered by OD19 (2026-12-10): bundled decisions stay as labelled parts only where options and rules belong to one decision, otherwise split (list for approval, no catalogue change yet); S1, S4 and S6 join the residency list, with draft residency lines for six decisions (T0 change list); a named client owner may waive any unmet go-live or test-exit criterion, including a residency one (S4 and S6 specs now, common-file sentence at T0); F5 owns the preview-in-production policy and F4 records tolerance only (F4, F5, A6 specs now); S4 keeps stopping when D-F4-01 is missing. Answered by OD20 (2026-12-10): the bundled-decision list is approved as recommended (four splits, seven labelled parts); the budget adjustment is approved as proposed and set at Sonnet 6,750k, Opus 4,200k, Haiku 800k; the waiver also covers hypercare exit criteria and a skipped rehearsal (S6 updated). Answered by OD21 (2026-12-10): D-P6-02 splits (D-P6-06); D-P6-03 stays as four labelled parts plus the Copilot in Fabric and Microsoft 365 web search settings; the extra T0 cost of the splits is approved to spend; ownerless decisions are carried as gaps for M3; a lower-trust vendor-documentation source type is added at T0; the D-S1-02 wording changes at T0; rule D5 on D-F6-02 stays; T0 fixes the catalogue key-input and Feeds gaps in one reviewed list; a Sonnet check of the 2026-12-15 cut-off runs first; the plan is approved so T0 can start, on the branch only. Nothing else is open for the owner at this gate.

Answered since: K9, keep library paths short, add a path-length lint check, change no machine setting (T0 adds the check). The F2 row is restored, and the C1 and C2 1,500-word cap is reworded as a guide (OD16). Open for the owner: confirm the revised M2 budget (Sonnet 6,100k, Opus 4,150k) and the outcome of the spec regeneration check (below).

## Exit checklist

- [ ] Gate D (light), P, I, R and coherence passed; findings closed or carried with an owner.
- [ ] Each pilot skill: lint clean, facts verified or labelled, trigger proxy test, win rule, verdict in `tests/results/m2/summary.md`; every pilot skill beats its baseline (a failed skill is handled by test-method section 7 and the owner, not skipped).
- [ ] TT-03 (partial) and TT-04 load tokens reported against 11.5k and 8k; S3 per-step and total load against 8,000 and 108,640 (after D-F7-06) with partial rows marked.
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

(Superseded by v4: L12 is advisory, no per-decision cap.) Gate I moved to T6b before T7; merge without squashing. Budget: S3 full-run grading and its seed named, per-skill sample rounding, copying moved to the main thread's tier (Sonnet), trigger proxy deviation stated, plan-gate cost set to the measured figure; set at Sonnet 5,700k, Opus 4,100k, Haiku 600k. Real-harness trigger test recorded as F-022 (M8). F5 seed 3 reason, change-log and scenario-level change notes, tool-call record for files read, Haiku-tier runner check, decision 1 wording.

## Changes from v3 (OD15, the owner's answers)

Budget: Sonnet set at 6,100k and Opus at 4,150k (seven A3 cards, D-F7-06, and the real scenario SC-A3-04 run in addition: 15 scenarios, 90 answers; OD16), Haiku unchanged. New decision D-F7-06 and its T0 edits (catalogue 124 to 125, F7 spec, S3 flow, lint order, digest, budget arithmetic). The three-reference limit is advisory: L12 warns, no per-decision cap, owner decision 7 of v3 removed, A3 builds all seven cards, no M5 reopening. Shared acceptance rule in the common file once. `size_waiver` and test-method rule 4. Real scenario SC-A3-04 (local, awaiting approval, outside the budget table). K9 long-path write-up in T0, T0 waits only for the owner's reply on it. Trigger-proxy note in test-method section 5 (F-022).

## Changes from v4 (OD17, spec regeneration)

The specs were regenerated without a word budget and the regenerated detail and verified class A rows are now carried in the tracked specs (F7, A3, F5, S3, C1, A2, P5, C2, A1, A5, A6, F6 so far; the rest follow in OD17 batches). Effects on this plan: the drafter reads a 6,000 to 11,000 word spec in T4 (small against a 300k draft, but the draft now has to realise every rule and fact row, so the 300k figure is untested and CP1 reports it; Review Focus 8); T3 researches far more fact rows per skill (32 to 43 against about 5 to 8) and CP1 measures that cost; T0 gains the card list and open-question work above. No decision count changes except D-F7-06 (124 to 125). The regeneration itself (about 7M tokens approved at OD17, raised to 13M at OD18; 13.8M spent, 106%) is outside this plan's budget table and is tracked in `docs/m2/spec-regeneration-ledger.md`. The budget rows are not changed until CP1 shows the measured research and draft cost; any tier more than 25% off its estimate stops the work for the owner.

## Changes from v4 (OD19, owner decisions after the batch 4 report)

All 31 specs now carry the regenerated detail (batches 0 to 4, 6 + 6 + 6 + 6 + 7). OD19 is applied as follows. Applied now: the waiver route in the S4 and S6 specs (D3 and D12 of D-S4-02, G1 of D-S6-01); the preview-in-production policy moved to F5 (D7, S7, one input and an A6 feed row), with F4 recording tolerance only and A6 reading the policy from F5; S4 confirmed as it was (stops when D-F4-01 is missing). Recorded for T0, not applied: the residency lines and the `residency_check_required` change, the key-input and Feeds gap list, the preview-policy sweep, the four common-file sentences, and the bundled-decision outcome (the owner approves the list before any catalogue change). T0 text and cost are adjusted above; the budget adjustment is proposed, not set. The plan itself is still not approved for the start of work.

## Changes from v4 (OD20, owner decisions after the OD19 commit)

Budget set at Sonnet 6,750k, Opus 4,200k, Haiku 800k with stop lines 8,438k, 5,250k and 1,000k (the OD19 proposal, approved). The bundled-decision list is approved (four splits, seven labelled parts); T0 gains the split and labelled-parts work, costed above at about 300k Sonnet and 50k Opus beyond the budget and not spent until the owner agrees. The waiver route also covers hypercare exit criteria and a skipped rehearsal (S6 specs updated; common-file sentence at T0 names the wider scope). D-P6-02 and D-P6-03 are being reviewed. The plan is still not approved for the start of work.

## Changes from v4 (OD21, owner answers after the OD20 commit)

The plan is approved for the start of T0 (branch only). D-P6-02 splits into D-P6-02 and D-P6-06; D-P6-03 stays as four labelled parts plus two P6-owned settings; the total is 130 decisions (131 with D-F7-06). The T0 split cost is approved to spend (about 330k Sonnet and 65k Opus beyond the OD19 proposal); the set budget is unchanged. T0 order: the change list in `docs/m2/entry-decisions.md`, light gate D by a fresh Opus, then the catalogue and dependent edits; the common-file sentences and the labelled-parts format with the L15 change do not touch the catalogue.
