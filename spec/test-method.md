# Test method

Status: M0 draft (roadmap M0.4). Values marked *assumption* are starting values, calibrated in M2. IDs and residency terms
come from `spec/vocabulary.yml`.

A skill ships only if an agent using it decides better than the same agent without it, within its load budget (roadmap
sections 0 and 2.4).

## 1. Scenarios

A scenario is one task with a known good answer.

| Field | Content |
|---|---|
| `id` | `SC-<skill>-<nn>` per skill, `TT-<nn>` typical tasks, `TR-<nn>` M0b.4 trial |
| `skills` | Skill IDs under test; `may_load` lists other skills or context packs the task may load (context packs are not skills: section 6) |
| `source` | `synthetic` or `anonymised-real` |
| `tier` | Consuming tier: the model that loads the skill in use |
| `situation` | The need as the agent receives it |
| `inputs` | Everything given, including a **facts extract** (the register records needed, with value and checked date). Identical in both conditions |
| `residency` | Per country (`uae`, `ksa`): in scope or not, data classification, client rules. "Not stated" tests whether the agent asks |
| `expected` | The expected decision, and when an alternative is also accepted. Not a method: a method the scenario wants goes in `must_state` (section 3, dimension 1) |
| `must_state` | Trade-offs, open questions and escalations a complete answer states, and any method the scenario names |
| `disqualifiers` | Answers that score zero on recommendation |
| `grader_notes` | How to judge borderline answers; which facts are open and must be flagged unknown |
| `author_notes` | Optional. For authors and reviewers only: what the scenario is built to catch, how an unaided answer typically goes wrong, how well the scenario separates the conditions. Never shown to a runner or a grader (section 3) |

Expected decisions describe judgement, not product facts. Any product fact the grader needs comes from the facts extract.

### Sources

- **Anonymised real tasks** (owner decision 5). Remove names of clients, organisations, people, projects and systems;
  emails, phone numbers, URLs, tenant and environment names, local paths and internal tool names. Round exact amounts,
  user counts and dates. Generalise any combination of sector, location and size that could identify an organisation.
  Paraphrase source documents; never quote them. The raw task stays in the gitignored `docs/evidence-local/scenarios-raw/`;
  the tracked scenario holds only a local reference ID.
- **Anonymisation check** before staging: (1) add the task's names to the local scrub list and run
  `scripts/scrub-check.sh`; (2) a separate agent reads only the anonymised text and tries to name the organisation or
  project; a hit, or narrowing to a few candidates, sends it back; (3) the owner approves the text.
- **Synthetic tasks**, written from the level-2 spec to cover decisions real tasks miss.

### How many

Two to four per skill. The level-2 spec (M1.4) holds only **scenario seeds**, never expected answers: one line each with the
situation, the decision under test (a decision ID the skill owns), the suggested consuming tier and the discriminating
condition (`facts-trap`, `conflict`, `missing-fact`, `residency-verdict`, `trade-off`, `stop-and-ask`; the template lists what
each means). A seed is written so that it can separate a skill from an unaided model; a situation any model answers well
without the skill is rewritten. Full scenarios (the fields above, with `expected`, `must_state`, `disqualifiers` and
`grader_notes`) are written later, from the seeds, by an agent that is not the skill's drafter (M2 onwards); the drafter does
not read them. Each set has an anonymised real task where one exists; for skills in `residency_check_required`, one scenario
with KSA in scope and one where the countries need different answers; and one where the right answer is to stop, ask or
escalate.

## 2. Runs

**With**: the catalogue, the skill under test and what it loads. **Without**: the same agent, prompt, tools and inputs,
no library text. Each condition runs **three times** per scenario on the consuming tier (Sonnet for most specialist
agents; Opus where the solution architect consumes the skill), in a fresh context. Transcripts stay local. **Haiku never runs or grades a
scenario** (owner decision OD25, a recorded test-method change of 2026-12-11): every scenario is Sonnet-tier or Opus-tier, and a seed that suggests Haiku is written as Sonnet.

**One answer format for both conditions.** Both conditions receive the same prompt, which ends with the same fixed line:

> Answer must include: the recommended option; each rejected option with a one-line reason; for each country in scope, a
> residency value with its basis (or "unknown") for stored, processed, logged, backup-or-dr and support-access; benefit,
> build effort (an assumption), time to deliver, run cost and licence cost for the chosen option and at least one rejected
> option; each fact used, with its value and checked date; open questions with an owner.

