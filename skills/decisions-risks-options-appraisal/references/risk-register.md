# Risk and assumption register

Loaded by D-F5-02. It holds the register shape, the rating and vocabulary notes, and the plans a treatment may need. The rules
of choice are in `references/decisions-risks-options-appraisal/D-F5-02.md`.

## Register line

One line per item: a risk, an assumption, an open question, a request for an override, waiver or dispensation, or a derived
workload figure. A step or the owner may add one at any time. A delivery estimate is not a register item; an assumption,
dependency or risk it rests on is (library-common, section 4).

| Field | Content |
|---|---|
| ID and source | Register ID and the record, step or owner that raised it |
| Item and kind | The statement, and risk, assumption, open question, request or derived figure |
| Rating | H, M or L, with the likelihood and the consequence stated beside the letter |
| Trigger | The event or date that shows the risk has occurred or the assumption has failed |
| Treatment | Accept, mitigate, transfer or avoid, and the rule that fired |
| Owner | A role, never a personal name unless that person is an acceptor. Delivery-side or client-side; owning is not accepting |
| Due date | The date of the action, the answer or the check |
| Status | Open, pending (no owner, or waiting on a named answer), treated, accepted, closed: local words of this register |
| Residency | Per country: verdict and facets in scope, copied from the source record, for a residency item |
| Acceptance | For accept: the acceptor's name and role, the date, the exact scope and country, the evidence reference, and the revisit trigger. Never the architect, the build team, the vendor or the delivery lead |
| Revisit when | The change that reopens the item (a fact's status, a derived input, a date) |

The status words here and the proof-of-concept states below are local words of this register, a proposal for the register
template. They are never a record `status` (that is proposed, accepted or superseded) and never go in a decision record.

Success by Design reviews record three kinds of finding ({{F:F-FND-008}}). Keep a risk apart from an issue as that record
defines them: an issue is affecting the implementation now, or will if not resolved. A risk register tool identifies, prioritises, monitors and mitigates
{{F:F-FND-010}}; assign an owner and an action to each {{F:F-FND-011}}.

## Rating

Rate H, M or L from the likelihood and the consequence, the practice published risk guidance describes {{F:F-FND-018}}. The
grid, the definition of each letter and the rating of an unknown in-scope residency item are open questions. Until they are
settled, state the likelihood and the consequence beside every letter, and rate an unknown in-scope residency item as a risk with
its open question, not as an assumption (D-F5-02 D1). A likelihood shown beside an unknown fact is "unconfirmed, likelihood
only": it is not an answer and never changes the verdict.

## Treatment words

The library's four words are accept, mitigate, transfer and avoid. The mapping to one body of published risk guidance is an inference,
not that guidance's own words.

| Library word | Closest published wording |
|---|---|
| Accept | Retain the risk by informed decision {{F:F-FND-016}} |
| Mitigate | Change the likelihood or the consequences, including contingency planning {{F:F-FND-016}} |
| Transfer | Share the risk, for example through commercial contracts {{F:F-FND-017}} |
| Avoid | Avoid the risk, where feasible, by not starting or continuing the activity {{F:F-FND-015}}. In this library avoid may be a hold-back that keeps the option: under D-F5-02 S3 the dependent scope is not built until a confirmed answer, a confirmed exception or a specific written acceptance of the residency risk itself releases it (never a general sign-off, a reassessment or a change of treatment alone), and the option stays in its record |

Whether a legal or regulatory obligation, including data residency, can be transferred by contract in the UAE or the KSA is
to find. It is an open question for the client's legal function, read through C1 and C2 (not legal advice). Until answered,
D-F5-02 D4 removes transfer for such an obligation.

## Written acceptance

An accept needs a written acceptance by a named person at the customer (library-common, section 8). Record it as a line, not
as a statement by the architect:

| Field | Content |
|---|---|
| Item | The risk, assumption, residency fact, preview feature or derived figure, by register ID |
| Acceptor | Name and role at the customer; contact details stay in the customer's own directory |
| Date and scope | The date, the exact scope and what the item's kind needs: the country for a residency item, and each specific exception it accepts (a client rule that accepts exceptions in general is no acceptance); the feature and the country for a preview feature; the figure, its method and its ratios for a derived figure |
| Evidence | Reference to the signed document, minute or message |
| Current until | The re-check trigger: Microsoft confirming or changing a named fact, the fact's re-check date, a change to a derivation input |

The written form and the way the person's authority is shown are open questions for the owner.

## Preview features in production

The engagement's standing policy is the register lines for preview features taken together. The default is preview not
accepted. The client's tolerance from D-F4-01 is an input, never an acceptance. List each acceptance on file for A6: feature,
country, named client owner, date, scope, and the status that reopens it.

## Proof of concept

A proof of concept is a mitigation and stays pending until it has run and met its success measure. Its line carries:

| Field | Content |
|---|---|
| Proposition | The unverified fact or setting the proof tests |
| Scope | What is built or tried, and where (region, environment) |
| Success measure | The result that counts as met, stated before the run |
| Owner and date | A role and the date the proof completes |
| Records re-opened | The decision records that reopen when the proof succeeds, and those that reopen when it fails |
| State | Pending, met or failed (local words of this register). S3 reads each pending proof as a readiness condition |

## Derived workload figure

A derived figure (library-common, section 9) is an assumption in the register:

| Field | Content |
|---|---|
| Figure | The value, its unit and its time window |
| Method | The derivation, naming every input and showing every ratio |
| Confirmer | A role or an opaque reference |
| Acceptance state | Not accepted, or the acceptance line above; accepting never makes it a D-F4-01 target |
| Check and owner | The check that keeps it honest, and who runs it |
| Reopens when | Any input of the derivation changes |

S3 reads each figure not yet accepted as a readiness condition.
