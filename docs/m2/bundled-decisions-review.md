# Bundled decisions: stay or split

Status: proposal for the owner, 2026-12-10, under OD19 item 1. Nothing is applied; the catalogue, specs and tracker are unchanged.

## Test applied

Stay when the parts answer one question, read the same inputs, are read together by the same consumers and have interlocking rules (one part's rules read another part's choice). Split when a part answers a different question, with its own inputs, consumers or residency line. A shared owner and step is not enough to stay; a long record is not enough to split.

The P5 candidates are D-P5-01, D-P5-03 and D-P5-05: the P5 spec's open question "Decision form" names all three, and `docs/evidence-local/regen/COMPARISON-b1.md` (P5-A6) flags multi-part decisions. `docs/m2/open-questions.md` row 3 also lists D-P6-02 and D-P6-03, which OD19 does not name; they are not reviewed here.

## Verdicts

Each entry: reason, then what the opposite choice would lose.

**D-P2-02 Dataverse security model: STAY** (A record access, B column access). One security model per environment, read as one by P3, P5 and A8, and column profiles attach to the teams and roles part A designs. Splitting gives consumers two records for one model.

**D-P2-05 Search, retention and capacity: SPLIT in three.** The levers have disjoint options and select rules, different inputs (D-F6-01 and D-P1-07; D-F6-02; volumes and D-P2-07), consumers (A5 and P5; S5 and A7; F2) and residency questions. Keeping them leaves one `chosen` field holding three unrelated answers.

**D-P4-03 Limits and error handling: SPLIT.** The connection model asks under whose identity the flow acts, reads D-A2-03, D-P2-02 and D-F6-01, and its rules (D9 to D11) never read the pattern. Keeping it hides an identity choice that A8 and the S4 identity track need.

**D-F4-03 Review method and verdict: SPLIT.** Method and verdict are different questions with different inputs and re-run triggers; only the verdict feeds D-S3-04, and F4's own open question 8 asks for this. Keeping them makes D-S3-04 read a verdict inside a method record.

**D-S4-01 Test strategy: STAY** (A strategy shape, B regression execution per family, C non-functional tracks, D test management and defect tracking). Chain B selects from chain A, rules D1 to D4 remove a strategy and a track or tool together, and S6 reads the whole strategy; D is the weakest fit but is the catalogue's "tools". Splitting duplicates the cross-chain rules.

**D-S6-01 Cutover plan: STAY** (A strategy, B rehearsal count, C rollback model, D checkpoints and authority). The catalogue names all four and rules read sibling parts (S8, S11, S12, D16, D17; D8 forces ST5). Splitting creates four records re-run together at every checkpoint.

**D-S6-02 Hypercare: STAY** (A model, B duration, C exit criteria). The parts read the same measures and receiver, the D8 floor spans B and C, and F3 and A9 read one plan. Splitting adds records no consumer reads alone.

**D-A4-02 AI gateway policies: STAY** (A policy set, B content safety call, C prompt and completion logging). All are policies on one gateway route, named in the catalogue statement or residency line, judged together by D1, and S7 picks logging from the policy set. Splitting takes step 7 over the 8,000-token cap.

**D-P5-01 Harness and decomposition: STAY** (A harness, B structure). One agent design from one use case, read together by A2 and F2; the record names a harness per agent when B chooses child or connected agents. Splitting separates the agent count from the harness that prices it.

**D-P5-03 Tools and authentication: STAY** (A tool path, B authentication). Authentication is an attribute of the chosen tool, and D4 and S6 tie the two. Splitting needs one authentication record per tool record.

**D-P5-05 Agent-level controls: SPLIT** (generative settings out; A authentication, B sharing, C maker restrictions stay). Generative settings decide where prompts are processed, read D-A5-02, D-P6-03 and D-F7-01, and hold the record's only residency rules (D1, D2), which is why the P5 spec questions the "-" residency line. Keeping them leaves a residency-moving choice under "-".

## Proposed new decisions