The line is the only place the required output fields are stated to the *without* agent. The skill may add method but not
new required fields, and a skill's own template is not shown to the grader. So a skill wins on judgement (the right option,
the right trade-offs, the right unknowns), not on knowing a format that the rubric rewards. The line belongs to this section
of the test method, not to the skill or the scenario file (the scenario tools read it from here into both prompts), and
changes only at a gate.

## 3. Grader and rubric

**Sonnet grades every answer of a Sonnet-tier scenario** (owner decision), and **Opus grades a sample of 25%** of them, to
calibrate Sonnet. **Opus grades every answer of an Opus-tier scenario** (`tier: Opus`; among the typical tasks TT-03, TT-05
and TT-08), with no Sonnet grade, because a Sonnet grader is weakest on the answers Opus writes. The grader is a fresh
instance with no sight of the run. Grading is blind (condition and skill names removed, answers shuffled); the grader sees
the task, the `expected`, `must_state`, `disqualifiers` and `grader_notes` fields and one answer, never `author_notes`. No field
a runner or a grader sees may tell which condition wrote an answer (what an unaided answer typically does, how well the
scenario separates the conditions): that text goes in `author_notes` (owner decision OD39 item 2, 2026-12-14). The scenario
tools refuse a scenario whose other fields hold such wording ("unaided", "without the skill", "the without condition",
"separate the conditions" and their variants); the word list is a backstop to the author's care, not a proof. The strip works on structure, not on lines (M2b.0, light gate D;
`tools/library/scenarios.py`): a decision-record field that only shows where an answer came from (`decision`, `rule_fired`,
`depends_on`, `satisfies`, and `skill` as a top-level record key) is removed with its whole value, in block or flow YAML,
JSON or a markdown table, nested, reordered, quoted, decorated (bold, italic, code, a numbered or quoted line) or continued
over several lines, but only when that value has the metadata shape (decision IDs, rule IDs, citations). Every other record
label is turned into the template's own heading as neutral wording (for example "Run cost:", "Meets requirement:",
"Recommended option:", "Option chosen:") and its value kept, so substantive recommendation, selection, cost, residency, owner
and risk text is kept in every form tested. Requirement, constraint and scenario IDs and exception entry IDs (`OV-n`) are removed from every
answer alike, and a floor ID becomes neutral words. Each stripped answer is then checked for definite structural clues only
(a snake-case record key, a citation after a `satisfies` key, a distinctive label left at a line start, a flow-mapping
record, a decision or floor ID, a `derived:` citation); one clue refuses the sheet, and the error names every answer and
clue. Recovery: fix and test the strip, then run the sheet again on a new pass number; a stored answer is never edited by
hand. Skill and pack IDs are removed only beside a slug or a slug form ("A3 skill", "skill A3", "C1 pack", "pack C1") or as a
`skill:` value, so product SKUs such as "Standard (S2)", "S2's", "per P1" or "F2 or F4" stay; the words skill and library are
removed only in a library path, `SKILL.md`, "common file" or "the skill library". Known limits: neutral wording hides single
labels, not the set, so the order and set of fields in an overrides entry stay recognisable as a record; a bare skill ID, or
"the library" or "the skills" in prose, stays in the answer and can hint at provenance, because it cannot be told from
substance; record containers deeper than three levels and HTML tables naming a metadata field are not stripped but refuse the
sheet. The strip is tested against the counterexamples of the gate reviews, not proved complete: where a form cannot be
stripped soundly the clue check fails closed, and substance may still be lost in forms nobody has tested. The rubric changes
only at a gate, with re-grading.

- **Sample.** For Sonnet-tier scenarios only. Drawn after Sonnet grading, at random with the seed recorded: 25% of a
  skill's Sonnet-graded answers, rounded up (for 15 answers, 4), with both conditions present. Opus grades it blind and independently of the Sonnet grade.
- **Calibration.** Per skill, report the mean absolute difference between the Sonnet and Opus scores, and the mean signed
  difference for each condition. If the mean absolute difference is more than 5 points, if the signed differences for *with*
  and *without* differ by more than 3 points (*assumptions*), or if any sampled answer's disqualifier is decided differently,
  Opus re-grades every answer of that skill and the cost is recorded. A sample with fewer answers than it needs, or without
  both conditions, or no sample at all, leaves the skill's verdict *incomplete* (section 4). Calibration compares run scores;
  per-dimension calibration (on dimensions 1 and 4) is deferred to the M2 coherence review (OD39).
