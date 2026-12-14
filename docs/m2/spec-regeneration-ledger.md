# Spec regeneration ledger (OD17)

Estimate: about 7,000,000 tokens (OD17), raised by the owner to about 13,000,000 (OD18, 2026-12-10), outside the M2 table. It is an estimate, not a limit: OD22 (2026-12-10) removed the 100% notice, the 125% stop-and-re-plan line (16,250,000) and the ask-before-spending rule. The ledger is updated after every agent batch and the running total is reported to the owner. (A 100% notice at 7M was given after batch 3, before OD22.) Figures are sub-agent totals reported by the harness (lower bounds; they may include cached reads); the main thread is excluded.

| Batch | Work | Sonnet | Opus | Running total | % of 7M |
|---|---|---|---|---|---|
| 0 (before OD17, not counted) | Regenerate F7, A3, S3, F5, C1, A2; compare | 1,705k | 273k | n/a | n/a |
| 0 apply and 1 regenerate | Apply batch 0 to six tracked specs (6 agents); regenerate P5, C2, A1, A5, A6, F6 (6 agents) | 2,629k | 0 | 2,629k | 38% |
| 1 compare and apply | Opus comparison of P5, C2, A1, A5, A6, F6 (Opus 302k); apply to the six tracked specs (Sonnet 959k) | 959k | 302k | 3,890k | 56% |
| 2 regenerate | Regenerate X1, A9, F2, A8, S5, F1 (6 Sonnet agents) | 2,001k | 0 | 5,891k | 84% |
| 3 regenerate | Regenerate P1, P2, P3, P4, P6, F3 (6 Sonnet agents) | 1,417k | 0 | 7,308k | 104% |
| OD18 edit | A5 and F6 preview-risk acceptance (1 agent) | 129k | 0 | 7,437k | 57% of 13M |
| 3 compare and apply | Opus comparison of P1, P2, P3, P4, P6, F3 (335k); apply to six tracked specs (1,053k) | 1,053k | 335k | 8,825k | 68% |
| 2 compare and apply | Opus comparison of X1, A9, F2, A8, S5, F1 (365k); apply to six tracked specs (1,044k) | 1,044k | 365k | 10,234k | 79% |
| 4 regenerate | Regenerate F4, S1, S2, S4, S6, A4, A7 (7 Sonnet agents) | 2,172k | 0 | 12,406k | 95% |
| 4 compare and apply | Opus comparison of the seven (136k); apply to seven tracked specs (1,256k) | 1,256k | 136k | 13,798k | 106% |
| OD19 | Opus review of the bundled-decision candidates (not regeneration work; counted here for the M2 total) | 0 | 211k | 14,009k | 108% |
| OD20 | Opus review of D-P6-02 and D-P6-03 (not regeneration work; counted here for the M2 total) | 0 | 146k | 14,155k | 109% |
The percentage column is against 7M up to and including batch 3 and against 13M (OD18) after it. A notice was given to the owner at 100% of 7M (batch 3), before OD22; the percentage is kept for reference, and the 13M figure is an estimate (106% at batch 4 compare and apply). Work paused before comparing and applying batches 2 and 3 and before regenerating batch 4. Projection to finish: batch 4 regeneration (7 specs) about 1.7M; three comparisons about 0.9M; three apply runs about 3M; total about 12.9M (184%).

## T0 spend so far (outside the regeneration table; counted in the M2 total)

