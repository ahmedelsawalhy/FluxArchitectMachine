# Level-2 skill spec template

Status: M0 draft. M1.4 fills one spec per skill after the taxonomy lock (M1.3); the spec is the entry to the skill's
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
- **Scenario task seeds** are one line each, two or three per skill, in the scenario format of `spec/test-method.md`. At least
  one seed must need a per-country residency verdict for skills in `residency_check_required`, and one must test a
  benefit-against-cost trade-off. Real tasks are anonymised before they are written here.
- **References and cards** name each file the body will load, with its load tier. A body loads at most three.
- **Build cost** is the token estimate for the skill from `spec/budget.md`, labelled as an assumption. The vocabulary
  `effort_scale` sizes solution options, not skill builds.
- **Owner model tier** follows ROADMAP 4.1: Sonnet drafts; Opus drafts the decision rules of P1, P5, A5, F7 and S3.

A spec is ready for approval when every field is filled or holds an open question with an owner.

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

## Scenario task seeds
1. <one line; what a good answer must decide and state>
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
