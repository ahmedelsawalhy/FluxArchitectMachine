# M1 open questions

What M1 leaves open, who answers, and what each blocks. Section 1 needs the owner; the rest are carried to the milestone named. Nothing here is a hidden default: where a spec or the register states an assumption, it is labelled as one.

## 1. Owner decisions (they change scope or wording)

| # | Question | Recommendation | Blocks |
|---|---|---|---|
| 1 | Accept the four owners chosen at the taxonomy lock: D-P1-07 (which product answers a need), D-P2-07 (where documents live), D-P5-06 (Microsoft 365 Copilot extensibility) and D-A3-06 (notification service per channel). `docs/m1/taxonomy-lock.md` section 2 | Accept | Pilot specs (P5, A3) and the P2 spec |
| 2 | Arabic and right-to-left support: is it a design decision (a skill chooses between options) or a requirement every design records? | Requirement recorded in S2, checked by F4; no decision owner | F4 and S2 specs |
| 3 | A declarative agent without Copilot Studio: does a skill choose between declarative agents and Copilot Studio agents, or are they two answers to D-P5-01? | One decision, D-P5-01, with both as options | P5 spec (pilot) |
| 4 | Are PIF and Abu Dhabi Department of Government Enablement announcements acceptable as `official-issuer` sources for the C1 and C2 packs? They are press releases from government bodies, not regulations | Accept as dated announcements only, never as a requirement | C1 and C2 facts |
| 5 | Test runner at the M2 pilot: the Read-only grading agent type works inside one session. A second option is an API key (cost per run is lower, set-up is the owner's) | Stay in-session for the M2 pilot; revisit only if grading cost exceeds the re-baselined estimate | M2 pilot cost (F-015) |
| 6 | Owner-versus-grader agreement is unmeasured: the owner reviewed trial sheet S1 only and chose not to review the rest | Measure on the five pilot specs' scenarios at M2 | Confidence in grading |
| 7 | Remove the throwaway worktree and branch from the T4 knowledge-base spike? Nothing was approved | Remove after the merge | Housekeeping only |

## 2. Taxonomy and flow issues found while writing the specs

The 31 spec writers read the catalogue against the S3 order and reported the same two kinds of problem. None is fixed in M1 (the lock closed on 2026-12-09); each is a short, bounded change at the milestone that drafts the skill.

**A. A `Feeds` entry points to a skill that runs earlier in S3.** This is the "feedback" case. Examples: D-F1-01 and D-S2-03 feed S1 (S1 runs first); D-A1-03 and D-A3-05 feed P2 (step 4, before their steps 5 and 6); D-A4-01 feeds A1; D-A8-02 feeds P2 and A7; D-A6-03 feeds P1; D-A6-04 feeds F6; D-P3-04 feeds A3; P5 feeds A2 and A6; D-P4-04 feeds A5; D-F2-02 and D-F2-04 feed skills that appear before them. Recommendation: define the `Feeds` column as "informs", and treat a feed to an earlier step as input to a loop-back or re-open (the s3-flow loop-back rule already exists), not as a dependency. Decide at the M2 entry, because S3 (a pilot) is the skill that routes it.

**B. A decision reads an input that is decided later.** These are real order breaches and need a catalogue change or an explicit assumption rule: D-A2-03 (step 3, reads components from steps 4 to 8); D-P6-01 (reads ALM needs, decided by X1 at step 11); D-P6-03 (reads AI features chosen at step 7, runs at step 1d; the policy-gap loop-back covers it); D-A5-01 reads evaluation results that D-A5-05 produces in the same step; D-S2-03 takes products from P1 while D-P1-01 reads D-S2-03 (starting product list undefined); D-S4-03 and D-P6-01, and D-S5-03 and D-S4-02, are circular without a re-open rule; D-S3-01 must be re-taken when step 7 applies after D-P1-03; D-P6-05 lists P6 among its own feeds. Decide at the entry of the milestone that drafts the skill (M2 for S3 and A3; M4 for P6; M5 for A2 and A5; M6 for S2, S4, S5).

**C. Gaps.** No decision owns data-flow mapping (the roadmap lists "map flows" in F7's scope); no decision owns the support-access facet (D-F3-03 touches it); D-F6-01 reads a data inventory from S2 that has no decision record; D-X1-04 (deployment identity) overlaps D-A2-03; D-S5-01 (data tooling) overlaps D-A3-02; D-A7-01 has no AKS or virtual machine option; S6 is titled "operate" but no decision covers operation beyond the release cadence (D-S6-03); D-A8-01 names no threat-model method; D-F3-04 sits outside the S3 flow and has no run point; D-F1-04 needs D-F2-05 and D-F5-02, which exist only at step 12, so standalone use needs a fallback. Decide at the M2 entry for F7 (data-flow mapping, support access), at each skill's entry for the rest.

## 3. Register and sources

| Item | State | Carried to |
|---|---|---|
| Unverified facts | 66 of 766. The reasons are in each fact's `note` (page does not show the whole table, the claim adds a date or a country the excerpt lacks, script-rendered page). They show as open in every consumer | Re-checked at the entry of the milestone that cites them |
| Residency facts | 24 (16 verified). Next re-check 2027-02-07 (60 days). At M2 entry the pilot skills' residency records are re-checked first | M2 entry |
| Saudi Arabia | No verified residency value for any item. Azure Saudi Arabia East has no region pair and appears only in the ExpressRoute locations table and one Copilot Studio table (neither gives a residency value) | M3 (C2 pack) and each Azure skill |
| Azure region availability | The "Products available by region" page is script-rendered; availability of about twenty services in UAE North, UAE Central and Saudi Arabia East is open. Options: a browser-rendered fetch step in the research tooling, or a manual check per service at the owning skill's entry | M5 entry |
| Pages with no inventory URL | 96 `to find` cells across the 31 specs (Power Platform region lists, Power Pages authentication limits, flow limits, test tools, GitHub and Terraform, Purview labels, regulator and government pages in C1 and C2). Each owning skill's research step resolves its own | Each skill's milestone |
| Nafath | Unreachable by script; no verified source for the C2 pack | M3 |
| Contradictions | Five pairs of first-party pages disagree (`docs/m1/baseline-findings.md`). Skills must show both | Each owning skill |
| Gate D finding 9 | The inventory carries 12 earlier records against a cap of 10 in one place; M2 measures the real load | M2 |
| Names not in the inventory | Microsoft Learn names an Azure service "Azure Translator in Foundry Tools"; the older "Azure AI Translator" row is kept as unverified with no rename inferred | M5 |

## 4. Tooling and process

- F-010 (plugin relative-path loading after installation) is tested at M2 with a session-only plugin directory.
- F-015 (grading cost): re-baselined at M1 T0; the M2 pilot measures the real figure per run.
- F-016 (scenarios that cannot separate a skill from an unaided model): status stays open. The 31 specs carry 2 to 3 seeds each, but 52 of 87 name only the shape of the answer (residency-verdict, trade-off, stop-and-ask), which an unaided model may also meet. Gate I found two pilot seeds (F7 and A3) too easy and gave each a verified trap (F-PP-029, F-AZ-352). M2 measures whether the five pilots' seeds separate; the other 26 are re-checked at their milestone.
- Research and merge tooling now covers fetch, excerpt check, support-sheet with page context, merge and confirm. Support checks are made by a separate reviewer that reads the claim, the excerpt and the page text around it, and nothing else.
- Decision rules for P1, P5, A5, F7 and S3 are drafted by Opus at M2 to M5 (60k Opus each, assumption).

## 5. Gate I items carried forward (minor)

Gate I (2026-12-09) found one blocker and three major issues, all fixed in M1 (F-PP-166 and F-AZ-293 facet values, the configuration list under the baseline table, two pilot seeds). Carried to M2 tooling work, none affecting a verified value today:

- `confirm_facts` leaves no trace that a fact was verified on a second check, and does not re-apply the 5 to 25 word excerpt rule; `merge_records` trusts the batch's `check` block rather than re-fetching. Gate I re-fetched all 700 verified facts: 695 excerpts present, 5 TDRA pages returned 503.
- Missing tests: `confirm_facts` rollback after a failed post-write register check; merge rollback across two area files or a newly created file.
- The support sheet shows the first occurrence of an excerpt only; 16 verified excerpts occur two or three times on their page.
- Who made each support verdict is not recorded in the verdict files; add a reviewer field at M2.
- Five availability citations that said nothing about availability were removed from the baseline (F-PP-011, F-AZ-176, F-AZ-270, F-PP-133); the F-AZ-270 "KSA: not listed" value now reads only what the page supports.