| Item | Sonnet | Opus | Note |
|---|---|---|---|
| Research check of the 2026-12-15 cut-off | 91k | 0 | OD21 item 10 |
| T0 entry-decisions draft and change list | 203k | 0 | one agent |
| Light gate D review (fresh Opus) | 0 | 257k | one agent; the T0 plan line for gate D was 100k |
| Apply of the approved change list | 226k | not reported | the agent used six Opus sub-agents for the owner-spec edits; their usage was not reported to the main thread |
| OD22 tools batch (L01, parts and L15, SP06, residency list, seeds) | 0 | 235k | one Opus agent |
| OD22 docs batch (common file, plan, budget wording, open questions) | 226k | 0 | one agent |
| OD22 acceptance sweep across 18 specs | 0 | 258k | one Opus agent |
| OD22 A8 and A9 reads and recomputed S3 figures | 278k | 0 | one agent |
| Fresh Opus review of the OD22 changes | 0 | 291k | read only; three blockers found and fixed |
| OD22 review fixes (blockers and should-fix) | 154k | 0 | one agent |
| OD22 L15 part-scope gaps (tests first) | 0 | 110k | one Opus agent |
| OD23 batch (acceptance of assumptions and ADRs, F4 D12 waiver, size limits to warnings) | 0 | 227k | one Opus agent |
| Licensing documents refresh (web work, folder, SOURCES.md) | 142k | 0 | one Sonnet agent; outside the repository |
| Licensing sources in the specs | 0 | 187k | one Opus agent |
| T1 scenario-prep, scenario-collect, scenario-grade-sheet | 0 | 266k | one Opus agent |
| T1 scenario-score, trigger-sheet, trigger-score | 0 | 239k | one Opus agent |
| T1 size_waiver, L19 (K9), L12 tests, F-021, false-positive log | 0 | 256k | one Opus agent |
| T1 load-token calibration (ten Sonnet runs; reported totals include about 54k of fixed context each) | 656k | 0 | docs/m2/load-token-calibration.md |
| T2 F5 and P5: scenarios, fixtures, trigger prompts (two Sonnet writers, with one fix round each plus a second) | 488k | 0 | tests/scenarios, tests/fixtures/upstream, tests/triggers |
| T2 F5 and P5: two independent Opus reviews (leakage, discrimination, gradeability) | 0 | 418k | read-only |
| T3 F5 and P5 research: four researchers (F5 204k, P5 residency two parts 250k and 231k, P5 other rows 352k; with the fix rounds) | 1,036k | 0 | docs/evidence-local/t3 (git-ignored) |
| T3 independent support checks: F5, p5a1 (two rounds), p5a2 (three rounds), p5b (three parts), three existing unverified facts | 957k | 0 | docs/evidence-local/t3 |
| T3 Opus review of the 155 merged facts | 0 | 245k | docs/evidence-local/t3/opus-review-report.md |
| T2 F7, A3 and S3: three Sonnet writers (F7 197k, A3 209k, S3 297k, each with two fix rounds) | 703k | 0 | tests/scenarios, tests/fixtures/upstream, tests/triggers; started ahead of the CP1 report on the owner's instruction ("Continue T2", 2026-12-11), as OD23 (e) allows |
| T2 F7, A3 and S3: three independent Opus reviews (scenario text 251k; facts, fixtures and triggers 294k; re-review 294k) | 0 | 839k | read-only |
| T3 F7, A3 and S3 research: eleven researcher runs (F7 a 192k, b 317k and 332k, c 180k and 190k, d 167k; A3 a 313k, 333k and 342k, b 299k and 321k, c 211k and 230k; S3 131k; with the fix rounds) | 3,558k | 0 | docs/evidence-local/t3 (git-ignored) |
| T3 F7, A3 and S3 independent support checks: about 35 Sonnet runs over eight batches (one to nine rounds each), plus 19 existing unverified facts | about 3,500k | 0 | estimate: each run reported 70k to 155k and the runs were not summed one by one; docs/evidence-local/t3 |
| T3 F7, A3 and S3 Opus review of the 454 merged facts (three sets: 295k, 261k, 282k) | 0 | 838k | read-only; reports opus-review-3b-A, -B1 and -B2 in docs/evidence-local/t3 |
| OD26 likelihood assessments: seven Sonnet assessors over 960 unknown residency facets (about 100k to 115k each, estimated) | about 750k | 0 | docs/evidence-local/t3/lik (git-ignored) |
| OD26 independent Opus review of the likelihood assessments (three sets: 246k, 205k, 252k) | 0 | 703k | read-only; reports rev1, rev2, rev3 in docs/evidence-local/t3/lik |
| OD26 re-research of 65 unverified or concern records: five researchers (99k, 135k, 112k, 137k, 120k) | 603k | 0 | docs/evidence-local/t3 (git-ignored) |
| OD26 independent support checks of the re-research and its fix rounds (ten Sonnet runs, 70k to 123k each) | about 950k | 0 | docs/evidence-local/t3 |
| OD26 Opus review of the re-researched records (two sets: 222k, 224k) | 0 | 446k | read-only; reports rc1 and rc2 |
| OD26 spec sweep and the S3 and F7 corrections | 0 | 292k | one Opus agent |
| OD27 independent support check of the merged F-PP-029 (one Sonnet run, 80k) | 80k | 0 | docs/evidence-local/t3 |
| OD27 Opus review of the alias rename and the F-PP-293 merge (163k) | 0 | 163k | read-only; report od27-review |
| Architect-process work, 2026-12-12: gap analysis (316k), standards research (261k), proposal review rounds 1 and 2 (340k, 274k), Microsoft archetype research (275k), UAE and KSA research (252k), learning-loop research (176k) | 0 | 1,894k | read-only; reports kept local in docs/evidence-local/arch; round 3 and later work not yet added |
| Architect-process work, 2026-12-13: round 3 proposal check (208k), OD29 application and learning-design review (215k), ERP scope clean-up agent (307k), scope clean-up review (207k) | 0 | 937k | specs and register edits by the Opus scope agent; reviews read-only; reports kept local |
| Astra bridge calls (OD30 item 5, OD31), counted not costed: 9 (one live ping on Sol/high; headless reviews at Astra/high of the M2b.0 brief, which found 2 blockers and 5 majors in an addendum that went into the M2b.0 work, and of the platform ruling, which agreed with the Opus conclusions; the OD30 removals review is the fourth the OD32 Project Operations review the fifth, and four rounds on the M2b.0 light gate D) | n/a | n/a | by count; the owner's ChatGPT quota |
| OD30 work, 2026-12-13: platform researcher (207k), three support checks (103k, 80k, 67k), Opus F-PP-322 review (102k), Opus platform review (232k), Opus spec agent for the removals (153k) | about 457k | about 487k | evidence records committed then retired with the products |
| OD32 and M2b.0, 2026-12-13: Project Operations spec agent (126k) and review (160k); M2b.0 implementation agent over five fix rounds (675k); four Opus gate review rounds (212k, 246k, 248k, 189k) | 0 | 1,856k | all Opus; Astra rounds counted below |
| T4 for F5 and P5, 2026-12-14: two drafters (Sonnet F5 551k over two runs, Opus P5 360k); three fact-support rounds (354k, 382k, 408k Sonnet); two Opus review rounds (188k, 263k, then 225k, 244k); fix rounds (F5 Opus 324k, P5 Opus 434k, common file 151k); round 3 verification 299k; round 4 verification 256k; scenario check 241k | about 1,695k | about 2,985k | skills, specs and scenario grading text edited; reports kept local in docs/evidence-local/t4 |
| Astra bridge calls in T4: 3 (rounds 1 to 3 on the F5 and P5 drafts); total 12 | counted | counted | rounds 1 to 3 each returned rework on edge cases; Opus approved with changes in rounds 2 to 4; the remainder is carried in F-030 |
| OD36, 2026-12-14: Opus applying agent (398k over three runs), fresh review (245k), final verification (225k) | 0 | about 870k | specs, skills, scenarios; Astra round 4 returned rework (call 13) |
| OD37 and OD38, 2026-12-14: applying agent (about 440k over two runs), fresh review (190k) | 0 | about 650k | Astra round 5 returned approve with changes (call 14) |
| Whole-library flow review, 2026-12-14: eight Astra calls (one per piece, calls 15 to 22; pieces 2 and 5 at xhigh) and one fresh Opus triage (447k) | 0 | about 450k | replies and triage kept local in docs/evidence-local/flow-review; 143 findings, accepted items in F-031 |
| OD39, 2026-12-14: packages A to D (Opus implementation about 1,500k over fix rounds; Opus reviews 930k), scenario rechecks 420k, the register triage 198k, spec updates 158k, the register review 234k; research and support checks (Sonnet about 480k) | about 480k | about 3,440k | five Astra calls (calls 23 to 27) on packages A to D and the register commit, all rework on deeper edge cases, Opus approve with changes, fixed |
| **Total known** | **about 17,232k** | **19,839k plus unreported** | lower bounds; agent-reported sub-agent totals, main thread excluded |

Against the T0 estimates (about 580k Sonnet and 215k Opus), Sonnet is now about double and Opus about five times, mainly because of the OD22 batches (the acceptance sweep, the independent review, the recompute and the L15 parts work were not in the T0 estimate). The figures are estimates, not limits (OD22), and are reported to the owner; the T0 work is complete; the figures are re-baselined in the report to the owner.
