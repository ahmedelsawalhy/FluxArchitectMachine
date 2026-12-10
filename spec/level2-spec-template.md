# Level-2 skill spec template

Status: M1 (seeds revised at the taxonomy lock). M1.4 fills one spec per skill after the taxonomy lock (M1.3); the spec is the entry to the skill's
pipeline (stage `M<n>.<skill>.spec`). Names come from `spec/vocabulary.yml`; decision IDs from `spec/decision-catalogue.md`.

## How to fill it

- **Decisions owned** are copied from the catalogue. A new or moved decision is changed in the catalogue first, with the
  catalogue's one-owner check re-run. For each, list the disqualify rules and select rules known now (`spec/skill-format.md`
  section 5); the draft stage completes them and shows that every rule can fire. Give one triggering input per rule; it becomes `rule_triggers` in the sidecar.
- **Sidecar fields.** The spec feeds the skill's `skill.meta.yml` (`spec/skill-meta.schema.json`): decisions owned, inputs,
  outputs, sources and references go there. The skill's frontmatter carries only `name` and `description`; draft the
  description here (one sentence, at most 40 words).
- **Placement.** At most about three decisions sit in the body. Mark where each decision goes: `body`, or `per-decision`
  (`references/<slug>/<decision-id>.md`). If more than about three need the body, or the body would still exceed 1,200
  words, flag the skill for a split at M1.3.
- **Inputs** say what happens when each is missing: ask, assume and label, or stop.
- **Microsoft sources** are the pages the research stage reads, each with its source type. `official-issuer` applies only to
  UAE or KSA regulator or government publications.
- **Facts to research** are claims the body will cite with `{{F:id}}`: statuses, limits, prices, dates, region availability.
  Give each a volatility class. Residency behaviour is always class `residency`. Do not assign fact IDs here; research does.
- **Residency relevance** is stated per country and per facet. Write `unknown` where M1.2 has no verified answer and list it
  as an open question. Name which facets D-F7-01 is expected to put in scope for the data the skill handles. F skills other than F7 write "points to F7".
- **Scenario seeds** are one line each, two to four per skill (owner decision OD22), in the form
  `<situation> | decision: <decision ID> | tier: <consuming model tier> | condition: <kind>`. They hold no expected answer: a later
  agent that is not the drafter writes the full scenarios (`spec/test-method.md` section 1). The condition names what makes the
  seed discriminate between a model with the skill and one without it: `facts-trap` (the facts extract holds a value that
  looks right and is not), `conflict` (two inputs or two sources disagree), `missing-fact` (a fact the answer needs is absent
  and invention is tempting), `residency-verdict` (the answer needs a separate verdict for the UAE and the KSA), `trade-off` (the
  right answer weighs a benefit against a cost) or `stop-and-ask` (the right answer is to stop, ask or escalate). Every skill has at
  least one `trade-off` seed; skills in `residency_check_required` also have at least one `residency-verdict` seed. Real tasks are anonymised
  before they are written here (`spec/test-method.md`).
- **References and cards** name each file the body will load, with its load tier. A body loads at most three.
- **Build cost** is the token estimate for the skill from `spec/budget.md`, labelled as an assumption. The vocabulary
  `effort_scale` sizes solution options, not skill builds.
- **Owner model tier** follows ROADMAP 4.1: Sonnet drafts; Opus drafts the decision rules of P1, P5, A5, F7 and S3.

A spec is ready for approval when every field is filled or holds an open question with an owner.

## Context-pack specs (C1, C2)

A context pack owns no decisions. Its spec has the header lines of the template and these sections, in this order: `Scope`
(the country, what the pack covers and what it leaves to other packs or skills), `Issuers and sources` (columns Issuer or
source, URL, Source type, Used for), `Items to cover` (columns Item, Country, Issuer, Volatility class, Residency record
needed (yes or no): one row for each rule, standard or scheme the pack will state), `Estimate and ownership` and `Open
questions`. Regulator and government rules are `official-issuer` sources; Microsoft pages are not used for them.

## What `cli specs` checks

`python -m tools.library.cli specs [--root PATH] [--complete] [paths ...]` reads `spec/skills/<ID>-<slug>.md` (exit 0 clean
or warnings, 1 errors, 2 could not run; `--complete` also requires a spec for every skill and pack):

| Rule | Check |
|---|---|
| SP01 | File name, first line, `slug`, `layer` and `milestone` (M2 to M6) agree with the vocabulary; `--complete`: no spec missing |
| SP02 | Description begins "Use when" and has at most 40 words |
| SP03 | Every section is present, in order, with the template's table columns; no empty cell or placeholder |
| SP04 | Every decision ID is in the catalogue and owned by this skill; every decision the catalogue gives this skill is listed once; placement is `body` or `per-decision`, at most three `body`; a pack lists none |
| SP05 | No decision appears in two specs |
| SP06 | Two to four seeds in the stated form, a decision this skill owns, a tier and a condition from the lists, one `trade-off`, and for `residency_check_required` skills one `residency-verdict`; wording that states an expected answer warns |
| SP07 | Volatility class is in the vocabulary; class `residency` exactly when a residency record is needed; fact IDs appear only in the Residency relevance table |
| SP08 | The table has one row each for `uae` and `ksa`; each facet cell is `unknown`, a register fact ID, `n/a` (not for skills that need a residency check) or, for F skills other than F7, `points to F7` |
| SP09 | Build cost and, for a skill, the drafting tier (Sonnet or Opus) are stated |
| SP10 | About 900 words as a guide; warns at any size above it and never fails (a spec is not cut to fit; owner decisions OD14 and OD16) |

## Template

```markdown
# Level-2 spec: <id> <title>

slug: <vocabulary slug>
layer: <vocabulary layer>
milestone: <M2 to M6>

description: <catalogue line, one sentence, at most 40 words>

## Decisions owned
| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |
|---|---|---|---|---|---|

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|

## Outputs
- Decision records (spec/appraisal-template.md section 5.1, used unchanged by S3) for each decision owned
- Artefact: <name and template>

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | | | | | | |
| ksa | | | | | | |

## Scenario seeds
1. <situation> | decision: <decision ID> | tier: <Haiku|Sonnet|Opus> | condition: <facts-trap|conflict|missing-fact|residency-verdict|trade-off|stop-and-ask>
2.
3.

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|

## Estimate and ownership
- Build cost: <tokens for the skill, from spec/budget.md> (assumption; measured in M2)
- Owner model tier for drafting: <Sonnet|Opus>, reason
- Retires or trims old packs: <generic names, see spec/disposition.md>

## Open questions
| Question | Owner | Blocks |
|---|---|---|
```
