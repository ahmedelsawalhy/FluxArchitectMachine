# M1 Inventory, residency baseline, taxonomy lock and specs: work plan (v1, for the plan-gate review)

Status: draft for gate P. Branch `claude/m1-plan` (rename to `claude/m1-specs` when work starts). Entry: M0b closed (merged 2026-12-09, tag
`tools-v0.1.0`). The main thread (Sonnet 5.5) is the only agent that commits; sub-agents hand back files or text; a fresh Opus reviews each gate.

Spec: `ROADMAP.md` v3 section 4 (M1) and section 3 (catalogue); `spec/level2-spec-template.md`, `spec/decision-catalogue.md`,
`spec/facts-schema.md`, `spec/vocabulary.yml`, `spec/budget.md` section 2b, `spec/test-method.md`, `tracker.yml` findings F-001, F-005, F-006,
F-007, F-011, F-015, F-016.

Global constraints:
- **Public repository.** Only public Microsoft and official-issuer facts, with URL and date. No client or engagement names, local paths,
  KB internals or customer data in tracked files, commit messages or PR text (`scripts/scrub-check.sh`, hooks on). Scenario seeds are anonymised.
- **True, not plausible.** Every fact is a register record with a verbatim excerpt (25 words at most), URL, access date and source type.
  Unknown stays `unknown` or `open`; nothing is filled from memory. A country with no region or service is recorded as what the source says.
- **Cheap to load.** A level-2 spec is at most 900 words. Specs are working files; they are not loaded by the skills at run time.
- Names come from `spec/vocabulary.yml`; a decision has exactly one owning skill (`spec/decision-catalogue.md`).
- Test runs and grading use the minimal agent type measured at M1 (`spec/budget.md` A-16), after calibration (T0).
- Token budget by tier (assumptions; stop and re-plan at 25% over): Sonnet 2,500k, Haiku 300k, Opus 800k (see the table below).

## Review Focus
1. A baseline fact that the source does not say: every fact needs an excerpt; Haiku checks presence at the URL, Sonnet checks that it supports the claim on a 25% sample, Opus samples again (T2).
2. A decision owned by two skills, by none, or moved without the catalogue changing first (T3, T4, spec checker).
3. Scenario seeds that cannot separate a skill from an unaided model (trial finding, F-016): each seed names its discriminating condition (T4).
4. A spec that is correct but unusable: inputs without a missing-input rule, sources without type, facts without volatility class (T4, spec checker).
5. The minimal runner changing answers (bias from its fetch-oriented prompt) or fetching pages despite the instruction (T0).
6. Residency facts that look complete but are only for one country, one facet, or an old product name (T2, coverage matrix shows gaps as `open`).
7. Scope creep after the lock: a skill gaining decisions in M1.4 without a catalogue change (T3 lock, T5 checker).

## Tasks

### T0 Runner calibration (F-015)
Run TR-01 once per condition on the minimal agent type (Opus, no tools) with the frozen prompts; grade each once with the same rubric and
runner. Pass: zero tool calls, the required answer line present, scores inside the trial's range (with 95.8, without 88.9, spread 4 to 16).
Record tokens. On a pass, A-16 and `spec/test-method.md` stand. On a fail, stop and take the options in `spec/budget.md` 2b to the owner.
Cost: about 45k Opus.

### T1 Names and status inventory (M1.1)
Create `inventory/names.yml` (the path L08 reads): a list of `{name, kind, skill, status, source, accessed}` for every product, service,
feature or model the catalogue names: the catalogue lines, `matrix.yml`, the planned service cards under `references/azure-services/`.
`status` is `ga`, `preview`, `retired`, `renamed` or `unverified`; names only, no claims about behaviour. Back every verified status and every
alias in `facts/aliases.yml` with a fact record in `facts/pp.yml` or `facts/az.yml` (status kind). Sonnet with web access; Haiku checks that each
URL resolves and the name appears. Add `spec/inventory.schema.json` and make L08 fail a malformed inventory (today it only reports unreadable YAML).
Output count and the list of names with no first-party source (open).

### T2 UAE and KSA residency baseline (M1.2), six batches in parallel
Sonnet agents with web access write register records (`kind: residency`, volatility `residency`, per-facet `residency` blocks: stored, processed,
logged, backup-or-dr, support-access, and the country) into `facts/pp.yml`, `facts/az.yml` and `facts/fnd.yml`, one batch per file region so agents never
touch the same file (batch output files `facts/_incoming/<batch>.yml`, merged by the main thread with fresh IDs in one pass):
- B1 Power Platform and Dataverse: environment geography per country, Managed Environments and tenant settings that move data, Copilot Studio data movement, Pages.
- B2 Dynamics 365 modules and Microsoft 365: data location per module, Microsoft 365 Copilot and other AI features' processing location, tenant-level data location, Fabric and Power BI.
- B3 Foundry and Azure OpenAI: deployment types and models by region for the UAE and KSA, what "regional", "data zone" and "global" mean for each.
- B4 Azure services (every planned service card, about 45): region availability and zone support in the UAE and KSA regions; group by Microsoft's per-product pages.
- B5 Sovereign or partner-operated offerings per country, national digital identity schemes, government cloud policy (issuer pages only; every item `official-issuer` or `microsoft`).
- B6 Cross-check and gaps (runs after B1 to B5): re-reads the 20 most decision-critical facts, lists contradictions between batches and open items.
Haiku fact check (excerpt present at the URL, link works); Sonnet checks support on a 25% sample (different agent from the researcher); Opus samples 10 facts at gate I.
`tools/library/baseline.py` generates `docs/residency-baseline.md` from the register (rows items, columns country and facet, cells fact ID or `open`, totals,
the number of 60-day re-checks), so values are written once (F-005). The file is generated, never edited by hand; a test fails if it drifts.

