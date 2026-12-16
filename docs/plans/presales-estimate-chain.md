# Pre-sales to estimate chain: coverage, gaps and roadmap placement

Status: plan for owner approval (2026-12-16). Nothing in the specs or skills is changed by this document. The owner answered section 6 on 2026-12-16: question 6 by OD43 item 7 and the other eight by OD43 item 8 (each recommended answer accepted). The rules are drafted in a separate change-sheet cycle after the F-032 cycle (OD44 item 6); until then the S1 passages they will replace are marked 'awaiting the pre-sales cycle'. The document records what the library covers today for the chain "read a tender, break the work down, estimate, then refine after the architecture exists", the gaps, where each gap sits on the roadmap, and the policy questions the owner must answer before rules are drafted.

## 1. What the library covers today

- **S1 (pre-sales and proposal)** takes three decisions: bid or no-bid and the response form (D-S1-01), the solution outline with its assumptions and exclusions lists (D-S1-02), and the estimating method and contingency (D-S1-03). Estimates are sized per outline component on the XS to XL effort scale as low and high values, with itemised contingency, per-country lines, time as a range with a critical-path item, and costs only from register prices or owner contracts.
- **Labelling:** every effort and time figure is a delivery-team estimate, provisional until the development manager confirms it and the project manager approves it. The customer accepts the overall plan, never an individual estimate. Close call is 25% of the wider range. ADR thresholds are library defaults.
- **UAE and KSA:** unknown residency is an open item, never an assumption; an unknown cost is an exclusion; a contingency line never accepts a risk; a held-back scope for one country stays in the record and the other country proceeds.
- **Tender rule decided (OD42 item 7):** where a tender asks for one unconditional whole-scope price and the estimate has exclusions because client answers are missing, the estimate stays provisional and the bid is held unless the customer accepts the exclusions in writing. Who can accept (OD43 item 7, answering question 6): a formal written clarification answer from the tender issuer that names the accepted exclusions counts as the customer's written acceptance for the bid, recorded with its reference and date; it accepts those exclusions only and never makes a claim true, and an answer that refuses an exclusion, leaves it unresolved or requires the work to be included releases nothing (the standing submission gate of D-S1-03; common file section 8).

## 2. Gaps

| # | Gap | Effect |
|---|---|---|
| G1 | No work breakdown. No skill produces work packages, deliverables or dependencies, and the non-build work (project management, testing, migration, training, cutover, hypercare) has no estimating home. | The biggest gap: the proposal estimate and any later refinement need a breakdown to compare against. |
| G2 | No re-estimate after the architecture exists, and no record of what changed against the proposal estimate. S3 counts decision records per size band and chains decisions for time; F2 excludes the pre-sales estimate from S3's roll-up. | The estimate is never refined from the design. |
| G3 | S1 does not say which input forms it reads (scans, PDFs, requirement spreadsheets, Arabic and English versions) and has no rule for unreadable text; S2 has one. | A tender in a scan or a table that did not extract could silently drive a rule. |
| G4 | S1 does not name who owns the estimate at bid stage, when no implementing team exists. | The "development manager confirms, project manager approves" rule has no named holders at bid time. |
| G5 | Price and commercial terms: no decision owns price (carried since OD21). | Known and carried; only the hand-off to whoever prices is stated. |
| G6 | A tender's stated budget ceiling or mandatory date is not tested against the estimate. | A bid could proceed against a mandatory date the estimate already breaks. |
| G7 | Bands alone are coarse for a priced proposal; the effort scale calibration due at M2 is outstanding. | Packages need person-day low and high values inside their band. |
| G8 | Testing, migration, cutover, hypercare and adoption decisions estimate nothing. | Needs the standard package set in G1 and a re-size after design. |
| G9 | Who can accept exclusions during a tender was open: OD42 item 7 names the customer, a tender issuer's clarification answer was not named as a customer acceptance, and before award a named customer person may not exist. | Answered (OD43 item 7): a formal written clarification answer from the issuer that names the accepted exclusions counts, with its reference and date, for those exclusions only. |

## 3. Proposed changes (drafts for the owner's answers; none applied)

