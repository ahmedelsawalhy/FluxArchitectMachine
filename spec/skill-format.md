# Skill format

Every drafting agent loads this file. It defines how a skill is written (ROADMAP 2.1 to 2.3). Names come from
`spec/vocabulary.yml`. The worked example is `spec/skeleton/SKILL.md` with its sidecar `spec/skeleton/skill.meta.yml`.

## 1. Frontmatter and sidecar

A skill is two files: `SKILL.md` and its sidecar `skill.meta.yml` in the same folder.

- **Frontmatter** (`SKILL.md`) holds only the native fields and validates against `spec/skill-frontmatter.schema.json`:
  `name` (the slug, one `skills[]` entry of the vocabulary) and `description` (the catalogue line: one sentence, at most 40
  words, saying when to load the skill). Native skills trigger on these two fields.
- **Sidecar** (`skill.meta.yml`) holds every other field (`id`, `title`, `decisions_owned`, inputs, outputs, assumptions,
  `fact_ids`, owner, review date, load tier, references, `rule_triggers`) and validates against
  `spec/skill-meta.schema.json`. `decisions_owned` lists catalogue IDs this skill alone owns. `owner` is a role, never a
  person or client.

Released frontmatter carries only `name` and `description`: valid in the plugin format and accepted everywhere (`docs/research/plugin-format.md`).

## 2. The common file

`common/library-common.md` loads once per task, before the first skill body (in S3, once per step sub-agent). It holds the
rule order, the residency check, the rule for unknown values, the appraisal fill rules, the decision record, the capability
switch, the common checks and escalations, and who may accept a risk or waive a criterion (section 8 of that file). A skill never repeats these; it points to the common file's section. The
common file owns no decisions, carries no facts and is not one of the three references a stage may load.

## 3. Body order

Sections appear in this order, with these headings. None may be dropped; a section with nothing skill-specific points to the
common file in one line.

1. **Inputs**: a table of input, what it is used for (by decision and rule), and what to do when it is missing: *ask*,
   *assume and label* (written into the record), or *stop*. Residency classification, the country of each workload and the
   facets in scope are never assumed.
2. **Decisions**: one subsection per owned decision, headed by its ID and text (section 5), at most about three in the body
   (see "Decisions per body").
3. **Residency check**: mandatory in every skill listed in `residency_check_required`; the other F skills point to F7. The
   skill lists each option's residency fact and the settings that control exceptions, or the open question.
4. **Appraisal**: the skill's benefit drivers and usual critical-path items.
5. **Output**: the decision records and the artefact template the skill produces.
6. **Done check**: the common checklist plus the skill's own items. **Escalate when**: the common list plus the skill's own.
7. **Capability switch**: the common switch plus any fact the skill must always re-verify.

## 4. Facts in a skill

A skill never states a status, limit, price, date or residency behaviour in its own words. It writes a marker,
`{{F:F-AZ-001}}`, and lists the ID in the sidecar's `fact_ids`. Every marker resolves to a register record; every listed ID is
used. Capabilities that do not change (a queue holds messages until read) may be stated plainly. Product names are current
names from `facts/aliases.yml`; old names are rejected. Rules for facts are in `spec/facts-schema.md`.

## 5. Decisions: the decision-aid rules

Each decision subsection has these parts, in this order.

1. **Scope line**: when the decision runs (for example once per interface of a given style).
2. **Disqualify (apply all, in order)**: rules `D1`, `D2` ... Each names the input it tests and the options it removes, for
   one country or all. Every rule runs; several may fire. In a skill that carries a residency check, `D1` is the residency
   disqualifier: an option with `meets_requirement: no` for a country, judged only on that country's facets in scope
   (D-F7-01), is out for that country.
3. **Select (first match wins)**: rules `S1`, `S2` ... Each names the input it tests and the one option it chooses. The first
   rule whose condition holds and whose option is still standing decides. A rule that chooses nothing is not a select rule.
4. **Default**: the option taken when no select rule chooses, with the reason.
5. **Options**: a table of option, fit criteria and the disqualify rules that can remove it. At least two options; "keep the
   current design" is an option when it is realistic.

**Decisions with parts.** A decision that answers more than one question, each with its own options, may be written as
parts A, B and so on under one decision ID, only when the options and rules belong strictly to that one decision;
otherwise split it. Each part has a heading `Part A: <title>` deeper than the decision heading, one level below it, and its
own scope line, disqualify rules, select rules, default and options. A scope line under the decision heading may say that
the parts are independent; no rule line sits outside a part. Rule IDs are scoped to the part and numbered from 1 in each;
cite them as `D-S4-01 B.S2`. Every part has its own default. The decision record is one record: `chosen` and `rule_fired`
hold one entry per part, keyed by the part letter (common file, section 4). A decision without parts is written as before.

The decision ends with a decision record (common file, section 4). `rule_fired` is the select rule or `default`; each rejected
option names the disqualify rule that removed it.

