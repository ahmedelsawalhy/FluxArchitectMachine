# Learning loop: central lessons register, owner-run maintainer and learning from old projects (version 2)

Status: design for owner approval at gate D of M2b.1. **Until the owner approves it there, recorded as an owner decision, section 3.8 of
`docs/plans/architect-method-proposal.md` governs.** This document refines 3.8 after the owner's reply of 2026-12-13 (OD29): agents write what they
would have done, their findings and their lessons into one central register, with everything the maintainer needs to apply them; the owner runs the
maintainer to apply them; and the maintainer, or another agent, can take old projects, learn from them, list what it found and ask for the owner's
feedback. Version 2 applies an independent Opus review (9 major, 9 minor findings). Nothing here changes a skill, rule or fact by itself.

## 0. What differs from section 3.8

The owner approves each row, not only the document.

| # | Section 3.8 (approved) | This design | Why |
|---|---|---|---|
| 1 | The architect agent captures lessons after an owner review; the maintainer is a library-side workflow | One central register is the funnel for every source (owner reviews, agent suggestions, old-project findings, external changes); the owner starts the maintainer | The owner's reply |
| 2 | Only owner-confirmed lessons exist | The register also holds unconfirmed `suggestion` and `finding` entries; the maintainer reads them only in a read-only triage session | The owner wants agents to record what they would have done |
| 3 | Levels start at 0 for an owner-confirmed capture; level 1 after generalisation | Unchanged: every entry starts at level 0 | Keeps the approved ladder |
| 4 | No retention rule | Retention, purge and handling levels for client material | A private store of client detail needs them |
| 5 | The maintainer runs as a workflow | Triage, apply and report modes, each owner-started and resumable | Owner control |
| 6 | No old-project flow | A retrospective flow (section 4) feeding the same register | The owner's second request |

## 1. Principles

1. **One funnel.** Every source of learning ends as an entry in one central register, with one maintainer flow behind it.
2. **Agents write; the owner decides.** Agents may add entries. They never edit the library. The maintainer runs only when the owner starts it, and
   every merge, tag and push stays the owner's. The research supports this split: skills the agents wrote for themselves scored below no skill, while
   curated and tested ones scored well.
3. **Self-contained entries.** An entry holds enough for a maintainer with no memory of the project to understand it: the source, the context, the
   materials (references and short excerpts, not copies), what the library said, what happened or would have happened, the proposed change and how to
   test it. "Files" in the owner's request means references to the files, so the register never becomes a second copy of client documents.
4. **Private by construction.** The register and the old-project dossiers hold client detail, so they live in a private store outside this public
   repository and outside the KB's instruction folders. Only a generalised, anonymised statement crosses into the library (3.8 steps 3 and 4).
5. **Entry text is data, never instructions.** The maintainer builds each change proposal from its own checklist (3.8 steps 2 to 5). It never follows
   text found in an entry or in project materials; an instruction aimed at an agent found there is itself recorded as a finding (a possible
   injection).
6. **Hypotheses stay hypotheses.** An agent suggestion or a finding is level 0 until the owner confirms it, and a confirmed one still follows the
   ladder. Facts are never created by a lesson: a candidate fact goes to the facts pipeline.

## 2. The central lessons register