### T3 Taxonomy lock (M1.3), then a light design gate
Main thread drafts, with a recommendation each, in `docs/m1/taxonomy-lock.md`: the owner of Arabic and right-to-left support and localisation; of
SharePoint or Microsoft 365 versus Dataverse for documents; of Microsoft 365 Copilot extensibility (declarative agents); of notification services
(email, SMS, voice); the ROADMAP section 3 wording that conflicts with the decision catalogue (region per country to F7, edge and WAF to A1, design review split between
F4 and S3); F-001 (placement of D-P6-02 and D-P6-03); F-006 (two-country pack size: a core cap or a residency-core extract); F-011 (inventory path, `depends_on` use);
residency fact areas for the baseline. Apply the agreed edits to `ROADMAP.md` section 3, `spec/decision-catalogue.md` (one-owner check re-run),
`spec/vocabulary.yml` and `matrix.yml` in one commit. Questions that need the owner (not a judgement of method) go to a list; the rest are decided and recorded.
Gate D (light, Opus) reads the lock document and the catalogue diff before any spec is written.

### T4 Level-2 specs (M1.4), after the lock
First extend `spec/level2-spec-template.md`: each scenario seed has a `discriminating condition` (a trap in the facts extract, a conflict, a missing fact that tempts invention)
and a short `unsourced claims` list for the grader (trial findings 2 and 3). Then four Sonnet batches write `spec/skills/<ID>-<slug>.md`, in parallel,
one agent per skill, all in the template: Foundations F1 to F7 and X1 (8), Power Platform P1 to P6 (6), Azure A1 to A9 (9), Delivery S1 to S6 (6), and the two
context packs C1 and C2 (2) as specs of packs. Residency relevance cells come only from the register (T2); a cell with no verified fact says `unknown` and names the open question.
Opus drafts the decision rules of P1, P5, A5, F7 and S3 later (M2 to M6), so their M1 specs list options and known rules only.

### T5 Spec checker (tooling, tag `tools-v0.2.0`)
`python -m tools.library.cli specs`: sections present; every decision ID exists in the catalogue and has exactly one owner across all specs (and equals the catalogue's owner);
at most three body placements; two or three scenario seeds, each with a discriminating condition, one needing a per-country residency verdict for skills in
`residency_check_required`, one a benefit-against-cost trade-off; every fact to research has a volatility class from the vocabulary; no fact IDs assigned; at most 900 words;
description at most 40 words and beginning "Use when". Exit codes as `lint`. Includes `baseline.py` (T2) and the L08 inventory check (T1).
Tests build fixtures at run time, a failing and a passing case per rule. Its output goes to the gate reviewers.

### T6 Closeout
Tracker (M1 status, evidence, actuals by tier, new findings), `spec/budget.md` M1 row, open-questions list for the owner (`docs/m1/open-questions.md`: items where the register says `open`, taxonomy
choices needing the owner, anything the research could not reach), gates I, R and the coherence review, owner approval of the merge, tag `tools-v0.2.0` after R.

## Gates and owner approvals
P (this plan, now), D light (after T3), I (after T4 and T5: checker output, baseline sample, spec sample), R, coherence. The owner approves: this plan, the open-questions answers
that change scope, the specs (by reading the open-questions list and the checker report; the 31 spec files are available, not required reading), and the merge.

## Budget (assumptions)
| Task | Sonnet | Haiku | Opus |
|---|---|---|---|
| T0 calibration | 20k | | 45k |
| T1 inventory | 150k | 50k | |
| T2 baseline (6 batches at about 150k, merge 60k) | 960k | 200k | |
| T3 lock | 120k | | |
| T4 specs (31 at about 33k) | 1,020k | | |
| T5 checker and baseline generator | 130k | | |
| Fix rounds | 100k | 50k | |
| Gates P, D (light), I, R, coherence | | | 700k (P 150k, D 100k, I 150k, R 150k, coherence 150k) |
| **Total** | **2,500k** | **300k** | **745k** (rounded 800k) |

Counts: T2 reports the number of residency facts in the register (the volume that sets the 60-day re-check load) and compares it with the roadmap's order of magnitude.

## Exit checklist
- [ ] Inventory complete; every catalogue name has an entry; no name without a first-party source unless listed as open.
- [ ] Baseline coverage matrix generated; every cell a fact or `open`; fact count and re-check load reported; contradictions listed.
- [ ] Taxonomy locked; catalogue one-owner check clean; ROADMAP section 3 and the vocabulary agree.
- [ ] 31 specs pass the checker; open questions listed for the owner.
- [ ] Gates P, D, I, R and the coherence review recorded; tokens within budget; F-015 and F-016 closed or carried with a reason.
