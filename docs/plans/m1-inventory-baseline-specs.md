# M1 Inventory, residency baseline, taxonomy lock and specs: work plan (v2, after the plan-gate review)

Status: v2 applies gate P (changes requested: one blocker, ten major findings). Branch `claude/m1-plan` (renamed `claude/m1-specs` when work starts).
Entry: M0b closed (merged 2026-12-09, tag `tools-v0.1.0`). The main thread (Sonnet 5.5) is the only agent that commits; sub-agents hand back
files or text; a fresh Opus reviews each gate. The main thread records progress in `tracker.yml` after every task, so a lost context can resume.

Spec: `ROADMAP.md` v3 sections 3 and 4 (M1); `spec/level2-spec-template.md`, `spec/decision-catalogue.md`, `spec/facts-schema.md`,
`spec/vocabulary.yml`, `spec/budget.md` (section 2b), `spec/test-method.md`; tracker findings F-001, F-005, F-006, F-007, F-008, F-011, F-015, F-016.

Global constraints:
- **Public repository.** Only public Microsoft and official-issuer facts, with URL and date. No client or engagement names, local paths, KB
  internals or customer data in tracked files, messages or PR text (`scripts/scrub-check.sh`, hooks on). Scenario seeds are anonymised or synthetic.
- **True, not plausible.** A fact is `verified` only when (1) its excerpt (25 words at most) is found, after whitespace and quote normalisation, in the **raw text** of the
  page fetched by script on the access date, and (2) a separate reviewer confirms that the excerpt supports the claim. Anything else stays `unverified` and shows as `open`.
  Unknown stays `unknown`; an empty region list is recorded only where the source says there are none. A page that is dynamic, login-gated, a PDF without text, or truncated
  is `open` with the reason, never filled from memory. Announced, preview or restricted availability is recorded as that, never as available.
  Two Microsoft sources that disagree: both are recorded, the more recently updated page is marked current, and the item is `open` until a reviewer settles it.
