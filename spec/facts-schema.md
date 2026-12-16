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
| `excerpt` | Verbatim text from the source, 5 to 25 words. The re-check uses it as a presence test: it must stand on the page as whole words and whole numbers, so a letter never runs on from a letter nor a digit from a digit at either end, and a number does not continue across a decimal or thousands separator or a dash ("100 requests" is not found inside "1100 requests" or "50-100 requests"; a footnote digit glued to the next word is no obstacle). |
| `status` | `verified` (excerpt found at the URL on the accessed date and the support check says it supports the claim and value), `assumption` (needs `note`), `unverified` (not checked, excerpt not found, or the support check was `unclear`) or `rejected` (the support check said `does-not-support`). |
| `volatility` | Re-check class, below. |
| `recheck_by` | Accessed plus the class period, or earlier; never before accessed. A merge keeps an earlier date the batch gives. |
| `note` | Reviewer note; for assumptions, what is assumed and why. |
| `reviewed` | The support check the status rests on: `{key, reviewer, date}`, the review key of the record as the checker saw it. Written by `merge-facts` and `confirm-facts` on a `verified` or `rejected` record from a keyed verdict; never written by hand. |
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
  `see_fact` points to another fact when this record's excerpt does not support the facet. A facet with a value other than
  `unknown` rests on this record's own excerpt or on a chain of `verified` `see_fact` records; a value resting on inference
  outside such a chain is `unknown`.

  Region proof (owner decision OD41 item 7, which replaces the OD40 wording and keeps "in the country"): residency is
  about countries, not regions. A region counts as in a country only when a `verified` register record confirms it or the
  owner has confirmed it. Owner-confirmed facts, dated 2026-12-15: UAE North and UAE Central are in the UAE; the Power Platform
  datacenter region named "United Arab Emirates (UAE)" is in the UAE; Saudi Arabia East is in Saudi Arabia; Qatar Central
  is in Qatar. Any other region named "UAE <something>" counts as in the UAE only once the owner confirms it. Any other
  region whose country is not confirmed (including any other Saudi region) is never assumed to be in a country: the facet
  is `unknown`, its note is the open question, and the question goes to the owner in plain English at the next report. The register has no owner-confirmed source type, so
  the owner's confirmation is recorded here with its date rather than as a register record. Where the page says data is
  stored, processed or logged in the region the customer selects or creates the resource in, a facet may take its value
  from that statement only when the statement covers that facet (a statement about where data is stored gives `stored`,
  not `processed` or `logged` unless it names them), the `configuration` pins a named region, and that region is confirmed
  in the country as above. Whether the service is offered in that region is a separate fact: record it where it matters;
  where it is not shown, the chain and the facet stand, and the open availability is an open question.
  Power Platform and Dynamics 365 regions sit inside macro regions (for example macro region 5, Europe, UK, Middle East,
  Africa), and a macro region is not in any one country: owner note, 2026-12-16. A facet takes an in-country value from a
  Power Platform region only where the configuration pins that region (Advanced Data Residency on all Microsoft 365 seats
  and the datacenter region selected); without a pinned region the platform can place data anywhere in the macro region
  and the facet is `unknown` (with a likelihood), whatever the owner has confirmed about the region's country.
- `likelihood` (optional, only on a facet whose value is `unknown`): the assistant's judgement of how the open question is likely to
  resolve, `{outcome: in-country | leaves-the-country | mixed, level: high | medium | low | none, basis: <one sentence>, judgement: true}`.
  It is never a page statement, never changes the `value`, and never counts as a verified cell in the baseline. `basis` is required and,
  above `none`, names the page (by title or host) or register record it rests on; `level: none` (basis such as "no evidence either way") carries no
  `outcome`. Skills render it as "unconfirmed, likelihood only" and never as an answer. Lint rule L18 checks the shape, that only
  `unknown` facets carry one, and the basis. The baseline reports likelihoods in their own section, apart from the verified cells.
- `model_deployment_type` (`global`, `data-zone`, `regional`): for model facts, the deployment type the record describes. One
  record per model, region and deployment type.
- `cross_border_exceptions`: each with the facet, what crosses the border, the destination and the `controlling_setting`
  (or `none`). It must not be empty when any facet is `in-country-with-exceptions`. A facet value here is the configured
  value the source states; the verdict a skill assesses from it (an exception with no controlling setting and no stated
  destination makes the assessed facet `unknown`, and an accepted storage exception counts the stored requirement as met)
  lives in the decision record under `common/library-common.md` section 2 item 5, and a client's acceptance never changes
  the register value.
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

A skill source file writes `{{F:F-AZ-001}}` where the value belongs and lists the ID in its sidecar's `fact_ids`. Every
marker resolves to a record and every listed ID is used. The render build replaces the marker with

`<value> [F-AZ-001, checked 2026-12-08]`

adding `unverified`, `assumption`, `rejected` or `re-check due` inside the brackets when they apply (a rejected fact never
renders like a verified one, in any build), so the agent sees value, age and standing in one
file. For a residency fact only `value` is rendered; facets come from the record or the service card.