| New ID | Title | Owner | S3 step and place | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|---|---|
| D-P2-05 (narrowed) | Choose the storage-capacity design: forecast by category and response when it exceeds the entitlement | P2 | 4, after D-P2-09 | Volumes, D-P2-07, D-P2-09 | F2 | - |
| D-P2-08 | Choose the Dataverse search design: indexed tables, default scope, none, or search handed outside Dataverse | P2 | 4, after D-P2-07 | D-P2-01, D-F6-01, D-P1-07 | A5, P5 | Where the search index is held, per country |
| D-P2-09 | Choose the retention design: keep online, long-term retention, archive out, or scheduled deletion | P2 | 4, after D-P2-08 | D-F6-02, D-P2-01, volumes | S5, A7, A9, F2 | Where retained and archived data are held, per country |
| D-P4-05 | Choose the connection and run identity for each production flow: owner connection, run-only users or non-human identity | P4 | 6, before D-P4-03 (its D5 allocation rule needs the licence the flow runs under) | D-A2-03, D-P2-02, D-F6-01 | A8, S4 | - |
| D-F4-04 | Record the Well-Architected review verdict: pass, pass with conditions or blocked, with each finding's route | F4 | 13, after D-F4-03, before D-S3-04 | D-F4-03, D-F4-01, step records | S3 | - |
| D-P5-07 | Choose the agent's generative settings: model and provider within D-A5-02, web search, answers limited to named sources, cross-geography use within D-P6-03 | P5 | 7, after D-P5-05 | D-A5-02, D-P6-03, D-F6-03, D-P5-02 | A8, S4, F7 | Where prompts are processed for the chosen model, provider and web search, per country (draft proposal) |

Each split keeps the old ID for the part the catalogue already ties to it: capacity (overlap row "Capacity"), limits, method (overlap row "Design review") and access controls. All key inputs come from earlier steps or earlier in the same row, so the step order rule holds.

## Effect of the splits

**Count.** +5: 124 to 129 now; 125 to 130 with D-F7-06. Power Platform 33 to 37, Foundations 27 to 28 (29 with D-F7-06). S3 rows 106 to 111 (112 with D-F7-06); entry 2 and outside 16 unchanged.

**References** (occurrences found by Grep; `docs/evidence-local/` holds 106 historical hits and stays):

| ID | Owner spec | Catalogue | s3-flow | Other specs | docs, tracker |
|---|---|---|---|---|---|
| D-P2-05 | P2: 19, plus ranges at lines 250, 254, 258 and placement (L17) for two new IDs | 2: entry; overlap row stays (capacity). Add 2 rows | 1: step 4 list | 12: S5 4 and A7 1 move to D-P2-09 (archive); F2 1 moves to D-P2-09 (retention lever); F2 3 and A7 2 stay (capacity); A9 1 add D-P2-09 | m1 taxonomy-lock 3; m2 open-questions 1; tracker 1 (OD19) |
| D-P4-03 | P4: 32, plus range at line 224 and placement of D-P4-05 | 1: entry wording drops run-only users. Add 1 row | 1: range "D-P4-01 to D-P4-03" | 7: A9 4 and S4 3 stay (limits, failure path); S4 D13 and its inputs row add D-P4-05 | open-questions 1; tracker 1 |
| D-F4-03 | F4: 27, including open question 8, now answered | 3: entry; D-S3-04 key input becomes D-F4-04; "Design review" row names both. Add 1 row | 1: step 13 list | 7: S3 6 move to D-F4-04 (D4, inputs row, open question); P1 1 stays (method) | m1 spec-digest 1, taxonomy-lock 1; open-questions 1; tracker 1 |
| D-P5-05 | P5: 20, plus residency-line open question, now answered, and the references table | 1: entry. Add 1 row | 0, but range "D-P5-01 to D-P5-06" must include D-P5-07 | 6: A4 2 (D6 of D-A4-03, human confirmation) move to D-P5-07; A4 open question on L15 answered; S4 3 add D-P5-07 for generative settings. S6 line 50 range | none |

No lint rule names these IDs. Hard-coded counts: `tools/tests/test_catalogue.py` (two asserts of 124), `tools/tests/test_l09.py` (124), `tools/tests/test_s3flow.py` ((106, 2, 16) becomes (111, 2, 16)); a comment in `tools/library/catalogue.py`. `matrix.yml` names no decision IDs and `tests/scenarios/` cites none of the four. Seeds F4 3 and P4 3 test the part that keeps its ID, so they stay. `docs/m1/spec-digest.md` (124 at line 39; ranges) and `docs/m1/taxonomy-lock.md` are M1 records: add an amendment line, as taxonomy-lock line 47 does. `docs/plans/m2-pilot.md` lines 64 and 166 ("124 to 125") and `spec/test-method.md` line 153 (108,220; 106) change.

**Budget (`spec/budget.md`).** Section 3, S3 run ceiling, at 420 per decision section (A-14); records handed in do not change because steps 4, 6, 7 and 13 are at the cap of 10:

| Step | Decisions | Load | Step total |
|---|---|---|---|
| 4 | 13 to 15 | 6,810 to 7,650 | 9,810 to 10,650 |
| 6 | 11 to 12 | 5,970 to 6,390 | 8,970 to 9,390 |
| 7 | 14 to 15 | 7,230 to 7,650 | 10,230 to 10,650 |
| 13 | 6 to 7 | 3,870 to 4,290 | 6,870 to 7,290 |
| Sum | 106 to 111 | 66,120 to 68,220 | 104,220 to 106,320 |

