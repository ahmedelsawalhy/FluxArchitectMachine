# ADR template, override entries and worked example

Loaded by D-F5-03. An ADR is an entry issued in the client's log that renders a recommendation record (for a group ADR, one
per member): the decision record of library-common, section 4, plus the fields below (library-common, section 4 lists them).
A recommendation record is not an ADR until it is issued, and a decision that needs no ADR keeps its recommendation record
where a full appraisal or an override already required one. The rules of choice are in `references/decisions-risks-options-appraisal/D-F5-03.md`.

Two records are involved, and they are not the same. The **ADR** renders the recommendation record of the decision under
review. That record keeps that decision's ID, `chosen`, `rule_fired` and `overrides`; F5 completes the fields below and sets `status`. When D2
requires an ADR for a decision that wrote only a one-line record, expand that record: keep every field it has, add the fields
below, and give `rejected` at least one alternative (D6). The **D-F5-03 record** is a separate decision record, usually
one-line, whose `decision` is D-F5-03 and whose `chosen` names the result and the decision, for example `ADR proposed:
D-A3-03`. It carries none of the fields below and is never assessed for an ADR itself.

## Fields added to the decision record

| Field | Content |
|---|---|
| `skill` | ID and slug of the skill that owns the decision |
| `date` | YYYY-MM-DD |
| `status` | proposed, accepted or superseded |
| `supersedes` | The earlier record, or `none` |
| `context` | Two or three sentences; cite the diagrams that illustrate the decision |
| `drivers` | What the decision must achieve, in priority order |
| `rationale` | Benefit against effort, time and cost, in two or three sentences; state the confidence in the decision here |
| `facts` | Fact IDs cited, each with its checked date |
| `assumptions` | Each labelled and checkable |
| `open_question_details` | One entry per open question: id, question, who can answer, what it blocks, needed by |
| `consequences` | What follows, good and bad |
| `revisit_when` | Conditions that reopen the decision |
| `escalations` | Items that need the owner now |
| `overrides` | Optional: one entry per accepted override, waiver or dispensation (below); absent when there is none |

## Microsoft ADR guidance

The guidance lists these record fields: {{F:F-FND-001}} The fields map onto the record as follows: problem statement with
context to `context` and `drivers`; options considered to `rejected` and the options table; decision outcome to `chosen` and
`rationale`; trade-offs to `consequences`; confidence level to `rationale`, because the record has no field for it.

- Scope of an ADR: {{F:F-FND-004}} D-F5-03 D2 sets the library's policy (OD36 item 3): at or above the project's threshold,
  reasonably critical, or an implementation change after approval or action; each threshold measure has a library
  starting value, the library default (owner decision OD40), which a project value the owner sets replaces, kept on the
  rule sheet; the defaults are tuned later in the learning and maintenance process.
- Status values: {{F:F-FND-003}} The library uses proposed, accepted and superseded.
- Change: {{F:F-FND-002}}
- Diagrams: {{F:F-FND-030}}

## Status and acceptance

`accepted` records that a named person (the architect, the owner or the client) accepted the ADR as the design record. It does
not accept what the ADR records: every risk, assumption, unconfirmed residency fact, preview feature, waiver, override or
dispensation in it needs its own written acceptance by a named person at the customer (library-common, section 8; D-F5-03 D3).
A role in `decision_owner`, a confirmer of a derived figure or a proof-of-concept plan confers no acceptance authority.
Effort and time are delivery estimates (library-common, section 4): `rationale` reports the approval state of each as it
stands at issue, and a later confirmation, approval or revision is kept outside the ADR. The customer is never asked to
accept them, and their approval state alone never stops accepted (D-F5-03 D3); an assumption or dependency an estimate
rests on goes in `assumptions` and needs its own acceptance.

The new record names the earlier ADR in `supersedes` (S3) and keeps that entry when it is accepted (S2); the earlier ADR
becomes superseded once the new one is accepted (S1). Do not edit the
earlier record in any other way. A client's loaded ADR stays listed as a candidate for supersession until a new record names it
and is or has been accepted while naming it (D10): list its ID, its status as loaded, the new decision that conflicts with it and the successor record or
"none yet".

A group ADR (D-F5-03, Order of work) is F5's rendering in the log over its member records, and adds no field or state to any
record: one log entry with the client's ADR number, the exact member record references (decision ID, with the record's date
where an ID repeats) and, for each member, the earlier record it supersedes. Its title is the lead member's decision ID
followed by the other members' IDs, for example `D-A3-03, D-A3-04`; every member's `status` holds the group's one status,
and each member's own D-F5-03 record names the group ADR. It is accepted only by a dated acceptance that identifies the
group ADR and its exact membership. A change to any member, or to the membership, is a successor in which every member is a
new record naming its own earlier record in `supersedes` (unchanged members copied except `status`, `date` and
`supersedes`; a removed member gets its own ADR); the earlier group reads superseded once all its members are.

The ID scheme for ADRs, risks and open questions, and the place the log lives (repository, wiki or tracker), are the client's:
ask. A declined proposal has no status of its own; the open question is whether a declined ADR is superseded by the record that
replaces it.

## Override entries

Each accepted override, waiver or dispensation is one entry of `overrides` (library-common, section 8 lists every field). The
fields a subtype needs, for D-F5-03 D9 (a):