What a fact may do depends on its status (owner decision OD39 item 3):
- A `verified` fact may decide a rule: a disqualify rule may remove an option on it, a select rule may choose on it.
- An `unverified` fact may only make a value unknown or raise an open question. A rule that cites one never removes or
  chooses an option on that fact, even together with other conditions; the input it feeds is recorded as `unknown`, or the
  question goes to the open questions. The linter cannot judge a rule by its meaning, so the fact check (T4) accounts for every
  citation of an unverified fact, in bodies, references and shared cards.
- A `rejected` fact is never cited by a released skill. Lint rule L04 warns daily and fails the release build on a citation.

## Support check

The support check is made by a reviewer who did not research the batch. `support-sheet` prints one line per record whose
excerpt was found: the ID, then `subject`, `claim`, `value`, `renders as` (the text the marker becomes once the fact is
verified), `excerpt`, for a residency record `residency` (configuration, regions, every facet that has a value with its
`see_fact`, deployment type, controlling setting and cross-border exceptions), `key` and `context` (the page text around each
place the excerpt stands, 200 characters either side by default). A list-price record also shows `price` (amount, currency,
unit, region and date). `support-sheet --facts ID ...` prints the same lines for register facts, for `confirm-facts`, with the
text as it will read once verified today.

A support file maps each line ID to `{verdict, reviewer, reviewed}`: the verdict is `supports` (the excerpt in its context
states what the claim and the rendered value say, no more), `does-not-support` or `unclear`; `reviewed` is the line's `key`.
The key is `v1:` and the first 32 hex digits of a SHA-256 digest of the reviewed content: kind, subject, claim, value, excerpt,
source (URL, type and publisher), the price block and the residency block, top-level text with spaces collapsed. Status, dates
and the note are outcomes of the check and are not covered. A verdict therefore belongs to the text the checker saw, not to
the batch ID, and the version prefix changes whenever what the key covers changes. `merge-facts` and `confirm-facts` refuse an
entry whose key no longer matches its record (a claim, value, price, facet or excerpt changed after review: print the sheet
again and have the record re-checked), and `merge-facts` refuses an entry that names no batch record, saying which record has
the same content if one does. An entry without a key (a support file from before review keys) is still read, but it never
verifies: `supports` in it gives `unverified`, with a note.

A `does-not-support` verdict gives `rejected`, whatever the batch status (an assumption included), with the reviewer in the
note; a batch record may say `status: rejected` only with such a verdict. Otherwise a keyed `supports` with the excerpt found
today gives `verified`, and `unclear` or no verdict gives `unverified`. A keyed verdict that gives `verified` or `rejected` is
kept in the record as `reviewed`, and L18 fails a record edited after its check. `confirm-facts` re-checks `unverified` and
`verified` facts the same way: `supports` verifies again, `does-not-support` rejects, `unclear` demotes a verified fact to
`unverified`. It never changes a `rejected` fact or an assumption; a corrected record goes through a new batch, which may
repeat the subject and claim of a rejected one. A shortened `recheck_by` that has not passed survives a confirmation. A note
saying "the support check says does-not-support" on an `unverified` record is a rejection from before the `rejected` status:
it is never removed, and `historical-rejections` lists such records for migration.

## Linter checks beyond the schema

Rule L18 (`spec/lint-rules.md`) runs all of these, each an error unless stated:
- Every register file is a list of records; each record validates against the schema.
- The ID area matches the file; no ID is defined twice.
- `accessed`, `recheck_by`, `price.as_of` and `reviewed.date` are real calendar dates; the excerpt has at least 5 words.
- `recheck_by` is not before `accessed` and not later than accessed plus the class period.
- A stored `reviewed` key matches the record's content (the record was not edited after its support check). A register
  file's `verified` records without one (verified before review keys) give one warning with their count.
- Every `see_fact` target is in the register and is not the record itself; a register record's target is not a teaching
  example; no record but a rejected one rests on a `rejected` target; a `verified` record's target is `verified`.
- Every register record a likelihood `basis` names exists.
- Every alias-map `fact_id` target is in the register.
- An illustrative record sits only under `facts/examples/`.
- A register subject is not a `previous` name of a `renamed` or `folded-into` alias entry: an error for a verified entry with
  a `fact_id`, a warning otherwise (a `replaced-by` predecessor still exists, so facts about it keep its name). The record
  the entry's `fact_id` names is exempt: the fact that proves a rename names the old product.
- A list-price `value` states the price's amount next to its currency code (compared as a number), the unit up to its first
  comma, the region before any bracket, and the `as_of` date.

The render build refuses a register that fails the first two (the structural checks), so a record that fails validation never
reaches the manifest's host list. `merge-facts` refuses a merge that brings a new L18 error, and `confirm-facts` a
confirmation that does; a rejection is recorded even when a record resting on the rejected fact then fails L18, which reports
that record for re-research.