Ceiling 108,220 to 110,320 (D-F7-06 adds its own 420). Steps 4 and 7 keep 350 tokens under the 8,000 cap instead of 1,190 and 770, so the line-225 note changes; one more split at step 7 would reach 8,070, over the cap. Section 2a: per S3 run 156,020 to 159,620; S3 test runs 1,123k to about 1,149k Sonnet (stop line about 1,437k); A-10's "106 records handed out" becomes 111. Section 2 build rows are per skill and do not move. A-14 counts a full 420 per section, so these figures overstate the change: the text already exists and only scope lines and defaults are added.

**Labelled parts (T0).** Eight decisions need the format: D-P2-02, D-S4-01, D-S6-01, D-S6-02, D-A4-02, D-P5-01, D-P5-03 and D-P5-05 (three parts after the split).

## Summary

| Candidate | Verdict | New IDs | Count delta | Files touched |
|---|---|---|---|---|
| D-P2-02 | Stay | - | 0 | P2 |
| D-P2-05 | Split | D-P2-08, D-P2-09 | +2 | catalogue, s3-flow, budget, P2, F2, S5, A7, A9, tests |
| D-P4-03 | Split | D-P4-05 | +1 | catalogue, s3-flow, budget, P4, S4, tests |
| D-F4-03 | Split | D-F4-04 | +1 | catalogue, s3-flow, budget, F4, S3, tests |
| D-S4-01 | Stay | - | 0 | S4 |
| D-S6-01 | Stay | - | 0 | S6 |
| D-S6-02 | Stay | - | 0 | S6 |
| D-A4-02 | Stay | - | 0 | A4 |
| D-P5-01 | Stay | - | 0 | P5 |
| D-P5-03 | Stay | - | 0 | P5 |
| D-P5-05 | Split | D-P5-07 | +1 | catalogue, s3-flow, budget, P5, A4, S4, S6, tests |

Recommended: split D-P2-05, D-P4-03, D-F4-03 and D-P5-05; keep the other seven as labelled parts.
Total effect: +5 decisions (124 to 129; 130 with D-F7-06), S3 rows 106 to 111, run ceiling 108,220 to 110,320, eight decisions in the labelled-parts format.
Owner to decide: approval of the list; whether D-P2-05 splits in three or in two (search out, retention and capacity kept as parts, which keeps step 4 at 7,230); whether D-P6-02 and D-P6-03 from open-questions row 3 are reviewed too.

## Addendum: D-P6-02 and D-P6-03 (OD20)

Status: proposal for the owner, 2026-12-10, same test and format as above. Nothing is applied.

**Placement.** Both sit in S3 step 1d (`spec/s3-flow.md` line 19, after D-P6-05), inside the flow, so the 8,000-token step cap applies; step 1d is light (load 3,450). The policy-gap loop-back (lines 96 and 97) re-opens either one when a later step adds a connector or AI feature.

### Verdicts

**D-P6-02 Data policies: SPLIT** (tenant isolation out; A rule model and allow list, B endpoint filtering stay). B names endpoints for connectors that A allows, so it reads A; tenant isolation asks whether connections may reach other tenants, reads other inputs (named cross-tenant integrations, D-P6-05, D-F7-03), has one rule (D4) that reads no other chain, and carries a residency question (the cross-tenant path) that the catalogue line, about where each connector's service processes data, does not cover. Keeping it leaves a cross-border path with no residency line and no record of its own for a D-F7-03 exception to cite.

Consumers stay shared (P4, P5, A4, A8). The D-P6-05 link is inference: with a tenant per country, cross-country traffic crosses tenants.

**D-P6-03 AI and cross-geography settings: STAY** (A move data across regions, B web search, C Copilot data sharing and manual review, D activity data storage and model provider). One question (which AI features may process or store data outside the country, per environment), one input set (D-F7-01, D-F7-02, AI features used, D-F7-03), one settings table read by P5, P1 and F7; B's select rule and D7 read A's state, D9 ties D to A, and D1, D3 and D6 span all four. Splitting makes B's select rule read another record and re-opens several records per AI policy gap. C is the weakest fit (own rule D8; United States tenants only, so R1 for any UAE or KSA tenant) but sits under the same residency line. Chains M, B, R, A become parts A to D.

### Proposed new decision

| New ID | Title | Owner | S3 step and place | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|---|---|
| D-P6-06 | Choose the tenant isolation setting: on, on with named tenants allowed, or off | P6 | 1d, after D-P6-02, before D-P6-03 | D-P6-05, D-F7-01, D-F7-02, cross-tenant integrations in the requirements record | P4, P5, A4, A8 | Where data goes on each allowed cross-tenant path, per country |