- **Cheap to load.** A level-2 spec is at most about 900 words (an assumption taken from the template's size, re-measured at M2). Specs are working files, not loaded at run time.
- Names come from `spec/vocabulary.yml`; a decision has exactly one owning skill. Grading uses the Read-only agent type (T0, `spec/budget.md` 2b); the runner for scenario runs is decided at the M2 pilot.
- Raw page fetches run through the PowerShell tool (the Bash tool's sandbox blocks the network; checked 2026-12-09). Pages are cached in `docs/evidence-local/cache/` (gitignored).
- Token budget by tier (assumptions; stop and re-plan at 25% over): Sonnet 3,200k, Haiku 150k, Opus 950k (table below).

## Dependencies
T0 → T1 → T2 → T4 (B0 first, then B1 to B6). T3 runs alongside T1 to T4 and ends with the light gate D. T5 needs T3's template and runs before T6.
T6 needs gate D, T4 (residency cells) and T5. T7 follows T6. Nothing writes specs before gate D, nothing is `verified` before T1's verifier exists.

## Review Focus
1. A baseline fact the source does not say: raw-text excerpt check on every fact, support check on every fact, Opus reads every `in-country` facet claim (T4).
2. Page text that is shortened, truncated or summarised and then taken as verbatim or as "not listed" (T1, T4).
3. A decision owned by two skills, by none, or moved without the catalogue changing first (T3, T5, T6).
4. Scenario seeds that cannot separate a skill from an unaided model (F-016) or that the drafter wrote for itself (T3, T6).
5. The minimal runner changing answers or fetching pages despite the instruction (T0).
6. Residency facts complete for one country or facet only, or on an old product name; facts that expire before the M2 release (T4: re-check at M2 entry).
7. Scope creep after the lock; short inventory names matching ordinary words in lint (T2, T3).
8. A lost context in the middle of six parallel batches (progress recorded per task in the tracker).

## Tasks

### T0 Runner calibration (F-015): done 2026-12-09, result partial
Run on the file-reading agent type with only a Read tool (the fetch-only type cannot read files). (a) Re-grading the six trial answers: **passed**, every grade within one point of the trial's two passes, no disqualifier differed;
20.2k per answer alone, 11.2k each in a batch of five. (b) Six runs of TR-01 (three per condition): five answered, one summarised the task file instead (17%), so the type is **not accepted as the runner**;
the five answers were not graded, to save about 100k tokens. Agent types with a narrower purpose refuse the task. Cost about 197k Opus (plan: 160k). Details and the cost table: `spec/budget.md` section 2b.
Consequence: M1 itself runs no scenarios, so nothing in M1 waits on this. Grading uses the Read-only type from M2. The runner for scenario runs is decided at the M2 pilot, which grades the runner's answers
(a run that does not contain a decision record is repeated); the owner may remove the problem by providing an API key for a direct script.

### T1 Research tooling (tools-v0.2.0, part 1)
`cli fetch <url>`: raw GET (generic user agent, 30 s timeout), HTML to text, normalised, cached by URL and date; reports status, length, and whether the text looks truncated
or script-rendered (very short, `noscript` notices). `cli verify-excerpts <batch.yml>`: finds each excerpt in the cached raw text; a fact that fails is set to `unverified` with the
reason. `cli merge-facts <batch.yml>`: validates against the schema, assigns IDs per area (continuing the register's numbers), rewrites `see_fact` links inside the batch, appends to
`facts/<area>.yml`, refuses a duplicate subject-claim pair. Batches live in `docs/evidence-local/incoming/` (gitignored, never read by lint or render). Tests with fixtures
built at run time, a mocked network, one failing and one passing case per behaviour.

### T2 Names and status inventory (M1.1)
`inventory/names.yml`, a list of `{name, kind, skill, status, source, accessed, fact_id, match, residency_required}` for every product, service, feature or model in the catalogue
lines, `matrix.yml` and the planned service cards (the card list comes from the matrix and the catalogue; the count is reported, not assumed). `status` is `ga`, `preview`,
`retired`, `renamed` or `unverified`; names only. Every verified status and every alias in `facts/aliases.yml` has a status fact in the register (via T1). `match` is `phrase` or
`case-sensitive-phrase` (required for names under nine letters or that are ordinary words, such as "Pages" or "Storage"). Change L08 (with tests): inventory names feed the
canonical-name check only; the residency-fact requirement applies to entries with `residency_required: true`; add `spec/inventory.schema.json` and fail a malformed inventory.
Sonnet researches with the fetch tool; Haiku checks name presence at the URL.

### T3 Taxonomy lock (M1.3) and light gate D, alongside T1 to T4
The main thread drafts `docs/m1/taxonomy-lock.md` with a recommendation for each: owner of Arabic and right-to-left support and localisation; of SharePoint or Microsoft 365 versus
Dataverse for documents; of Microsoft 365 Copilot extensibility (declarative agents); of notification services (email, SMS, voice); the ROADMAP section 3 wording that conflicts with
the decision catalogue (region per country to F7, edge and WAF to A1, design review split between F4 and S3); F-001 (placement of D-P6-02 and D-P6-03); F-006 (two-country pack size);
F-008 (whether the 1,200-word budget counts source or rendered words); the S3 flow and its 106,540-token ceiling if any decision moves; where sector overlays are specified; and the
skill-ID list (add it to the vocabulary and read it in `catalogue.py` instead of the hard-coded pattern). It also changes the template and `spec/test-method.md` section 1 so that
the spec holds **scenario seeds** only (one line: situation, decision under test, suggested tier, the kind of discriminating condition: a trap in the facts extract, a conflict,
a missing fact that tempts invention), never expected answers; full scenarios (expected, must_state, grader notes, unsourced-claims list) are written later by an agent that is not the
drafter (M2 onwards). Fact areas stay as the vocabulary has them (`pp` for Power Platform, Dynamics 365 and Microsoft 365, `az` for Azure and AI services, `ctx` for national schemes). Edits to `ROADMAP.md` section 3,
the decision catalogue (one-owner check re-run), the vocabulary and `matrix.yml` go in one commit. Gate D (light, Opus) reads the lock document and the diff. Questions that need the owner go to
`docs/m1/open-questions.md` with a recommendation each.

### T4 UAE and KSA residency baseline (M1.2)
Researchers (Sonnet, general-purpose, with the PowerShell tool) read pages through `cli fetch`, never through summarising tools, copy excerpts from the cached raw text, and write batch
files (`kind: residency`, volatility `residency`, per-facet blocks: stored, processed, logged, backup-or-dr, support-access, per country). Records that the source gives per product are one record
per product, country and facet-group; a record that cannot be stated from the page is not written. First **B0** (shared: Microsoft's geography and data-residency overview pages,
the definitions of regional, data-zone and global processing, per-product residency pages), then in parallel: B1 Power Platform and Dataverse (environment geography per country,
Managed Environments and tenant settings that move data, Copilot Studio data movement, Pages); B2a Dynamics 365 modules; B2b Microsoft 365 Copilot and other AI features' processing location,
tenant-level data location, Fabric and Power BI; B3 Foundry and Azure OpenAI (deployment types and models by region for the UAE and KSA); B4 Azure services (the T2 service list: region
availability and zone support in both countries, from Microsoft's per-product pages); B5 sovereign or partner-operated offerings per country and national digital identity schemes (issuer
pages only; government cloud policy and regulator rules belong to C1 and C2 in M3). B6 cross-checks the answers to the seven items in ROADMAP M1.2 across batches and lists contradictions.
Pipeline per batch: `verify-excerpts` (script), then a support check on **every** fact by minimal-type agents (claim and excerpt only, 25 per call, a different agent from the researcher),
then `merge-facts`; Opus reads every `in-country` facet claim and a 10-fact sample of the rest at gate I. `tools/library/baseline.py` generates `docs/residency-baseline.md` from
the register and the T2 list (rows: items; columns: country and facet; cells: fact ID or `open`; totals; the number of 60-day re-checks), so values are written once (F-005). A test
fails if the file drifts from the register. Because residency facts expire after 60 days, the M2 entry re-checks them (recorded in the tracker).

### T5 Spec checker (tools-v0.2.0, part 2): `cli specs`, separate from `lint`, built before T6
Profiles `skill` and `pack` (C1 and C2: scope, issuers, item list, no decisions owned). Rules: sections present; every decision ID exists in the catalogue and has exactly one owner across
all specs and equals the catalogue's owner; at most three body placements; two or three scenario seeds with the fields above, at least one needing a per-country residency verdict for skills in
`residency_check_required` and one a benefit-against-cost trade-off; each fact to research has a volatility class from the vocabulary; fact IDs appear only in residency cells (and must exist
in the register); description at most 40 words and beginning "Use when"; at most 900 words (a warning band as in L01). Exit codes as `lint`. Tests build fixtures at run time.

### T6 Level-2 specs (M1.4), after gate D, T4 and T5
Six Sonnet agents, each writing several specs in the template to `spec/skills/<ID>-<slug>.md`, so the 54k start-up cost of an agent is paid six times, not 31: Foundations and X1 (8), Power
Platform (6), Azure A1 to A5 (5), Azure A6 to A9 (4), Delivery (6), context packs C1 and C2 (2). Residency cells are copied from the register or say `unknown` with the open question. The decision rules
of P1, P5, A5, F7 and S3 are drafted by Opus later; their M1 specs list options and known rules. `cli specs` runs on every file before hand-back.

### T7 Closeout
Tracker (statuses, evidence, actuals by tier, findings), `spec/budget.md` M1 row, `docs/m1/open-questions.md` and a one-page digest of all 31 specs (skill, decisions, open questions). Gates I, R, coherence.
The owner approves: this plan, the open questions that change scope, the **five pilot specs** (F5, F7, P5, A3, S3; they gate M2) read in full, the digest for the rest (each remaining spec is re-confirmed
at its milestone's entry, as the standard entry already requires), and the merge. Tag `tools-v0.2.0` after R.

## Budget (assumptions)
| Task | Sonnet | Haiku | Opus |
|---|---|---|---|
| T0 calibration (actual about 197k Opus) | 20k | | 197k |
| T1 research tooling | 100k | | |
| T2 inventory and L08 | 150k | 50k | |
| T3 lock | 120k | | |
| T4 baseline: B0 to B6 (7 batches at about 150k), support checks, merge | 1,150k | 100k | 60k (in-country claims and sample) |
| T5 spec checker | 80k | | |
| T6 specs: 6 agents at 54k start plus 31 at about 30k | 1,250k | | |
| Main thread (coordination, merges, fixes) | 330k | | |
| Gates P, D (light), I, R plus coherence | | | 730k (P 205k, D 100k, I 225k, R and coherence 200k) |
| **Total** | **3,200k** | **150k** | **950k** |

T4 reports the number of residency facts in the register (this sets the 60-day re-check load) against the roadmap's order of magnitude.

## Exit checklist
- [x] T0 done: grading accepted, runner left to the M2 pilot (recorded in `spec/budget.md` 2b and finding F-015).
- [ ] Inventory complete; every catalogue name has an entry; names without a first-party source listed as open.
- [ ] Baseline matrix generated; every cell a verified fact or `open`; contradictions listed; fact count and re-check load reported.
- [ ] Taxonomy locked; one-owner check clean; ROADMAP section 3, the vocabulary and the catalogue agree.
- [ ] 31 specs pass `cli specs`; five pilot specs and the digest ready for the owner; open questions listed.
- [ ] Gates P, D, I, R and the coherence review recorded; tokens within budget; F-015 and F-016 closed or carried with a reason.