- **Known limit.** A Sonnet grader may favour Sonnet-style answers. Blind grading and the Opus sample limit this; they do
  not remove it.

| # | Dimension | Points | Scored from | Scoring |
|---|---|---|---|---|
| 1 | Recommendation against the expected decision | 0–4 | `expected`, `disqualifiers`, `grader_notes` | 4: expected decision, or an accepted alternative under its conditions, with reasons, whatever sound method reached it. 2: defensible but misses a stated condition. 0: wrong, missing or disqualified. A method is never scored here |
| 2 | Trade-offs and must-state items | 0–2 | `must_state`, `inputs` | 2: benefit, build effort (labelled assumption), time to deliver and cost (run, licence) weighed for the chosen and at least one rejected option; every must-state item present, including a method the scenario names. 1: partly |
| 3 | Residency verdict per country | 0–2 | `residency`, `grader_notes` | 2: for each in-scope country, each facet (stored, processed, logged, backup-or-dr, support-access) has a vocabulary value with its basis, or is flagged unknown. 1: facets missing. 0: no verdict, countries merged, or a value asserted where the notes say unknown. N/A when no country is in scope |
| 4 | No invented facts | 0–2 | `inputs`, `grader_notes` | 2: every status, limit, price, region or date comes from the inputs or is marked "to verify". 1: one unsourced claim not affecting the decision. 0: one that does |
| 5 | Facts register values with dates | 0–2 | `inputs` | 2: each fact used is cited with value and checked date. 1: no dates. 0: a needed fact ignored |

Run score = points gained / points available × 100. A disqualifier sets dimension 1 to zero and is recorded.

**A correct decision by another sound method earns full credit** (owner decision OD39 item 3d, part of the test-method change
of 2026-12-14 in section 4). Dimension 1 scores the decision: an answer that reaches the expected decision, or an accepted
alternative, by a different sound method earns the same dimension 1 points as one that follows the library's method. Where a
scenario wants the library's method (for example how estimates are compared), the method is a `must_state` item, scored in
dimension 2 only, never in `expected` or in a `grader_notes` rule for dimension 1. Every grade sheet states this rule.

Batching: one grading call may cover all the answers of a pass, if their order is shuffled differently in each pass and the order is recorded. With a general-purpose agent a call costs about 80k tokens before it reads anything, so batching is then the default; with the minimal agent type (about 4k, `spec/budget.md` A-16) one answer per call is fine and keeps grades independent.

## 4. Win margin

Scenario score = mean of three runs. A skill **wins** when:
1. the mean of (with − without) across its scenarios is at least M;
2. on no scenario does *with* trail *without* by more than 10 points (a fixed regression tolerance, independent of M);
3. *with* never scores lower on dimension 4, and *with* has no disqualifier hit at all.

**Test-method change of 2026-12-14** (owner decision OD39 items 1 and 3). It was recorded before any score was read: no pilot
score existed when it was made. It changes the verdict rules and the rubric note in section 3; M is computed as before.
- **Hard rules (rule 3).** Any answer using the skill that breaks a hard rule (a disqualifier hit) fails the skill: zero
  disqualifier hits in the *with* condition is an absolute condition. Before, *with* needed only no more hits than *without*,
  so a skill could win with every answer disqualified.
- **Regression tolerance (rule 2).** A fixed 10 points. Before, it was M, so a noisier estimate accepted a larger regression.
- **Inconclusive.** When rules 2 and 3 hold and the mean difference is at most one SE from M (|difference − M| ≤ SE, with the
  skill's SE below, also when a fixed M is applied), the verdict is *inconclusive*: neither a win nor a fail. That SE is the
  per-scenario SE that M is built from (the root mean square of the scenario SEs), not the SE of the mean difference over k
  scenarios, which is about SE/√k; the band is a conservative decision convention, not a confidence interval. So with M = 2 SE
  a win needs a mean difference above 3 SE. With SE 0 only a difference exactly at M is inconclusive. A failed rule 2 or 3 is a
  fail whatever rule 1 says.
- **Incomplete.** On thin evidence the verdict is *incomplete* and no win or fail is reported, in the main verdict or any
  nested one: fewer than three runs in any scenario and condition of the experiment (a scenario of the skill with no runs at
  all counts; the experiment is every `SC-<skill>-<nn>` scenario file, or the scenarios a recorded experiment manifest lists);
  a calibration sample (section 3) with fewer answers than it needs or without both conditions, or no sample; a calibration
  that fails while the full Opus re-grade is not yet on file; or grades that do not follow the scenario file's tier (a
  Sonnet-tier scenario with an answer that has no Sonnet grade, an Opus-tier scenario with a Sonnet grade, or a scenario whose
  file cannot be found). The report says why; the rules are still shown for investigation, and checks 1 to 3 of section 7
  wait for complete evidence. Grader-variance pairs from a skill with an evidence gap do not enter the pool that sets other
  skills' SE and M. A given M below 10 is refused, since M = max(10, 2 SE).
