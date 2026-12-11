# M2 entry decisions and catalogue change list

## 1. Purpose and status

This is the T0 deliverable of the M2 plan (`docs/plans/m2-pilot.md`, section "T0 Entry decisions and light gate D"). Light gate D (`docs/evidence-local/gate-d-t0.md`, a fresh Opus) returned PASS WITH CHANGES with 16 required changes. The part of this list that gate D allowed has been applied to the worktree for `claude/m2-pilot` (not committed when this was written): the catalogue and S3 flow edits, the owner-spec rows and citation moves, the preview-policy sweep, the vendor-documentation source type, the count tests, the digests and the `spec/budget.md` section 3 figures. The tables below were corrected to match what was applied, and the gate's numbered changes are cited where they changed a row. Items marked **OWNER CHOICE** are not decided here, and nothing marked "waiting for the owner" (section 9) was applied. Wording marked "draft proposal" is a proposal to be confirmed, not a fact. Owner decisions are cited as OD13, OD15 and OD18 to OD21 (`tracker.yml`); "review" means `docs/m2/bundled-decisions-review.md` and "plan" means `docs/plans/m2-pilot.md`. The real figures (131 decisions, 113 in the step rows, run ceiling 112,060) were reproduced with the repository's own `catalogue.py` and `s3flow.py`; the results of the checks and tests are in section 9.

**Update after OD22 (2026-12-10).** The owner answered the open choices in section 8.3 and the items waiting in section 9.2. OC-1, OC-2, OC-3, OC-4, OC-5, OC-6 and OC-7 are marked answered where they appear, with what changed. Spend limits are removed (OD22 item 3): this document no longer states stop lines, and every figure in it is an estimate; the ledger and `tracker.yml` `token_actual` are updated after every agent batch and reported. The common-file text (section 5) and the labelled-parts paragraph (section 6.1) are now in `common/library-common.md` and `spec/skill-format.md`. Figures that move with the decision count or the A8 and A9 key-input reads are marked estimates to re-measure at the first checkpoint (CP1, F5 and P5); no figure was changed by that update.

**Update after the OD22 recompute (2026-12-10).** The A8 and A9 key-input reads (OC-7) are applied to the catalogue and to the A8 and A9 Inputs tables (section 3.3a), the run ceiling and per-step loads are recomputed with the real tools (section 4.2a: ceiling 112,060 to **114,160**, per run 164,060, covered rows 43,260 of 110,160), and the scenario-seed limit text is two to four (OD22 item 2). The figures in sections 3.3 and 4.2 and in the paragraphs that quote 112,060, 112,960 or 113,860 are the T0 figures and stay as the history of that gate; section 4.2a holds the current ones. All are estimates, re-measured at the first checkpoint (F5 and P5).

**Update after OD23 (2026-12-11).** Notes only; no spec logic changes here. F7, A3 and S3 carry on after the first checkpoint (CP1, F5 and P5), and a figure more than 25% off its estimate is flagged in the report, not a stop (OD23 item (e)). The budget basis waits for the first checkpoint (OD23 item (g)): the one-fifth basis of the M2 S3 test-run cell (section 4.2, OC-6) and the 1,350-token common-file load assumption (A-12; the sensitivity in section 4.2a) are re-measured then, and no figure in this document is changed before it. The small owner choice in section 3.3a (further key inputs) is settled by the OD23 default: none are added, and D-F6-03 stays a key input of D-A8-01 (R1). The OD23 answers are rows 22 to 28 of `docs/m2/open-questions.md`.

## 2. Decisions this document settles

