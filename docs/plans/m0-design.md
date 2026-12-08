# M0 Design: work plan (v2, after the plan-gate review)

Status: T0 to T7 drafted; gate D round 1 fixes applied; round 2 review pending.

Spec: `ROADMAP.md` v3 (sections 1 to 4, M0). Branch `claude/m0-design`. Gates: **D** and **P** by a fresh Opus (P done: approve with
changes, applied here), the milestone-end **coherence review**, then the owner approves the merge. Tooling (linters, render build,
scaffold) is M0b.

Global constraints:
- **Public repository.** No client or engagement names, local paths or internal KB tool details in tracked files. Concrete KB detail
  lives in `docs/evidence-local/` (gitignored). `scripts/scrub-check.sh` (terms in the untracked `docs/evidence-local/scrub-terms.txt`)
  runs before every commit; Haiku runs it and the name checks.
- A skill body is at most about 1,200 words, a reference about 1,500, a service card 150 to 250 words, a catalogue line at most 40 words (about 60 tokens),
  and the shared common file about 900 words, loaded once per task.
  `spec/skill-format.md` itself is at most about 1,500 words (every drafting agent loads it).
- Every design skill has a residency check and the one shared appraisal table (benefit, build effort, time to deliver, run cost, licence cost, risk, residency fit).
- Volatile facts live only in the facts register (`{{F:id}}` markers). Unknown is an open question, never an assumption.
- Residency is judged **per country** (UAE and KSA separately: a KSA workload in a UAE region leaves the country) and covers stored,
  processed and logged data, backup and disaster-recovery location, and support or operator access.
- All names (skill IDs, slugs, residency values, effort scale, stage names, source types, fact ID format) come from `spec/vocabulary.yml`.
- M0 token budget: set in `spec/budget.md`; stop and re-plan at 25% over.

## Review Focus
1. A decision with two owning skills, or none (T3 check).
2. A requirement R1 to R16 or named product mapped to nothing (T6 check).
3. The appraisal template cannot express unknown residency, a price missing from the register, or a per-country verdict (T1 check).
4. The test method cannot tell a skill that helps from one the model does not need (T4 baseline rule).
5. The bridge design assumes agents can read a folder the write guard or integrity check blocks (T5 maps each risk to the M0b.3 spike).
6. Vocabulary drift between artefacts (T0 files; T7 cross-check).
7. Leakage of client or local-path details into this public repository (scrub before every commit).
8. Whether M0b and M1 can start from the outputs (T3 level-2 template, T4 scenarios, T1 file layout).

## Files and owners
| File | Responsibility | Model |
|---|---|---|
| `spec/vocabulary.yml`, `spec/skill-frontmatter.schema.json`, `spec/skill-meta.schema.json` | Shared names and the two schemas: frontmatter (name and description) and sidecar (T0) | Opus |
| `spec/skill-format.md`, `spec/skeleton/SKILL.md`, `spec/skeleton/skill.meta.yml` | Skill format, source and rendered layout, rendered-file marker, skeleton with its sidecar (T1) | Opus |
| `common/library-common.md` | Shared procedures loaded once per task: rule order, residency check, appraisal fill rules, decision record, capability switch (T1) | Opus |
| `spec/lint-rules.md` | Rules the M0b.2 linters implement (T7) | Opus |
| `spec/appraisal-template.md` | Frozen F5 appraisal and recommendation record (T1) | Opus |
| `facts/fact.schema.json`, `spec/facts-schema.md`, `facts/aliases.yml`, `facts/examples/*.yml` | Facts register, residency record design by Opus, rest by Sonnet (T2) | Opus + Sonnet |
| `spec/decision-catalogue.md`, `spec/s3-flow.md`, `spec/level2-spec-template.md` | Decision map, S3 flow, template M1.4 uses (T3) | Opus |
| `spec/test-method.md`, `tests/scenarios/` (`typical-tasks.md`, `m0b4-trial.md`), `tests/results/<milestone>/summary.md` | Test method, the scenario sets, and the per-milestone results summary the method defines (T4) | Opus |
| `spec/kb-bridge.md` (generic, tracked); concrete version in `docs/evidence-local/` | Bridge design (T5) | Sonnet |
| `tracker.yml`, `matrix.yml`, `spec/disposition.md` (generic, tracked), `spec/budget.md`; concrete dispositions in `docs/evidence-local/` | Tracking, matrix, 34 pack dispositions, budget (T6) | Sonnet |

## Tasks
### T0 Vocabulary and frontmatter schema
- [ ] `spec/vocabulary.yml`: the 29 skill IDs with slugs, the two context packs and sector overlays, residency values (per country: stored, processed, logged, backup-or-DR, support-access; each in-country, in-country-with-exceptions, leaves-the-country, unknown), effort scale (XS to XL with meaning), pipeline stage names, source types, fact ID format, gate names, status values.
- [ ] `spec/skill-frontmatter.schema.json`: the native frontmatter fields, `name` and `description` only. `spec/skill-meta.schema.json`: the sidecar `skill.meta.yml`, which holds the other roadmap 2.2 fields and the load tier.
- Check: the files parse; every ID in the roadmap section 3 appears in the vocabulary.

