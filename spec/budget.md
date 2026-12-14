# Token budget

Status: **planning assumptions**, derived from ROADMAP 4.2 and re-baselined on 2026-12-10 with the costs measured in M0b and M1 (section 2c). The M2 to M6
figures are still estimates: the cost of drafting a skill has not been measured (no skill exists yet), and M2 measures it. Figures are tokens in thousands (k) or millions (M).

**Budgets are estimates, not limits (OD22, 2026-12-10).** There is no stop line, no spend notice and no ask-before-spending rule. Spend is still tracked: the ledger and `tracker.yml` `token_actual` are updated after every agent batch and reported to the owner. The 8,000-token step cap, the S3 run ceiling and the S3 load checks below are warnings that are measured and reported; no skill is trimmed to fit them. The owner's global stop-loss and production-approval rules are not changed by this.

Two different costs are tracked and never added together:

- **Load tokens**: skill text an agent reads when it does a task. Paid on every task, by the consuming tier. Target: a typical single-country task loads at most about 8k (ROADMAP section 0); a two-country task has its own budget of 11.5k (A-15).
- **Build cost**: tokens spent making and checking the library (research, drafting, fact checks, scenario tests, reviews). Paid once per skill version, plus re-checks.

## 1. Assumptions

| ID | Assumption | Source |
|---|---|---|
| A-1 | Build cost is about 300k Sonnet tokens per skill (research, draft, fact check, tests), for 29 skills. | ROADMAP 4.2 |
| A-2 | A review costs about 150k Opus tokens. There are about 50 review-equivalents: four gates plus a coherence review in each of the 11 milestones M0a to M8, lighter for the small ones (OD29 inserts M2b; its review allocation is set at its P gate). Allocation used here: 5 for M0, M2, M3, M4, M5, M6 and 4 for M0a, M0b, M1, M7, M8 (total 50). M9 has no allocation; each patch release needs its own Opus diff review. | ROADMAP 4.2 (allocation by milestone is this plan's assumption) |
| A-3 | Haiku does the mechanical checks. ROADMAP gives no Haiku figure; it is added here as 10% of the milestone's Sonnet figure. | Assumption |
| A-4 | The Opus draft of decision rules for P1, P5, A5, F7 and S3 (ROADMAP 4.1) costs about 60k Opus tokens per skill, on top of the Sonnet figure. | Assumption |
| A-5 | S3 is built in M2b (moved from M2 by OD29, 2026-12-13) and finished in M6: the second pass costs one extra skill-equivalent (300k Sonnet) in M6, because each flow step is run as a sub-agent in tests. | Assumption (ROADMAP 4.2: S3 is budgeted per step and as a whole) |
| A-6 | C1, C2 and the sector overlays have no line in ROADMAP 4.2. They are costed as two skill-equivalents (600k Sonnet) in M3. | Assumption; the owner may prefer a different figure |
| A-7 | One word is about 1.5 tokens (markdown tables included), so 1,200 words is about 1.8k tokens. | Assumption; the load measurement at M0b.4 replaces it |
| A-8 | Scenario test runs are included in the 300k per skill and run on the consuming tier. Extra Opus spend when Opus is the consuming tier is not budgeted here; it is measured at M2 and added to the plan then. Grading is not in the 300k: see A-9. | ROADMAP 4.2 says "plus scenario tests on the consuming tier"; runs read here as included, which needs confirming at M2 |
| A-9 | Grading of Sonnet-tier scenarios: Sonnet grades every answer and Opus grades a random 25% sample (`spec/test-method.md` section 3). A skill has 2.5 scenarios on average, 3 runs per condition and 2 conditions, so 15 answers. One grade costs 5k to 8k tokens (reviewer's estimate; midpoint 6.5k). One revision and re-test across the library adds 25%. Per-skill scenarios are assumed Sonnet-tier until the M1.4 specs set their tiers; each skill whose scenarios turn out Opus-tier moves about 120k from Sonnet to about 120k Opus. | Measured at M0b.4: 18k a grade when a general-purpose agent grades 8 answers in one call (80k fixed overhead); about 8.5k with the minimal agent type (A-16, section 2b). Use the minimal type; batching is then optional |
| A-16 | The fixed cost of a spawned agent depends on its type: about 80k (general-purpose, Opus, trial), 54k (general-purpose, Sonnet), 151k (documentation-guide), about 4k (minimal fetch-only type, either model). Grading uses the Read-only type (20k alone, 11k batched); a run costs 11k to 24k (section 2b). | Measured at M0b.4 and M1 (one trivial task per type); M1 T0 measured the Read-only type for grading and running (section 2b) |
| A-13 | Opus-tier scenarios are graded in full by Opus, with no Sonnet grade. Among the typical tasks these are TT-03, TT-05 and TT-08 (18 of the 54 answers per scoring round). | Owner decision, round 2 of gate D |
| A-10 | S3 runs one sub-agent per step (16 steps). Records handed in (300 each, at most 10 per step) count in the run ceiling (section 3). Outside it: 300 per record handed out (113 records, one per decision in the step rows) and about 1,000 per step for the dispatch prompt and task (assumed). | `spec/test-method.md` section 6; dispatch figure assumed |
| A-11 | C1 and C2 core packs are planned at about 1,500 words (2,250 tokens) each. This is a guide, not a cap: legal content is never trimmed to fit (OD14, OD15); the measured size is reported against A-15 and a miss goes to the owner. Sector overlays are references. | `spec/test-method.md` section 6 |
| A-12 | The shared common file loads once per task and is about 900 words (1,350 tokens). The limit is advisory (OD22): the file now carries section 8 (acceptance and waivers) and is measured and reported, not shortened; 1,350 stays as the planning figure until it is re-measured at the first checkpoint. In S3 it loads once per step sub-agent. | `spec/skill-format.md` section 6 |
| A-14 | A decision section (scope line, rules, default, options) is about 315 words, so about 420 tokens at A-7 (the skeleton's two decisions average about this). An S3 step loads one per decision in its row. | Assumption; M2 measures |
| A-15 | A two-country task loads both core packs, so it has its own budget: median at most 11,500 load tokens, a warning level (OD33 (1), "warnings only"; nothing fails on it). If a measure is over, one option is a residency-core extract per pack. | Owner decision, round 2 of gate D; assumption until M2 |

Not covered by ROADMAP 4.2 (it prices skills and reviews only), so no figure is derived: the M1 baseline and specs work, M0a and M0b building,
the M7 role files, the M8 fact sweep and the M9 re-checks. Each of these milestones sets its Sonnet and Haiku budget at its own P gate.

## 2. Build cost by tier and milestone

Skills per milestone follow `tracker.yml` (`built_in`). Sonnet = skills x 300k (A-1) plus adjustments (A-5, A-6). Haiku = 10% of Sonnet (A-3). Opus = reviews x 150k (A-2) plus
decision-rule drafting (A-4). The figures are estimates. A milestone or tier that runs more than 25% over is flagged in the milestone report with its cause and a revised figure; nothing stops (OD22).

| Milestone | Skills built | Sonnet | Haiku | Opus reviews | Opus drafting | Opus total |
|---|---|---|---|---|---|---|
| M0a | 0 | set at its P gate | set at its P gate | 600k | 0 | 600k |
| M0 | 0 | see section 4 | see section 4 | 750k | 600k | 1,350k |
| M0b | 0 | 1,300k | 150k | 600k | 0 | 600k (the trial, reduced by the owner, used 994k Opus on top: 8 runs and 2 batched grading passes) |
| M1 | 0 (31 specs) | 3,200k | 150k | 950k (plan `docs/plans/m1-inventory-baseline-specs.md`; includes 160k of calibration runs) | 0 | 950k |
| M2 | 5 (F5, F7, P5, A3, S3) | 5,942k | 150k | 1,100k | 1,159k (drafting 180k, grading sample 280k, typical tasks 699k) | 2,259k |
| M2b | OD29: S3, F4 and S2 (moved here) plus S0 and the method layer | planning estimate, set at the M2b P gate: net new about 13.4M to 22.3M tokens all tiers (docs/plans/architect-method-proposal.md section 6); the extra proof runs approved by OD39 item 13 (2026-12-14: an expected-requirements list per case, a matched lite pair and the sensitivity pair; the matched lite and standard-depth pair is the one-third test, owner-approved by OD40, 2026-12-14): the two pairs add about 0.35M to 0.7M (an estimate, six extra graded runs outside the 72; the lists are extra and small), so about 13.75M to 23.0M in all, inside the 13M to 22M range unless the upper end is reached (proposal section 5) | Haiku for excerpt and link checks only | set at its P gate | set at its P gate | set at its P gate |
| M3 | 5 (F1 to F4, F6) + C1, C2 | 5,150k | 210k | 1,100k | 280k (grading sample) | 1,380k |
| M4 | 5 (P1 to P4, P6) | 4,550k | 150k | 1,100k | 340k (drafting 60k, grading sample 280k) | 1,440k |
| M5 | 8 (A1, A2, A4 to A9) | 7,280k | 240k | 1,100k | 508k (drafting 60k, grading sample 448k) | 1,608k |
| M6 | 6 (X1, S1, S2, S4 to S6) + S3 final | 7,939k | 210k | 1,100k | 1,095k (drafting 60k, grading sample 336k, typical tasks 699k) | 2,195k |
| M7 | 0 | set at its P gate | set at its P gate | 600k | 0 | 600k |
| M8 | 0 | set at its P gate | set at its P gate | 600k | 0 | 600k |
| M9 | ongoing | set per release | set per release | per patch release | 0 | per release |
| **Derived total (M2 to M6)** | 29 skills | **30,861k** | **960k** | 5,500k | 3,382k | **8,882k** |

**OD29 (2026-12-13) note.** S3 (M2), F4 (M3) and S2 (M6) are built in M2b. The M2, M3 and M6 cells above still include them and have not been re-baselined; the M2b estimate nets out F4 and S2 but not S3's M2 share, so S3 is counted in both until the M2b gate P re-baselines these rows.

The M2 to M6 rows above were **re-baselined on 2026-12-10** (section 2c explains each figure). The Sonnet figures of M2 (5,942k) and M6 (7,939k) were raised by 10k and 48k after the S3 run cost was recomputed on 2026-12-10 for the 131 decisions and the A8 and A9 key-input reads (OD22 items 4 and 5; section 2a); they are estimates, re-measured at the first checkpoint (F5 and P5). The earlier planning rows were Sonnet 1,500k, 2,100k, 1,500k, 2,400k and 2,100k (9,600k in total) and Opus 930k, 750k, 810k, 810k and 810k (4,110k in total); they counted 300k Sonnet per skill and 150k per review, and left runs, most grading and the typical-task runs out of the milestone figure.

M1 actual (lower bound, sub-agent totals at completion, main thread excluded): Sonnet about 4,500k against 3,200k; Opus about 1,290k against 950k; Haiku none. Both tiers overran their budgets without a re-plan (finding F-017). The largest Sonnet items were the residency batches (about 1.6M), the inventory (about 1.0M) and the 31 specs (about 1.2M, including stalled and re-run agents).

Comparison with ROADMAP 4.2 ("order of 9M Sonnet and 7.5M Opus"): Sonnet is 8.7M for the 29 skills (29 x 300k); A-5 brings it to 9.0M and A-6 to 9.6M. Opus reviews are
50 x 150k = 7.5M, the same figure as ROADMAP 4.2; with M0's own drafting (600k) and A-4 (360k) the Opus total is about 8.5M. Haiku adds about 1.1M including M0.

**Projected totals of the earlier plan (superseded by section 2c; kept to show what changed).** The current M2 to M6 totals are 30.9M Sonnet and 8.9M Opus (section 2c).

| Tier | Build (section 2) | Grading (section 2a) | S3 test runs (section 2a) | Total |
|---|---|---|---|---|
| Sonnet | 9,600k | 3,948k | 1,181k | **14,729k (about 14.7M)** |
| Opus | 8,460k | 1,308k | 0 | **9,768k (about 9.8M)** |
| Haiku | 1,060k | 0 | 0 | **1,060k (about 1.1M)** |

Without the S3 test runs, Sonnet is about 13.5M. The round 2 reviewer estimated about 13.8M Sonnet and 9.6M Opus; the
difference is Opus grading in full of TT-03, TT-05 and TT-08 (A-13) and the recomputed S3 runs. Both are well above the
roadmap's order of magnitude, and the owner should acknowledge that. The figures are driven, in order, by A-1 (300k Sonnet per
skill, 8.7M), A-2 (150k Opus per review, 50 reviews, 7.5M), A-9 (6.5k per grade, 15 answers per skill) and A-13.

### 2a. Grading and S3 test budget

Per skill (A-9): 15 answers, each graded once by Sonnet (15 x 6.5k = 98k, plus 25% for a re-test = 122k, rounded to **120k Sonnet**); Opus grades 25% of them
(4 answers x 6.5k = 26k, plus 25% = 33k, **33k Opus**). Typical tasks (9 tasks, 54 answers) are scored at M2 and at M6 (assumption). Each time: the six
Sonnet-tier tasks give 36 answers, graded by Sonnet (36 x 6.5k = 234k) with a 25% Opus sample (9 x 6.5k = 58.5k); the three Opus-tier tasks give 18
answers graded by Opus only (A-13; 18 x 6.5k = 117k). So 234k Sonnet and 175.5k Opus each time.
The S3 full-run test (A-10) costs per run the run ceiling (section 3, 114,160) plus 113 records handed out x 300 = 33,900 and 16 dispatches x 1,000 = 16,000:
114,160 + 33,900 + 16,000 = **164,060 per run**, on the consuming tier (assumed Sonnet). Two S3 scenarios x 3 runs is 6 x 164,060 = 984,360, so 984k at M6; at M2 only a fifth of the flow exists (assumption),
so 984,360 / 5 = 196,872, about 197k. S3 answers are graded within the skill grading above. These figures are estimates, re-measured at the first checkpoint (F5 and P5).

Basis kept (OD22 item 5): the M2 cell stays at one fifth of the flow (197k above), and the test-run cost basis of the M2 plan (`docs/plans/m2-pilot.md`, budget section) is unchanged. The covered rows (1a, 1b, 6, 7, 12 and 13) are 43,260 of the 110,160 step sum, 39.3%, so the fifth is a low estimate; the basis is not changed. Only the figures that move with the decision count (131) or with the A8 and A9 key-input reads (OD22 item 4) were recomputed, on 2026-12-10, with the real catalogue and flow readers: the run ceiling 112,060 to 114,160 (section 3), the run cost 156,020 to 164,060 (114,160 + 33,900 + 16,000), the M2 cell 187k to 197k, the M6 cell 936k to 984k, the S3 test-run total 1,123k to 1,181k (197k + 984k), the Sonnet total of the earlier plan 14,671k to 14,729k (9,600k + 3,948k + 1,181k) and the M2 to M6 Sonnet total 30,803k to 30,861k (+10k at M2, +48k at M6). All are estimates, re-measured at the first checkpoint (F5 and P5).

| Milestone | Skills tested | Sonnet grading | Opus sample | Typical tasks (Sonnet / Opus) | S3 test runs (Sonnet) |
|---|---|---|---|---|---|
| M2 | 5 | 600k | 165k | 234k / 176k | 197k |
| M3 | 5 | 600k | 165k | | |
| M4 | 5 | 600k | 165k | | |
| M5 | 8 | 960k | 264k | | |
| M6 | 6 | 720k | 198k | 234k / 175k | 984k |
| **Total** | 29 | **3,480k** | **957k** | **468k / 351k** | **1,181k** |

Grading totals: Sonnet 3,948k and Opus 1,308k. The S3 test runs are extra Sonnet build cost of 1,181k (estimate). Revision re-tests beyond the 25%
allowance, and any full Opus re-grade triggered by the calibration rule, are not included; the milestone report records them.

### 2b. Spawn overhead and the test runner (measured at M0b.4 and M1)

The trial measured a general-purpose agent on Opus at about 80k tokens before it reads the task. At M1 the same trivial task ("reply OK", no tools) was
measured on other agent types: general-purpose on Sonnet about 54k; the documentation-guide type about 151k (it loads reference material); the minimal fetch-only type about 4.0k on Sonnet and
4.2k on Opus. The overhead depends mainly on the agent type's system prompt and tool list; for the general-purpose type it also differs by model. One measurement per type, not a series.

The minimal fetch-only type cannot read files, so every prompt and answer would have to pass through the main thread. M1 task T0 therefore tried the file-reading agent type that carries only a Read tool
(Opus, 2026-12-09). Results:

- **Grading works.** It re-graded all six trial answers; every grade was within one point of the trial's two passes on every dimension, and no disqualifier decision differed.
  One answer graded alone cost 20.2k tokens; five answers in one call cost 56.2k (11.2k each, the rubric being read once).
- **Running is not reliable.** Six runs of TR-01 (three with the pack, three without) cost 23.1k to 23.9k with the pack and 11.1k to 15.3k without. Five answered the task; one summarised the task file instead
  of answering it (a 17% failure rate, so about one run in six has to be repeated). The failure is easy to see (the answer has no decision record) but a harness must check for it. The score range of the five answers was not graded,
  to save about 100k tokens: the runner is not accepted until the M2 pilot grades it. Agent types with a narrower purpose refuse the task (the credential-redaction type did, 2 of 2).
- **Saving answers costs the main thread.** The output files of background agents are empty on disk, so an answer reaches the main thread as a message and has to be copied into a file
  (about 5k output tokens each) before a blind grader can read it.

| Item | Section 2 or 2a figure | Measured or estimated |
|---|---|---|
| One grade, alone | 6.5k | 20.2k (measured) |
| One grade, five answers per call | 6.5k | 11.2k each (measured) |
| One scenario run (prompt, facts extract, skill or pack, answer) | inside the 300k build budget (A-8) | 11k to 15k without a pack, 23k to 24k with a 4.7k-word pack (measured), plus about 5k of main-thread copying; about 17% repeats |
| Grading per skill (15 answers, batched) | 98k, with re-test 122k | about 168k, with re-test about 210k |
| Runs per skill (15, with copying and repeats) | | about 350k to 450k |

Grading in section 2a therefore rises by about 70% (Sonnet 3.9M to about 6.7M, Opus 1.3M to about 2.2M), and runs per skill (about 350k to 450k) do not fit inside A-8's 300k build budget
together with drafting, which M2 re-baselines against real runs. The owner's 2026-12-09 acceptance of the grading cost was given on the older figures. Options to cut the cost: (a) a script that calls
the model API directly for runs and grades, reading and writing files itself (needs an API key, the owner's decision; it removes the start-up and copying cost); (b) a headless command-line run with
a minimal prompt and no tools (the command is not installed here); (c) fewer answers per skill, which the owner decides. With a general-purpose spawn per run the cost would be about 1.35M per skill.
M1 proceeds on the Read-only type for grading; M2 decides the runner after its pilot measures real runs.

### 2c. Re-baseline of M2 to M6 (2026-12-10, finding F-017)

**What was measured, and what was not.** M1 built no skills, so the cost of drafting a skill is still unmeasured. Three costs were measured and are used below: the cost of a review (M1), the cost of a grade and of a run (M1 T0, section 2b) and the M1 overrun pattern.

| Input | Earlier figure | Re-baselined figure | Basis |
|---|---|---|---|
| Review, Opus | 150k (A-2) | **220k** | M1: Opus 1,290k less the 197k calibration runs, over five reviews (gates P, D, I, R and coherence) is about 219k. Gate I alone was 225k and gate R 269k. |
| Draft, research and fact checks per skill, Sonnet | 300k (A-1) | **300k, unchanged** | Not measured. The M1 overrun came from fact batches that were re-checked and from spec agents that stalled and were re-run, not from drafting. M2 measures it (checkpoint below). |
| Scenario runs per skill, Sonnet | inside the 300k (A-8) | **400k** | Section 2b: 350k to 450k for 15 runs with main-thread copying and about 17% repeats. They do not fit inside the 300k. |
| Grading per skill | 122k Sonnet, 33k Opus (A-9) | **210k Sonnet, 56k Opus** | Section 2b: 11.2k a grade batched, 15 answers, plus the 25% re-test; Opus grades a 25% sample. |
| Typical tasks, each scoring round (M2 and M6) | grades only: 234k Sonnet, 176k Opus | **1,195k Sonnet, 699k Opus** | 54 answers at 11.2k a grade (36 Sonnet-tier, 9 of them also sampled by Opus, 18 Opus-tier), plus the 54 runs at about 22k each (assumption: half with a pack, half without, 5k copying). The earlier plan did not price the runs. |
| S3 runs, M2 and M6 | 187k and 936k | **197k and 984k** (estimate) | Run ceiling 114,160 (section 3), assumption; arithmetic in section 2a. |

Per skill the Sonnet cost is therefore 300k + 400k + 210k = **910k** and the Opus grading sample is **56k**; Haiku stays at 10% of the draft figure (A-3). Each milestone is: skills x 910k, plus C1 and C2 (600k, M3), S3 final (300k, M6), S3 runs (M2, M6) and the typical-task round (M2, M6) for Sonnet; and five reviews x 220k, plus drafting (A-4), the grading sample and the typical-task round for Opus. Section 2 holds the results.

| Tier | M2 to M6 plan (earlier) | M2 to M6 plan (re-baselined) | Change |
|---|---|---|---|
| Sonnet | 9,600k build + 3,948k grading + 1,181k S3 runs = 14,729k | **30,861k** | about 2.1 times |
| Opus | 4,110k build + 1,308k grading = 5,418k | **8,882k** | about 1.6 times |
| Haiku | 960k | **960k** | unchanged; M1 used none |

Spent so far, lower bounds from `tracker.yml`: M0 Sonnet 804k and Opus 1,260k; M0b Sonnet 1,000k and Opus 1,488k (994k of it the trial); M1 Sonnet about 4,500k and Opus about 1,290k. M7 and M8 are priced at their own P gates; their eight reviews at 220k each add about 1.8M Opus.

**What drives the figure.** Runs and grading are 610k of the 910k per skill. Three options would cut it; each is the owner's decision and none is assumed above. They are not additive.
(a) An API script that runs and grades by itself, reading and writing files, removes the start-up and copying cost. It needs an API key and a different set-up (F-015, owner question 5); the saving is not measured. (b) Fewer answers per skill: 9 instead of 15 (for example 3 runs in each of 2 conditions for 1.5 scenarios on average, instead of 2.5) would cut about 40% of runs and grading, about 244k a skill and about 7.1M Sonnet in all. (c) Accept the cost.
Option (b) weakens the power to separate a skill from an unaided model (F-016) and needs the owner's say.

**Checkpoint rule (changed by OD22: tracking and reporting, no stop line).** (1) The main thread adds every sub-agent's reported total to `token_actual` in `tracker.yml` and to the ledger at the end of each batch, before starting the next, and reports the running figure against each tier's budget to the owner. (2) There is no notice level and no stop level: a tier over its estimate is reported, not stopped. (3) M2 has a measuring checkpoint: after the first two skills (F5 and P5) have been drafted, run and graded, the main thread reports the measured 300k, 400k and 210k and re-baselines M3 to M6, whatever the variance. A tier more than 25% from the estimate at that point is flagged to the owner with the cause and a revised figure for the M2 to M6 plan, not only the M2 row.

## 3. Load tokens

The tiers are in ROADMAP 2.1 and `spec/vocabulary.yml` (`load_tiers`, `load_limits`). Token figures use A-7.

| Tier | Size limit | Tokens (planning) | Loaded |
|---|---|---|---|
| Catalogue line | description at most 40 words, about 60 tokens per entry | 60 each | Always |
| Skill body | about 1,200 words | up to 1,800 | When the skill triggers |
| Reference | about 1,500 words | up to 2,250 | When a step names it |
| Service card | 150 to 250 words | 225 to 375 | When a step names it |
| Core context pack (C1, C2) | about 1,500 words | up to 2,250 | When that country is in scope; one per country |
| Shared common file | about 900 words (A-12) | up to 1,350 | Once per task |

A 40-word description is about 60 tokens (A-7), so the line budget is about 60 tokens; 40 tokens would limit a description to about 28 words. Catalogue size grows as skills are released: the catalogue has 29 skills and 2 context packs, so 31 entries.

| After milestone | Catalogue entries | Always-visible catalogue |
|---|---|---|
| M2 | 5 | 300 tokens |
| M3 | 12 | 720 tokens |
| M4 | 17 | 1,020 tokens |
| M5 | 25 | 1,500 tokens |
| M6 | 31 | 1,860 tokens |

Worked ceiling for a typical task at M6, with the loading rule (a stage skill is expected to load at most two other skills and, as an advisory figure, three references; context packs are neither):

| Composition | Tokens |
|---|---|
| Catalogue | 1,860 |
| Shared common file (once) | 1,350 |
| Main skill body (maximum) | 1,800 |
| One reference (maximum) | 2,250 |
| **Typical ceiling, one skill and one reference** | **7,260** (within the 8k target, leaves about 740 tokens) |
| Add one other skill body (maximum) | 9,060 |
| Rule maximum: three skill bodies and three references | 15,360 |
| Two-country task, maximum sizes: catalogue, common file, two skill bodies, two core packs (4,500) | 11,310 with the 1,350-token common file used in this table; 11,795 at the measured 1,835 tokens, which is over the 11,500 two-country budget (A-15) by that estimate |

The common file was measured at 1,223 words (about 1,835 tokens at A-7; it moves by a few words with each edit), not the 1,350 tokens the table uses: at 1,835 the one-skill ceiling is 7,745 (still within 8k), one other skill body 9,545, the rule maximum 15,845, and the two-country task 11,795, which is over the 11,500 budget by this estimate. The common-file size is re-measured at the first checkpoint (F5 and P5); nothing is shortened to fit (OD22).

The rule maximum is above the 8k target. The reference and card limits are advisory (owner decision OD15): lint warns above
them, the load of every measured task is reported against the targets, and no skill content is cut to meet a target; a miss
goes to the owner. The structural limits do not guarantee 8k; the measured scenario tasks do
(`tests/scenarios/typical-tasks.md`, `spec/test-method.md`). Context packs count as load but not against the skill and
reference limits. TT-03 and TT-05 are two-country tasks: they are held to 11,500 (A-15), not 8k. M3 (when C1 and C2 are
built) measures real pack sizes; if M2 or M3 measures a task over its level, one option is a residency-core extract per pack,
not a quietly higher budget. All these levels are warnings, measured and reported; none fails a task (OD33 (1)). Load tokens
per scenario task are recorded at every milestone and compared with 8k or 11.5k in the milestone report.

**S3 run ceiling** (*estimate*, recomputed on 2026-12-10 for the 131 decisions and the A8 and A9 key-input reads, to be re-measured at the first checkpoint, F5 and P5). One sub-agent per step (A-10). Per step: common file 1,350 (A-12) + 420 per decision section (A-14) +
300 per record handed in. Records handed in are the distinct earlier records that the key inputs of the row's decisions name in `spec/decision-catalogue.md`,
plus the baseline records every design step reads once they exist (D-F5-01, D-F7-01, D-F7-02, D-F2-03), at most 10; steps 12 and 13 read every record through
a roll-up table and count at the cap.

| Step | Decisions | Records in | Load (1,350 + 420 x decisions) | Handed in (300 x records) | Step total |
|---|---|---|---|---|---|
| 1a | 7 | 1 | 4,290 | 300 | 4,590 |
| 1b | 7 | 2 | 4,290 | 600 | 4,890 |
| 1c | 4 | 7 | 3,030 | 2,100 | 5,130 |
| 1d | 6 | 9 | 3,870 | 2,700 | 6,570 |
| 2 | 8 | 9 | 4,710 | 2,700 | 7,410 |
| 3 | 6 | 10 | 3,870 | 3,000 | 6,870 |
| 4 | 15 | 10 | 7,650 | 3,000 | 10,650 |
| 5 | 3 | 9 | 2,610 | 2,700 | 5,310 |
| 6 | 12 | 10 | 6,390 | 3,000 | 9,390 |
| 7 | 15 | 10 | 7,650 | 3,000 | 10,650 |
| 8 | 7 | 10 | 4,290 | 3,000 | 7,290 |
| 9 | 2 | 10 | 2,190 | 3,000 | 5,190 |
| 10 | 4 | 10 | 3,030 | 3,000 | 6,030 |
| 11 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 12 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 13 | 7 | 10 | 4,290 | 3,000 | 7,290 |
| **Sum** | **113** | **137** | **69,060** | **41,100** | **110,160** |

Ceiling = orchestrator 4,000 + 110,160 = **114,160** tokens per full run, an estimate (16 x 1,350 = 21,600; 113 x 420 = 47,460; 137 x 300 = 41,100; 21,600 + 47,460 + 41,100 = 110,160). The A8 and A9 key-input reads
(OD22 item 4) move three rows: step 1d from 8 to 9 records (D-A8-01 reads D-F6-03), step 9 from 7 to 10 (12 distinct records, counted at the cap of 10) and step 10 from 7 to 10 (18 distinct, at the cap): +7 records, +2,100 tokens, from 112,060. The decision count (113 in the step rows, 131 in the catalogue) is unchanged by the reads. Every step's load
is under the 8,000 step cap, a warning level that is measured and reported, not a limit that fails; no skill is trimmed to fit it (largest: step 4 and step 7, 7,650 each; no other step is within 1,000 tokens of 8,000, the next being step 6 at 6,390). Step 4 and step 7 each leave 350 tokens: room for a card, not for a 2,250-token reference, so a reference at those steps is loaded in place of a decision section, not in addition. The common file is now 1,223 words (about 1,835 tokens at A-7), not the 900 words (1,350 tokens) the table uses (A-12): at 1,835 each step load is 485 tokens higher, step 4 and step 7 reach 8,135 (above the 8,000 warning level) and the ceiling is 114,160 + 16 x 485 = 121,920. The table keeps 1,350 until the first checkpoint re-measures the file. Recompute when the step table or the key inputs change. Records handed out
and dispatch (A-10) are outside the ceiling and costed in section 2a.

**Effect of M2b.0 (2026-12-13; advisory, OD22; the table above is unchanged until the first checkpoint re-measures).**
Figures use A-7 (1.5 tokens per word); the proposal cites a measured 2.36, at which every overrun below is larger.

- *Handoff.* Appraisal template 1.3 adds the optional fields `satisfies` and `decision_owner` to the decision record and an
  optional `overrides` list of accepted exceptions to the recommendation record. Estimated from field sizes (about four
  characters per token for text, fewer for IDs): `satisfies` with one to four citations and a `decision_owner` role add about
  10 to 35 tokens per record, so a record is about 310 to 335 tokens against the 300 used here, and a step at the cap of 10
  records receives about 3,100 to 3,350. Each `overrides` entry adds about 120 to 320 tokens to its record. On the ceiling:
  137 records x 10 to 35 = 1,370 to 4,795. Records handed out (section 2a): 113 x 10 to 35 = 1,130 to 3,955. A record that
  cites a `REQ` or `CON` also reads its D-S2-01 slice, which is not one 300-token record; its size is measured at M2b.1.
  Step 6 was already at the cap of 10 records, so the new A3 key inputs (D-S2-01, D-P2-06, D-F4-01) add no records.
- *Steps 12 and 13.* The 137 records handed in count steps 12 and 13 at the cap of 10 each, because they read every record
  through a roll-up table, not the 113 records in full. If they received all 113 records at 300 tokens, each would take
  33,900 instead of 3,000, adding 61,800 to the ceiling. How much of an `overrides` entry the roll-up carries (it must carry
  status and expiry for D-S3-04) is measured at M2b.1.
- *Common file.* The record contract, the workload figures and their comparisons, the floors with their conditions, the
  `satisfies` and `decision_owner` rules and the `overrides` contract take the common file from 1,331 to 3,103 words
  (`words.count_words`, 2026-12-13, after the fifth fix round; 2,310, 2,778, 2,883 and 3,026 at the earlier reviews; the
  1,223 above is an older count): growth of 1,772 words against the 400 to 800 that proposal section 3.7 assumed. That is
  about 4,655 tokens against the 1,350 the table uses, so each step load is about 3,305 tokens above the table: 16 x 3,304.5
  = 52,872, and the ceiling at the measured common file is about 167,032 (168,402 to 171,827 with the handoff growth). Three
  step loads pass the 8,000 warning level: steps 4 and 7 at about 10,955 each and step 6 at about 9,695; with the handoff
  growth at the 10-record cap those steps also receive about 350 more tokens of records (about 11,305 and 10,045 in load and
  growth together).
- *Full-run test cost* (section 2a). 164,060 becomes about 219,432 to 225,682: 52,872 from the common file at every step,
  1,370 to 4,795 from records handed in and 1,130 to 3,955 from records handed out (166,560 to 172,810 with the handoff
  growth alone).
- *Single-decision and two-country tasks* (`spec/test-method.md` section 6, maximum sizes). The typical task rises from
  7,260 to about 10,565 (catalogue 1,860, common file 4,655, skill body 1,800, reference 2,250), above the 8,800 level. The
  two-country task rises from 11,310 to about 14,615 (catalogue, common file, two skill bodies, two core packs of 4,500),
  above the 12,650 level, so TT-03 and TT-05 would be reported over it by this estimate.
- *What moving text would do.* Section 9 has 488 words (about 732 tokens); moving it alone would leave the typical task at
  about 9,833 and would break the pointers to "common file section 9" in D-A3-02 D7, D-A3-03 D5 and the F5 inputs. Clearing
  8,800 on maximum sizes would need about 1,177 words off the single-decision path, and 12,650 about 1,310.

**Owner decision OD33 (1), 2026-12-13, at the M2b.0 gate: warnings only.** The single-decision level (8,800) and the
two-country level (12,650) become warnings, measured and reported at every milestone, as OD22 did for the step figure and
the run ceiling (`spec/test-method.md` section 6). No common-file text is moved or cut (OD14, OD22). No tool fails a task on
these levels: the scoring tool's check 4 compares each measured load with the budget given in its load file and reports it to
the owner, never as a reason by itself to trim or withhold (OD14). The first checkpoint re-measures the common file and these
tasks with the consuming model's token counter; moving engagement-path or exception-only text to references with stated load
triggers remains an option for M2b.1, when S0 exists.

By consuming tier: Haiku (mechanical checks), Sonnet (research, drafting, most roles) and Opus (solution architect, review) all use the same 8k target. The roadmap sets no
lower ceiling for the cheaper tiers; M2 measures whether one is needed. For comparison, ROADMAP section 0 gives about 41k for the solution architect today.

## 4. M0 budget

M0 is a size M milestone. Its own budget is set here (the M0 plan requires it). It is an estimate: actual spend is reported per tier and in total, and nothing stops at a level (OD22).

| Tier | What it pays for | Budget |
|---|---|---|
| Opus | Reviews: the gate D and gate P reviews (including the second plan round) and the coherence review (5 review-equivalents, A-2) | 750k |
| Opus | Drafting the format, appraisal template, facts residency design, decision catalogue, S3 flow, test method (judgement work, ROADMAP M0 models) | 600k |
| Sonnet | Facts schema files, bridge design, tracker, matrix, dispositions, budget, integration checks | 600k |
| Haiku | Scrub runs, name and word-count checks | 100k |
| **Total** | | **2,050k** |

Two failed fix rounds on one gate still stop the work for a re-plan (ROADMAP section 4). That is a design rule, not a spend rule.
Actual spend is recorded in `tracker.yml` (`token_actual` of M0) at T7 and reported against this table.

## 5. Milestone report: table to fill

Each milestone report states actual against budget (ROADMAP 4.2). Copy the table, one row per tier, and add the load row.

| Field | Budget | Actual | Variance | Over 25% (flag only)? |
|---|---|---|---|---|
| Sonnet build tokens | | | | |
| Haiku build tokens | | | | |
| Opus build tokens (reviews) | | | | |
| Opus build tokens (drafting) | | | | |
| Scenario tests on the consuming tier | | | | |
| Grading: Sonnet grades and Opus sample | | | | |
| S3 test runs including sub-agent overhead | | | | |
| Total build tokens | | | | |

| Load measure | Target | Measured | Within target? |
|---|---|---|---|
| Typical task, skill text loaded (tokens) | 8k | | |
| Largest scenario task (tokens) | 8k; two-country 11.5k | | |
| S3, per step and in total (once S3 exists) | 8,000 per step; run ceiling 114,160 (section 3, estimate): warning levels, measured and reported | | |

| Report item | Value |
|---|---|
| Milestone, date | |
| Skills released / planned | |
| Gate verdicts (D, P, I, R, coherence) | |
| Open findings | |
| Open owner decisions | |
| Risks | |
| Next milestone | |

Variance is (actual - budget) / budget. Any cell over 25% is flagged: the report names the cause and the revised figure, and work continues (OD22).