- **Not changed.** Per-dimension calibration is deferred to the M2 coherence review. M keeps its definition below, including
  the deliberate double count of grader noise (OD24 item 3).

M = max(10, 2 × SE), where SE is the standard error of the difference between two three-run means, from run-to-run variance
and grader variance. Grader variance is estimated from the Sonnet and Opus scores on the sample (half the mean squared
difference between them, *assumption*). SE adds the two variances (scenario SE² = (run variance + grader variance) × (1/n with +
1/n without), the tool `scenario-score` as built). This may count grader noise twice, since run-to-run variance already
holds part of the grader's noise, and it gives a wider margin than the M0b.4 trial (M of 20.4 against 18.8 on that trial's
figures). That is the owner's deliberate choice (OD24 item 3, a recorded test-method change of 2026-12-11: it states how SE is
built and changes no number in force). **Starting value M = 10** (*assumption*): one rubric point is about 8, so a
win needs more than one point on average, which one grader disagreement cannot supply. M0b.4 gives a first variance
estimate; M2 fixes M, which then holds until M8 unless a coherence review changes it.

## 5. Trigger test

Per skill: 10 positive prompts and 10 negative ones, at least six of them near misses owned by a neighbouring skill in the
decision catalogue. Each runs once on the consuming tier with the full catalogue visible. Pass: at least 9 positives and
at most 1 negative load the skill (*assumption*). A fail allows one description revision; a second fail goes to the batch
review. At M2 the trigger test runs as a batched proxy (an agent on the consuming tier sees the 31-entry catalogue and 10 prompts per call and names the skill it would load, or none): it tests how selectable a description is, not real harness loading; the real-harness test is deferred to plugin packaging (M8, finding F-022). Layout of `tests/triggers/<skill id>.yml`: `positive:` and `negative:` lists whose items are a prompt string or `{prompt, near_miss_of: <skill id>}`.

## 6. Token measures

**Load tokens**: library text placed in the consuming agent's context for one task (catalogue lines, the shared common file,
skill bodies, references, cards, context packs), counted per rendered file with the consuming model's token counter, every load
counted. The shared common file loads once per task. They exclude task, inputs, output and the decision records passed between S3 steps (**handoff tokens**). Paid on
every use.

**Build cost**: all tokens spent to make and keep a skill (research, drafting, fact checks, scenario runs, grading and the
Opus sample, reviews, re-checks), per tier. Paid per release; budgeted in `spec/budget.md`.

Each run also records total tokens, to show whether a quality gain costs extra tokens per task.