- **D-S1-04, work breakdown for the response (new decision in S1).** Runs after D-S1-02 and before D-S1-03, and again at each re-baseline point. Options: W1 component-led, W2 phase-led (the default), W3 tender-structured (the tender's own deliverables or price-schedule rows form the top level), W4 capability-led. Every package has an ID, deliverables, country (or shared with an allocation rule), dependencies, links to the assumptions and exclusions it rests on, and a status (firm; provisional subject to an open question; held for a country with its release condition; excluded). A standard set is present or written n/a with a reason (project management and governance, discovery, design, environments and ALM, integration, data migration, testing and acceptance, security and residency evidence, training and adoption, cutover and hypercare, handover). Every tender requirement maps to a package or to the exclusions list. A breakdown that drops a country's held-back scope, or merges countries with no allocation rule, is removed. IDs of the existing S1 decisions stay.
- **Re-baseline after design (S1, fed by S3).** Two re-baseline points in D-S1-03 and D-S1-04: after discovery and after design. A variance table per package and country records added, removed, resized, status changed and the cause (a decision, a fact change, a scope change, a residency answer or acceptance) and which contingency line each change consumed or released. A change caused by an open residency item is never absorbed by contingency. D-S3-04 and the S3 step 12 hand-off feed S1 with effort, time and dependencies, and delivery time comes from package dependencies. An optional D-S1-05 (variance treatment: re-baseline or change requests) only if the owner wants the library to choose.
- **Input handling in S1 (copy of the S2 rule).** An inputs row for document form, version, addendum, date and language; no rule fires on a clause the agent could not read reliably; the compliance matrix follows the tender's own requirement sheet; the governing language is what the tender states, otherwise an open question and a clarification request. The processor hold stays (common file Gates item 5): real tender text goes only to tooling the owner has approved for the engagement and whose handling of that text is documented and assessed as meeting every applicable restriction, or under a confirmed exception; until then the tooling receives synthetic text only.
- **Estimate owner at bid stage (common file section 4 clarification, one assured batch).** At bid the estimate is the bidder's delivery estimate, provisional until the delivery-side roles named for bids confirm and approve it; the customer never accepts an estimate, only the exclusions and customer-side assumptions.
- **Tender ceiling and mandatory dates.** After D-S1-03, re-run D-S1-01 when the tender states a ceiling or mandatory date; a known breach (every value of the time range past a mandatory date) removes the bid forms it affects; a range that crosses stays provisional; a money ceiling is tested only when a price exists.

## 4. Roadmap placement

| Change | Where | Milestone |
|---|---|---|
| Owner policy answers (section 6) | tracker owner decision | now |
| D-S1-04 catalogue row; D-S3-04 feeds S1; common file section 4 clarification | catalogue, common file | one assured batch riding the M2b.1 gate D catalogue change list |
| S3 hooks (step 12 hand-off, time from package dependencies) | S3 spec and S3 flow | designed in M2b.1, built in M2b.3 |
| Shared source-intake reference reused from S2 | references | built in M2b.3 |
| D-S1-04 rules, D-S1-03 changes, variance table, input rules, scenario seeds | S1 spec | spec in M2b.1 with the catalogue; S1 skill drafted and tested in M6 |
| Tender-to-re-baselined-estimate run | test scenario | M6 exit, beside the full notes-to-ADRs run |

## 5. Cost and review plan

Spec-level work only (rules, catalogue row, common file text, S3 hooks): about 1.2M to 2.2M Opus tokens, 0.15M to 0.3M Sonnet tokens and 2 to 3 Astra calls, one to two working days after the owner's answers. Building and testing the S1 skill stays in M6's budget. Review under the standing method: one package, one fresh Opus (latest version, high effort) and one Astra opinion, one shared severity scale, fix blockers and majors only, at most two fix rounds, then one verification; the common file clarification is a library-wide rule and goes in as one assured batch with a single counting unit.

## 6. Questions for the owner before any rule is drafted

1. One new decision for the breakdown (D-S1-04), or fold it into D-S1-03? Recommended: a new decision.
2. Who owns the estimate at each stage? At bid: the pre-sales architect drafts, the bidder's delivery development manager confirms and the delivery project manager approves (recommended); or the bid manager approves in place of the project manager; or the estimate stays provisional throughout the bid. After discovery and design: the implementing team, as the common file says.
3. Where does the post-design re-estimate live? Recommended: S1 re-runs D-S1-04 and D-S1-03 after D-S3-04 with a variance table; a third re-baseline after the test, migration and cutover decisions only on request.
4. How fine is the breakdown? Recommended: packages at component or phase level, sized XS to L with person-day low and high inside the band.
5. Does the budget envelope include delivery labour, and who turns effort into money? Recommended: the library stays in effort and leaves price to the commercial team; test mandatory dates against the estimate, and money ceilings only when a price exists.
6. Who can accept exclusions during a tender? Recommended: a formal written clarification answer from the tender issuer that names the exclusions counts as the written acceptance for the bid, recorded with its reference, accepting the exclusion only and never making a claim true.
7. May bid tooling read real tender documents, and which language version governs? Recommended: only tooling the owner has approved for the engagement; the tender states the governing version, otherwise an open question. Accepted (OD43 item 8); the processor hold still applies (section 3, input handling).
8. Contingency: itemised lines only until the owner gives a house rate (recommended), or a house rate now.
9. Variance treatment: record the change and stop (recommended), or add D-S1-05 so the library also chooses between re-baseline and change requests.
