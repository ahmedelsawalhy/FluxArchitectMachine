# Facts register: schema and rules

The register holds every status, limit, price, date and residency statement a skill relies on (ROADMAP 2.3). Skills cite
facts and never state such things in their own words. Schema: `facts/fact.schema.json`; names: `spec/vocabulary.yml`.

## Files

`facts/<area>.yml` holds a YAML list of fact records, with the area code in lower case (`facts/az.yml` for `F-AZ-...`). Each
item must validate against the schema. `facts/examples/` holds teaching records; files named `invalid-*` must fail validation.

## Fields

| Field | Meaning |
|---|---|
| `id` | `F-<area>-<number>`, three or more digits, never reused. |
| `kind` | `status`, `capability`, `limit`, `list-price`, `date`, `residency` or `regulation`. Drives the rules below. |
| `subject` | Current name of what the fact is about, and its type (product, service, feature, model, regulation, guidance). |
| `claim` | The statement the fact supports, in one sentence. |
| `value` | Text the render build puts in place of the marker; short enough for a sentence or table cell. |
| `source` | `type` (`microsoft`, `official-issuer`, `standard` or `vendor-documentation`), `url` (https) and `publisher`. A regulation fact needs `official-issuer` or `standard`. A residency fact for a Microsoft service never rests on `vendor-documentation`. A skill states such a fact as the vendor's statement. |
| `accessed` | Date the source was last read and the excerpt found on it. Rendered as the checked date. |
| `excerpt` | Verbatim text from the source, at most 25 words. The re-check uses it as a presence test. |
| `status` | `verified` (excerpt found at the URL on the accessed date and supports the claim), `assumption` (needs `note`) or `unverified`. |
| `volatility` | Re-check class, below. |
| `recheck_by` | Accessed plus the class period, or earlier. |
| `note` | Reviewer note; for assumptions, what is assumed and why. |
| `illustrative` | `true` only in `facts/examples/`; forces `unverified`; never cited by a released skill. |
| `price`, `residency` | Kind-specific blocks, below. |

## Volatility and expiry

| Class | Re-check period | Typical use |
|---|---|---|
| stable | 365 days | Capabilities, standards |
| semi-stable | 180 days | Product status, guidance structure |
| volatile | 90 days | Limits, list prices, preview features |
| residency | 60 days | Every residency fact |

ROADMAP 2.3 gives volatile as 60 to 90 days; the vocabulary fixes 90 (residency records: 60). A fact past `recheck_by` is **expired**. Day to day
the linter warns and the render adds `re-check due`. At release an expired fact fails the build. Residency facts are also
re-checked whenever a skill run relies on them (the capability switch). Re-checks group by URL: one fetch checks every
excerpt on that page.

## The residency record

Required when `kind` is `residency` (subject a service, feature or model) and forbidden otherwise, so each residency
statement lives in one place. That every service or feature a skill names has a residency fact is a linter rule.

The record has `configuration` (tier, region, features on or off: residency depends on it), a `uae` block, a `ksa` block and
`evidence`. Countries are judged separately: a KSA workload in a UAE region leaves the country.

Each country block holds:
- `regions_available`: in-country regions offering the subject. An empty list means the source confirms there are none;
  `unknown` means not established.
- Five facets, `stored`, `processed`, `logged`, `backup-or-dr` and `support-access`, each with a `value` of `in-country`,
  `in-country-with-exceptions`, `leaves-the-country` or `unknown`. `unknown` needs a `note` phrased as the open question.
  `see_fact` points to another fact when this record's excerpt does not support the facet.
- `likelihood` (optional, only on a facet whose value is `unknown`): the assistant's judgement of how the open question is likely to
  resolve, `{outcome: in-country | leaves-the-country | mixed, level: high | medium | low | none, basis: <one sentence>, judgement: true}`.
  It is never a page statement, never changes the `value`, and never counts as a verified cell in the baseline. `basis` is required and,
  above `none`, names the page (by title or host) or register record it rests on; `level: none` (basis such as "no evidence either way") carries no
  `outcome`. Skills render it as "unconfirmed, likelihood only" and never as an answer. Lint rule L18 checks the shape, that only
  `unknown` facets carry one, and the basis. The baseline reports likelihoods in their own section, apart from the verified cells.
- `model_deployment_type` (`global`, `data-zone`, `regional`): for model facts, the deployment type the record describes. One
  record per model, region and deployment type.
- `cross_border_exceptions`: each with the facet, what crosses the border, the destination and the `controlling_setting`
  (or `none`). It must not be empty when any facet is `in-country-with-exceptions`.
- `controlling_setting`: the main setting keeping data in the country, or `none`.

`evidence` gives a `confidence` (high: every facet has a first-party excerpt; medium: some inferred; low: mostly unknown or
inferred) and a note on what each facet rests on.

## List prices

A `list-price` fact needs `price` with `amount`, ISO 4217 `currency`, `unit`, `region` and `as_of` date, and is `volatile`.
Its `value` states the same amount, currency, unit, region and date, so the rendered price cell is complete
(`spec/appraisal-template.md`). Contract prices are never stored: they are an owner input.

## Alias map

`facts/aliases.yml` lists names that changed: `current`, `previous`, `relation` (`renamed`, `folded-into`, `replaced-by`, `unknown`),
`changed`, `status` and the `fact_id` that proves it. Skills, references and cards use the current name; the linter rejects any
`previous` name; an entry with relation `unknown` is documentation only and never enforced. An entry stays in the map at least 24 months after `changed`. Seed entries are `unverified` with
`fact_id: null` until M1.1 backs each with a first-party fact.

## Citing a fact in a skill

A skill source file writes `{{F:F-AZ-001}}` where the value belongs and lists the ID in its frontmatter `fact_ids`. Every
marker resolves to a record and every listed ID is used. The render build replaces the marker with

`<value> [F-AZ-001, checked 2026-12-08]`

adding `unverified`, `assumption` or `re-check due` inside the brackets when they apply, so the agent sees value, age and standing in one
file. For a residency fact only `value` is rendered; facets come from the record or the service card.

## Linter checks beyond the schema

ID area matches the file; IDs unique; `recheck_by` within the period; `see_fact` and `fact_id` targets exist; illustrative
records stay in `facts/examples/`; subject names are current; list-price `value` agrees with `price`. Rule L18
(`spec/lint-rules.md`) runs the schema validation, the area check and the unique-ID check, and the render build refuses a
register that fails them.