**Every rule must be reachable.** For each disqualify rule there is an input that fires it. For each select rule there is an
input where no earlier select rule chooses and this one does. Order the select rules so that a broader condition never
precedes a narrower one it contains. The sidecar's `rule_triggers` lists
them: for each rule of each owned decision, including `default`, an entry `{decision, rule, trigger_input}`, plus `part`
for a decision with parts (each part has its own entries, and the same rule ID in two parts needs one entry each), where
`trigger_input` is one sentence naming an input that fires it. Lint rule L15 requires it.

Rules test the requirement ("messages must be processed in order"), not the product ("use sessions"). A volatile fact in a
rule is a marker, in the rule or in the card it names.

**Decisions per body.** A body holds at most about three decision subsections. Each further owned decision goes in a
per-decision reference, `references/<slug>/<decision-id>.md` at the library root, holding its scope line, rules, default
and options (at most about 450 words); the body lists it in one line under Decisions. It is loaded only when that decision is
taken and is not one of the three references. If that still leaves the body over budget, M1.3 splits the skill. S3 loads
by decision section: a step sub-agent reads the common file once and, for each decision in its row, only that decision's
subsection or per-decision reference (`spec/s3-flow.md`). Lint rule L17 checks this.

## 6. Size budgets

The word limits of the common file and of this file are advisory (OD22): lint L01 and the self-check warn above them and do
not fail, the size is measured and reported, and nothing is shortened to fit. The other limits below are guides too
(OD14): an over-size skill is reported to the owner with the reason and is never trimmed to fit. The skill body, reference
and per-decision reference limits are advisory as well (OD23 item (f)): L01 warns above them at any size, with the measured
count and the guide, and never fails. All size limits in the table are advisory, except the service card range, where L01's
10% rule still applies as `spec/lint-rules.md` states, and the 40-word catalogue line, which lint L02 enforces; neither was
named by OD22 or OD23. The limit of two other skills per stage stays an error. The one size error left, the service card range, can be waived: a skill's sidecar may carry `size_waiver {rule: L01, files, reason, owner_decision}`, set only by an owner decision recorded in `tracker.yml`; lint then turns that card's error into a warning that carries the reason and lists the waivers used in its summary line. A skill's `references` list above three warns and has no schema maximum.

A word is a whitespace-separated token; frontmatter and HTML comments are excluded, and table syntax counts. The body budget is measured on the rendered body, so a drafter aims at
about 1,100 source words to leave room for the markers' expansion.

| Item | Budget | Measured on |
|---|---|---|
| Catalogue line (`description`) | about 60 tokens, at most 40 words | frontmatter |
| Skill body | at most about 1,200 words | rendered body, frontmatter excluded |
| Common file | at most about 900 words, loaded once per task | rendered file |
| Reference | at most about 1,500 words | rendered file |
| Service card | 150 to 250 words | rendered file |
| Per-decision reference | at most about 450 words | rendered file |
| One stage's load | the skill, at most two other skills, and three references (advisory, OD15) | per step |

Over budget: move tables and question banks into references; never cut the rules or the residency fact list.

## 7. References and cards

A reference is a comparison table, question bank or checklist that a step needs only sometimes. A card is an Azure service
card of fixed shape: use for, avoid when, Power Platform connection path, residency summary (per country, citing the residency
fact), fact IDs. Cards and references own no decisions and carry no rules that contradict a skill; a card states no volatile
fact without a marker.

**Naming.** The sidecar's `references` lists every file the body may load (at most three), written exactly as the body names
it. `azure-services/<service>.md` is a shared card in `references/azure-services/` at the library root; `<name>.md` is in the
skill's own `references/` folder. The body names the file at the step that needs it, with the condition. Another skill is
named by ID and slug (`F7 residency-sovereignty`) and passes back a decision record, never its body.

## 8. Source and rendered layout

```
common/library-common.md                       source common file
skills/<slug>/SKILL.md                         source: name and description, markers in the body
skills/<slug>/skill.meta.yml                   source sidecar: no rendered key
skills/<slug>/references/<name>.md             source references
references/azure-services/<service>.md         source service cards
facts/<area>.yml                               facts register
dist/common/library-common.md                  rendered common file
dist/skills/<slug>/SKILL.md                    rendered: markers replaced; name and description only
dist/skills/<slug>/references/<name>.md        rendered references
references/<slug>/<decision-id>.md             source per-decision references
dist/references/...                            rendered cards and per-decision references
render-meta/skills/<slug>/skill.meta.yml       rendered sidecar: source sidecar plus rendered key; not shipped
```

Only source files are edited. The render build replaces each marker with the fact's value, ID and checked date
(`spec/facts-schema.md`), copies the frontmatter unchanged, and writes the rendered sidecar with

```yaml
rendered:
  from_commit: <commit of the source>
  rendered_at: <ISO 8601 date-time with offset>
```

A source sidecar must not carry `rendered`. The linter rejects any change to a file under `dist/` that does not match a fresh
render of its source. Released packages and the KB snapshot contain only `dist/`, with paths unchanged below
it (so the common file is `common/library-common.md` from the snapshot root), and no sidecar ships. `spec/skeleton/` is a
specimen and is excluded from the link check.

## 9. Writing rules

- Plain British English, imperative mood, no filler. Decide, do not describe.
- State assumptions as assumptions and unknowns as open questions. Never guess.
- No client or engagement names, local paths or internal tool details: the repository is public.