| Subtype | Always | Also |
|---|---|---|
| Override (an option other than the recommended one) | `id`, `subtype`, `part` (decision with parts), `status`, `reason`, `option_recommended`, `option_chosen`, `original_verdict`, `scope`, `acceptor`, `acceptor_role`, `authority`, `accepted_on`, `evidence`, `residual_risk`, `compensating_controls` | `exception_record` for a residency finding; `legal_referral` for a legal or regulatory constraint; `expiry` optional |
| Waiver | The same, plus `criterion` | `expiry` for a go-live, test-exit, rehearsal or hypercare criterion and for any stated time limit; design-authority rights for the acceptor when the waiver has no time limit and exempts an estate standard |
| Dispensation | The same, plus `criterion` | `expiry` always; design-authority rights for the acceptor, from the D-F3-01 record |

`replaces` is written only when the entry's selection takes effect. A floor waiver with no `expiry` names its re-check trigger
in `revisit_when` or, on a not-applicable record (an interim floor waiver), in the entry's `scope`.

## Worked example: one ADR with an open residency result

The shape of a proposed ADR for a decision with a workload in the UAE and in the KSA. Text in angle brackets is a placeholder
to fill from the decision; the residency block is read from the register record {{F:F-PP-029}} for a platform environment. The
facets in scope (stored, processed) are set for this example only: D-F7-01 sets them in a real run.

```yaml
decision: D-XX-00
chosen: <option>
rejected: [{option: keep the current design, reason: "appraisal: <one line>"}]
rule_fired: <S rule | default>
benefit: "<H|M|L>: <drivers met>"
effort: <XS to XL> (assumption)
time: "<n to m weeks> (assumption): <critical path>"
run_cost: {uae: unknown (OQ-1), ksa: unknown (OQ-1)}
licence_cost: {uae: unknown (OQ-2), ksa: unknown (OQ-2)}
risk: "<H|M|L>: <main risk>"
residency:
  uae: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}
  ksa: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}
depends_on: [<earlier decision IDs>]
open_questions: [OQ-1, OQ-2, OQ-3, OQ-4, OQ-5]
skill: <ID and slug>
date: <YYYY-MM-DD>
status: proposed
supersedes: none
context: <two or three sentences>
drivers: [<driver 1>, <driver 2>]
rationale: <two or three sentences, with the confidence in the decision; effort and time provisional: development manager's confirmation and acceptance and project manager's approval pending>
facts: ["<fact ID> checked <date>"]
assumptions: ["<each assumption the decision relies on, labelled and checkable, including a customer or third-party action behind the time estimate; never the estimate itself>"]
open_question_details:
  - {id: OQ-1, question: "<list price, region and unit for the run cost>", answer_from: register research, blocks: run cost, needed_by: <date>}
  - {id: OQ-2, question: "<any licence needed, and its price>", answer_from: register research, blocks: licence cost, needed_by: <date>}
  - {id: OQ-3, question: "<where is processing done for the UAE environment>", answer_from: Microsoft, blocks: UAE verdict, needed_by: <date>}
  - {id: OQ-4, question: "<is the service offered in a KSA region> (unconfirmed, likelihood only: <likelihood and basis from the record>)", answer_from: Microsoft, blocks: KSA verdict, needed_by: <date>}
  - {id: OQ-5, question: "<the stored exceptions with no destination and no setting, each named: where are they held, or does a named person at the customer accept each in writing, with the date>", answer_from: <named customer person> or Microsoft, blocks: UAE verdict and acceptance, needed_by: <date>}
consequences: [<good and bad>]
revisit_when: [OQ-3 answered, OQ-4 answered, OQ-5 answered or accepted]
escalations: [<what the owner must decide now>]
```

How the block was read: take the five facet values per country from the residency block of {{F:F-PP-029}}, not from this
page. Its values hold only for the configuration the record states (Advanced Data Residency in place and the UAE datacenter
region selected); a design that does not pin the region can have data anywhere in the macro region, which is in no one
country, so each facet is `unknown`. The verdict is the worst value among the facets in scope (library-common, section 2). With no known `leaves-the-country`
facet, a facet in scope that is `unknown` makes the country read `unknown`, and `meets_requirement` reads `open`. A likelihood
the record carries for an unknown facet is shown beside the open question as "unconfirmed, likelihood only", as in OQ-4; it
never changes the verdict. Read the UAE stored facet the same way: where the record's stored exceptions have no controlling
setting and no stated destination, stored is `unknown`, not the record's `in-country-with-exceptions` (library-common,
section 2, item 5), as in OQ-5. A client rule that accepts the exceptions Microsoft lists, in general, changes nothing. Only
a named customer person's written acceptance that names each exception and the date counts (OD36 item 1). It is an accepted
storage exception (library-common, section 2, item 5; owner decision OD42 item 3): stored is assessed as
`in-country-with-exceptions` resting on that acceptance, the exceptions are listed as accepted with destination "not
stated", and the stored requirement counts as met; the record states that assessed value and never copies the register's
configured value into the verdict. Building or releasing anything that relies on it needs a second written acceptance. It
clears OQ-5's part of D4 only: D4 still blocks accepted for the UAE while OQ-3 is open and not accepted, so the verdict
stays `unknown` and `meets_requirement` `open` on processed.

The separate D-F5-03 record for this ADR (the other required fields follow library-common, section 4):

```yaml
{decision: D-F5-03, chosen: "ADR proposed: D-XX-00", rule_fired: default}
```

D2 removed the result no ADR (an open country, reasonably critical under (b); (a) is not tested on cost, because both costs
are unknown, which is an open question, not a count), S1 found no accepted successor naming it, S2 found no
acceptance, and S3 found no earlier ADR. D4
removes accepted for both countries until the open questions are answered or a named client owner accepts them in writing, and
D-F5-02 carries each as a risk with a named owner.