### T1 Skill format and F5 template
- [ ] `spec/skill-format.md` (at most about 1,500 words): description plus sidecar, the common file, body order, size budgets, reference and card rules, how a skill names the references it loads, source versus rendered layout and the rendered-file marker. `common/library-common.md` (about 900 words): the procedures every skill shares.
- [ ] `spec/appraisal-template.md`: seven-column options table, effort scale reference, price-cell rule (value, currency, region, date, fact ID), per-country residency fit, recommendation record (feeds an ADR), the rule for unknown values.
- [ ] `spec/skeleton/SKILL.md` and `spec/skeleton/skill.meta.yml`: a real small decision whose `{{F:...}}` markers resolve to T2 example records; word count measured.
- Check: each rule in the format document can be found in the skeleton; the skeleton validates against the two T0 schemas.

### T2 Facts register
- [ ] `facts/fact.schema.json`: all fields of roadmap 2.3, the residency record per country (stored, processed, logged, backup-or-DR, support access, model deployment type, cross-border exceptions, the controlling setting), source types.
- [ ] `spec/facts-schema.md`: field meanings, volatility classes and periods, expiry behaviour, list-price rule, alias-map rule.
- [ ] `facts/aliases.yml` seeded from `docs/research/` (marked unverified); `facts/examples/`: one product-status fact, one residency fact, plus three invalid records.
- Check: the valid examples validate; the invalid ones fail (excerpt over 25 words, residency fact without a residency record, unknown source type).

### T3 Decision catalogue, S3 flow, level-2 template
- [ ] `spec/decision-catalogue.md`: every decision, its single owning skill, inputs, and skills it feeds, for all 29 skills (provisional until M1.3).
- [ ] `spec/s3-flow.md`: ordered steps in 16 step rows (1a to 1d, 2 to 13: constraints, platform, identity, data, integration, AI, hosting, security, operations, ALM, cost-benefit roll-up, ADRs and readiness), the decision record (appraisal template 5.1) passed between steps; the load-token budget per step is defined in T4.
- [ ] `spec/level2-spec-template.md`: what M1.4 fills for each skill (decisions owned, inputs, outputs, sources to check, scenario tasks, residency relevance).
- Check: each decision has exactly one owner; each skill owns at least one decision; each S3 step names its owning skill.

### T4 Test method and scenario sets
- [ ] `spec/test-method.md`: scenario format; sources (anonymised real tasks, raw tasks stay local, anonymisation check; synthetic tasks); three runs per condition with and without the skill on the consuming tier; grader and rubric (recommendation, trade-offs, per-country residency verdict, no invented facts); win margin and how it is chosen; trigger test; token measurement; **load tokens** (per step and in total for S3) distinct from **build cost**; the result that shows a skill is not worth keeping.
- [ ] `tests/scenarios/typical-tasks.md`: the set that defines a "typical task" for the 8k measure. `tests/scenarios/m0b4-trial.md`: scenarios for the two existing packs trialled in M0b.4 (names generic).

### T5 KB bridge design (generic and tracked; concrete version local)
- [ ] `spec/kb-bridge.md`: snapshot flow, role-to-skill map, citation-host allow-list from the register, KB change list (each with the reason, a named test and a rollback), folder location, and the open spike questions, each mapped to a task in M0b.3. Concrete code references only in `docs/evidence-local/kb-bridge-concrete.md`.
- Check: every KB change has a test and a rollback; every spike question maps to an M0b.3 task.

### T6 Tracking, matrix, dispositions, budget
- [ ] `tracker.yml`: stage IDs `<milestone>.<skill>.<stage>`, status values, evidence link, open findings, owner decisions; every skill by stage and every milestone with gate status.
- [ ] `matrix.yml`: R1 to R16 and every named product to the skill, reference, card or stated non-goal.
- [ ] `spec/disposition.md` (generic, tracked) and the concrete per-pack table (local): each of the 34 packs once, from audit groups A to D: keep, trim, merge into a library skill, or retire, with the closing milestone.
- [ ] `spec/budget.md`: load tokens and build cost by tier and milestone from roadmap 4.2, plus M0's own budget.
- Check: each skill appears in the tracker; each requirement has a matrix row; each of the 34 packs appears exactly once.

### T7 Integrate, review, close
- [ ] Cross-check names against `spec/vocabulary.yml`; run `scripts/scrub-check.sh`; measure word counts.
- [ ] Gate D review by a fresh Opus of all documents; fix findings (two rounds at most).
- [ ] Milestone-end coherence review by a fresh Opus (catalogue, decision catalogue, vocabulary, diffs and sampled documents).
- [ ] Record M0 tokens against budget in `tracker.yml`; commit; report; owner approves the merge.