D-F7-03 stays read through the exception route. D-P6-02 keeps its ID for the connector policy (catalogue line 191; key inputs of D-P5-05, D-A4-04).

### Effect

**Count.** +1: 129 to 130 (131 with D-F7-06); Power Platform 37 to 38; S3 rows 111 to 112 (113). No earlier split is at step 1d; step 7 keeps its 350 tokens.

**References** (Grep: 68 D-P6-02 hits in 23 files):

| File group | Change |
|---|---|
| Catalogue | 4 hits: line 92 drops tenant isolation; 89, 119, 191 stay. Add 1 row; count line 9 |
| P6 spec | 11 hits: line 13 loses chain C and D4; lines 155 and 182 split; 8 stay, including seed 2. Add decision, feeds and reference rows; facts rows 97 and 116 cite D-P6-06 |
| Other specs | 38 hits in 14 specs: A4 line 33 and A8 line 35 add D-P6-06; 36 stay |
| s3-flow | 3 hits: row 1d gains D-P6-06; lines 96 and 97 should name D-P6-06 for a cross-tenant connection |
| Tests | `test_catalogue.py` (2) and `test_l09.py` to 130; `test_s3flow.py` to (112, 2, 16); `catalogue.py` comment |
| matrix.yml, scenarios | no D-P6 IDs |
| Digest, docs | spec-digest lines 19 and 39; `m2-pilot.md` line 59; `spec/test-method.md` line 153; open-questions row 3 |

**Budget.** Row 1d: 5 to 6 decisions, load 3,450 to 3,870 (4,130 under the cap), step total 5,850 to 6,270. Records in stay at 8 if D-P6-05, earlier in the row, is not counted as handed in (+300 if it is). Ceiling 110,320 to 110,740 (111,160 with D-F7-06). Section 2a: per run 159,620 to 160,340; S3 test runs about 1,154k Sonnet (stop about 1,443k); A-10's 111 records become 112.

**T0 cost.** On the D-F7-06 pattern (`m2-pilot.md` lines 147 and 160), about 30k Sonnet and 15k Opus (assumption), outside the approved T0 line, which was sized for the earlier list. Labelled parts for both are assumed to fit the existing format work.

### Summary

| Candidate | Verdict | New IDs | Owner | Step | Count delta | Files touched |
|---|---|---|---|---|---|---|
| D-P6-02 | Split | D-P6-06 | P6 | 1d | +1 | catalogue, s3-flow, budget, P6, A4, A8, digest, tests |
| D-P6-03 | Stay | - | P6 | 1d | 0 | P6 |

Combined with the earlier list: +6 decisions (124 to 130; 131 with D-F7-06), S3 rows 106 to 112 (113), run ceiling 108,220 to 110,740 (111,160), ten decisions in the labelled-parts format.

Owner to decide:
1. Approve the D-P6-02 split. Keeping isolation as part C with a wider catalogue residency line fails the test on inputs and rules.
2. Whether part C of D-P6-03 stays, given it can only be R1 outside the United States.
3. Who owns the Copilot in Fabric setting and the Microsoft 365 web search policy (P6 open question, line 176): P6 would add parts to D-P6-03; A6 or a Microsoft 365 admin would take them outside it.

## Owner decisions on this review (OD20, OD21)

OD20 approved the first list as recommended: split D-P2-05 (D-P2-08 search, D-P2-09 retention, D-P2-05 narrowed to capacity), D-P4-03 (new D-P4-05), D-F4-03 (new D-F4-04) and D-P5-05 (new D-P5-07); keep D-P2-02, D-S4-01, D-S6-01, D-S6-02, D-A4-02, D-P5-01 and D-P5-03 as labelled parts.

OD21 approved the addendum: **D-P6-02 splits** (new **D-P6-06**, tenant isolation, owned by P6, S3 step 1d, after D-P6-02 and before D-P6-03); **D-P6-03 stays** as four labelled parts, with the Copilot data-sharing part kept (always off outside the US); the Copilot in Fabric and Microsoft 365 web search settings are owned by P6 and become further parts of D-P6-03. The extra T0 cost for the splits is approved: about 300k Sonnet and 50k Opus for the first four, about 30k Sonnet and 15k Opus for D-P6-06.

Approved totals: 124 decisions become 130 (131 with D-F7-06); S3 decisions 106 to 112 (113); run ceiling 108,220 to 110,740 (111,160). Ten decisions use the labelled-parts format: the seven kept from the first list, D-P5-05 and D-P6-02 (after their splits) and D-P6-03. The catalogue and every dependent file change at T0, after light gate D.