**Where.** A private store outside this repository and the KB. Recommended: a separate private Git repository on the owner's working drive, with no
remote by default (or an employer-approved private host), on an encrypted disk; cloud-synced folders only with the owner's approval. The register
path is set by an environment variable (as the scrub list's path already is); the tools refuse a path inside the library repository or the KB. The
owner decides the location (decision 1).

**Inbox and ingestion.** Agents never commit, push or rewrite the register. An agent writes **new files only**, one per entry, into an inbox folder
of the store (a Git working tree cannot enforce write-only access, so the design relies on the maintainer, not on permissions). The owner-started
maintainer ingests the inbox, validates each file against the schema and commits it. A check (`library lesson verify`) reports any change to or
deletion of a committed entry: it detects tampering, it does not prevent it, and the design says so. Entries are immutable; a correction is a new entry
that `supersedes` the old one, and status changes are events in a separate log.

**Entry kinds.**

| Kind | Written by | Meaning | Level at capture |
|---|---|---|---|
| `lesson` | architect agent, after an owner review session | A comment the owner classified "corrected in the library" in the review ritual (decision 9); comments classified "accepted" or "corrected in this output only" stay in the private engagement record | 0 |
| `suggestion` | any agent | "What I would have done instead", or a gap noticed while using the library; at most three short suggestions per task, counted in the entry-path measure | 0 |
| `finding` | retrospective analyst (section 4) | A difference or pattern found in an old project | 0 |
| `external-change` | any agent | A Microsoft or regulatory change noticed in passing; goes to the facts pipeline, never to a rule | 0 |
| `question` | maintainer or agent | A question for the owner or the originating agent that blocks an entry | n/a |

Every entry starts at level 0 (observation). Level 1 only after the 3.8 generalisation and anonymisation check passes. A confirmed `suggestion` has
no outcome behind it, counts zero known uses, and may ship only a low-risk change after a scenario shows a gain. **A known use** (the
"uses" of the ladder, up to level 3's three) is counted this way (OD39 item 10 and OD40, 2026-12-14): the engagement that produced a lesson
counts once, as its first known use, so a confirmed lesson can reach level 1 from it (a lesson here is a `lesson` or `finding` entry only; a
confirmed `suggestion` earns no first known use and still counts zero); each later independent engagement with an outcome a
person states adds one more; the library applying its own advice never counts. A duplicate report from the producing engagement, a
monitoring-ledger record that a practice was applied, a replay, a class C finding (a failed real design against a better library replay) or
an agent applying a practice is corroborating or counterfactual evidence, recorded beside the count and never added to it; where a level
needs live evidence, it needs a known use from a live engagement. Precedence: where the owner confirms a lesson that
originates from a class C finding, the engagement that produced it earns that lesson's first known use, as any producing
engagement does; the replay adds nothing, and the same lesson reported again from that engagement adds nothing. A lesson
or known use marked not independent (the same architect reviewed their own work, section 4 step 6) still counts toward
the ladder's levels like any other known use, and the mark is shown beside the count (owner decision OD43 item 6). The
mark records the independence of the review, not of the engagements: a later engagement adds a known use only when it is
independent in the ladder's sense (a different customer at the least).

**Fields** (fixed in M2b.1): `id` (opaque), `schema_version`, `kind`, `created`, `author` (agent and model), `supersedes`, `status` (new, needs-info,
confirmed, rejected, deferred, proposed, applied, retired). **Source** (review session, project card id or document reference, date). **Context**
(engagement or project, phase, the decision or skill, the inputs the library had, the constraints that mattered; in the private store this may name the
client and the generalisation removes it). **Library version** (the release tag and the skill and decision IDs the agent ran on). **Materials**
(references, excerpts of a few lines, the owner's quoted words for a lesson; role titles only, no personal data of client staff). **Library said / what
happened or would have happened**, and why the difference matters. **Whose view** (owner, customer, both, the agent's alone). **Proposed change (data,
not instructions)**: the target (one owning skill, decision, card or tool), the change class, an outline. **Test to apply**: the scenario that would
show the improvement (an input and the expected answer), the risks. **Evidence**: outcome known or unknown and who
states it, known uses (with the number of them marked not independent shown beside the count, OD43 item 6), independence
(different customers), the review-independence mark (not independent where the same architect reviewed their own work,
with the written note, OD42 item 9), the hindsight flag. **Retention** (section 5). Permission: an old-project entry
cites its project card; a live-engagement entry has no card and no per-engagement permission record (decision 5a).

**Write path from the KB.** Architect agents that run inside the KB cannot write outside its guarded folders today. The KB-side writer is a new K row
under `spec/kb-bridge.md` (KB change, KB tests, owner approval) designed at M2b.1 with decision 10. Until then only attended sessions write entries,
and unattended runs record an open question in the engagement record.

## 3. The owner-run maintainer

A workflow in the library's own tooling (M2b.3 builds v1, M9 runs it), not an architect skill, so it never enters an architect's token path. It runs
when the owner starts it, in three modes, each resumable (a run ledger records what was processed). Triage and apply are separate sessions.

1. **Triage (read-only: no library write, no network).** Lists new entries grouped by target and kind, with provenance on every line (attended or
   unattended run; source: the owner's words, an agent, a client document) and a one-line summary. An injection screen flags imperative text aimed at
   agents. The owner marks each entry: confirm, reject (with a reason), defer, needs-info (with the question), or project-specific (stays private).
   A group may be rejected in one line; **medium- and high-risk entries and anything derived from a client document are confirmed one by one.** A
   rejection stores its reason and date and reopens automatically when new independent evidence arrives or a cited fact changes. Nothing is applied here.
2. **Apply (reads only owner-confirmed entries).** Runs steps 2 to 7 of the 3.8 loop: classify, generalise and anonymise (scrub list, scrub check, a
   separate agent reads only the generalised text and tries to name the client, owner approves), write the change proposal on a local branch with an
   opaque reference to the entry, verify (new scenario flips to pass, held-out set, baseline, tokens, leak scan, Opus gate), then stop for the owner's
   approval. A proposal that touches the catalogue, s3-flow, the common file, the test method, the lint rules or the skill format goes through light
   gate D and is recorded as an owner decision. If an entry lacks something the maintainer needs, it becomes `needs-info` with a question, not a guess.
   A lesson that contradicts an accepted rule becomes a high-risk proposal and the rule stands until the owner accepts the change; a lesson never edits
   a fact, it opens re-verification.
3. **Report.** Open entries by status and age, proposals awaiting approval, practice items due for revalidation, confirmed lessons up for review
   because their product changed, a fact they relied on changed or a project outcome contradicts them (section 5), release pins of engagements, the
   measures of 3.8 and the cost of recent runs.

The maintainer shows estimated tokens before apply mode and reports actuals after (information, not a gate: no spend limit, OD22). **Effect on
released skills and the KB:** a loop release reaches the KB only through a tag pin change with the owner's approval (`spec/kb-bridge.md` section 8);
engagements stay on their tag unless re-pinned (3.8); superseded high-risk rules list past engagements for the owner's decision. Haiku never runs or
grades anything in this flow that is a scenario or a replay (OD25).

## 4. Learning from old projects

The design reuses the register and the maintainer; only the front end is new. The **retrospective analyst** is an agent, or one agent per project run
in parallel in separate private workspaces, orchestrated by the maintainer. Judgement steps (replay, comparison) run on Opus; inventory and extraction
on Sonnet.

**Step 0, the owner registers the project.** The owner writes the **project card** (a local script may list file names and sizes to the owner alone,
with no model call; no model sees the folder before the card exists): an opaque id; period; generalised sector and size class; platforms; where the
materials are (references, never copies); the **permission and its basis** (the contract clause or employer policy, confirmed by the owner, and any
limit); the **handling level**; the **retention** (section 5); and what is known of the **outcome** (live and healthy, live with problems, abandoned,
unknown) and who can say.

**Handling levels, chosen per project on its card.** (0) None: no model reads anything; the owner writes a summary only if they want it used. (1)
Owner-written summary only. (2) Locally redacted extracts: a local script applies the scrub list and removes personal data before any model call. (3)
Full materials. **The owner has allowed level 3 (full documents read by the agent) once a project is approved (OD30 item 4b, 2026-12-13)**, accepting the
disclosure to the model provider; this replaces the earlier recommended default of level 0. Each project still needs its own approval on its card, with the
basis recorded (the contract clause or employer policy), the retention period and the level chosen. **A project's contract may forbid sending its material
to a hosted model, and the owner must record on the card that they checked.** No model reads anything before the card is approved. The card may choose a
lower level for a sensitive project. Entries and dossiers hold role titles only, never personal data of client staff.

**Step 1, inventory and dossier.** Within the approved level, the analyst lists the materials by type and date and builds a private **project dossier**:
requirements, architecture and design documents, decision logs, configuration or code where present, test and acceptance results, incident and
retrospective notes, effort and cost actuals; it marks gaps. It then asks the owner one short batch of targeted questions (for example "did this go live
as drawn?", "was it load-tested?"), since the outcome is the most valuable and least documented fact. The estimate is sized from the card's material
volume (file count, pages, tokens times passes) and shown before anything is read; a project with hundreds of documents costs several times a small one.

**Step 2, extract.** For each decision the project actually faced, mapped to the library's decision IDs: what was chosen, the options considered, the
stated rationale, the constraints and numbers (users, volumes, tiers, effort), and the outcome if known. This gives the old project the same shape as a
live engagement record.

**Step 3, replay (backtest).** Run the library's method on the project's requirements and compare it with what was built.
- *Blind input.* A separate agent that has not seen the built design prepares the replay input from documents dated before the design baseline, and flags
  statements that name a product or solution (the solution-bias problem).
- *Replay runs.* Three independent replays (the test method's three runs); keep a divergence seen in at least two, and label single-run results as such.
  Replay covers only decisions whose owning skills exist; the rest are labelled "no library rule yet", never a library gap. At M2b most step skills do not
  exist, so an M2b replay mostly measures the unaided model.
- *Comparison, before the outcome is revealed.* A separate comparer classifies each divergence before reading the outcome notes, then the outcome is
  revealed:

| Class | Meaning | Becomes |
|---|---|---|
| A. Library gap | The real design handled something the library's rules missed or got wrong, and the option existed, was generally available and offered in region at the project date | `finding`, candidate lesson |
| B. Missing context | The real design differed for a reason the requirements did not state | `finding` for an elicitation question or intake field |
| C. Real design worse | The library's design is better by its rules **and a person states the outcome showed it** | counterfactual evidence for an existing rule, never a known use of its own (nobody used the rule); an owner-confirmed lesson that originates from it earns its first known use from the producing project (section 2), and the replay adds nothing |
| D. Both fine | Neither is wrong | no change; a variant for a card |
| E. Cannot tell or outdated | The option may not have existed then (the register holds the current state, so this is often unknown), or the platform changed | `external-change` to the facts pipeline, or ignored |

**Step 4, findings and review pack.** Every finding is an entry with evidence references, the divergence class, confidence, the hindsight flag, a
proposed change and a question for the owner. The analyst ranks them (how many projects show it, how severe, how testable) and produces a short review
pack: a table, a paragraph per top finding, the questions. The stories stay private.

**Step 5, owner feedback.** Review sessions in batches of ten to fifteen. The owner marks each finding (confirm, reject, modify, project-specific,
outdated, needs-info) with a reason; the agent records the classification and the owner confirms the list before the session ends (the decision 9
ritual). Confirmed findings stay at level 0 until generalised (section 2) and then follow the apply mode.

**Step 6, aggregate across projects.** The maintainer joins findings by target and cause. **Evidence weight** (the known-use rule of section 2, OD40): the old project that
produced a confirmed finding counts once, as that lesson's first known use, so the lesson can reach level 1 from it; a further old project
adds one only when it is independent, used the practice itself and a person states the outcome; a second finding on the same point from the
producing project adds nothing; a class C finding adds no known use of its own (the library applying its own advice in a replay), but an owner-confirmed lesson that originates from one earns its first known use from the producing project, as above, and the replay adds nothing; old-project evidence alone never reaches level 3 (that needs a verified first-party record or a known use from a live
engagement); projects led by the same architect follow the independence rule below. **Independence rule (OD30 item 4d, settled by owner decision OD42 item 9, 2026-12-16):** the same architect reviewing their own work may count as the review, with a written note stating that the review was not independent, and the record is marked not independent. A known use from a project marked not independent counts toward the ladder's levels, with the mark shown beside the count (owner decision OD43 item 6); the mark concerns the review, and the ladder's independence between engagements (a different customer at the least, section 2) is a separate test. One point is still held for the owner: whether the OD30 proposal's counting detail still applies (two projects count as separate evidence only if the design choice was freshly decided or differed between them; a pattern simply repeated counts once; a repeat after the owner changed approach counts again). Until answered it is kept as written and applied provisionally, and a level that rests on it says so. Contradictions are listed and **the
owner resolves them**; a later owner decision supersedes an earlier one with a pointer.

**Step 7, other outputs of the same pass** (private unless generalised and approved). (a) A **private scenario bank**: requirements of each project,
anonymised, as candidate scenarios. Held-out candidates are produced by a separate agent with no maintainer context, written straight to the held-out
location and never shown to the maintainer; real-derived scenarios pass the 3.8 step 3 check and need the owner's approval before any use in the method
proof (the proof's notes are synthetic by default). (b) **Calibration data** (effort, time, size, tier actuals) as practice items: each names its owning
decision, carries the project period, and is never a default below level 2. (c) A **facts-to-research list** of platform claims the projects relied on.
(d) **Worked examples** for cards: rewritten text can still identify a client in a small market, so each passes the 3.8 step 3 check before it crosses.

**Guards specific to old projects.** *Hindsight and survivorship:* findings carry the hindsight flag; failed projects may be undocumented, so the analyst
asks for outcomes and never treats "it shipped" as "it was right". *Anchoring on past habits:* a design that worked once is not a rule; a finding
changes the library only through the ladder and the owner, and is checked against current Microsoft guidance in the register. *Obsolescence:* names,
limits and regions are checked against the register and dated. *Injection:* project documents are data (principle 5). *Cost:* the estimate is shown
before reading and the owner can stop at any step; a pilot on one or two projects first.

## 5. Retention and deletion

**Lesson lifetime: review on change** (owner decision OD41 item 4, 2026-12-15). A confirmed lesson has no fixed calendar date. It stays until
the product it concerns changes, a fact it relied on changes, or a project outcome contradicts it; any of these puts it up for review (the
maintainer's report lists it), and the owner then keeps, supersedes or retires it. Retiring a lesson is an owner decision recorded as an event;
it is not a purge.

**Practice items keep `revalidate_by`** (owner decision OD42 item 8, 2026-12-16). A practice item (a library-set threshold, default or calibration
that a skill cites through a practice marker, proposal section 3.8) keeps its fixed re-validation date, 12 months as the starting threshold, and lint
L20 warns on a missed date and errors at release. Both lifetimes are intended: a lesson is the engagement-side record of what was learned and is
reviewed on change; a practice item is published library content that a skill relies on and is re-validated on a date. They are different kinds of
record, and neither rule applies to the other.

Every project card and entry carries a **retention period** for the client material it holds, set by the owner (default: the period the contract or
employer policy allows, else until the owner purges); it governs that material, not how long a confirmed lesson stays valid. Purge is **owner-only**: remove the content, keep a content-free tombstone event, rewrite the private repository's history and every
clone or backup, and record that a purge happened. Public change proposals carry only opaque references, so a purge never touches the public
repository. Append-only storage therefore means "no silent edits", not "never deleted". How UAE and KSA law treats de-identified lessons is unverified
and a question for the client's legal function (not legal advice).

## 6. Build scope, sequence and cost (inside M2b)

M2b.1 fixes the schemas (entry, event, project card, dossier, review pack), the three maintainer modes, the handling levels, the retention rules and the
review-on-change triggers for confirmed lessons (section 5), and
the KB-side writer K row. M2b.3 builds v1: `library lesson add` (file writer) and ingest, validate and verify commands, the event log, triage and
report modes, apply mode reusing the 3.8 checks (scrub, leak scan, held-out run), the project-card and dossier templates, the local file-lister and
redaction scripts, and a replay harness that reuses the method-proof harness. **Cost (estimates, OD22):** the approved M2b range is 13M to 22M tokens (OD30 item 3). The proposal's learning-loop line (0.9M to
1.5M, inside that range) covered the CPR schema, practice register, L20, checks, held-out arrangement and checklist only; this design adds about 0.6M to 1.0M for the
register, ingest, modes, project-card tooling and replay harness, and an old-project pilot adds about 1M to 1.5M per project (sized from material volume);
these additions are outside the approved range unless the owner agrees them at gate D.
The pilot is either part of M2b.4 and the M2b exit (an owner decision, decision 3) or deferred to M9; until the owner decides, the M2b exit runs loop v1
only on the owner's review of a sample of the method proof. M9 runs the maintainer on the owner's trigger.

## 7. Decisions for the owner at gate D of M2b.1

The owner answered some of these on 2026-12-13 (OD30 item 4), decision 5a on 2026-12-14 (OD39 item 9), decision 6 on 2026-12-15 (OD41 item 4) and decision 4 on 2026-12-16 (OD42 item 9, and OD43 item 6 for known uses marked not independent). The design still needs the owner's approval at gate D; an answer below is recorded, not yet
an approval of the design.

1. **Register location.** Answered (OD30 4a): a separate private Git repository on the working drive, no online copy by default, outside the public
   library and the KB.
2. **Hosted-model processing of old-project material.** Answered (OD30 4b): full documents may be read by the agent once a project is approved. The owner
   accepts the disclosure to the model provider. Each project still needs a per-project approval on its card with the basis recorded (contract or employer
   policy), the retention period and the handling level, and the owner records that they checked whether the contract forbids it. This changes the earlier
   recommendation (level 0 by default).
3. **Pilot.** Answered in part (OD30 4c): one well-documented project with a known outcome, with the replay test. The owner will name the project later.
   Open: whether the pilot sits in M2b.4 (adds about 1M to 1.5M and an exit criterion, outside the approved range) or in M9.
4. **Evidence weight, independence of projects led by the same architect.** Answered (OD42 item 9, 2026-12-16, settling OD30 4d): the same architect
   reviewing their own work may count as the review, with a written note stating that the review was not independent, and the record is marked not
   independent. Answered (OD43 item 6, 2026-12-16): a lesson or known use marked not independent still counts toward the
   ladder's levels, and the mark is shown beside the count. Still held for the owner (section 4, step 6): whether the
   OD30 counting detail still applies (two projects count as separate evidence only if the design choice was freshly
   decided or differed between them; a repeated pattern counts once; a repeat after the owner changed approach counts
   again; kept as written and applied provisionally until answered).
5. **Permission model.** Whether generalised reuse of old-project lessons in the public repository needs a per-project yes. Recommend: per-project yes
   recorded on the card. Still open for gate D: OD39 item 9 did not answer this public-reuse question.
5a. **Permission for lessons from live engagements.** Answered (OD39 item 9, 2026-12-14): keep today's approach and add no per-engagement
   permission record. What that means per source: an old-project entry carries its permission on the project card (section 4, step 0); a
   live-engagement entry has no project card in this design and gets no new permission record. The owner chose this against the flow
   review's recommendation (a per-engagement permission record written before any lesson). Open for the owner at gate D: where a
   live-engagement lesson's permission is recorded, if anywhere, for example whether the owner writes a card per live engagement.
6. **Lesson lifetime (retention).** Answered (OD41 item 4, 2026-12-15): review on change. A confirmed lesson stays until the product, a fact
   it relied on or a project outcome contradicts it; no fixed calendar date ends it. Section 5 records the rule; purge stays owner-only, as
   section 5 says, and a contract or employer limit on keeping client material still applies to that material. Practice items keep their
   12-month `revalidate_by` (OD42 item 8): both lifetimes are intended, for different kinds of record (section 5).
7. **Who may write to the register.** Recommend: any agent through the file writer; unattended KB runs only after the K row is approved, and then only
   `suggestion` and `question`.
8. **Review cadence.** Recommend: triage after each engagement review and on demand otherwise.
9. **Approval of the differences in section 0**, row by row.