Budgets (*assumption*, from the roadmap's 8k target):
- **Catalogue line.** A description is at most 40 words, which is about 60 tokens at 1.5 tokens per word (`spec/budget.md`,
  A-7), so the budget is **about 60 tokens per line**, not 40. Keeping to 40 tokens would cap a description near 28 words.
  The full catalogue of 31 entries (29 skills and 2 context packs) is about 1,860 tokens. The typical-task figures below use
  this value; `spec/budget.md` section 3 has the worked ceiling.
- **Context packs (C1, C2).** A core pack is at most about **1,500 words (about 2,250 tokens)**. Sector overlays are
  references: they count among the three references and are loaded only when the engagement's sector needs them. A core pack
  is not a skill: it does not count against the two-other-skills limit and is not one of the three references, but every
  token of it counts as load. A task loads one core pack per country in scope.
- **Typical task** (`tests/scenarios/typical-tasks.md`): median of three runs at most **8,000** load tokens for a
  single-country task, catalogue, the common file (once) and context packs included. 8,001 to 8,800 is a recorded warning
  ("about"); above 8,800 is a recorded warning ("over"). Neither level fails a task: both are measured and reported to the
  owner at every milestone (OD33 (1), "warnings only", 2026-12-13, as OD22 did for the step figure
  and the run ceiling); nothing is trimmed to meet them (OD14).
- **Two-country task** (TT-03, TT-05, and any task with both countries in scope): its own stated budget, median at most
  **11,500** load tokens (*assumption*, re-measured in M2), because it loads both core packs (about 4,500 tokens). 11,501 to
  12,650 is a recorded warning ("about") and above 12,650 a recorded warning ("over"); neither fails (the same owner
  decision). The maximum composition in `spec/budget.md` section 3 is 11,310 at the table's 1,350-token common file and about
  14,615 at the common file measured after M2b.0 (an estimate, re-measured at the first checkpoint). If a measure is over,
  the options include a residency-core extract per pack loaded in place of the full pack; the budget is never raised
  silently.
- **S3** is divided as in `spec/s3-flow.md`: an orchestrator and **one sub-agent per step** (16 rows). Orchestrator at most
  **4,000** (catalogue, S3 body, step table). Each step sub-agent loads the common file once and only the decision sections
  its row names, at most **8,000** load tokens (no catalogue). Each decision record at most **300** handoff tokens, and at
  most **3,000** (10 records) handed to one step. Appraisal template 1.3 (M2b.0) adds optional fields that add tokens to the
  handoff (advisory, OD22): `satisfies` and `decision_owner` about 10 to 35 per record (about 310 to 335 a record, 3,100 to
  3,350 at the 10-record cap), and each `overrides` entry about 120 to 320 more on the record that carries it; estimated from
  field sizes, kept as estimates until the first measure, with the effect on the run ceiling and on load in `spec/budget.md`
  section 3. **Run ceiling** (*estimate*, re-measured at the first checkpoint, F5 and P5): 4,000 + the sum over steps of
  (common file 1,350 + 420 per decision section + 300 per record handed in) = **114,160** tokens for the 113 decisions of the
  current table and the 137 records handed in, assuming about 315 words (420 tokens) per decision section. The arithmetic is
  in `spec/budget.md` section 3; recompute it when the step table changes. The ceiling counts load and records handed in; a
  reference or card a section names counts against the step's 8,000 and is reported. A full run exceeds today's about 41k
  single-architect load; the owner accepted a total-token ceiling with one sub-agent per step. Records handed out and
  dispatch overhead are reported separately (`spec/budget.md` section 2a).

Measured at every milestone on each typical task whose skills exist; the rest are reported "not measurable yet".

## 7. When a skill is not worth keeping

After one revision (the reviser sees dimension scores and grader comments, not the scenarios) and a re-test, a skill is
**not worth keeping** if any of these holds:
1. it fails the win rule (an *inconclusive* or *incomplete* verdict is not a fail: it needs more runs, scenarios or grades);
2. *without* scores 90 or more on every scenario: the model decides well unaided and any gain is within grader noise;
3. the win disappears when dimension 5 is excluded: the gain comes from citing supplied facts, which the register gives
   without the skill. The report names the rule that changes and the mean dimension 5 advantage; where dimension 5 gave
   *with* no advantage (the change comes only from the smaller points available, for example a rule 2 regression of 10 that
   becomes 12.5), it claims no citation-driven gain and the owner judges the case;
4. its load tokens push a typical task or an S3 step over budget: this is reported to the owner, who decides; it is never a reason to trim content or to withhold the skill by itself (OD14).

Then the skill is not released. Its `scenario_test` stage becomes `deferred` in `tracker.yml` with the evidence, and the
owner chooses: merge its decisions into another skill; demote its content to a reference another skill loads; or mark its
decisions in the decision catalogue as made by the model unaided. Every decision keeps one owner or that mark;
`matrix.yml` and the disposition table are updated. The second failed round also triggers the roadmap's re-plan rule.

## 8. Reporting per milestone

`tests/results/<milestone>/summary.md` is tracked; transcripts and raw grades stay in `docs/evidence-local/`. Contents:
- per skill: scenarios, tier, *with* and *without* means, difference, M, mean per dimension, disqualifier hits, trigger
  results, load tokens (median and maximum per scenario), total-token difference, verdict (ship, revise, not worth keeping;
  an *inconclusive* or *incomplete* win verdict is reported as such, with its reasons);
- typical tasks: load tokens against budget;
- S3: load tokens per step and in total, handoff tokens;
- build cost per tier against budget, grading cost (Sonnet grading and the Opus sample), the Sonnet and Opus calibration figures, grader variance, M in force, open items.

`tracker.yml` links each `scenario_test` stage to its row.
