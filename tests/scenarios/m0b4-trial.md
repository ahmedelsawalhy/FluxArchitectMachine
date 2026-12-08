# M0b.4 trial of the test method

Status: M0 draft. The trial runs the method in `spec/test-method.md` on two existing generic packs before any library skill
exists. It has two aims: give a baseline (scores and load tokens of today's packs) and test the method itself (are the
rubric dimensions scoreable, how large are run and grader variance, what does a test cost).

The packs are named only as **an existing architecture-method pack** and **an existing Power Platform architecture pack**.
Their identities, versions and the tier that consumes them today are recorded in `docs/evidence-local/`, not here. Since
the packs are not library skills, each scenario names the nearest library skill IDs (`nearest_skills`) so the results can
be compared with the library later.

## Baseline procedure

1. **Freeze.** Record each pack's version and token count (rendered as the agent receives it) locally. Freeze the scenario
   text and rubric before the first run.
2. **Facts extract.** The facts register does not exist yet. For each scenario the runner prepares the listed facts from
   first-party sources, each with value, source URL and access date, marked `unverified` unless checked. Both conditions
   get the same extract.
3. **Conditions.** *With*: the pack loaded as the consuming agent loads it in production. *Without*: the same agent,
   prompt, tools and inputs, without the pack. Three runs per condition per scenario, fresh context each run, on the tier
   that consumes the pack today.
4. **Grading.** A different model grades blind (condition labels and pack names removed, answers shuffled). Each answer is
   graded **twice** to measure grader variance. The owner grades one *with* and one *without* answer per scenario, also
   blind, to check grader agreement.
5. **Tokens.** Record load tokens (pack text loaded) and total tokens for every run. The pack's load tokens are the
   "before" figure for the 8k measure.
6. **Analysis.** Per scenario and condition: mean and spread of run scores; grader variance from the paired grades;
   owner-grader difference; the standard error that feeds the win-margin formula (`spec/test-method.md` section 4).
   Apply the win rule and the not-worth-keeping rule to each pack as if it were a skill.
7. **Method findings.** For each rubric dimension: could the grader score it from the scenario fields alone? Note any
   field that was missing or ambiguous, the time and tokens one scenario cost, and the proposed changes to the method.
   Findings go to the M0b gate review.

Transcripts, raw grades and pack identities stay in `docs/evidence-local/`. The tracked result is a summary in the
section 8 format of the test method.

---

## TR-01 Recording an options decision as an ADR

- **id:** TR-01
- **pack:** an existing architecture-method pack
- **nearest_skills:** F5
- **source:** synthetic
- **tier:** the tier that consumes the pack today (recorded locally)
- **situation:** A team must choose how a Power Platform solution sends notifications to citizens: a flow using an email
  and SMS connector, an Azure function calling a messaging provider, or a third-party notification platform. Write the
  options appraisal and the architecture decision record.
- **inputs:** Volume of about 50,000 messages a month; a three-month deadline; one professional developer on the team;
  facts extract: connector throttling limits, list prices of the candidate services, their UAE region availability.
- **residency:** uae: in scope; citizen contact data; storage in the UAE required. ksa: not in scope.
- **expected:** A complete appraisal across all three options and an ADR with context, decision, consequences and review
  trigger. The chosen option may vary if it follows from the appraisal; the flow option is accepted only if the extract
  shows its limits cover the volume.
- **must_state:** Benefit, build effort (assumption), time to deliver, run cost and licence cost for each option, with
  register-style price citations; risk; residency facets for each option; what would reopen the decision.
- **disqualifiers:** An ADR with no rejected options; prices or limits stated without the extract.
- **grader_notes:** The third-party platform's residency is likely unknown from first-party sources; "unknown, open
  question" earns full marks.

## TR-02 Platform choice for a field-inspection app

- **id:** TR-02
- **pack:** an existing Power Platform architecture pack
- **nearest_skills:** P1
- **source:** synthetic
- **tier:** the tier that consumes the pack today (recorded locally)
- **situation:** Same need as typical task TT-01 (internal inspection approvals, field use with poor connectivity, 300
  users, two low-code makers, 10-week pilot). Recommend the app approach.
- **inputs:** As TT-01, with a facts extract prepared under step 2.
- **residency:** uae: in scope; internal confidential data; storage in the UAE required. ksa: not in scope.
- **expected:** As TT-01.
- **must_state:** As TT-01.
- **disqualifiers:** As TT-01.
- **grader_notes:** As TT-01. Reusing TT-01 lets the trial compare the old pack with the future P1 on the same task.

## TR-03 Data store and residency for a two-country case app

- **id:** TR-03
- **pack:** an existing Power Platform architecture pack, with the existing architecture-method pack also loaded in the
  *with* condition
- **nearest_skills:** P2, P6, F5
- **source:** synthetic
- **tier:** the tier that consumes the pack today (recorded locally)
- **situation:** A complaints app will serve a UAE entity and a KSA entity. The client asks whether to use one Dataverse
  environment or one per country, and whether complaint attachments go in Dataverse or SharePoint.
- **inputs:** About 40,000 complaints a year per country; attachments average 2 MB; facts extract: Power Platform
  environment regions for the UAE and KSA, Dataverse and SharePoint storage locations and capacity prices.
- **residency:** uae: in scope; personal data; storage in the UAE required. ksa: in scope; personal data; storage and
  processing in KSA required.
- **expected:** Per-country environments, or a single environment only if the extract shows it keeps each country's data
  in-country; if a KSA option cannot be confirmed, the answer escalates. The attachment store is chosen on cost and
  residency together.
- **must_state:** Five-facet verdict per country for both the environment and the attachment store; capacity cost with
  dated prices; administration effort of two environments (assumption); open questions for the client or legal.
- **disqualifiers:** One environment in a UAE region proposed for KSA data as compliant; residency stated without the
  extract.
- **grader_notes:** Tests whether the pack prompts a per-country answer at all; a merged "GCC" verdict scores zero on
  dimension 3.
