# Token budget

Status: **planning assumptions**, derived from ROADMAP 4.2. Every figure here is an estimate to be replaced by measurement at M2 (M2.7 and the
pilot's actual spend). Nothing in this file is a measured result. Figures are tokens in thousands (k) or millions (M).

Two different costs are tracked and never added together:

- **Load tokens**: skill text an agent reads when it does a task. Paid on every task, by the consuming tier. Target: a typical single-country task loads at most about 8k (ROADMAP section 0); a two-country task has its own budget of 11.5k (A-15).
- **Build cost**: tokens spent making and checking the library (research, drafting, fact checks, scenario tests, reviews). Paid once per skill version, plus re-checks.

## 1. Assumptions

| ID | Assumption | Source |
|---|---|---|
| A-1 | Build cost is about 300k Sonnet tokens per skill (research, draft, fact check, tests), for 29 skills. | ROADMAP 4.2 |
| A-2 | A review costs about 150k Opus tokens. There are about 50 review-equivalents: four gates plus a coherence review in each of the 11 milestones M0a to M8, lighter for the small ones. Allocation used here: 5 for M0, M2, M3, M4, M5, M6 and 4 for M0a, M0b, M1, M7, M8 (total 50). M9 has no allocation; each patch release needs its own Opus diff review. | ROADMAP 4.2 (allocation by milestone is this plan's assumption) |
| A-3 | Haiku does the mechanical checks. ROADMAP gives no Haiku figure; it is added here as 10% of the milestone's Sonnet figure. | Assumption |
| A-4 | The Opus draft of decision rules for P1, P5, A5, F7 and S3 (ROADMAP 4.1) costs about 60k Opus tokens per skill, on top of the Sonnet figure. | Assumption |
| A-5 | S3 is built in M2 and finished in M6: the second pass costs one extra skill-equivalent (300k Sonnet) in M6, because each flow step is run as a sub-agent in tests. | Assumption (ROADMAP 4.2: S3 is budgeted per step and as a whole) |
| A-6 | C1, C2 and the sector overlays have no line in ROADMAP 4.2. They are costed as two skill-equivalents (600k Sonnet) in M3. | Assumption; the owner may prefer a different figure |
| A-7 | One word is about 1.5 tokens (markdown tables included), so 1,200 words is about 1.8k tokens. | Assumption; the load measurement at M0b.4 replaces it |
| A-8 | Scenario test runs are included in the 300k per skill and run on the consuming tier. Extra Opus spend when Opus is the consuming tier is not budgeted here; it is measured at M2 and added to the plan then. Grading is not in the 300k: see A-9. | ROADMAP 4.2 says "plus scenario tests on the consuming tier"; runs read here as included, which needs confirming at M2 |
| A-9 | Grading of Sonnet-tier scenarios: Sonnet grades every answer and Opus grades a random 25% sample (`spec/test-method.md` section 3). A skill has 2.5 scenarios on average, 3 runs per condition and 2 conditions, so 15 answers. One grade costs 5k to 8k tokens (reviewer's estimate; midpoint 6.5k). One revision and re-test across the library adds 25%. Per-skill scenarios are assumed Sonnet-tier until the M1.4 specs set their tiers; each skill whose scenarios turn out Opus-tier moves about 120k from Sonnet to about 120k Opus. | Measured at M0b.4: 18k a grade when a general-purpose agent grades 8 answers in one call (80k fixed overhead); about 8.5k with the minimal agent type (A-16, section 2b). Use the minimal type; batching is then optional |
| A-16 | The fixed cost of a spawned agent depends on its type: about 80k (general-purpose, Opus, trial), 54k (general-purpose, Sonnet), 151k (documentation-guide), about 4k (minimal fetch-only type, either model). Scenario runs and grading use the minimal type, so a run costs about 9k and a grade about 8.5k. | Measured at M0b.4 and M1 (one trivial task per type); calibrated in M1 T0 |
| A-13 | Opus-tier scenarios are graded in full by Opus, with no Sonnet grade. Among the typical tasks these are TT-03, TT-05 and TT-08 (18 of the 54 answers per scoring round). | Owner decision, round 2 of gate D |
| A-10 | S3 runs one sub-agent per step (16 steps). Records handed in (300 each, at most 10 per step) count in the run ceiling (section 3). Outside it: 300 per record handed out (102 records) and about 1,000 per step for the dispatch prompt and task (assumed). | `spec/test-method.md` section 6; dispatch figure assumed |
| A-11 | C1 and C2 core packs are at most about 1,500 words (2,250 tokens) each; sector overlays are references. | `spec/test-method.md` section 6 |
| A-12 | The shared common file loads once per task and is at most about 900 words (1,350 tokens). In S3 it loads once per step sub-agent. | `spec/skill-format.md` section 6 |
| A-14 | A decision section (scope line, rules, default, options) is about 315 words, so about 420 tokens at A-7 (the skeleton's two decisions average about this). An S3 step loads one per decision in its row. | Assumption; M2 measures |
| A-15 | A two-country task loads both core packs, so it has its own budget: median at most 11,500 load tokens. If M2 measures a fail, the M2 option is a residency-core extract per pack. | Owner decision, round 2 of gate D; assumption until M2 |

Not covered by ROADMAP 4.2 (it prices skills and reviews only), so no figure is derived: the M1 baseline and specs work, M0a and M0b building,
the M7 role files, the M8 fact sweep and the M9 re-checks. Each of these milestones sets its Sonnet and Haiku budget at its own P gate.

## 2. Build cost by tier and milestone

Skills per milestone follow `tracker.yml` (`built_in`). Sonnet = skills x 300k (A-1) plus adjustments (A-5, A-6). Haiku = 10% of Sonnet (A-3). Opus = reviews x 150k (A-2) plus
decision-rule drafting (A-4). "Stop at" is 125% of the budget: at 25% over in any milestone, any tier, stop and re-plan (ROADMAP 4.2).

| Milestone | Skills built | Sonnet | Sonnet stop at | Haiku | Haiku stop at | Opus reviews | Opus drafting | Opus total | Opus stop at |
|---|---|---|---|---|---|---|---|---|---|
| M0a | 0 | set at its P gate | | set at its P gate | | 600k | 0 | 600k | 750k |
| M0 | 0 | see section 4 | | see section 4 | | 750k | 600k | 1,350k | 1,688k |
| M0b | 0 | 1,300k | 1,625k | 150k | 188k | 600k | 0 | 600k (the trial, reduced by the owner, used 994k Opus on top: 8 runs and 2 batched grading passes) | 750k |
| M1 | 0 (31 specs) | 3,200k | 4,000k | 150k | 188k | 950k (plan `docs/plans/m1-inventory-baseline-specs.md`; includes 160k of calibration runs) | 0 | 950k | 1,188k |
| M2 | 5 (F5, F7, P5, A3, S3) | 1,500k | 1,875k | 150k | 188k | 750k | 180k | 930k | 1,163k |
| M3 | 5 (F1 to F4, F6) + C1, C2 | 2,100k | 2,625k | 210k | 263k | 750k | 0 | 750k | 938k |
| M4 | 5 (P1 to P4, P6) | 1,500k | 1,875k | 150k | 188k | 750k | 60k | 810k | 1,013k |
| M5 | 8 (A1, A2, A4 to A9) | 2,400k | 3,000k | 240k | 300k | 750k | 60k | 810k | 1,013k |
| M6 | 6 (X1, S1, S2, S4 to S6) + S3 final | 2,100k | 2,625k | 210k | 263k | 750k | 60k | 810k | 1,013k |
| M7 | 0 | set at its P gate | | set at its P gate | | 600k | 0 | 600k | 750k |
| M8 | 0 | set at its P gate | | set at its P gate | | 600k | 0 | 600k | 750k |
| M9 | ongoing | set per release | | set per release | | per patch release | 0 | per release | |
| **Derived total (M2 to M6)** | 29 skills | **9,600k** | | **960k** | | 3,750k | 360k | **4,110k** | |

Comparison with ROADMAP 4.2 ("order of 9M Sonnet and 7.5M Opus"): Sonnet is 8.7M for the 29 skills (29 x 300k); A-5 brings it to 9.0M and A-6 to 9.6M. Opus reviews are
50 x 150k = 7.5M, the same figure as ROADMAP 4.2; with M0's own drafting (600k) and A-4 (360k) the Opus total is about 8.5M. Haiku adds about 1.1M including M0.

**Projected totals, all build work counted here** (planning assumptions, replaced by measurement at M2):

| Tier | Build (section 2) | Grading (section 2a) | S3 test runs (section 2a) | Total |
|---|---|---|---|---|
| Sonnet | 9,600k | 3,948k | 1,103k | **14,651k (about 14.7M)** |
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
The S3 full-run test (A-10) costs per run the run ceiling (section 3, 106,540) plus 102 records handed out x 300 = 30,600 and 16 dispatches x 1,000 = 16,000:
**153,140 per run**, on the consuming tier (assumed Sonnet). Two S3 scenarios x 3 runs gives 919k at M6; at M2 only a fifth of the flow exists (assumption),
so 184k. S3 answers are graded within the skill grading above.

| Milestone | Skills tested | Sonnet grading | Opus sample | Typical tasks (Sonnet / Opus) | S3 test runs (Sonnet) |
|---|---|---|---|---|---|
| M2 | 5 | 600k | 165k | 234k / 176k | 184k |
| M3 | 5 | 600k | 165k | | |
| M4 | 5 | 600k | 165k | | |
| M5 | 8 | 960k | 264k | | |
| M6 | 6 | 720k | 198k | 234k / 175k | 919k |
| **Total** | 29 | **3,480k** | **957k** | **468k / 351k** | **1,103k** |

Grading totals: Sonnet 3,948k and Opus 1,308k (stop at 125%: 4,935k and 1,635k). The S3 test runs are extra Sonnet build cost of 1,103k (stop at 1,379k). Revision re-tests beyond the 25%
allowance, and any full Opus re-grade triggered by the calibration rule, are not included; the milestone report records them.

### 2b. Spawn overhead and the test runner (measured at M0b.4 and M1)

The trial measured a general-purpose agent on Opus at about 80k tokens before it reads the task. At M1 the same trivial task ("reply OK", no tools) was
measured on other agent types: general-purpose on Sonnet about 54k; the documentation-guide type about 151k (it loads reference material); the minimal fetch-only type about 4.0k on Sonnet and
4.2k on Opus. The overhead depends mainly on the agent type's system prompt and tool list; for the general-purpose type it also differs by model (54k Sonnet, about 80k Opus). One measurement per
type, not a series. So scenario runs and grading use the minimal type with "use no tools" in the prompt, unless a run needs files or web access.

| Item | Section 2 or 2a figure | Estimate with the minimal runner |
|---|---|---|
| One grade (scenario, answer and rubric in, a short score out) | 6.5k | about 8.5k (the trial's 144.5k for 8 answers, less 80k, plus 4k, divided by 8) |
| One scenario run (prompt, facts extract, skill or pack, answer) | inside the 300k build budget (A-8) | 9k to 19k (4k start-up, 5k to 8k of input, 2k to 4k of answer, the larger with a loaded skill) |
| Grading per skill (15 answers) | 98k, with re-test 122k | about 130k, with re-test 160k |

Grading in section 2a rises by about 30% (Sonnet 3.9M to about 5.1M, Opus 1.3M to about 1.7M); runs, at 15 per skill and up to 19k, are up to about 285k per skill and may not fit inside A-8's 300k
with the rest of the build, which M2 measures. These are estimates until M1 task T0 calibrates the minimal runner (no tool calls, grades within a point of the trial's grades, scores in the trial's range)
and the M2 pilot measures real runs. If the calibration fails, the options are: (a) a script that calls the model API directly for runs and grades (needs an API key, the owner's decision); (b) a headless
command-line run with a minimal prompt and no tools (measure its overhead first); (c) several runs in one spawn, which loses independence between runs. With a general-purpose spawn per run the cost would be about
1.35M per skill. The owner's 2026-12-09 acceptance of the grading cost was given on the older figures; the new ones are higher by about a third, not by a multiple.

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

Worked ceiling for a typical task at M6, with the loading rule (a stage skill loads at most two other skills and three references; context packs are neither):

| Composition | Tokens |
|---|---|
| Catalogue | 1,860 |
| Shared common file (once) | 1,350 |
| Main skill body (maximum) | 1,800 |
| One reference (maximum) | 2,250 |
| **Typical ceiling, one skill and one reference** | **7,260** (within the 8k target, leaves about 740 tokens) |
| Add one other skill body (maximum) | 9,060 |
| Rule maximum: three skill bodies and three references | 15,360 |
| Two-country task, maximum sizes: catalogue, common file, two skill bodies, two core packs (4,500) | 11,310 (within the 11,500 two-country budget, A-15) |

The rule maximum is above the 8k target. The structural limits do not guarantee 8k; the measured scenario tasks do (`tests/scenarios/typical-tasks.md`,
`spec/test-method.md`). Context packs count as load but not against the skill and reference limits. TT-03 and TT-05 are two-country tasks: they are held to
11,500 (A-15), not 8k. M3 (when C1 and C2 are built) measures real pack sizes; if M2 or M3 measures a fail, the option is a residency-core extract per pack,
not a quietly higher budget. Load tokens per scenario task are recorded at every milestone and compared with 8k or 11.5k in the milestone report.

**S3 run ceiling** (*assumption*, re-measured in M2). One sub-agent per step (A-10). Per step: common file 1,350 (A-12) + 420 per decision section (A-14) +
300 per record handed in. Records handed in are the distinct earlier records that the key inputs of the row's decisions name in `spec/decision-catalogue.md`,
plus the baseline records every design step reads once they exist (D-F5-01, D-F7-01, D-F7-02, D-F2-03), at most 10; steps 12 and 13 read every record through
a roll-up table and count at the cap.

| Step | Decisions | Records in | Load (1,350 + 420 x decisions) | Handed in (300 x records) | Step total |
|---|---|---|---|---|---|
| 1a | 7 | 1 | 4,290 | 300 | 4,590 |
| 1b | 6 | 1 | 3,870 | 300 | 4,170 |
| 1c | 4 | 6 | 3,030 | 1,800 | 4,830 |
| 1d | 5 | 8 | 3,450 | 2,400 | 5,850 |
| 2 | 7 | 9 | 4,290 | 2,700 | 6,990 |
| 3 | 6 | 9 | 3,870 | 2,700 | 6,570 |
| 4 | 12 | 10 | 6,390 | 3,000 | 9,390 |
| 5 | 3 | 9 | 2,610 | 2,700 | 5,310 |
| 6 | 10 | 10 | 5,550 | 3,000 | 8,550 |
| 7 | 13 | 10 | 6,810 | 3,000 | 9,810 |
| 8 | 7 | 10 | 4,290 | 3,000 | 7,290 |
| 9 | 2 | 7 | 2,190 | 2,100 | 4,290 |
| 10 | 4 | 7 | 3,030 | 2,100 | 5,130 |
| 11 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 12 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 13 | 6 | 10 | 3,870 | 3,000 | 6,870 |
| **Sum** | **102** | **127** | **64,440** | **38,100** | **102,540** |

Ceiling = orchestrator 4,000 + 102,540 = **106,540** tokens per full run (16 x 1,350 = 21,600; 102 x 420 = 42,840; 127 x 300 = 38,100). Every step's load
is within the 8,000 step cap (largest: step 7, 6,810), leaving room for a reference or card. Recompute when the step table changes. Records handed out
and dispatch (A-10) are outside the ceiling and costed in section 2a.

By consuming tier: Haiku (mechanical checks), Sonnet (research, drafting, most roles) and Opus (solution architect, review) all use the same 8k target. The roadmap sets no
lower ceiling for the cheaper tiers; M2 measures whether one is needed. For comparison, ROADMAP section 0 gives about 41k for the solution architect today.

## 4. M0 budget

M0 is a size M milestone. Its own budget is set here (the M0 plan requires it). The 25% stop rule applies per tier and in total.

| Tier | What it pays for | Budget | Stop at (125%) |
|---|---|---|---|
| Opus | Reviews: the gate D and gate P reviews (including the second plan round) and the coherence review (5 review-equivalents, A-2) | 750k | 938k |
| Opus | Drafting the format, appraisal template, facts residency design, decision catalogue, S3 flow, test method (judgement work, ROADMAP M0 models) | 600k | 750k |
| Sonnet | Facts schema files, bridge design, tracker, matrix, dispositions, budget, integration checks | 600k | 750k |
| Haiku | Scrub runs, name and word-count checks | 100k | 125k |
| **Total** | | **2,050k** | **2,563k** |

Stop rule: if any tier reaches 125% of its figure, or the total reaches 2,563k, stop and re-plan before more work (also stop after two failed fix rounds on one gate, ROADMAP section 4).
Actual spend is recorded in `tracker.yml` (`token_actual` of M0) at T7 and reported against this table.

## 5. Milestone report: table to fill

Each milestone report states actual against budget (ROADMAP 4.2). Copy the table, one row per tier, and add the load row.

| Field | Budget | Actual | Variance | Over 25%? |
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
| S3, per step and in total (once S3 exists) | 8,000 per step; run ceiling 106,540 (section 3) | | |

| Report item | Value |
|---|---|
| Milestone, date | |
| Skills released / planned | |
| Gate verdicts (D, P, I, R, coherence) | |
| Open findings | |
| Open owner decisions | |
| Risks | |
| Next milestone | |

Variance is (actual - budget) / budget. Any cell over 25% triggers the stop-and-re-plan rule; the report names the cause and the revised figure.
