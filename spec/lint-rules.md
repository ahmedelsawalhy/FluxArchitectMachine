# Lint rules

Status: M0 design; M0b.2 implements every rule. Names come from `spec/vocabulary.yml`.

**Modes.** *Daily* is any ordinary run; *release* is the build of a tagged release. `--today DATE` fixes the date L07 uses. Exit codes: 0 clean or warnings only, 1 an error, 2 the check could not run. A release run of a library with no skill fails with one `RELEASE` error, because every skill rule would have checked nothing. **Severity:** `error` fails in both;
`warn` never fails; `warn, error at release` warns daily and fails at release; `release-only` runs and fails only at release, and prints nothing in daily mode.

| ID | Rule | What it checks | Severity | Source |
|---|---|---|---|---|
| L01 | Structure and size | A skill source has the body sections in order (or a one-line reason where one does not apply). Sizes: body about 1,200 words, reference 1,500, per-decision reference 450, card 150 to 250, common file 900. Over a stated size by up to 10% warns; beyond that fails. A card is 150 to 250 words with the same 10% either way. Words are counted as in `spec/skill-format.md` section 6. | `error` (size inside 10%: `warn`) | `spec/skill-format.md` (body order, size budgets) |
| L02 | Description | `description` is present, one sentence (the abbreviations `e.g.`, `i.e.`, `vs.` and `cf.` do not end it), at most 40 words, and begins with `Use when` (the checkable proxy for "says when to load the skill"). `name` equals the folder slug and one skill entry of the vocabulary. Frontmatter holds only `name` and `description`. | `error` | `spec/skill-format.md` (frontmatter and sidecar) |
| L03 | Sidecar schema | `skill.meta.yml` validates against `spec/skill-meta.schema.json`. Each owned decision is in the catalogue with this skill as only owner. | `error` | `spec/skill-meta.schema.json`, `spec/decision-catalogue.md` |
| L04 | Fact markers resolve | Every marker resolves to a record in the register. Every ID in `fact_ids` is used, and every used ID is listed. Illustrative records are never cited by a released skill. | `error` (illustrative citation: `release-only`) | `spec/facts-schema.md` |
| L05 | Marker format | A marker is exactly `{{F:<id>}}` with an ID matching the vocabulary pattern, no spaces, no unclosed braces. | `error` | `spec/vocabulary.yml` (`fact_ids`), `spec/skill-format.md` (facts in a skill) |
| L06 | Alias map | A `previous` alias name is rejected in a skill, reference or card; a `replaced-by` name may appear beside the current name. Entries that are `unverified` or of relation `unknown` only warn. | `error` for verified entries; `warn` otherwise | `facts/aliases.yml`, `spec/facts-schema.md` |
| L07 | Expiry | A cited fact past `recheck_by`. The build also writes the earliest `recheck_by` of the cited facts into the release manifest. | `warn, error at release` | `spec/facts-schema.md` |
| L08 | Residency check present | A skill in `residency_check_required` has the residency section, covering UAE and KSA separately. Every service, feature or model named in a skill or card has a residency fact (names found as below). | `error` for the section and for a malformed inventory; `warn, error at release` for a missing fact | `spec/skill-format.md` (body order), `spec/vocabulary.yml`, `spec/inventory.schema.json` |
| L09 | Inputs come from earlier steps | In the S3 step order, every decision input that is another decision ID is produced in an earlier step, or earlier in the same step, or is an entry input from S2. | `error` | `spec/decision-catalogue.md`, `spec/s3-flow.md` |
| L10 | Rendered files | A file under `dist/` equals a fresh render of the current source, made with the recorded `rendered_at` as its clock (so the re-check-due notes agree); `rendered_at` itself is ignored. `from_commit` is provenance and must be an ancestor of HEAD. The rendered sidecar in `render-meta/` equals the source sidecar plus `rendered`, whose `from_commit` and `rendered_at` equal the manifest's. A source file carries no `rendered` key. | `error` | `spec/skill-format.md` (source and rendered layout) |
| L11 | Links | Relative links and reference paths in tracked markdown resolve. `spec/skeleton/` and `facts/examples/` are excluded. | `error` | `spec/skill-format.md` (source and rendered layout) |
| L12 | Reference limit | At most three references (a card counts as one) and at most two other skills named per skill. Every file the body names is listed in the sidecar, except the skill's own per-decision references (`references/<slug>/<decision-id>.md`), which L17 requires the body to name and which are not among the three. | `error` | `spec/vocabulary.yml` (`load_limits`), `spec/skill-format.md` (size budgets, references and cards) |
| L13 | Trigger test file | `tests/triggers/<skill id>.yml` exists with 10 positive and 10 negative prompts, at least six negatives marked `near_miss_of: <skill id>`. | `warn, error at release` | `spec/test-method.md` section 5 |
| L14 | Public hygiene | No tracked or staged file, or file name, contains a term from the untracked local term list, or an absolute local path. The rule runs `scripts/scrub-check.sh` (one source of patterns). Output gives file and line only. | `error` | `spec/skill-format.md` (writing rules), `scripts/scrub-check.sh` |
| L15 | Rules reachable | Every disqualify and select rule and the default has a `rule_triggers` entry in the sidecar, naming an input that fires it, or reaches it with no earlier select rule choosing. | `warn, error at release` | `spec/skill-format.md` section 5 |
| L16 | Dependencies run forward | Every `depends_on` ID in a skill's sidecar is an S3 entry record, or in an earlier row or earlier in the same row of the `spec/s3-flow.md` order. | `error` | `spec/s3-flow.md` (step order rule) |
| L17 | Decisions per body | A body has at most three decision subsections (four warns). Every owned decision appears exactly once: as a body subsection or as `references/<slug>/<decision-id>.md`, which the body lists in one line. Each section is complete (scope, rules, default, options), so S3 can load it alone. | `error` (four subsections: `warn`) | `spec/skill-format.md` section 5 (decisions per body) |
| L18 | Facts register is valid | Every record in `facts/<area>.yml` and in each valid teaching record under `facts/examples/` (`invalid-*` files are not read) validates against `facts/fact.schema.json`. The ID area matches the register file (`F-AZ-001` lives in `facts/az.yml`). No ID is defined twice, in the register or between the register and the examples. A register file is a YAML list of records. The count is the number of fact files examined. The render build refuses (could not run, exit 2) a register that fails these checks, so a record that fails validation never reaches the manifest's host list. | `error` | `spec/facts-schema.md` (files, linter checks beyond the schema) |

## How L08 finds names

The **subject list** is the union of: every fact subject of type product, service, feature or model; every `current` name in
the alias map; and the entries of `inventory/names.yml` (M1.1) with `residency_required: true`. Matching is case-insensitive
on whole phrases, longest first, except for inventory entries marked `case-sensitive-phrase`, in skill, reference and card
text, ignoring code fences and link targets. A name found needs a `residency` fact with that subject. A name in none of the
sources cannot be detected; batch reviews cover that gap.

**The inventory** is a YAML list that validates against `spec/inventory.schema.json`. A malformed inventory is an `error` in
both modes: unreadable YAML, not a list, a record that fails the schema (one finding per record, at its line), a name listed
twice ignoring case, a `fact_id` that is not in the register, or a status other than `unverified` whose fact is not
`verified`. A missing inventory is normal before M1.1. Entries with `residency_required: false` record a name and its status
for authors and for the spec checker; L08 does not look for them.