| Item | Decision | Source |
|---|---|---|
| F-018 upstream fixture shape | A scenario's upstream records (the decision records of earlier S3 steps that a skill under test reads) live at `tests/fixtures/upstream/<scenario id>.yml`, for example `tests/fixtures/upstream/SC-A3-04.yml`. Each record is in the decision-record template shape (`spec/appraisal-template.md` section 5.1) and the file carries `fixture: true` at the top. A fixture never creates or edits a register fact, is never loaded by a skill, and is read only by the test runner, which adds it to the prompt of both conditions. | Plan T0, F-018 |
| S3 coverage at M2 | Covered rows are 1a, 1b, 6, 7, 12 and 13. All six are **partial**: the plan names four (1a, 1b, 6, 7), but rows 12 and 13 also hold decisions of unbuilt skills (row 12: D-F2-02, D-F2-04, D-F2-05, D-F1-04; row 13: D-F4-03, D-F4-04), so their measured load is reported with the A-14 estimate for the missing sections and does not prove the 8,000 step cap. Built decisions after the changes: 1a 2 of 7, 1b 4 of 7, 6 6 of 12, 7 7 of 15, 12 1 of 5, 13 5 of 7 (25 of 113). Share of the run ceiling: the plan's 41,280 of 104,220 (40%) becomes 43,260 of 108,060 (40.0%); see section 4.2 for the arithmetic. The plan's figure with only D-F7-06 added is 41,700 of 104,640. D-S3-02 is exercised by the S3 seeds, not by the full run. | Plan T0; OD20, OD21 |
| F-019 card list | One list: `matrix.yml` at the repository root. A spec card row that `matrix.yml` does not hold is invalid until the matrix changes first. The A3 spec lists eight card or reference rows; the matrix has six A3 cards (service-bus, event-grid, event-hubs, logic-apps, functions, data-factory) and Azure Communication Services only as a skill-kind row (`matrix.yml` line 348). Recommendation: make the Azure Communication Services entry a product with homes skill A3 and card `references/azure-services/communication-services.md`, milestone M2, status planned (seven cards, change 78). Add no Notification Hubs card or matrix row at M2: push notification is not named in D-A3-06 (email, SMS, voice). If push is later in scope, add the matrix row first. The A3 spec's notification-hubs reference row is marked "not built at M2". | Plan T0, F-019, F-023 |
| F-020 Feeds | Feeds means "informs, plus loop-back" (change 2). A feed to a skill that runs at an earlier step is an input for a re-open, not a dependency; the step order rule applies to Key inputs only. By script, 110 skill-level feeds point to an earlier step, 41 of them touching a pilot skill (for example D-F7-01 to F5, D-F7-03 to F5, D-A3-05 to P2, D-P3-04 to A3, D-P5-07 to F7). None needs a cell change; the definition covers them. D-F4-04 feeding F5 is a loop-back feed, because D-F5-02 runs at step 12. L09 needs no code change for D-F7-06 (the plan's "lint order rule"): the existing step order rule reads the new row. All 41 breaches that touch a pilot skill (`skill-level feed -> target`, the target runs at an earlier step; run on the changed catalogue): D-F1-04->S3, D-F2-01->S3, D-F2-02->P5, D-F2-03->F5, D-F2-05->S3, D-F4-03->S3, D-F4-04->S3, D-F4-04->F5, D-F5-02->F1, D-F5-02->S3, D-F5-03->S3, D-F7-01->F5, D-F7-01->S3, D-F7-03->S3, D-F7-03->F5, D-F7-04->S3, D-P1-01->S3, D-P3-04->A3, D-P5-01->A2, D-P5-01->F2, D-P5-02->A6, D-P5-02->F6, D-P5-03->A4, D-P5-03->A2, D-P5-03->A8, D-P5-04->A2, D-P5-04->F2, D-P5-05->A8, D-P5-06->A4, D-P5-06->A8, D-P5-06->F2, D-P5-07->A8, D-P5-07->F7, D-P6-03->F7, D-A3-01->A7, D-A3-02->A7, D-A3-03->F2, D-A3-05->P2, D-A3-06->F2, D-S3-03->X1, D-S3-04->F1. The total is 110 skill-level feeds to an earlier step. | Plan T0, OD15 item 2; gate change 14 |
| D-F7-06 data-flow map | New decision owned by F7, S3 step 1b, placed after D-F6-03 and before D-F7-01, which gains it as a key input (changes 3 and 72). It records each hop the data takes between systems and the country each system sits in, and sets no requirement (D-F7-01 does). The statement and the residency line (labelled "draft proposal") are draft wording for F7 to confirm. | OD15 item 2 |
| Over-budget skills | Decided at OD14 and OD15: the sidecar gains an optional field `size_waiver: {rule, reason, owner_decision}`. T1 built it for the one size error left, the service card range; OD24 (2026-12-11) made that range advisory and removed the field. This document only records the decision; the ten labelled-parts decisions will exceed the 450-word per-decision reference guide and need it. | OD14, OD19 |
| K9 long paths | Keep library paths short: skill slugs and decision file names at most 42 characters, any path at most 120 characters from the repository root (both limits are proposals: no source fixes the 120; the owner agreed the principle at OD16). No machine setting changes (`core.longpaths` stays at its default). The path-length lint check is built at T1, not T0 (confirmed by OD22 item 8; the plan lines that said T0 are corrected). The spike measured 134 characters for the longest path in a worktree against a limit of 260; today the longest repository path is 66 characters. | Plan T0, K9 |
| Scenario shape | One file per scenario, `tests/scenarios/SC-<skill>-<nn>.md`, in the shape of `SC-A3-04.md`: a title line, header bullets (`id`, `skills`, `may_load`, `source`, `tier`, `decision under test`, `condition`), then Situation, Inputs, Residency, Expected, Must state, Disqualifiers and Grader notes. The fixed answer line comes from `spec/test-method.md` section 2 and is added by the runner. `must_state` and `disqualifiers` are lists of short items, so a grader scores each one. | `spec/test-method.md` section 1 |
| Role-map row for the dispatch (T7) | One row in the K2 role map for the dispatch role: scope worktree only, loaded on demand, never merged to main. T7 builds it. | Plan T7, K2 |

Where the plan leaves a choice: the plan says only that T0 settles the Azure Communication Services and Notification Hubs cards; the recommendation above is mine and gate D confirms it. The plan lists four partial rows; rows 12 and 13 are added here.

## 3. The catalogue change list

Line numbers are the current lines in `spec/decision-catalogue.md` unless the file column says otherwise. Edits to one file apply together. Costs of the changes are in section 7.

### 3.1 Count, definition and new decisions (a, b, h)

| # | File | Line or entry (current text) | Change | Reason and source | Dependent files |
|---|---|---|---|---|---|
| 1 | `spec/decision-catalogue.md` | line 9: "The catalogue holds **124 decisions** owned by the 29 skills: Foundations 27, Power Platform 33, Azure 39, Cross-cutting 5, Delivery 20." | Replace with "The catalogue holds **131 decisions** owned by the 29 skills: Foundations 29, Power Platform 38, Azure 39, Cross-cutting 5, Delivery 20." Keep the line break after "Cross-cutting 5,". | 124 + 7 new (D-F4-04, D-F7-06, D-P2-08, D-P2-09, D-P4-05, D-P5-07, D-P6-06). `catalogue.py` reads both counts by regex. | `test_catalogue.py`, `test_l09.py`, `test_s3flow.py` (section 4.4) |
| 2 | same | line 17, Feeds bullet: "skills that take this decision's record as an input." | "skills that take this decision's record as an input, plus loop-back. A feed to a skill that runs at an earlier step (`spec/s3-flow.md`) is an input for a re-open, not a dependency of any earlier step. The step order rule applies to Key inputs only." | F-020, OD15 item 2 | None |
| 3 | same | Foundations table, after the D-F7-05 row (line 57) | Insert: `D-F7-06 / Choose the data-flow map: every hop the data takes between systems, with the country each system sits in / Interfaces and data inventory in the requirements record, D-F6-01 / A1, A3, A8, X1 / Draft proposal: which hops cross a border and through which intermediary, per country; the map records the country of each system and sets no requirement (D-F7-01 does)` (five columns, `|` separated). | D-F7-06 decision (OD15 item 2); gate change 13 (label and wording). Own-skill reader F7 is not listed in Feeds. | s3-flow row 1b (change 72); F7 spec records; X1, A1, A3, A8 key-input reads at their milestones |
| 4 | same | Foundations table, after the D-F4-03 row (line 46) | Insert: `D-F4-04 / Choose the Well-Architected review verdict: pass, pass with conditions or blocked, with each finding's route / D-F4-03, D-F4-01, step records / S3, F5 / -` | Review: D-F4-03 split into method and verdict. Feeds F5 is added by me: the F4 spec says F5 reads findings (see section 8). | s3-flow row 13 (change 77); F4 spec |
| 5 | same | Power Platform table, after the D-P2-07 row | Insert: `D-P2-08 / Choose the Dataverse search design: indexed tables, default scope, none, or search handed outside Dataverse / D-P2-01, D-F6-01, D-P1-07 / A5, P5 / Where the search index is held, per country` | Review: D-P2-05 split in three; step 4 after D-P2-07 | s3-flow row 4 (change 74); P2 spec; A5 reader |
| 6 | same | after the new D-P2-08 row | Insert: `D-P2-09 / Choose the retention design: keep online, long-term retention, archive out, or scheduled deletion / D-F6-02, D-P2-01, volumes / S5, A7, A9, F2 / Where retained and archived data are held, per country` | same | s3-flow row 4; P2, S5, A7, A9, F2 specs |
| 7 | same | D-P2-05 (line 74): "Choose the search, retention and storage-capacity design (Dataverse search, long-term retention, file storage) / Volumes, D-F6-02, D-P2-07 / F2, A9 / Where search indexes and retained data are held, per feature" | Statement: "Choose the storage-capacity design: forecast by category, file storage included, and the response when it exceeds the entitlement". Key inputs: "Volumes, D-P2-07, D-P2-09". Feeds: "F2". Residency: "-". | Review: capacity stays. A7 mentions two capacity references that stay with D-P2-05 (A7 spec line 14), so the F2 feed is the only one kept; A9 now reads D-P2-09. | F2, A7, A9, S5, P2 specs (4.5) |
| 8 | same | Power Platform table, after the D-P4-04 row | Insert: `D-P4-05 / Choose the connection and run identity for each production flow: owner connection, run-only users or non-human identity / D-A2-03, D-P2-02, D-F6-01 / A8, S4 / -` | Review: D-P4-03 split | s3-flow row 6; P4 spec |
| 9 | same | D-P4-03 (line 83): "Choose the limits and error-handling design for flows (request limits, retries, concurrency, run-only users) / Volumes, D-P2-06" | Statement: "Choose the limits and error-handling design for flows (request limits, retries, concurrency)". Key inputs: "Volumes, D-P2-06, D-P4-05" (its allocation rule needs the licence the flow runs under). Feeds "A9, S4" unchanged. | Review | P4, A9, S4 specs |
| 10 | same | after the D-P5-06 row | Insert: `D-P5-07 / Choose the agent's generative settings: model and provider within D-A5-02, web search, answers limited to named sources, and cross-geography use within D-P6-03 / D-A5-02, D-P6-03, D-F6-03, D-P5-02, D-F7-01 / A8, S4, F7 / Draft proposal: where prompts are processed for the chosen model, provider and web search, per country` | Review: D-P5-05 split; OD20 | s3-flow row 7; P5 spec |
| 11 | same | D-P5-05 (line 89): "...: authentication mode, sharing, maker restrictions, generative settings / D-F6-03, D-P6-02" | Statement: "Choose the agent-level controls: authentication mode, sharing and maker restrictions". Key inputs: "D-F6-03, D-P6-02, D-P5-02, D-P5-03, D-A2-05, D-F3-01". Feeds "A8, S4" unchanged. | Review; the key inputs add the reads the P5 spec names (all earlier steps) | P5, A4, S4 specs |
| 12 | same | after the D-P6-05 row | Insert: `D-P6-06 / Choose the tenant isolation setting: on, on with named tenants allowed, or off / D-P6-05, D-F7-01, D-F7-02, cross-tenant integrations in the requirements record / P4, P5, A4, A8 / Where data goes on each allowed cross-tenant path, per country` | Review addendum, OD21 | s3-flow row 1d; P6 spec |
| 13 | same | D-P6-02 (line 92): "...: connector classification, endpoint filtering, tenant isolation" | Statement: "Choose the data policies: connector classification and endpoint filtering". Other cells unchanged. | Review addendum | P6 spec (7 of its 9 "tenant isolation" lines), A4 (1), A8 (1) |
| 14 | same | D-P6-03 (line 93): statement "...for AI and cross-geography data movement"; Feeds "P5, P1, F7" | Statement: "Choose the tenant and environment settings for AI and cross-geography data movement, including Copilot in Fabric and Microsoft 365 web search". Feeds: "P5, P1, F7, A6" (A6 added as a proposal: it owns the Fabric estate; gate to confirm). | OD21; P6 spec open question (line 176); both settings become further parts of D-P6-03 (section 6) | P6, P5, A6 specs |
| 15 | same | D-F4-03 (line 46): "...workload guides) and record the review verdict" | Statement: "Choose the review method and pillar set (Azure or Power Platform Well-Architected, workload guides)". | Review | F4 spec |
| 16 | same | D-S3-04 (line 164): Key inputs "All records, D-F4-03" | "All records, D-F4-04" | Verdict now lives in D-F4-04. The same row's residency cell "Rule: open residency questions block readiness unless the owner accepts them" becomes "... unless a named client owner accepts them in writing" (gate change 11, OD13); "common file section 8" was not cited here because that section did not exist yet; it exists since OD22, so the citation can be added in a later catalogue edit | S3 spec (6 D-F4-03 mentions: re-point where they mean the verdict; done, see section 4.3) |
| 17 | same | Cross-skill handoffs, P6 row (line 191): "D-P6-05 topology, D-P6-02 data policies" | "D-P6-05 topology, D-P6-02 data policies, D-P6-06 tenant isolation" | Keeps the handoff table true | None |
| 18 | same | Decisions that could belong to two skills, "Design review" row (line 227): "F4 reviews pillars (D-F4-03); S3 gives readiness (D-S3-04)" | "F4 reviews pillars (D-F4-03) and gives the review verdict (D-F4-04); S3 gives readiness (D-S3-04)" | Review | None |
| 19 | same | same table, after the "Cross-geography settings for AI features" row (line 206) | Insert: `Tenant isolation and cross-tenant connections / P6, A2, F7 / P6 (D-P6-06) / It is a tenant setting; F7 sets the requirement and signs off exceptions (D-F7-03)` and `Generative settings of an agent / P5, A5, P6 / P5 (D-P5-07) / Agent-level settings; A5 keeps the deployment type (D-A5-02), P6 the tenant switches (D-P6-03)` | Review overlap table | None |

The "Capacity" overlap row (line 223) stays: F2 buys, P2 designs storage use (D-P2-05, capacity only).

Decisions D-P2-05, D-P4-03, D-F4-03, D-P5-05 and D-P6-02 keep their IDs and rules for the part that stays. New IDs take the owning skill's next free number, as the catalogue rule requires.

### 3.2 Residency lines (c, d)

Each new text replaces the whole residency cell and begins "Draft proposal:". The spec rules that already run in the owner spec are cited. None is a residency fact; each is a question for F7 and the owner skill.

| # | File | Current cell | New cell | Reason and source | Dependent files |
|---|---|---|---|---|---|
| 20 | catalogue, D-S4-01 (line 165) | "-" | "Draft proposal: where a hosted test, evaluation or red-teaming tool stores or processes test data, per country, tested like the D-S4-03 rule" | S4 spec D7 and D16 mirror D-S4-03; S4 spec line 170 | S4 spec |
| 21 | D-S6-01 (line 172) | "-" | "Draft proposal: where rehearsal, cutover and rollback copies and any hosted cutover tool hold data, per country (stored and backup-or-dr), and whether the production region is the one D-F7-02 sets" | S6 spec D1 to D3 of D-S6-01; S6 spec line 177 | S6 spec |
| 22 | D-S6-03 (line 174) | "-" | "Draft proposal: whether a platform update or release wave switches on a feature that moves data outside the country, per country; such a feature goes back to D-P6-03 and D-F7-03" | S6 spec D2 of D-S6-03 | S6 spec |
| 23 | D-A9-04 (line 139) | "-" | "Draft proposal: where alert and health notifications and their delivery logs, which can carry content, are processed and held, per country" | A9 spec D1 of D-A9-04 | A9 spec |
| 24 | D-F2-04 (line 38) | "-" | "Draft proposal: where cost, billing and usage data are held and exported, per country (logged facet)" | F2 spec open question (line 187) | F2 spec |
| 25 | D-S5-03 (line 170) | "-" | "Draft proposal: where comparison workspaces, discrepancy reports and reconciliation evidence holding row copies are kept, per country" | S5 spec D1 of D-S5-03 and open question (line 209) | S5 spec |
| 26 | D-S1-02 (line 156) | "Rule: the proposal states its residency assumption per country" | "Rule: the proposal states its residency position per country; unconfirmed stays not confirmed" | OD13 | S1 spec |

The new D-P5-07 row (change 10) carries the seventh draft residency line.

### 3.3 Key-input and Feeds gaps (e)

Each change appends the stated items to the end of the cell, after a comma and a space, so the cell stays one list. All additions come from earlier steps or are outside the S3 table, so L09 stays clean (checked by script). OD21 item 9: add where L09 allows; a read of a later step is not added and travels as a loop-back input under the Feeds definition. Source in every row: the owner spec's open question and OD21 item 9, and the "Feeds" definition (change 2).

| # | Decision (line) | Cell and current text | Append | Note |
|---|---|---|---|---|
| 27 | D-F1-02 (32) | Key inputs "Business goals, current-state figures" | ", D-F1-01" | |
| 28 | D-F2-01 (35) | Key inputs "User counts, usage profile, existing agreements, D-P1-01" | ", D-P1-02, D-P1-03, D-P1-05" | Statement gap: **OWNER CHOICE** OC-2 |
| 29 | D-F3-01 (40) | Feeds "F2, P6, X1, S6" | ", A1, A2, P5" | |
| 30 | D-F3-02 (41) | Key inputs "Team skills inventory, time envelope D-F1-03"; Feeds "P1, X1, S1" | Key: ", D-F3-01"; Feeds: ", P2, A3, A5" | |
| 31 | D-F3-03 (42) | Key inputs "D-F3-01, quality targets D-F4-01"; Feeds "S6, A9, A8" | Key: ", D-F3-02, D-F7-01, D-F7-02, D-F7-05"; Feeds: ", A3" | |
| 32 | D-F3-04 (43) | Key inputs "Stakeholders, D-F1-02" | ", D-F1-03" | Outside the S3 table |
| 33 | D-F4-01 (44) | Feeds "A9, A7, P2, S4" | ", A1, A3, A5, A6, F3, F7, S3" | |
| 34 | D-F6-01 (50) | Key inputs "Data inventory from S2, organisation policy, C1 or C2"; Feeds "F7, P2, A6, A8" | Key: ", AI use cases named in the requirements record" (text, not an ID); Feeds: ", P1, P5, A2, A5, S4" | |
| 35 | D-F6-02 (51) | Feeds "P2, P6, A6, A8" | ", A9, S5" | |
| 36 | D-F6-03 (52) | Feeds "P1, P5, A5, S4" | ", A4" | |
| 37 | D-F7-02 (54) | Key inputs "D-F7-01, D-F7-05, region availability facts" | ", D-F4-01" | |
| 38 | D-P1-04 (66) | Key inputs "Data volume, relational and security needs, D-P1-01" | ", D-F3-02, D-F6-01" | P1 spec line 223 |
| 39 | D-P1-06 (68) | Key inputs "D-P1-02, devices, connectivity where users work, D-F6-01" | ", D-F3-02" | P1 spec line 223 |
| 40 | D-P1-07 (69) | Key inputs "Audiences per country, D-P1-02, S2 requirements" | ", D-F3-02, D-F6-01" | P1 spec line 223 |
| 41 | D-P2-04 (73) | Feeds "X1, A3" | ", P3" | |
| 42 | D-P3-01 (77) | Key inputs "D-A2-01, D-A2-05, audiences" | ", D-A2-02, D-P1-07, D-F6-01" | P3 spec line 205 |
| 43 | D-P3-02 (78) | Key inputs "D-P2-02, audiences" | ", D-F6-01, D-A8-01" | P3 spec line 205 |
| 44 | D-P3-03 (79) | Key inputs "Public content, threat model D-A8-01" | ", D-F6-01" | P3 spec line 205 |
| 45 | D-P4-01 (81) | Feeds "F2, X1" | ", P5" | P4 spec line 223 |
| 46 | D-P6-01 (91) | Key inputs "D-F7-02, D-P6-05, D-F3-01, ALM needs" | ", D-F4-01" | |
| 47 | D-A1-01 (101) | Feeds "A7, A8, A9, F2" | ", X1" | X1 runs at step 11, after A1 |
| 48 | D-A4-01 (116) | Key inputs "D-A3-01, consumers, D-A1-02" | ", D-P1-03, D-A1-03, D-F3-01, D-A2-01, D-A1-01, D-F1-03" | |
| 49 | D-A4-02 (117) | Key inputs "D-A5-02, D-F6-03" | ", D-A4-01, D-A5-05" | D-A4-01 is in step 6; D-A5-05 is earlier in the step 7 row, which holds D-A4-02 (gate change 16) |
| 50 | D-A4-04 (119) | Key inputs "D-A4-01, D-P6-02" | ", D-A1-03, D-A2-03, D-F2-01" | |
| 51 | D-A5-02 (121) | Feeds "P5, P4, A4, F2" | ", A8, A9" | |
| 52 | D-A6-02, D-A6-03, D-A6-04 (126 to 128) | Key inputs end "latency need", "D-P1-02", "data estate" | ", D-A6-01" on each | Same step 4 row, D-A6-01 first |
| 53 | D-A7-02 (130) | Key inputs "D-P1-04, D-P2-07, access pattern" | ", D-F7-01, D-F7-02, D-F3-02, D-F3-03" | |
| 54 | D-A7-03 (131) | Key inputs "D-F4-01, D-F2-03" | ", D-F7-01, D-F7-02, D-A1-01, D-A1-02, D-A1-03, D-F3-02, D-F3-03, D-A7-01, D-A7-02" | A7 spec line 188 area |
| 55 | D-X1-01 (145) | Key inputs "D-F3-02, D-P6-01" | ", D-P6-05, D-F7-01, D-F7-02, D-F7-05, D-F2-01, D-F3-01" | X1 spec line 175 |
| 56 | D-X1-02 (146) | Key inputs "D-P1-02, D-P2-04" | ", D-F3-01, D-F3-02" | |
| 57 | D-X1-03 (147) | Key inputs "D-X1-01" | ", D-F6-01, D-A8-02" | D-A8-02 is step 9, X1 step 11 |
| 58 | D-S4-02 (166) | Feeds "S6" | ", S5" | |
| 59 | D-S4-03 (167) | Key inputs "D-F6-01, D-P6-01" | ", D-F7-01, D-F7-02, D-F6-02, D-A2-05" | Outside the S3 table |
| 60 | D-S5-01 (168), D-S5-02 (169) | Key inputs "Volumes, downtime window, D-P2-06"; "D-P2-01, D-F6-02" | D-S5-01: ", D-S5-02, D-S5-04"; D-S5-02: ", D-F7-01, D-S4-03, D-A7-02" | Outside the S3 table. The S5 run order is D-S5-02, D-S5-04 (where it applies), D-S5-01, D-S5-03 (S5 spec line 207; gate change 16) |
| 61 | D-S6-01 (172) | Key inputs "D-S5-01, D-S4-02" | ", D-S4-03, D-S5-03, D-S5-04, D-A9-02, D-A9-03, D-X1-05, D-F3-01, D-F7-01, D-F7-02" | Outside the S3 table |
| 62 | D-S6-03 (174) | Key inputs "D-X1-05, Microsoft release cycle" | ", D-S4-01, D-P6-01, D-F3-01, D-S6-02" | Outside the S3 table |
| 63 | D-F7-01 (53) | Key inputs "D-F6-01, C1, C2, sector overlays, client policy" | ", D-F7-06" | D-F7-06 is in the same row, earlier (change 3 and 72) |

Reads not added at T0 (gate change 3; **OC-7 answered by OD22 item 4: the A8 and A9 reads are added now (section 3.3a), and the run ceiling and per-step loads are recomputed with the real tools (section 4.2a); the figures quoted in this paragraph are the T0 estimates**): the A8 and A9 additions (A9 spec line 251; D-A8-02 feeding P2 and A7). OD21 item 9 and OD14 ask for the reads to be added where L09 allows, so the deferral is an owner choice, not a rule of the list. The reason is cost: the A9 reads push step 10 to the records cap (7 to 10 records, +900 tokens: ceiling 112,060 to 112,960), and the worst case for A8 and A9 together is a ceiling of 113,860 (about +1,800). The choice was to add them now (and re-baseline the figures above) or to leave them for M5; the owner chose to add them now (OD22). D-F2-04 runs at step 12, after A9, so a read of it stays a loop-back input in either case. Reads that name a later step stay loop-back inputs: D-A7-02 and D-A7-03 reading A1 decisions are added only where the A1 record is earlier (D-A7-03 is step 8, A1 step 5; D-A7-02 is step 4, so its A1 reads are not added); D-X1-04 feeding A1 and D-A8-02 feeding P2 and A7 are covered by the Feeds definition.

#### 3.3a A8 and A9 key-input reads applied (OD22 item 4)

Each change appends to the end of the cell, after a comma and a space, as in section 3.3. The reads are the ones the A8 and A9 specs name for the decision (the A9 list at its open-question row, the A8 and A9 Inputs tables and the rule texts), and each comes from an earlier step, from an earlier decision of the same skill row, or from a decision that runs earlier in the same step (L09 passes, checked by `scripts/run-tools.sh lint`). No option, rule or default changes.

| # | Decision (catalogue line) | Cell | Append | Reason in the owner spec |
|---|---|---|---|---|
| R1 | D-A8-01 (139) | Key inputs | ", D-F7-01, D-F6-03" | D1 reads the facets in scope; the AI use cases and their risk level decide D2 and D3 (A8 Inputs, "AI use cases") |
| R2 | D-A8-02 (140) | Key inputs; Feeds | ", D-A8-04, D-A1-02, D-A2-03, D-A2-04, D-P4-05"; Feeds ", A9" | D4 reads the baseline; vault network exposure, role access and stored secrets follow D-A1-02, D-A2-04 and D-A2-03; A8 reads which production flows run under a personal connection or a non-human identity (P4 feeds table). A9 reads D-A8-02 (R5, R7) |
| R3 | D-A8-03 (141) | Key inputs | ", D-F7-02, D-F6-02" | D2 reads the regions per country; D8 reads the retention need ("D-F6-02 feeds this skill") |
| R4 | D-A8-04 (142) | Key inputs | ", D-F7-01" | D2 and S3 read the requirement |
| R5 | D-A9-01 (143) | Key inputs | ", D-A8-03, D-A8-02, D-A5-05, D-P6-04" | D5 and S3 read the security monitoring record; keys for telemetry stores; agent monitoring against the D-A5-05 boundary; the Power Platform admin and monitoring tooling |
| R6 | D-A9-02 (144) | Key inputs | ", D-F7-01, D-A9-01, D-A3-03, D-A7-02, D-A7-03, D-A6-01" | D2 reads the requirement; D11 reads the tier chosen in D-A7-03, D-A3-03 and D-A7-02; D8 reads the analytics platform |
| R7 | D-A9-03 (145) | Key inputs | ", D-A9-01, D-A9-02, D-A8-02, D-A7-02, D-A7-03" | the earlier A9 records are read in order; D7 reads the key record; the stores come from D-A7-02 and D-A7-03 |
| R8 | D-A9-04 (146) | Key inputs | ", D-A9-01, D-A9-02, D-A9-03, D-A8-03, D-A3-04, D-A5-05, D-P2-06, D-P4-03" | D2 reads the telemetry chosen; D6 requires the alerts that these earlier records need |
| R9 | D-F6-03 (53), D-F7-02 (55), D-A1-02 (109), D-A2-03 (114) | Feeds | ", A8" on each | each is now read by an A8 decision (R1 to R3) |

Not added, and why:

- D-F2-04 (read by A9): it runs at step 12, after A9 at step 10, so it stays a loop-back feed. Its Feeds cell already lists A9, so the catalogue records it; the A9 Inputs row says so.
- D-P1-03 (AI use cases, read by D-A8-01), D-P1-01 (read by D-A8-04, "assume and label, re-open when it differs"), D-P6-02, D-P6-03 and D-P6-05 (read by D-A8-04 and decided after it in the same step): later steps or later in the same step, so loop-back reads recorded in the A8 Inputs table. D-A2-02, D-A1-04, D-A5-05 and D-P3-03 as mitigation owners of D-A8-01: they run after it, so they are re-open targets, not inputs.
- Spec reads that are not in the A9 open-question list and stay read-through inputs through the step records (adding them costs no tokens, because step 10 is already at the cap of 10 records, and L09 would pass): D-F6-01, D-F7-05, D-P1-01, D-A1-01, D-A1-02, D-A8-04, D-A8-01 (S4 of D-A9-03), D-A5-02, D-A5-04, D-P2-05, D-P2-09, D-S2-02. **Owner choice (small):** add any of them as key inputs. **Settled by the OD23 default (2026-12-11):** no further key inputs are added; D-F6-03 stays a key input of D-A8-01 (R1).

Spec edits made with the reads: the A8 Inputs table marks each key input and gains the D-P4-05 row (with its missing-input handling: ask, else assume owner connections and label); the A9 Inputs table marks each key input and says D-F2-04 is a loop-back feed; the open-question row of A9 on the catalogue is answered; the A8 seed row now says the template allows four seeds.

**OWNER CHOICE** items found in the key-input and Feeds review (no catalogue change made):

- OC-2: D-F2-01 names no Dynamics 365 licence option, although D-P1-05 feeds F2 with `licence_cost` (F2 spec line 174). Add a Dynamics 365 option to the statement, or keep it as an input. **Answered by OD22 item 7:** the option is added at F2's milestone (M3); nothing in the catalogue now. What changed: this document and the plan record it; no catalogue edit.
- OC-3: D-A7-01 has no AKS or virtual machine option (A7 spec, note 2.C). Add one, or confirm both are out of scope. **Answered by OD22 item 7:** the option is added at A7's milestone (M5); nothing in the catalogue now. What changed: this document and the plan record it; no catalogue edit.
- OC-4: container image and package storage has no owner in the catalogue (A7 spec line 187). Which skill owns it (X1 with D-X1-04's build agents, or A7)? **Answered by OD22 item 7:** it is carried with the other ownerless gaps to M3. What changed: the carried-gaps paragraph under section 3.4 now includes it.

### 3.4 Vocabulary, residency list and carried gaps (f, g, h)

| # | File | Line or entry (current text) | Change | Reason and source | Dependent files |
|---|---|---|---|---|---|
| 64 | `spec/vocabulary.yml` | `source_types` (lines 384 to 390): microsoft, official-issuer, standard | Add after `standard`: `- type: vendor-documentation` / `  meaning: Documentation from a vendor other than Microsoft for a product the library covers, for example GitHub, Terraform or a third-party migration tool. Lower trust than microsoft: it states what the vendor says, never sets a residency verdict for a Microsoft service, and a skill that uses it names the vendor and calls the value the vendor's statement.` | OD19, OD20. X1 spec lines 65 and 168 and S5 find no allowed source type for these today. The register and tools read the type list in two other places that must change with it (next rows). | `facts/fact.schema.json`, `tools/library/render.py`, `spec/facts-schema.md` |
| 65 | `facts/fact.schema.json` | line 64 (gate change 4 corrects the line) enum `["microsoft", "official-issuer", "standard"]` | add `"vendor-documentation"` | the schema holds the type list by value, not by reference. Applied, with the comment in `facts/examples/invalid-unknown-source-type.yml` | register tests |
| 66 | `tools/library/render.py` | **Not applied (waiting for the owner; gate change 4).** Line 25 `TRUSTED_SOURCE_TYPES = ("microsoft", "official-issuer", "standard")` | add `"vendor-documentation"`. The tuple gives the host allow-list for rendered links (`trusted_hosts`, line 80); without the addition a verified vendor fact's host is not allowed. | Not applied: `spec/kb-bridge.md` lines 27 and 48 fix the KB's trusted-link host list at three source types, and OD21 item 6 approved a lower-trust label, not wider link trust. Carried to the X1 milestone as a question for the owner and gate I (confirmed by OD22 item 6: vendor documentation stays a lower-trust label, not a trusted host); until then a verified vendor fact's host is not on the rendered-link allow-list | `test_render` tests of the allow-list, `spec/kb-bridge.md` |
| 67 | `spec/facts-schema.md` | line 20, `source` row: "`type` (`microsoft`, `official-issuer` or `standard`) ... A regulation fact needs `official-issuer` or `standard`." | add `vendor-documentation`; add: "A residency fact for a Microsoft service never rests on `vendor-documentation`. A skill states such a fact as the vendor's statement." | how a fact is labelled | skills that cite it (X1 rows at M-X1) |
| 68 | `spec/vocabulary.yml` | **Approved by OD22 item 2 (OC-5); the edit is made in the OD22 batch, not at T0.** Line 164: `residency_check_required: [P1, P2, P3, P4, P5, P6, A1, A2, A3, A4, A5, A6, A7, A8, A9, X1, S3, S5]` | `[P1, P2, P3, P4, P5, P6, A1, A2, A3, A4, A5, A6, A7, A8, A9, X1, S1, S3, S4, S5, S6]` (21 skills) | OD19, OD21. S1, S4 and S6 specs each ask for it (S1 line 139, S4 line 170, S6 line 178). | see below |
| 69 | `matrix.yml` | **Approved by OD22 item 2; made in the OD22 batch.** Line 106 note "mandatory in the 18 skills"; R11 `evidence.skills` list ends "..., X1, S3, S5]" | "21 skills"; add S1, S4, S6 to the list | keeps the matrix true | none |
| 70 | `tracker.yml` | **Approved by OD22 item 2; made in the OD22 batch.** Per-skill `residency_check_required: false` for S1 (line 596), S4 (639), S6 (663) | `true` | same | none |
| 71 | `spec/skills/S1`, `S4`, `S6` | **Approved by OD22 item 2; made in the OD22 batch.** The open-question rows "not in residency_check_required" (S1 line 139, S4 line 170, S6 line 178) | mark answered (OD19, OD21) | | S1, S4, S6 specs |
| 78 | `matrix.yml` | **Applied.** Line 348: `{product: Azure Communication Services, kind: skill, skill: A3, milestone: M2, status: planned}` | make it a product entry with homes: skill A3 and card `references/azure-services/communication-services.md`, milestone M2, status planned, in the shape of the six A3 card entries (lines 172 to 210). No Notification Hubs entry. | F-019 recommendation (section 2) | A3 spec card table; matrix tests |

Effects of change 68 (checked in `tools/library/specs.py` and the lint rules):

- **SP06 becomes an error** for S1, S4 and S6, because each now needs a `residency-verdict` seed and none has one (their seeds are trade-off, missing-fact and conflict; S4: trade-off, missing-fact, facts-trap). Changes 68 to 71 must land in one commit with the OC-5 outcome: change 68 alone gives three SP06 errors (verified by gate D on a scratch copy). The KSA per-country seed of each (S1 line 106, S4 line 140, S6 line 140) is the natural one to relabel `residency-verdict`, but it must not be the trade-off seed, and relabelling drops the missing-fact or conflict coverage of that seed. **OC-5 answered by OD22 item 2: add a fourth seed per skill, with no relabelling** (SP06 permits up to four seeds, so the SP06 rule in `specs.py` changes with it, tests first). What changed: a fourth residency-verdict seed is added to each of S1, S4 and S6, every existing seed unchanged and none relabelled; S1, S4 and S6 join `residency_check_required` (changes 68 to 71, with the tests); the earlier option (relabel the KSA seed) is not used. The text in this paragraph before this answer is the analysis that led to the question. The three seed sets were not reviewed by the owner. The residency lines for D-S4-01, D-S6-01 and D-S6-03 (changes 20 to 22) are applied as draft proposals regardless.
- SP08 stops accepting "n/a" for these three. Their residency tables have no "n/a" cell, so nothing else changes.
- L08 requires a Residency check section in each body covering UAE and KSA, at their milestones (M6).
- `spec/level2-spec-template.md` and `spec/test-method.md` need no text change.

The four decisions with no owning skill stay carried as gaps for M3, with no catalogue change: S1 price and commercial terms, S2 data inventory, A9 runbooks and incidents, Power Automate governance. Container image and package storage is carried with them (OC-4, OD22 item 7). Per OD21 the price and commercial terms gap also covers the other ownerless items.

## 4. Dependent files

### 4.1 Applied at T0 after gate D (applied, except where marked)

**S3 flow** (`spec/s3-flow.md`). Six cells change; the sixteen rows stay.

| # | Row (line) | Current | New |
|---|---|---|---|
| 72 | 1b (17) | "F7: D-F7-01, D-F7-05, D-F7-02 (reads C1, C2, sector overlay)" | "F7: D-F7-06, D-F7-01, D-F7-05, D-F7-02 (reads C1, C2, sector overlay)" |
| 73 | 1d (19) | "P6: D-P6-05, D-P6-02, D-P6-03" | "P6: D-P6-05, D-P6-02, D-P6-06, D-P6-03" |
| 74 | 4 (22) | "P2: D-P2-01 to D-P2-04, D-P2-07, D-P2-05, D-P2-06" | "P2: D-P2-01 to D-P2-04, D-P2-07, D-P2-08, D-P2-09, D-P2-05, D-P2-06" |
| 75 | 6 (24) | "P4: D-P4-01 to D-P4-03" | "P4: D-P4-01, D-P4-02, D-P4-05, D-P4-03" (a range cannot hold a new decision in the middle) |
| 76 | 7 (25) | "P5: D-P5-01 to D-P5-06" | "P5: D-P5-01 to D-P5-05, D-P5-07, D-P5-06" |
| 77 | 13 (31) | "F4: D-F4-03" | "F4: D-F4-03, D-F4-04" |
| 77a | loop-back, residency (93) | "F7 takes D-F7-03 and the owner signs off." | "F7 takes D-F7-03 and a named client owner signs off in writing." (gate change 11, OD13) |
| 77b | loop-back, policy gap (98) | "F7 takes D-F7-03 and the owner signs off before the setting is enabled." | "F7 takes D-F7-03 and a named client owner signs off in writing before the setting is enabled." (gate change 11) |

Policy-gap loop-back text (lines 96 and 97): "(D-P6-02 deny by default; D-P6-03 AI and cross-border features off unless enabled)" becomes "(D-P6-02 deny by default; D-P6-06 cross-tenant connections off unless named; D-P6-03 AI and cross-border features off unless enabled)", and "S3 re-opens D-P6-02 or D-P6-03 with the addition" becomes "S3 re-opens D-P6-02, D-P6-03 or D-P6-06 with the addition". The order inside the rows follows the step order rule: D-P2-08 before D-P2-09 before D-P2-05; D-P4-05 before D-P4-03; D-P5-07 after D-P5-05; D-P6-06 after D-P6-02 and before D-P6-03; D-F4-04 after D-F4-03 and before D-S3-04. Positions are checked by `catalogue.py` (L09): the changed catalogue and flow give no breach (confirmed with the repository's own tools: lint reports L09 checked 131, 0 errors). In the rows: 113 decisions, 2 entry records and 16 outside the table, 131 in all (106 + 7 = 113; 113 + 2 + 16 = 131).

**Catalogue tests that hard-code counts** (`tools/tests/`):

| File and test | Assertion now | New value |
|---|---|---|
| `test_catalogue.py` lines 44 to 46, `test_holds_124_decisions_as_the_prose_says` | `len(self.cat.decisions)` 124; `declared_total` 124 | 131 and 131; rename to `test_holds_131_decisions_as_the_prose_says` |
| `test_catalogue.py` line 50, section counts | Foundations 27, Power Platform 33, Azure 39, Cross-cutting 5, Delivery 20 | 29, 38, 39, 5, 20 |
| `test_l09.py` line 188 | `rep.checked["L09"]` 124 | 131 |
| `test_s3flow.py` lines 85 to 89, `test_row_and_outside_and_entry_account_for_all_124` | `(106, 2, 16)` | `(113, 2, 16)`; rename to `..._all_131` |
| `test_s3flow.py` line 51, row 1b decisions | `("D-F6-01", "D-F6-02", "D-F6-03", "D-F7-01", "D-F7-05", "D-F7-02")` | `("D-F6-01", "D-F6-02", "D-F6-03", "D-F7-06", "D-F7-01", "D-F7-05", "D-F7-02")` |
| `test_s3flow.py` line 56, position of D-F7-02 | `(1, 5)` | `(1, 6)` |
| `tools/library/catalogue.py` line 45, comment | `"holds **124 decisions**"` | `"holds **131 decisions**"` |

Lines 58 and 67 to 69 of `test_s3flow.py` stay (positions of D-F1-01, D-P1-06, D-F1-04 and the outside list do not move). New test, written first: `test_split_decisions_keep_their_order_in_the_flow` in `test_s3flow.py`, asserting that D-P2-08 precedes D-P2-09 precedes D-P2-05, D-P4-05 precedes D-P4-03, D-P5-07 follows D-P5-05, D-P6-06 sits between D-P6-02 and D-P6-03, and D-F4-04 sits between D-F4-03 and D-S3-04. A matching test in `test_catalogue.py`, `test_new_decisions_start_with_choose_and_are_owned_once`, names the seven new IDs. No test hard-codes 108,220. Both tests, the six count asserts and the `catalogue.py` comment are applied.

**Prose and digests** (lines, not history rewrites; a dated amendment line is added where a file records a past decision):

- Applied: `docs/m1/spec-digest.md` line 39: "Decisions owned across the 29 skills: 124 (catalogue: 124 decisions, ...)" becomes 131 in both places. Per-skill lines for F4 (line 10), F7 (13), P2 (15), P4 (17), P5 (18), P6 (19) change their count and range: "4: D-F4-01 to D-F4-04", "6: D-F7-01 to D-F7-06", "9: D-P2-01 to D-P2-09", "5: D-P4-01 to D-P4-05", "7: D-P5-01 to D-P5-07", "6: D-P6-01 to D-P6-06". Add one line under the table: "Amended 2026-12-10 (OD15, OD20, OD21): seven decisions added by splits and D-F7-06."
- `docs/m1/taxonomy-lock.md`: add after line 47 (which carries the earlier amendment): "Amended on 2026-12-10 by OD15, OD20 and OD21: the catalogue grows from 124 to 131 decisions (Foundations 27 to 29, Power Platform 33 to 38). D-F7-06 is added; D-P2-05 is split in three, D-P4-03, D-F4-03 and D-P5-05 each in two, and D-P6-06 is split from D-P6-02. The S3 run ceiling in `spec/budget.md` section 3 moves from 108,220 to 112,060." Lines 18 and 19 are history and stay.
- `spec/test-method.md` line 153: "= **108,220** tokens for the 106 decisions" becomes "= **112,060** tokens for the 113 decisions".
- Other quotes of the old ceiling or run cost: `ROADMAP.md` lines 273 and 279, `tracker.yml` line 277 (RK-02), `spec/skills/S3-design-a-solution.md` lines 109 and 139, `docs/plans/m2-pilot.md` lines 54, 58, 64, 166 and 199. Each is updated to the new figure; the plan's lines are history for approved text and gain a one-line pointer instead.

**Budget** (`spec/budget.md`; section 3 applied, section 2a waiting for the owner, see 4.2). Rates are the budget's own: load per step 1,350 + 420 per decision (A-12, A-14); handed in 300 per record, at most 10 per step; orchestrator 4,000.

### 4.2 Recomputed section 3 table

Records handed in follow the section 3 rule (distinct earlier records the row's key inputs name, plus the baseline D-F5-01, D-F7-01, D-F7-02, D-F2-03 once they exist, capped at 10; steps 12 and 13 at the cap). The model reproduces today's table exactly (127 records) before the changes.

| Step | Decisions | Records in | Load (1,350 + 420 x decisions) | Handed in (300 x records) | Step total |
|---|---|---|---|---|---|
| 1a | 7 | 1 | 4,290 | 300 | 4,590 |
| 1b | 7 | 2 | 4,290 | 600 | 4,890 |
| 1c | 4 | 7 | 3,030 | 2,100 | 5,130 |
| 1d | 6 | 8 | 3,870 | 2,400 | 6,270 |
| 2 | 8 | 9 | 4,710 | 2,700 | 7,410 |
| 3 | 6 | 10 | 3,870 | 3,000 | 6,870 |
| 4 | 15 | 10 | 7,650 | 3,000 | 10,650 |
| 5 | 3 | 9 | 2,610 | 2,700 | 5,310 |
| 6 | 12 | 10 | 6,390 | 3,000 | 9,390 |
| 7 | 15 | 10 | 7,650 | 3,000 | 10,650 |
| 8 | 7 | 10 | 4,290 | 3,000 | 7,290 |
| 9 | 2 | 7 | 2,190 | 2,100 | 4,290 |
| 10 | 4 | 7 | 3,030 | 2,100 | 5,130 |
| 11 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 12 | 5 | 10 | 3,450 | 3,000 | 6,450 |
| 13 | 7 | 10 | 4,290 | 3,000 | 7,290 |
| **Sum** | **113** | **130** | **69,060** | **39,000** | **108,060** |

Checks: 16 x 1,350 = 21,600; 113 x 420 = 47,460; 21,600 + 47,460 = 69,060; 130 x 300 = 39,000; 69,060 + 39,000 = 108,060. Ceiling = 4,000 + 108,060 = **112,060** tokens per run (today 108,220). Largest load: step 4 and step 7, 7,650 each, 350 under the 8,000 step cap (today step 7 at 7,230, 770 under; step 4 at 6,810, 1,190 under). The note under the table changes to say that step 4 and step 7 leave 350 tokens: a card, not a reference.

Step by step from the review's figures: splits only add 5 decisions (D-P2-08, D-P2-09, D-P4-05, D-P5-07, D-F4-04), 2,100 tokens: 110,320 (the review's figure, confirmed). With D-P6-06: 110,740 (confirmed). With D-F7-06: 111,160 (confirmed). The review assumes records handed in stay unchanged; they do not once the key-input additions of section 3.3 are made: step 1b rises from 1 to 2 (D-F7-02 reads D-F4-01), step 1c from 6 to 7 (D-F3-03 reads D-F7-05) and step 3 from 9 to 10 (D-P3-01 reads D-A2-02 and others, at the cap), so +3 records, +900 tokens: 112,060. If the owner drops any of those additions, subtract 300 each.

Section 2a: run cost per S3 run = ceiling 112,060 + 113 records handed out x 300 (33,900) + 16 dispatches x 1,000 (16,000) = **161,960** (today 108,220 + 31,800 + 16,000 = 156,020). Six runs at M6 (two scenarios x three): 971,760, so the M6 cell 936k becomes 972k. The M2 cell is 187k today (a fifth of 936k). Kept at a fifth it becomes 194k (971,760 / 5 = 194,352) and the S3 test-run total 1,123k becomes 1,166k (1,123 - 187 - 936 + 194 + 972 = 1,166). The plan says the covered rows are 40% of the ceiling, not a fifth; at 40% the M2 cell would be 389k and the total 1,361k. **OC-6 answered by OD22 item 5: the test-run cost basis stays as the plan says, and `spec/budget.md` section 2a keeps its one-fifth basis for the M2 cell.** What changed: nothing in the budget numbers; the figures that move with the decision count or the A8 and A9 reads (above) are marked estimates to re-measure at the first checkpoint (F5 and P5), and a later task recomputes them.

Covered rows at M2 (1a, 1b, 6, 7, 12, 13): 4,590 + 4,890 + 9,390 + 10,650 + 6,450 + 7,290 = 43,260 of 108,060 = 40.0%. Today the same rows give 41,280 of 104,220 = 39.6% (the plan says 40%).

If the common file grows by the text of section 5 (about 180 words after gate changes 5 and 6), the common-file load moves from 1,350 to about 1,620 tokens (1.5 tokens a word), each step load rises by about 270, step 4 and 7 loads reach about 7,920 (80 under the cap) and the ceiling reaches about 116,380 (+4,320) and the 2a run cost about 166,280. OC-1 is answered (OD22 item 1): the limits are advisory, so this growth is measured and reported, not trimmed; the step 4 and step 7 loads stay a warning level.

Other budget edits. Applied (real tools, `budget.md` section 3): the table at lines 204 to 222 is replaced by the one above; line 224 reads "Ceiling = orchestrator 4,000 + 108,060 = **112,060** tokens per full run (16 x 1,350 = 21,600; 113 x 420 = 47,460; 130 x 300 = 39,000)"; the step cap sentence names step 4 and step 7 at 7,650 with 350 tokens left each; line 265 reads "run ceiling 112,060 (section 3)". Answered by OD22 item 5 (OC-6: basis unchanged, figures marked estimates; a later task recomputes them): A-10 (line 26) "(106 records)" becoming "(113 records)", line 82 (it quotes 108,220 and 106 records handed out), the 2a table, and lines 67, 95, 140 and 146 with the 1,123k, 1,404k, 14,671k and 30,803k figures derived from section 2a (gate change 8); they follow the one-fifth basis the owner kept. Until the later task, `budget.md` section 2a, A-10 and the S3 spec cost line still quote the 108,220-based run cost 156,020 (the S3 spec line now names the new ceiling and says so).

### 4.2a Recomputed after the A8 and A9 key-input reads (2026-12-10, OD22 items 4 and 5)

Method: the same model as section 4.2 (it reproduced the T0 table of 112,060 exactly from the T0 catalogue before any read was added), run on the catalogue and flow with the reads of section 3.3a, using the real `catalogue.py` and `s3flow.py` readers. Rates are `spec/budget.md`'s own: load per step 1,350 + 420 per decision (A-12, A-14), 300 per record handed in, at most 10 per step, orchestrator 4,000. The decision count does not change: 131 in the catalogue, 113 in the step rows, 2 entry records, 16 outside the table.

| Step | Decisions | Distinct earlier records (T0, now) | Records counted (T0, now) | Load | Handed in | Step total (T0, now) |
|---|---|---|---|---|---|---|
| 1a | 7 | 1, 1 | 1, 1 | 4,290 | 300 | 4,590, 4,590 |
| 1b | 7 | 2, 2 | 2, 2 | 4,290 | 600 | 4,890, 4,890 |
| 1c | 4 | 7, 7 | 7, 7 | 3,030 | 2,100 | 5,130, 5,130 |
| 1d | 6 | 8, 9 | 8, 9 | 3,870 | 2,700 | 6,270, **6,570** |
| 2 | 8 | 9, 9 | 9, 9 | 4,710 | 2,700 | 7,410, 7,410 |
| 3 | 6 | 10, 10 | 10, 10 | 3,870 | 3,000 | 6,870, 6,870 |
| 4 | 15 | 15, 15 | 10, 10 | 7,650 | 3,000 | 10,650, 10,650 |
| 5 | 3 | 9, 9 | 9, 9 | 2,610 | 2,700 | 5,310, 5,310 |
| 6 | 12 | 22, 22 | 10, 10 | 6,390 | 3,000 | 9,390, 9,390 |
| 7 | 15 | 14, 14 | 10, 10 | 7,650 | 3,000 | 10,650, 10,650 |
| 8 | 7 | 19, 19 | 10, 10 | 4,290 | 3,000 | 7,290, 7,290 |
| 9 | 2 | 7, 12 | 7, 10 | 2,190 | 2,100 to 3,000 | 4,290, **5,190** |
| 10 | 4 | 7, 18 | 7, 10 | 3,030 | 2,100 to 3,000 | 5,130, **6,030** |
| 11 | 5 | 16, 16 | 10, 10 | 3,450 | 3,000 | 6,450, 6,450 |
| 12 | 5 | 7, 7 | 10, 10 | 3,450 | 3,000 | 6,450, 6,450 |
| 13 | 7 | 6, 6 | 10, 10 | 4,290 | 3,000 | 7,290, 7,290 |
| **Sum** | **113** | | 130, **137** | **69,060** | 39,000, **41,100** | 108,060, **110,160** |

Arithmetic: loads 16 x 1,350 = 21,600 and 113 x 420 = 47,460, so 69,060 (unchanged). Handed in 137 x 300 = 41,100 (T0: 130 x 300 = 39,000). Step sum 69,060 + 41,100 = 110,160. Ceiling 4,000 + 110,160 = **114,160** (T0 112,060; +2,100 = 7 more records x 300: step 1d +1, step 9 +3, step 10 +3).

- Run cost per S3 run (budget section 2a): 114,160 + 113 x 300 (33,900) + 16 x 1,000 (16,000) = **164,060** (T0 161,960; today's budget text had 156,020). Six runs at M6: 984,360, so the M6 cell is 984k; the M2 cell at the kept one-fifth basis is 984,360 / 5 = 196,872, about 197k; the S3 test-run total is 197k + 984k = 1,181k (was 1,123k). The Sonnet total of the earlier plan is 9,600k + 3,948k + 1,181k = 14,729k (was 14,671k); the M2 to M6 Sonnet total is 30,803k + 10k (M2) + 48k (M6) = 30,861k (M2 row 5,942k, M6 row 7,939k).
- Covered rows at M2 (1a, 1b, 6, 7, 12, 13): 4,590 + 4,890 + 9,390 + 10,650 + 6,450 + 7,290 = 43,260, unchanged by the reads, of the 110,160 step sum: 39.3% (37.9% of the 114,160 ceiling). The one-fifth M2 cell stays (OC-6); it is a low estimate.
- 8,000-token step figure (a warning level): the largest loads are step 4 and step 7 at 7,650 each, 350 under it. Only those two steps are within 1,000 tokens of 8,000; the next is step 6 at 6,390. The reads add no decision section, so no load moves.
- Sensitivity, not applied (the budget keeps A-12's 1,350 until the first checkpoint re-measures it): the common file is now 1,223 words, about 1,835 tokens at 1.5 tokens a word. At that size each step load is 485 higher, step 4 and step 7 reach 8,135 (over the warning level by 135) and the ceiling is 114,160 + 16 x 485 = 121,920. The limits are advisory (OD22 item 1), so this is reported, not trimmed.

All figures here are estimates to re-measure at the first checkpoint (F5 and P5). Pinned tests: the counts (131 decisions; 113, 2 and 16 in `test_s3flow.py`) are unchanged, so no pin moved; `test_s3flow.py` gains a check that the budget's section 3 table matches the real tools (the step cap is reported there as a warning, not a failure).

### 4.3 Owner-spec edits applied at T0 (counts by Grep)

Only the records that move or are cited by ID are touched at T0. Counts are occurrences of the ID string in `spec/skills/*.md` before the edit. Gate change 1: a decision-table row for each new ID is written in its owner spec in the same change as the catalogue, F7 and P5 included, because `specs --complete` gives an SP04 error for each ID the owner spec lacks. Rule texts moved with the split decisions were moved word for word, with a short trace ("was D9 of D-P4-03") on each moved rule; the rules that stay keep their IDs.

| ID | Where it moves | Occurrences (specs) | Edit |
|---|---|---|---|
| D-P2-05 | P2 holds the three decision records (19). Cited in A7 (3), A9 (1), F2 (4), S5 (4). | 31 | In P2: three records (search D-P2-08, retention D-P2-09, capacity D-P2-05). Rule mapping: D1 splits between search and retention; D2 to D4, S1 to S3, the retention default and R-levers go to D-P2-09; D7, D8, S4, S5, the search default and Q-levers to D-P2-08; D5, S6, S7, the capacity default and C-levers stay; D6 (preview) applies to all three. Citations: F2 option 5 "D-P2-05 retention and archive" moves to D-P2-09 (gate change 7; the other F2 citations are capacity and stay); S5 (3 sentences and the Inputs row) and A7 ("hands an in-country archive") move to D-P2-09; A9 reads D-P2-09 in addition (Inputs, step records list); A7's two capacity references stay. |
| D-P4-03 | P4 (32); A9 (4), S4 (3) | 39 | D9 to D11, S5, S6 and the second-pass default move to the new D-P4-05 (numbered from 1); D1 to D8, D12 and S1 to S4 with the default stay. S4 D13 and the S4 Inputs row add D-P4-05 (gate change 7). |
| D-F4-03 | F4 (27); P1 (1), S3 (6) | 34 | Method D1 to D5 and S1 to S7 stay; the verdict rules D6 to D13, S8 to S10 and the verdict vocabulary V1 to V3 move to D-F4-04. S3 mentions that mean the verdict point to D-F4-04 (D-S3-04 D4 and its source and trigger, the Inputs row and the vocabulary open question); the P1 mention is the method and stays. |
| D-P5-05 | P5 (20); A4 (3), S4 (3) | 26 | The generative chain (D1, D2, S8, S9 and its default; D4 and D8 split) moves to D-P5-07; the authentication, sharing and maker chains stay as parts A, B and C. The two A4 citations in D6 of D-A4-03 move to D-P5-07; the three S4 citations add D-P5-07 (D13 and the Inputs row, with D-P4-05 beside them); S6 line 50 reads "D-P5-01 to D-P5-07" (gate change 7). |
| D-P6-02 | P6 (12) in 15 specs, 63 occurrences on 49 lines | 63 | Only the "tenant isolation" mentions move to D-P6-06: P6 (7 of 9 lines), A4 (1, the Inputs row), A8 (1, the facts row). The other 54 occurrences concern connector classification and endpoint filtering and stay. |
| D-P6-03 | P6 (15); P5 (11), S3 (6) and 10 other specs | 53 | Gains Copilot in Fabric and Microsoft 365 web search as parts E and F (section 6); P6 states them as further settings and keeps the tenant-level question for research. Citations stay. |
| D-F7-06 | F7 (new) | 0 | New row (per-decision, because F7 already has three body decisions, the limit), run-order sentences of D-F7-01, D-F7-05 and D-F7-02, the data-flow Inputs row, the Feeds row and the open question. S3 (line 132), X1 (line 186) and S2 (line 159) no longer say no decision owns data-flow mapping. |

New records for D-F7-06, D-P2-08, D-P2-09, D-P4-05, D-F4-04, D-P5-07 and D-P6-06 are written by the owner skill's spec pass at T0 from the split rows, with the draft residency wording above. The pilot skills' specs (F7, P5) are regenerated at their own tasks; P2, P4, F4, P6 are non-pilot and are edited at T0 only as far as the table says, to keep the specs consistent with the catalogue.

**Preview-policy sweep** (gate change 2, plan T0 item (e), OD19 item 4, open-questions row 8). The Inputs row for the policy on preview features names F5 as its source, as A6 line 33 does: "F5 (D-F5-02 owns it through the shared acceptance rule, OD19); the client's tolerance comes from F4 D-F4-01". Applied to A1 (line 36, with the global-services half left with the owner), A2 (line 32), P1 (line 38), P3 (line 38), P5 (line 42) and X1 (line 48). The open questions are re-pointed at A2 (line 170, now answered by OD19 item 4) and P5 (line 204). P1 line 220 keeps asking the owner who may accept; the owner answer is the same rule and can be re-pointed at the P1 milestone.

Not edited at T0: the A8 Inputs list has no row for D-P4-05 although it is now a feed to A8. Added after OD22 item 4 (section 3.3a): the A8 Inputs table has the D-P4-05 row.

### 4.4 Left to the owner skill's milestone

The A8 and A9 key-input additions (section 3.3a, OC-7: done after OD22 item 4); D-X1-04's feed to A1, which stays a loop-back feed; the X1 source rows for GitHub and Terraform, which can use `vendor-documentation` now that changes 64, 65 and 67 are applied (X1 lines 65 and 168), and the `render.py` host question (change 66, carried to X1 and gate I by OD22 item 6); the fourth seed in S1, S4 and S6 (OC-5, OD22 item 2); the Dynamics 365 licence option (F2, M3) and the AKS or virtual machine option (A7, M5) (OD22 item 7); L08 residency sections in S1, S4, S6 bodies; the A3 notification-hubs reference row. Per-decision references for the ten labelled-parts decisions are written at their skills' milestones.

## 5. Common-file text

**Applied by OD22 (item 1; OC-1 answered: the word limits are advisory, nothing shortened).** The text below was applied to `common/library-common.md`, corrected by gate changes 5, 6 and 9, and with OD22 item 9 as one clause in the first paragraph's acceptance sentence (no new section): "only a named person at the customer, in writing, can accept a risk, an unconfirmed residency fact or a preview feature, or waive or override a criterion or rule, and the solution architect, the build team, the vendor and the delivery lead never can (owning or treating a risk is not the same as accepting it)". The applied section 8 is 234 words; the whole file is 1,223 words (896 before). The per-part record form is in section 1 and the record blocks. Original draft note: new section 8 of `common/library-common.md`, added after section 7. It is appended, not placed earlier, because about 78 citations in other specs refer to common file sections 1 to 7 by number. Heading: "8. Acceptance and waivers". The text, exactly:

> An unknown or unconfirmed residency fact gets the verdict "not confirmed" (recorded as unknown). Only a named client owner can accept it, in writing, for that country, stating the date and exactly what is accepted; the solution architect cannot accept it for the client. An acceptance covers only the facts it names, and is re-checked when Microsoft confirms or changes a named fact or its re-check date passes.
>
> Where two first-party pages give different values for one fact, the value stays unknown and both pages are shown.
>
> A named client owner may accept in writing the risk of using a preview feature in production, stating the date, the exact scope and, where it applies, the country; without that acceptance a preview feature is not recommended for production.
>
> A client may waive an unmet go-live or test-exit criterion, a skipped or failed rehearsal, or an unmet hypercare exit criterion, including a residency criterion, when a named client owner gives the waiver in writing with its date, its exact scope and a re-check date; the solution architect never waives for the client.

The first paragraph is 68 words and follows the F5 D-F5-02 wording ("Shared residency rule", spec F5 line 13) and OD13; the second (19 words) is OD18 and says "first-party pages" as OD18 does, because open-questions row 1 cites UAE PASS pages; the third (40 words) is OD18 with its terms of a named owner, date, exact scope and country; the fourth (53 words) is OD19 and OD20. All four add up to 180 words; with the heading, about 184. The common file goes from 896 to about 1,080 words. Wording: the recorded vocabulary value stays `unknown` (the vocabulary has no value "not confirmed", and F7 open question F7-A9 asks the same); "not confirmed" is a label in text. Gate change 9: the common file (lines 14, 62 and 88) and `spec/s3-flow.md` line 59 define `rule_fired` as a single value, so if the labelled-parts form is adopted both record blocks gain the per-part form (`chosen` and `rule_fired` hold one entry per part, keyed by the part letter), a not-applicable decision with parts takes a single `not-applicable`, and those words count under OC-1. Apart from that nothing else in the common file changes. As applied, the common file's section 1, record block, a new "Decision with parts" paragraph and the done check carry the per-part form. `spec/s3-flow.md` line 59 now carries the same per-part form and the single `not-applicable` rule; that edit was made in commit d3650f1, not by this document.

**Word limits.** The plan says the 900-word figure is advisory (OD14), but the code is not. `tools/library/lint/l01.py` line 60 checks the common file against 900 and fails above 990. `test_lint_batch_a.py::test_common_file_boundaries` asserts (900, 0 errors), (990, 0 errors, 1 warning), (991, 1 error); `test_selfcheck.py` asserts the common file is at most 900 words and exactly 896 (`test_regression_figures_for_the_word_count_rule`), and `skill-format.md` at most 1,500 words (it is exactly 1,500 today, so any addition to section 5 breaks it). Adding the text breaks these. **OWNER CHOICE** OC-1: (a) make L01's shared-file limits advisory (warning at any size) and update the three tests; (b) raise the recorded limits (common file to about 1,100 words, skill-format to about 1,700; L01 fails 10% above) with the budget recomputed (section 4.2 shows +4,000 on the run ceiling); or (c) keep the limits and shorten the text, which would depart from the text above. I recommended (b), because the common file loads at every step and its size is a real cost that should stay visible. The wording of the four paragraphs is not changed by any option. **Answered by OD22 item 1: option (a), advisory, with nothing shortened.** What changed: L01 warns instead of erroring for the two shared files, the three `test_selfcheck` and `test_lint_batch_a` pins are re-pinned as advisory (tools task, not this document), and the budget text says the limits are guides (`spec/budget.md` A-12, `spec/skill-format.md` section 6, ROADMAP 2.1).

## 6. Labelled parts and the L15 change

### 6.1 Text for `spec/skill-format.md` section 5

Insert after item 5 (Options) and before "The decision ends with a decision record":

> **Decisions with parts.** A decision that answers more than one question, each with its own options, may be written as parts A, B and so on under one decision ID. Each part has a heading `Part A: <name>` one level below the decision heading, and its own scope line, disqualify rules, select rules, default and options. Rule IDs are scoped to the part and numbered from 1 in each; cite them as `D-S4-01 B.S2`. Every part has its own default. The decision record is one record: `chosen` and `rule_fired` hold one entry per part, keyed by the part letter. A decision without parts is written as before.

**Applied by OD22 item 1** in `spec/skill-format.md` section 5, with the gate change 10 corrections: the part heading is deeper than the decision heading, a scope line may sit under the decision heading but no rule line sits outside a part, a part is allowed only where the options and rules strictly belong to that one decision (otherwise split), and the record form points to the common file section 4. As drafted it is 107 words. In the paragraph that describes `rule_triggers`, change "an entry `{decision, rule, trigger_input}`" to "an entry `{decision, rule, trigger_input}`, plus `part` for a decision with parts".

### 6.2 Other edits

- `spec/skill-meta.schema.json`, `rule_triggers` items: add an optional property `part`, type string, pattern `^[A-Z]$`, description "The part letter, required when the decision is written in parts." (`additionalProperties` stays false.) Add `part_id_pattern: '^[A-Z]$'` to `decision_rules` in `spec/vocabulary.yml` and to the comment above it (lines 338 to 340): "A decision written in parts keeps one rule_fired per part."
- `spec/appraisal-template.md` section 5.1 (lines 95 to 99 and the one-line form): `chosen:` comment becomes "the option chosen; for a decision with parts, one entry per part keyed by the part letter, for example {A: Entra ID, B: tenant-wide}"; `rule_fired:` comment becomes "select rule ID (S1, S2 ...) or default; for a decision with parts, one per part, for example {A: S2, B: default}"; the `rejected` item gains an optional `part` key, and its `reason` names "A.D2" style IDs in a decision with parts. Not applied: the template is frozen at v1.2 (a change needs a gate D review and a new version number), so line 99 of `spec/appraisal-template.md` keeps a single `rule_fired`; this per-part edit is carried to the next template gate (`docs/m2/open-questions.md` row 21).
- `spec/lint-rules.md` L15 row: "Every disqualify and select rule and the default has a `rule_triggers` entry in the sidecar ... For a decision written in parts, each part is checked on its own: every rule and the default of each part has an entry carrying that part's letter, and every part has a default. Part-less decisions are unchanged."

### 6.3 L15 behaviour (`tools/library/lint/l15.py`)

What is checked, per part: every `D`, `S` and `default` rule line has exactly one entry with the same decision, part and rule; each part has a default line; an entry whose part is not in the decision is reported; an entry with no `part` for a decision with parts is reported; an entry with `part` for a decision without parts is reported; a duplicate entry inside one part is reported, but the same rule ID in two parts is allowed (each has its own entry); an empty `trigger_input` is reported. What is reported: the existing wording plus the part, for example "D-P5-05 part B rule S2 has no rule_triggers entry in the sidecar" and "D-P5-05 part C has no Default rule". Daily mode warns and release mode errors, as now. The scanner records, for each decision, rules keyed by (part, rule) with part None when the decision has no part heading; a part heading is a heading matching `^#{n}\s+Part\s+([A-Z])\b` that is deeper than the decision heading. Part headings are read in both the body mode and the per-decision-reference ("whole") mode, where other headings are ignored today. Rule lines keep the existing pattern. L17 is unchanged: it looks for the markers `**Disqualify`, `**Select`, `**Default.**` and `**Options**` anywhere in the section and for level 3 headings, so level 4 part headings pass; the weakness is that one part with a default makes the section pass L17, which L15 catches per part.

Gate change 10 adds three rules to the behaviour: a rule line that sits between the decision heading and the first part heading is reported; in whole mode a `Part X` heading at any level starts a part; the empty-trigger and severity tests assert the part letter (otherwise they already pass before the change).

### 6.4 Tests written first

In `tools/tests/test_l15.py`, using the existing helpers (`decision_section`, `body`, `triggers`, `sidecar`):

- `test_part_less_decision_behaves_as_before`: all existing tests stay green unchanged.
- `test_decision_with_parts_passes_when_every_part_rule_and_default_has_an_entry`: parts A and B, entries carry `part`, no finding.
- `test_the_same_rule_id_in_two_parts_needs_one_entry_per_part`: S1 in A and B, one entry only: one finding naming the part that lacks it.
- `test_rule_without_entry_is_reported_with_its_part`: message contains "part B rule S2".
- `test_part_without_a_default_is_reported`.
- `test_entry_for_a_part_the_decision_does_not_have_is_reported`.
- `test_entry_without_part_for_a_decision_with_parts_is_reported`.
- `test_entry_with_part_for_a_part_less_decision_is_reported`.
- `test_duplicate_entry_inside_one_part_is_reported_but_not_across_parts`.
- `test_empty_trigger_input_in_a_part_is_reported`.
- `test_part_headings_in_a_per_decision_reference_are_read`: whole mode, headings of parts do not end the decision.
- `test_parts_report_a_warning_daily_and_an_error_at_release`.
The "passes" fixture reuses rule IDs across parts (that gives a duplicate finding today, so the test fails first as intended). `test_part_less_decision_behaves_as_before` and the L17 test are regression guards, not tests that fail first. A schema test, `test_schema_accepts_a_part_letter_and_refuses_lower_case`, goes with the schema change; an L17 test, `test_part_headings_do_not_break_the_completeness_check`, checks level 4 part headings.

### 6.5 The ten decisions

D-P2-02, D-S4-01, D-S6-01, D-S6-02, D-A4-02, D-P5-01, D-P5-03, D-P5-05, D-P6-02 and D-P6-03. Notes:

- D-P5-05 after the split: parts A (authentication), B (sharing) and C (maker restrictions). The generative chain is in D-P5-07, which has no parts unless the P5 spec shows two chains.
- D-P6-03: the four existing chains become parts A to D (the review letters them M, B, R and A; part B holds the web search setting through Bing, and the P6 spec's own chain names stay as the part names), and Copilot in Fabric (part E) and Microsoft 365 web search (part F) are further parts, both owned by P6. This is six parts, where the review and the plan say four parts plus two settings (section 8).
- D-P6-02 is given as in the brief and counts among the ten (OD21). After the split it holds connector classification and endpoint filtering as parts A and B (the addendum). Gate change 15 removes the earlier note that it might drop out.
- The review said eight decisions and the addendum made it ten (section 8).

A skill drafted from the level-2 specs for D-P5-05 looks like this, with rule texts carried over unchanged from the spec rows (shown here by name only):

```markdown
### D-P5-05 Agent-level controls

Scope line: once per agent. Parts A, B and C are independent.

#### Part A: Authentication mode
Disqualify (apply all, in order)
- **D1.** <rule text from the spec, chain A>
- **D2.** <rule text>
Select (first match wins)
- **S1.** <rule text>
- **S2.** <rule text>
- **Default.** <option and reason>
Options: table of option, fit and the disqualify rules that can remove it.

#### Part B: Sharing
- **D1.** <rule text>
- **S1.** <rule text>
- **Default.** <option and reason>

#### Part C: Maker restrictions
- **D1.** <rule text>
- **S1.** <rule text>
- **Default.** <option and reason>
```

The sidecar entries are `{decision: D-P5-05, part: A, rule: D1, trigger_input: "..."}`, and so on for each rule and each default. The record:

```yaml
decision: D-P5-05
chosen: {A: <option>, B: <option>, C: <option>}
rejected:
  - {part: A, option: <option>, reason: "A.D2: <one line>"}
rule_fired: {A: S2, B: default, C: S1}
```

Level-2 specs today number rules D1 to Dn and S1 to Sn across chains (for example the P5 spec's chains for D-P5-05 run D1 to D8 and S1 to S9). The drafting pass renumbers them per part and maps the old numbers in a table in the skill's review notes. Eighteen citations in the specs have the form "D-XX-NN D7" (14 on D-S4-01, 3 on D-P6-03, 1 on D-P6-02) and go stale for these decisions; they are updated when the decision's skill is drafted.

## 7. Cost

T0 expected cost, from the plan's lines (tokens; Sonnet / Opus):

| Line | Sonnet | Opus | Source |
|---|---|---|---|
| T0 line: this document and light gate D | 100k | 100k | plan budget table |
| OD19 proposal: change list, common sentences, labelled-parts adjustment | 120k | 50k | plan table, OD19 |
| Approved splits and D-P6-06 beyond the OD19 proposal | about 330k | about 65k | OD20, OD21 |
| D-F7-06 line | 30k | (15k, as listed in OD15 text) | OD15 |
| **Total attributable to T0** | **about 580k** | **about 215k (230k with D-F7-06's 15k)** | |

The 330k and 65k are 300k + 30k Sonnet and 50k + 15k Opus: re-sectioning P2, P4, F4 and P5 records about 160k, ID updates in F2, S5, A7, A9, A4, S3, S4 and S6 about 60k, catalogue, flow, digest, budget and the three count tests about 60k, larger S3 test runs about 26k and a longer gate D about 50k Opus; D-P6-06 about 30k Sonnet and 15k Opus. Nothing here exceeds the figures the owner approved (OD15, OD19, OD20, OD21). The plan reports its totals against the set budget as about 7,016k Sonnet (266k, 3.9%, over 6,750k) and 4,240k Opus (40k, 1%, over 4,200k); these are estimates (OD22 removed the stop lines); I did not re-derive those totals. Changes this document adds to the plan's scope, with no figure in the plan: the L15 `part` change, the schema and vocabulary edits, the vendor-documentation type (four small edits), the path-length check (T1) and the size-limit decision (OC-1). I estimate them at under 40k Sonnet and 15k Opus together, inside the OD19 line, but that estimate is mine; the ledger records the actual cost after each batch and the owner receives it in the report (OD22: reported, not capped). The S3 run cost rises by 5,940 per run (156,020 to 161,960), and the test-run total as in section 4.2 (OC-6).

## 8. Disagreements, risks and open points

### 8.1 Where the plan, the review and the repository disagree

1. Partial rows: the plan names 1a, 1b, 6 and 7; rows 12 and 13 are also partial (decisions of F2, F1 and F4 are unbuilt).
2. Records handed in: the review says they stay unchanged; the key-input additions raise them by 3 (+900 tokens). The review's three intermediate ceilings (110,320, 110,740, 111,160) are right for the splits and D-F7-06 alone.
3. Labelled parts: the review says eight decisions, the addendum ten; the review letters the P6 chains M, B, R and A, which the P6 spec names differently. The six parts of D-P6-03 match OD21 item 3 (four chains plus Copilot in Fabric and Microsoft 365 web search), so that is not a disagreement (gate change 15).
4. D-F4-04 feeds: the review lists S3 only; the F4 spec says F5 also reads the findings. I added F5.
5. D-P2-05 feeds: the review gives F2 only; today's catalogue also has A9, and A7 cites two capacity references that stay (A7 line 14). A9's read moves to D-P2-09.
6. Common file: the plan and OD14 treat 900 words as advisory; L01 fails above 990 and `test_selfcheck.py` asserts at most 900 and exactly 896. skill-format.md is exactly 1,500 words, the limit of its own test. Resolved by OD22 item 1: the limits are advisory in the tools too (L01 warns, the pins are re-pinned).
7. Cards: the plan speaks of A3's seven cards; `matrix.yml` has six and a skill-kind Azure Communication Services row. The A3 spec lists eight card or reference rows.
8. "Not confirmed" (OD13): not a vocabulary value; the recorded value is `unknown`.
9. Step 7 headroom: the plan says 770 tokens; after the changes it is 350 (and about 100 if the common file grows).
10. S3 test-run cost: the budget uses a fifth of the flow at M2 (187k); the plan says the covered rows are 40% (OC-6).
11. Residency list size: `matrix.yml` says 18 skills; it becomes 21 (change 69).

### 8.2 Risks

- The SP06 error for S1, S4 and S6 and the missing-fact coverage lost by relabelling a seed (OC-5): answered by OD22 item 2, a fourth seed is added and no seed is relabelled, so no coverage is lost.
- The L01 and test limits on the common file and skill-format.md (OC-1): answered by OD22 item 1, advisory.
- The A8 and A9 key-input reads were deferred (OC-7): answered by OD22 item 4, they are added now.
- Step 4 and step 7 loads at 7,650 tokens leave 350 under the 8,000-token step figure; a longer common file nearly removes the margin. The figure is a warning level that is measured and reported (OD22 item 3). With the common file now 1,223 words (about 1,835 tokens), the two loads would be 8,135 (section 4.2a).
- Part-numbering changes stale 18 rule citations across specs.
- D-F7-06's statement, the six draft residency lines, D-P5-07's line and the D-P6-03 feed to A6 are my draft wording; none is a fact, all are labelled, and F7 and the owner skill confirm them.
- The "records handed in" model reproduces today's 127 exactly, but it is a model of the budget's rule, not a run; M2 measures the real figure.
- Each of the seven new decisions adds 420 tokens to the ceiling, which rests on the A-14 assumption (about 315 words a section).
- The D-S4-01 residency line says "tested like the D-S4-03 rule" because the spec rules mirror it; if F7 prefers its own wording the line changes, not the structure.
- The vendor-documentation type needs the research checker to accept a non-Microsoft first party; the research tool and its tests are not checked here.

### 8.3 OWNER CHOICE items

All seven are **answered by OD22 (2026-12-10)**; the question text is kept, with the answer and what changed.

- OC-1: size limits of the common file and skill-format.md (section 5): advisory, raised, or shorten. **Answered by OD22 item 1: advisory.** What changed: L01 and the self-check warn; the common-file sentences and the labelled-parts paragraph are applied; nothing is shortened.
- OC-2: D-F2-01 Dynamics 365 licence option in the statement (section 3.3). **Answered by OD22 item 7:** added at F2's milestone (M3), nothing in the catalogue now. What changed: recorded here and in the plan.
- OC-3: D-A7-01 AKS or virtual machine option (section 3.3). **Answered by OD22 item 7:** added at A7's milestone (M5), nothing in the catalogue now. What changed: recorded here and in the plan.
- OC-4: owner of container image and package storage (section 3.3). **Answered by OD22 item 7:** carried with the other ownerless gaps to M3. What changed: the carried-gaps paragraph names it.
- OC-5: relabel one seed of each of S1, S4, S6 as `residency-verdict` (not the trade-off seed), or add a fourth seed, which also needs an SP06 rule change (section 3.4). **Answered by OD22 item 2: add a fourth seed.** What changed: a fourth residency-verdict seed in each of S1, S4 and S6, no existing seed relabelled, SP06 permits four, S1, S4 and S6 join `residency_check_required` (changes 68 to 71, with the tests).
- OC-6: M2 S3 test-run cost basis, a fifth or 40% of the flow (section 4.2). **Answered by OD22 item 5: the basis stays** (the plan's figure; section 2a keeps one fifth). What changed: figures that move with the decision count or the A8 and A9 reads are marked estimates to re-measure at CP1 (F5 and P5); they were recomputed with the real tools after the reads were added (section 4.2a: per run 164,060, M2 cell 197k, M6 cell 984k, S3 test runs 1,181k).
- OC-7: whether the A8 and A9 key-input reads are added now (ceiling 112,960 with the A9 reads, up to 113,860 with both) or left to M5 (section 3.3). **Answered by OD22 item 4: add them now.** What changed: the reads are added to the catalogue (section 3.3a) and the run ceiling and per-step loads are recomputed with the real tools (section 4.2a): ceiling 114,160, +2,100 on 112,060 (the 113,860 worst case above assumed only step 9 and step 10 would rise by 900 each; step 1d also rises by 300 because D-A8-01 reads D-F6-03).

### 8.4 Not resolvable from the repository

Whether push notification is ever in scope (decides if Notification Hubs gets a matrix row); what the F2 and F1 decisions beyond D-F2-03 read at row 12 (their specs are unbuilt); whether Microsoft Fabric and Microsoft 365 web search settings are tenant-level in the registers' sources (the P6 spec leaves them as an open question, line 176); the cut-off date of the developer-environment change (2026-12-15), which a Sonnet check runs before X1 or P6 rely on it (OD21 item 10).

## 9. Applied, waiting for the owner, and results

### 9.1 Applied (after gate D)

Changes 1 to 65, 67 and 72 to 78 as corrected by gate changes 1 to 3, 7, 8 (section 3 figures), 11, 13 to 16, plus the preview-policy sweep (gate change 2) and the owner-spec rows and citation moves (gate changes 1 and 7). Change 66 and the items below were not applied. The labelled-parts work of section 6 (L15 code and tests, schema, vocabulary `part_id_pattern`, appraisal template, lint-rules row) was not part of this pass and is still to do; its skill-format.md paragraph was applied at OD22 (OC-1 answered).

### 9.2 Waiting for the owner (all answered by OD22, 2026-12-10; the table keeps the original reasons and adds the answer)

| Item | Reason |
|---|---|
| The four common-file sentences (section 5) and the skill-format.md parts paragraph (section 6.1) | **Answered by OD22 item 1; applied (common file section 8, skill-format section 5).** OC-1: the word limits of L01 and the three tests (common file 896 to about 1,080 words; skill-format.md exactly at its 1,500 limit). The D-S3-04 residency cell and s3-flow lines 93 and 98 say "a named client owner ... in writing" without citing section 8, which does not exist yet; add the citation now that section 8 exists (a later edit to the catalogue and `spec/s3-flow.md`). |
| Changes 68 to 71 (`residency_check_required` for S1, S4, S6, matrix note, tracker flags, the open-question rows) and the SP06 seed relabelling | **Answered by OD22 item 2: a fourth seed instead of relabelling; made in the OD22 batch.** OC-5: SP06 becomes an error for S1, S4 and S6 until each has a `residency-verdict` seed; all four changes and the seed outcome land in one commit. The residency lines for D-S4-01, D-S6-01 and D-S6-03 are applied as draft proposals. |
| `budget.md` section 2a figures, A-10 (106 records), line 82 and lines 67, 95, 140, 146 | **Answered by OD22 item 5: basis unchanged; figures marked estimates; recomputed in a later task.** OC-6: the M2 cell basis (a fifth or 40%). Figures ready: per run 161,960 (112,060 + 113 x 300 + 16 x 1,000), six runs 971,760, a fifth 194,352. |
| Change 66 (`tools/library/render.py` `TRUSTED_SOURCE_TYPES`) | **Answered by OD22 item 6: not applied; carried to X1 and gate I.** It widens the KB's trusted-link host list, which `spec/kb-bridge.md` lines 27 and 48 fix at three types; OD21 item 6 approved a lower-trust label only. Question for the owner and gate I at the X1 milestone. |
| A8 and A9 key-input reads | **Answered by OD22 item 4: added now.** OC-7: against OD21 item 9 and OD14, deferred for cost. A9 reads: step 10 goes from 7 to 10 records (+900 tokens). A8 reads: step 9 from 7 to 10 (+900) and step 1d from 8 to 9 (+300). Ceiling 114,160 (section 4.2a), against the 113,860 worst case. |

### 9.3 Results

Counts and budget (repository tools on the changed worktree): 131 decisions (Foundations 29, Power Platform 38, Azure 39, Cross-cutting 5, Delivery 20); 113 in the step rows, 2 entry records, 16 outside; 130 records handed in; load 69,060, handed in 39,000, step sum 108,060, run ceiling 112,060; largest step load 7,650 (steps 4 and 7, 350 under the 8,000 cap); covered rows 1a, 1b, 6, 7, 12, 13 = 43,260 of 108,060 (40.0%). Checks: `lint` 0 errors (L09 checked 131), `specs --complete` 0 errors and 0 warnings other than the existing SP10 size warnings, `baseline --check` up to date, `scrub-check` clean, 608 unit tests pass.

