"""Scenario tools for the with-and-without test (`spec/test-method.md` sections 1 to 3; M2 plan, task T1): assemble the two
prompts of a scenario, store the answers of its runs, and write blind grade sheets.

    scenario-prep SCENARIO.md [--dry]                       prompts, load list and load-token estimate
    scenario-collect SCENARIO.md RUN_ID ANSWER.md [--repeat REASON]
    scenario-grade-sheet SCENARIO.md --pass N --seed S

Scenario file (`tests/scenarios/<id>.md`; the shape settled at T0, `docs/m2/entry-decisions.md` section 2, as in SC-A3-04):

    # <id>: <title>
    - **id:** SC-<skill>-<nn> (TT-<nn>, TR-<nn>); text after the ID, such as a local reference, is ignored
    - **skills:** skill IDs under test, comma-separated
    - **may_load:** other skill or context-pack IDs the task may load, or `none` (optional)
    - **source:** synthetic | anonymised-real
    - **tier:** Sonnet | Opus (the consuming tier; Haiku never runs or grades a scenario, OD25)
    - **decision under test:** one or more decision IDs owned by the skills under test; other text is ignored
    - **condition:** facts-trap | conflict | missing-fact | residency-verdict | trade-off | stop-and-ask (first word counts)
    - **facts:** register fact IDs for the facts extract, comma-separated, or `none` (optional; absent warns)
    ## Situation / ## Inputs / ## Residency / ## Expected / ## Must state / ## Disqualifiers / ## Grader notes
    ## Author notes (optional)

Who sees which section: Situation, Inputs and Residency make the task (both prompts, and the grade sheet's task as given);
Expected, Must state, Disqualifiers and Grader notes go to the grader as written; Author notes go nowhere. They hold what an
author or reviewer needs and a grader must not see: what the scenario is built to catch, how a typical answer goes wrong when
that tells which condition wrote it, and how well the scenario separates the conditions (OD39 item 2). Any other section, a
repeated one, an empty Author notes, a repeated header line (in any case) and any heading after the title that is not a
`## <section>` line at the start of a line (an indented or deeper heading would leave its text in the section above) are
refused. So is condition-revealing text (`CONDITION_TEXT`: "unaided", "unassisted", "without the skill", "with the F5
skill", "with the library" but not "the library of", "without skills", "the without condition", "control arm", "*with*",
"baseline model", "skill-aided", "no-skill", "separate the conditions" or "the arms", and their variants) in any section but
Author notes, and in the facts extract and upstream records, which reach the runner too; the check is a backstop, not proof
that no other wording hints. `read_header` is the one header reader, shared with `scenario-score`.

The seed line of a level-2 spec (`<situation> | decision: <ID> | tier: <tier> | condition: <kind>`) maps onto the Situation
section and the `decision under test`, `tier` and `condition` header lines. Residency holds one bullet per country,
`- uae: <scope>. <client rules>` and `- ksa: ...`, where the scope is `in scope`, `not in scope` or `not stated`. Other header
lines are ignored. Upstream decision records, when a scenario has them, are `tests/fixtures/upstream/<id>.yml`: a YAML mapping
whose first key is `fixture: true` (T0, F-018).

Store, under `docs/evidence-local/scenarios/<id>/` (Git ignores it; transcripts stay local):

    prep.yml            the scenario's tier, decisions, residency scope, facts extract, load list and load-token estimate
    prompt-with.md      catalogue and library file list, then the task
    prompt-without.md   the task alone: situation, inputs, residency, facts extract, upstream records, the fixed answer line
    runs.yml            {scenario, attempts: [{run, condition, slot, attempt, file, repeat, reason, flags}]}
    answers/<run ID>.<attempt>.md
    grade-sheet-pass<N>.md, grade-key-pass<N>.yml   the blind sheet, and the key from answer label to run (never shown to a grader)

A run ID names a run slot: `with-1` to `with-3` and `without-1` to `without-3` (three runs per condition, section 2).

Behaviour chosen where the test method and the plan are silent:
- The fixed answer line is read from the quoted block in section 2 of `spec/test-method.md`, so it changes only with that file.
  Both prompts end with it; the with prompt is the without prompt preceded by the library text, so the task is identical.
- The catalogue is one line per skill and context pack in the vocabulary (`- <slug>: <description>`), using the shipped
  description of a built skill (`dist/`, else `skills/`) and the level-2 spec's description otherwise.
- The load list is the catalogue, the rendered common file, each skill's rendered body, every reference or card its sidecar
  lists, and the per-decision reference of each decision under test where one exists: an upper bound, since a body loads a
  reference only at the step that needs it. `may_load` entries are listed apart and not added to the estimate; a context pack
  has no file layout before M3, so it is listed as not built. Words follow the library's one word-count rule
  (`words.count_words`: frontmatter and HTML comments excluded; the description is counted in the catalogue line), and each
  file's tokens are words times `TOKENS_PER_WORD`, rounded up.
- A load-list file that is missing is an error (exit 1, nothing written) unless `--dry`, which writes the prompts with a
  warning and marks the prep dry; a dry prep takes no answers. Re-preparing is allowed until an answer is stored; after that,
  only a prep that changes nothing is accepted.
- An answer is stored even when it lacks a field of the fixed answer line; the gap is flagged (a warning, exit 0) for the
  grader's attention. The checks are text heuristics, not scores: a recommendation word; a rejection word; for each country
  whose residency is not `not in scope`, a paragraph naming the country, a facet and a residency value or unknown, with all
  five facets named somewhere; a fact ID, or the word fact with a date (only when the facts extract is not empty); and the
  words open question or an OQ ID. The trade-off fields of the line (benefit, effort, time, costs) are not flagged, because the
  plan lists only these five.
- A repeat is a new attempt for a run slot that already holds one, recorded with `--repeat` and a reason; the newest attempt is
  the one graded. At most two repeats per slot. The repeat rate per condition is repeats divided by attempts, for the scenario
  and for every scenario in the store. A stored answer file is never overwritten: it is created exclusively. The index
  assumes one writer per scenario (the main thread saves answers one at a time, plan T5).
- A grade sheet covers one scenario and needs an answer in every run slot. The order is shuffled with
  `random.Random("<scenario>:<seed>:<pass>")` (`answer_order`): it is keyed independently for each scenario and is
  reproducible for one scenario, seed and pass, and across scenarios one seed and pass do not give a single
  condition-by-position order (a grader who sees two sheets could otherwise carry a tell from one to the other); another pass
  gives a fresh shuffle, with no promise that the condition sequence differs. A written pass is never replaced by a
  different sheet. The seed and the pass number are only in the key: the slot order is fixed and the shuffle seeded, so
  either on the sheet would let a grader recover every answer's condition. A sheet is refused when the scenario, its facts
  or its upstream records no longer give the stored task (changed since prep). The sheet holds the task as given (identical
  in both conditions), the rubric note of OD39 item 3d (`RUBRIC_NOTE`: dimension 1 credits the decision whatever sound
  method reached it; a method named in Must state is scored in dimension 2 only), the Expected, Must state, Disqualifiers
  and Grader notes sections as written (never Author notes), and the stripped answers. The sheet's own text never states
  the scenario ID, the skills or any answer's condition (they are in the key), and the stripped answers carry no scenario ID
  or task number.
- Stripping (answers only; the scenario's own fields are shown as written) works on structure first, then line by line.
  First, runner narration and runner paths go, in every answer alike. Narration is a closed set of whole-sentence patterns,
  each a sentence that says only what the run read or used, removed sentence by sentence (an initial such as "S. Aziz" does
  not end a sentence): the run (I, we, it, the run, the task file) reading, using, opening, naming or summarising its files,
  the task file, the library or reference files, the prompt or a counted set of files, with at most a short tail ("I used
  the five library files.", "The task file named no other files to read."); "Its input was" the task, scenario, prompt or a
  path; "It read in full", with an optional "and nothing came out garbled"; "Nothing came out garbled"; an `unread:` line. A
  sentence with assessment content (a fact, open-question or decision ID, a date, a figure, "because" or "so") is never
  narration, and nor is a table row, a line inside a fence or a record value, so "The contract was read in full by the
  client's legal team on 2026-12-10." stays. A file name in emphasis or a code span loses the emphasis first. Paths go where they
  stand: a local drive path (a drive letter, a colon and either slash, at a line start or after a space, quote, bracket or
  backtick, so never inside a URL or a longer token; a folder name may hold one space before one capitalised word, as in
  "Program Files", and the path never runs across sentence punctuation; a lowercase second word stops it and the tail stays)
  and a file of the run (`tasks/task-<n>`, `task-<n>.md`, `prompt-with.md`, `prompt-without.md`, an answer file named by
  its run slot, a key file), with any relative folders in front. Every other word of the line stays; a line goes only when
  nothing but a list marker (bulleted or numbered), punctuation, brackets, bare decoration or a runner label is left of it. A runner label (a
  closed list: files read, file read, relevant file(s), files used, sources read, unread, summary of files, file(s); bold or
  plain, with or without a colon) goes when the block under it is left empty, checked again after the library-path removal
  below until nothing changes; an ordinary sentence or heading is never such a label. An answer left empty refuses the
  sheet. Then a leading metadata label in markdown decoration (`**satisfies:**`, `__x:__`, `*x*:`, a code span,
  `<b>x:</b>`, the colon inside or outside, after `> `, a `1.`, `*` or `+` marker, or written `name = value`) is rewritten
  as `name: value`. A markdown table (outer pipes optional, an escaped pipe kept inside its cell) loses each column headed by
  a metadata field whose cells all have the metadata shape, and its snake-case or decorated record headers become neutral
  wording. A record (a fenced block, or a run of lines that starts with a record key or a bare bracket before one, in block
  YAML, flow YAML or JSON, quoted keys and capitalised distinctive keys included, with its deeper-indented lines,
  continuation lines and blank lines inside a multiline scalar) is parsed as YAML with every scalar kept as written; a
  repeated key makes the text go to the line fallback, so no entry is dropped. A YAML comment is substance: it is parsed as
  a bracketed note on its line (`rule_fired: S2 # no waiver` keeps "(no waiver)"), or, where that would break the line,
  follows the flattened record as a note line. A mapping counts as a record when it holds `decision` or `chosen`, or two
  record keys of which one is a core 5.1 key (a generic key such as `id` or `scope` counts only beside a core key); a
  container of records, up to three levels deep, counts too; any other fence is left as written. A record becomes
  protected plain lines with no keys, indentation, list markers or brackets. The metadata fields `decision`, `rule_fired`,
  `depends_on` and `satisfies` go with their whole value, at any depth and in any order, only when the value has the
  metadata shape (a decision ID, rule IDs, decision IDs, citations); `skill` goes only as a top-level key of a mapping that
  holds `decision` or `chosen`. Any other value is substance and stays. Every other record label becomes the template's own
  heading as neutral wording ("Run cost:", "Verdict:", "Meets requirement:", "Recommended option:", "Option chosen:",
  "Owner:" ...), nested labels inline (`uae: Facets in scope: ...; Verdict: ...`). A key that is not a record key (a
  country, a part letter) stays in front of its value. Text that does not parse falls back to lines: a metadata key line
  goes with the lines its value spans only when that value has the metadata shape, and an unclosed bracket never takes a
  following sibling key such as `chosen` or `risk`. A flow mapping inside a prose line that is a record is treated the same
  way. Protected lines skip the label pass, so a kept value such as `risk: "owner: ..."` is never re-read as a key. Then
  lines: a Markdown heading (`## Text`) becomes a bold line with its full text (`**Text**`), in every answer alike, and that
  text is then neutralised like any other line (IDs, rule IDs, field names), so a heading such as "Residency: chosen option"
  still labels the table under it; a bold line used as a heading is left as it is; setext underlines, horizontal rules and
  code-fence lines are removed; record labels are made neutral. A
  `rule_fired` value loses the rule list that leads it (rule IDs in one shape everywhere, `S2`, `s2`, `B.S2`, `B: S2`, and
  `default` or `not-applicable` standing as an ID, with their joining words and closing stop) and keeps every other word as
  written, so "(no waiver)" survives in the plain, list, bold, comment, flow-list and record forms and a rule ID later in the
  text follows the prose policy (kept); in a mapping under it only the values under part keys (`A`, `T1`) are rule
  positions, so `minimum_sku: S1` stays; the line goes whole only when nothing is left (one closing full stop does not count
  against the metadata shape, two do). A snake-case record field name left as a whole token in prose, a code span or a
  table cell (`meets_requirement`, `run_cost`) becomes the same neutral wording, with the author's first-letter case
  ("meets requirement", "run cost"), in every answer alike: both conditions can name the fields, since the shared task's
  upstream records use them, so the value beside the name stays. A name inside a file name, path or query string
  (`run_cost.csv`, `run_cost.2026.csv`, `?run_cost=450`) is left as written, and the clue check uses the same boundaries. An
  inline record (one sentence of one table cell, or one code span, code spans being taken out before a line is split into
  cells, naming two or more distinct keys of the record-key set
  as `key:` or `key=`, at least one a snake-case key or `decision`, `chosen` or `rejected`; the set is the snake-case record
  keys plus decision, chosen, rejected, residency, risk, benefit, effort, time, verdict, run cost, licence cost and open
  questions) is left exactly as written and is a clue. A metadata name labelling a value inside a sentence loses that value
  only when it has that key's metadata shape and is a complete token (`rule_fired`: rule IDs, `default`, `not-applicable`;
  `depends_on`: decision IDs or the placeholders `<decision>` and `<D-ID>`, bracketed or not; not `default.json`, not a
  list that runs on into `P1`) and becomes "rule fired" or "depends on" ("has rule_fired: default." becomes "has rule
  fired."); with any other value it stays and the clue check refuses it. A metadata name alone in a table body cell stays
  and refuses the sheet; alone in a table header it is renamed by the table pass ("Rule fired", or "Note" over a rule column
  whose cells carry notes, or the column goes when every cell is metadata). Elsewhere a metadata name is only mentioned and
  is rewritten like any other field name. An answer holding an HTML table is not neutralised at all: the clue check runs on
  the text as it stands after the structural steps. Neutral wording hides a single label, not which fields an answer chooses
  to name, in what order, or the backticks around a name (a known limit). `{{F:id}}` becomes the fact ID and a rendered
  marker `[F-.., checked <date>, ..]` becomes `(F-.., checked <date>, ..)`, keeping the value for rubric dimension 5; a
  floor ID becomes neutral words ("the audit baseline"). A decision ID the task as given shows the grader (in its situation,
  inputs, residency, facts extract or upstream records) is shared substance: it stays as written, in prose, a table column
  and a record value alike (a `decision` or `depends_on` value holding one is kept without its label), and is not a clue. Any
  other decision ID goes from a citation list, a table cell of its own or straight after the word "decision", and elsewhere
  reads as "the decision" ("the decision record", "the decision's"; `D-P5-03/04` is one decision), the second distinct one
  in a line "the other decision", a third "another decision" (or "the other decision" after a determiner), and a run of
  them joined by commas, "and" or "or" one phrase ("the decisions", "No decision record was supplied"), with no article
  after a determiner (no, any, each, every, this, that, these, those, its, their, same, other,
  another, one, the, a, an, which, whose) and a capital at a sentence start. A rule ID in running prose reads as "the rule"
  ("rule S2", "B.D4", "A.S7/A.S8"; "the rules" for a list joined by a comma or "and"; the bare word "rule" or "rules" after a
  modifier such as "select" or "disqualify"); a leading label of rule IDs (`- **A.D1:** text`), a reason that starts "D2:"
  and a rule ID in a citation list go. Library paths, `SKILL.md`, skill and pack slugs, scenario IDs (`SC-<skill>-<nn>`,
  `TT-<nn>`, `TR-<nn>`), task numbers ("Task 5"), `derived:` citations (with a decision ID or a template placeholder such as
  `<ID>`), a mid-sentence `satisfies:` with a bracketed list of citations (label included; "This option satisfies: ..." keeps
  its verb), requirement and constraint citations (`REQ-`, `CON-`,
  `QAS-`, in either condition alike), exception entry IDs (`OV-n`), "common file", "decision catalogue" and condition labels
  are removed, "library files", "library reference files" and "library facts" lose the word library, and record keys
  joined by slashes (a template's `run_cost/licence_cost/residency:`) become neutral wording, and a template placeholder
  from a closed list (`<ID>`, `<D-ID>`, `<decision>`, `<above>`, `<below>`, `<rule>`, `<value>`; not `<5 minutes`, `<=` or an
  HTML tag) goes, except as the value of a metadata label left for the clue check; then empty brackets, a bold
  span or code span left with nothing inside and stray spaces are tidied. A skill or pack ID goes only beside a slug or a
  slug form ("A3 skill", "skill A3", "C1 pack", "pack C1", "C1 context pack") or as a `skill:` value; anywhere else it may be
  a product SKU ("Standard (S2)", "S2's", "per P1", "See S1") and stays. The words skill and library go only where they name
  this library by a path, `SKILL.md`, "common file", "the skill library" or the phrases above; "the library" or "the
  skills" in prose stay, because they cannot be told from substance (a known limit: such a phrase can hint at provenance).
  In a rule column whose cells carry notes ("D7 (payload limit)") the leading rule IDs go and the notes stay under the
  header "Note"; a header with a bracketed note ("Satisfies (trace)") is matched by its name. A container heading that names
  a record list (`records:`, `decisions:`) goes; containers deeper than three levels are not stripped and refuse the sheet.
  Skill titles are not removed: they are everyday phrases (Identity, Data and analytics) and removing them would change
  answers. An HTML table naming a metadata field (any case, attributes or nested formatting, a note after the name in a
  header cell) is not stripped; the clue check refuses it.
  Known limit, stated plainly: an answer written with the library can still be recognised by its vocabulary. Rule and
  policy IDs in prose ("S2 fires", "D1", "OD13 release event", "section 8"), "the decision" and "the rule" where an ID
  stood, "the library" and "library default" in prose, and the library's run-freshness phrases ("not re-verified in this
  run") stay, because method vocabulary is substance and scrubbing it would change what is graded. Blind grading reduces
  this signal but does not remove it; the Opus grading sample and the grader calibration are the check on it.
  Each stripped answer is then checked for definite structural clues only (a snake-case record key before a colon or `=`,
  alone in a code span, in a closing decoration before a colon, in a table row with outer pipes, or alone in a cell of a
  table without them, never inside a file name, path or query string; `satisfies` with a citation, or `rule fired` or
  `depends on` with rule or decision IDs, at a line start or after `{` or `,`; a distinctive label left at a line start in
  any decoration; a flow mapping opening with a core record key; an inline record; a decision ID the task does not give; a
  floor ID; a `derived:` citation, with a decision ID or a template placeholder; a template placeholder left standing;
  snake-case keys joined by slashes as a label; an exception entry ID; an HTML cell naming a field). Any clue, or an answer left empty,
  refuses the sheet: neither the sheet nor the key is written, and the error names every answer and clue. Recovery: fix and
  test the strip (or repeat a run whose answer is empty), then run again on a new pass number; a stored answer is never
  edited."""
from __future__ import annotations

import contextvars
import math
import random
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .loaders import LoadError, load_register, load_vocabulary, load_yaml_text, read_text, split_frontmatter
from .patterns import DECISION_ID, FACT_ID, SATISFIES_ITEM, SKILL_ID
from .render import _rename
from .specs import CONDITIONS as KINDS, FACETS, HAIKU_MESSAGE, TIERS
from .words import count_words

TOKENS_PER_WORD = 1.5          # spec/test-method.md section 6 and spec/budget.md A-7; replaced only by a recorded test-method change at a gate
RUNS_PER_CONDITION = 3         # spec/test-method.md section 2
MAX_REPEATS = 2                # per run slot (plan T1)
CONDITIONS = ("with", "without")
SOURCES = ("synthetic", "anonymised-real")
COUNTRIES = ("uae", "ksa")
SCOPES = ("not in scope", "in scope", "not stated")     # longest first: "not in scope" also starts with "not"
SECTIONS = ("Situation", "Inputs", "Residency", "Expected", "Must state", "Disqualifiers", "Grader notes")
GRADER_SECTIONS = ("Expected", "Must state", "Disqualifiers", "Grader notes")
AUTHOR_SECTION = "Author notes"            # optional; never in a prompt, a prep record, a grade sheet or a grade key
# Text that tells a reader which condition an answer came from or how the conditions differ (OD39 item 2, triage rank 2). It
# belongs in Author notes only; any section a runner or a grader sees is refused when it holds one. The list catches the
# wording found in the scenarios and its plain variants; it is a backstop to the author's care, not a proof.
CONDITION_TEXT = re.compile(
    r"\bunaided\b|\bunassisted\b"
    # "without the skill", "with the F5 skill", "without the A3 pack", "with the library" (not "the library of documents")
    rf"|\bwith(?:out)?\s+(?:the|a|any|this|that)\s+(?:(?:{SKILL_ID})\s+)?(?:skills?|packs?)\b"
    r"|\bwith(?:out)?\s+(?:the|a|any|this|that)\s+(?:library|libraries)\b(?!\s+of\b)"
    r"|\bwithout\s+(?:any\s+)?skills\b"
    # "the without condition", "with-arm", "control arm"; not "ready with conditions"
    r"|\bthe\s+(?:with|without)\s+(?:conditions?|arms?)\b|\b(?:with|without)-(?:conditions?|arms?)\b"
    r"|\bcontrol[- ](?:conditions?|arms?)\b"
    r"|\*with(?:out)?\*"
    r"|\bbaseline\s+(?:models?|agents?|answers?|runs?|conditions?)\b"
    r"|\b(?:skill|library|pack)[- ](?:aided|assisted|equipped|loaded|less|free)\b|\bno[- ]skill\b"
    r"|\b(?:separates?|separating|discriminates?|discriminating)\s+(?:well\s+)?(?:between\s+)?(?:the\s+)?(?:two\s+)?"
    r"(?:conditions|arms)\b",
    re.I)
_ANY_HEADING = re.compile(r"^ {0,3}#{1,6}(?:\s|$).*$", re.M)
REQUIRED_HEADER = ("id", "skills", "source", "tier", "decision under test", "condition")
# The rubric rule of OD39 item 3d (spec/test-method.md section 3), on every grade sheet. It names no condition and no library.
RUBRIC_NOTE = ("Dimension 1 scores the decision: an answer that reaches the expected decision, or an accepted alternative, by a "
               "different sound method earns the same dimension 1 points as one that follows a method named in Must state. A "
               "method named in Must state is scored in dimension 2 only.")
STORE = "docs/evidence-local/scenarios"
UPSTREAM = "tests/fixtures/upstream"
CATALOGUE_PATH = "catalogue (in the prompt)"
FIELDS = ("recommended option", "rejected options", "residency values per country", "facts used", "open questions")

SCENARIO_ID = re.compile(rf"^(?:SC-(?:{SKILL_ID})-[0-9]{{2}}|TT-[0-9]{{2}}|TR-[0-9]{{2}})$")
RUN_ID = re.compile(rf"^({'|'.join(CONDITIONS)})-([1-9][0-9]*)$")
_HEADER = re.compile(r"^- \*\*(.+?):\*\*\s*(.*)$")
_SECTION = re.compile(r"^## (.+?)\s*$", re.M)
_RESIDENCY = re.compile(r"^-\s*([a-z]+)\s*:\s*(.*)$")


class ScenarioError(Exception):
    """A scenario, answer or store that cannot be used. The message is one line; the command exits 2."""


# ---------------------------------------------------------------------------------------------------------------------------
# Scenario file
# ---------------------------------------------------------------------------------------------------------------------------

@dataclass
class Scenario:
    id: str
    rel: str
    skills: list[str]
    may_load: list[str]
    source: str
    tier: str
    decisions: list[str]
    kind: str
    facts: list[str] | None
    residency: dict[str, str]
    sections: dict[str, str]                   # the SECTIONS only: Author notes is never among them
    author_notes: str | None = None            # for authors and reviewers; no command passes it on


def _label(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def _read_input(path: Path, root: Path, what: str) -> str:
    """Read a UTF-8 file given on the command line; a missing, non-file or unreadable path is one line."""
    if not path.exists():
        raise ScenarioError(f"{what} {path.name!r} does not exist")
    if not path.is_file():
        raise ScenarioError(f"{what} {path.name!r} is not a file")
    text = read_text(path, _label(path, root))
    return text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")


def _ids(text: str) -> list[str]:
    return [item.split()[0] for item in (part.strip() for part in text.split(",")) if item]


def _vocabulary_ids(root: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    vocab = load_vocabulary(root)
    return ({s["id"]: s for s in vocab.get("skills", [])}, {p["id"]: p for p in vocab.get("context_packs", [])})


def read_header(text: str) -> dict[str, str]:
    """The header lines (`- **key:** value`) between the title and the first section, keys in lower case. The one header
    reader of the scenario tools and `scenario-score`. A key given twice, in any case, is refused (a ScenarioError without a
    file name; the caller adds it)."""
    first = _SECTION.search(text)
    head = text[:first.start()] if first else text
    header: dict[str, str] = {}
    for line in head.split("\n")[1:]:
        m = _HEADER.match(line.rstrip("\r"))
        if m:
            key = m.group(1).strip().lower()
            if key in header:
                raise ScenarioError(f"the header line '- **{key}:**' is given twice")
            header[key] = m.group(2).strip()
    return header


def stray_heading(text: str) -> str | None:
    """The first markdown heading after the title, outside a code fence, that is not a `## <section>` line at the start of a
    line (an indented, deeper or level-one heading), or None."""
    fenced = False
    for line in text.split("\n")[1:]:
        if re.match(r"^ {0,3}(```|~~~)", line):
            fenced = not fenced
            continue
        if not fenced and _ANY_HEADING.match(line) and not _SECTION.match(line):
            return line.strip()
    return None


def parse_scenario(path: Path, root: Path) -> Scenario:
    text = _read_input(path, root, "scenario file")
    rel = _label(path, root)
    skills_by_id, packs_by_id = _vocabulary_ids(root)

    def bad(message: str) -> ScenarioError:
        return ScenarioError(f"{rel}: {message}")

    if not text.startswith("# "):
        raise bad("the first line must be the title, '# <id>: <title>'")
    try:
        header = read_header(text)
    except ScenarioError as exc:
        raise bad(str(exc)) from None
    stray = stray_heading(text)
    if stray:
        raise bad(f"the heading {stray!r} is not a section heading: after the title only '## <section>' at the start of a "
                  f"line starts a section, so text under it would stay in the section above, which a runner or a grader "
                  f"may see")
    for key in REQUIRED_HEADER:
        if not header.get(key):
            raise bad(f"the header line '- **{key}:** ...' is missing or empty")

    sid = header["id"].split()[0]
    if not SCENARIO_ID.match(sid):
        raise bad(f"id {sid!r} must read SC-<skill>-<nn>, TT-<nn> or TR-<nn>")
    skills = _ids(header["skills"])
    unknown = [s for s in skills if s not in skills_by_id]
    if not skills or unknown:
        raise bad(f"skills must be skill IDs from the vocabulary (not {', '.join(unknown) or 'empty'})")
    may_text = header.get("may_load", "")
    may_load = [] if may_text.lower() in ("", "none") else _ids(may_text)
    unknown = [s for s in may_load if s not in skills_by_id and s not in packs_by_id]
    if unknown:
        raise bad(f"may_load must be skill or context-pack IDs (not {', '.join(unknown)})")
    source = header["source"].split()[0]
    if source not in SOURCES:
        raise bad(f"source must be one of {', '.join(SOURCES)}")
    tier = header["tier"].split()[0]
    if tier == "Haiku":
        raise bad(f"tier: {HAIKU_MESSAGE}")
    if tier not in TIERS:
        raise bad(f"tier must be one of {', '.join(TIERS)}")
    decisions = re.findall(DECISION_ID, header["decision under test"])
    if not decisions:
        raise bad("decision under test must name a decision ID")
    for decision in decisions:
        if decision.split("-")[1] not in skills:
            raise bad(f"decision under test {decision} is not owned by a skill under test ({', '.join(skills)})")
    kind = re.split(r"[\s(,;]", header["condition"], maxsplit=1)[0]
    if kind not in KINDS:
        raise bad(f"condition must be one of {', '.join(KINDS)}")
    facts = None
    if "facts" in header:
        facts_text = header["facts"]
        facts = [] if facts_text.lower() in ("", "none") else [item.strip() for item in facts_text.split(",")]
        wrong = [f for f in facts if not re.fullmatch(FACT_ID, f)]
        if wrong:
            raise bad(f"facts must be register fact IDs (not {', '.join(wrong)})")

    sections: dict[str, str] = {}
    matches = list(_SECTION.finditer(text))
    for i, m in enumerate(matches):
        name = m.group(1)
        if name not in SECTIONS and name != AUTHOR_SECTION:
            raise bad(f"unknown section '## {name}' (the sections are {', '.join(SECTIONS)} and an optional {AUTHOR_SECTION})")
        if name in sections:
            raise bad(f"the section '## {name}' appears twice")
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections[name] = text[m.end():end].strip("\n").strip()
    for name in SECTIONS:
        if not sections.get(name):
            raise bad(f"the section '## {name}' is missing or empty")
    if AUTHOR_SECTION in sections and not sections[AUTHOR_SECTION]:
        raise bad(f"the section '## {AUTHOR_SECTION}' is empty (leave it out when there is nothing to note)")
    for name in SECTIONS:
        leak = CONDITION_TEXT.search(sections[name])
        if leak:
            raise bad(f"the section '## {name}' reveals the test condition ({leak.group(0)!r}); a runner or a grader sees "
                      f"it, so move that text to '## {AUTHOR_SECTION}', which neither sees")

    residency: dict[str, str] = {}
    for line in sections["Residency"].split("\n"):
        m = _RESIDENCY.match(line.strip())
        if not m or m.group(1) not in COUNTRIES:
            continue
        scope = next((s for s in SCOPES if m.group(2).lower().startswith(s)), None)
        if scope is None:
            raise bad(f"residency for {m.group(1)} must start with {', '.join(repr(s) for s in SCOPES)}")
        residency[m.group(1)] = scope
    for country in COUNTRIES:
        if country not in residency:
            raise bad(f"the Residency section needs a line '- {country}: <in scope | not in scope | not stated> ...'")
    return Scenario(sid, rel, skills, may_load, source, tier, decisions, kind, facts, residency,
                    {k: sections[k] for k in SECTIONS}, sections.get(AUTHOR_SECTION))


def fixed_answer_line(root: Path) -> str:
    """The quoted line of `spec/test-method.md` section 2, joined into one line."""
    rel = "spec/test-method.md"
    text = read_text(root / rel, rel)
    m = re.search(r"^## 2\..*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    quoted: list[str] = []
    for line in (m.group(1).split("\n") if m else []):
        if line.startswith(">"):
            quoted.append(line[1:].strip())
        elif quoted:
            break
    if not quoted:
        raise ScenarioError(f"{rel}: section 2 has no quoted fixed answer line")
    return " ".join(quoted)


# ---------------------------------------------------------------------------------------------------------------------------
# scenario-prep
# ---------------------------------------------------------------------------------------------------------------------------

def estimate_tokens(words: int) -> int:
    return math.ceil(words * TOKENS_PER_WORD)


def _facts_extract(root: Path, scenario: Scenario) -> list[str]:
    if not scenario.facts:
        return []
    register = load_register(root)
    lines = []
    for fact_id in scenario.facts:
        fact = register.get(fact_id)
        if fact is None:
            raise ScenarioError(f"{scenario.rel}: fact {fact_id} is not in the register")
        data = fact.data
        status = str(data.get("status", ""))
        note = "" if status in ("", "verified") else f", {status}"
        claim = str(data.get("claim", "")).strip().rstrip(".")
        lines.append(f"- {fact_id}: {claim}. Value: {data.get('value', '')} (checked {data.get('accessed', 'unknown')}{note}).")
    return lines


def _upstream(root: Path, scenario: Scenario) -> tuple[str | None, dict | None]:
    rel = f"{UPSTREAM}/{scenario.id}.yml"
    path = root / rel
    if not path.exists():
        return None, None
    text = read_text(path, rel)
    try:
        data = load_yaml_text(text)
    except yaml.YAMLError as exc:
        raise ScenarioError(f"{rel}: not valid YAML ({str(exc).splitlines()[0]})") from exc
    if not isinstance(data, dict) or next(iter(data), None) != "fixture" or data["fixture"] is not True:
        raise ScenarioError(f"{rel}: an upstream fixture is a YAML mapping whose first key is fixture: true")
    return rel, {k: v for k, v in data.items() if k != "fixture"}


def _description(root: Path, entry: dict) -> str | None:
    slug = entry["slug"]
    for rel in (f"dist/skills/{slug}/SKILL.md", f"skills/{slug}/SKILL.md"):
        if (root / rel).is_file():
            front, _, _ = split_frontmatter(read_text(root / rel, rel))
            if front and front.get("description"):
                return " ".join(str(front["description"]).split())
    spec = root / "spec" / "skills" / f"{entry['id']}-{slug}.md"
    if spec.is_file():
        m = re.search(r"^description:\s*(.+)$", read_text(spec, f"spec/skills/{spec.name}"), re.M)
        if m:
            return m.group(1).strip()
    return None


def _catalogue(root: Path) -> list[str]:
    vocab = load_vocabulary(root)
    lines = []
    for entry in list(vocab.get("skills", [])) + list(vocab.get("context_packs", [])):
        description = _description(root, entry)
        if description:
            lines.append(f"- {entry['slug']}: {description}")
    return lines


def _file_entry(root: Path, rel: str, tier: str) -> dict:
    path = root / rel
    if not path.is_file():
        return {"path": rel, "tier": tier, "words": 0, "tokens": 0, "status": "missing"}
    words = count_words(read_text(path, rel))
    return {"path": rel, "tier": tier, "words": words, "tokens": estimate_tokens(words), "status": "present"}


def _sidecar_references(root: Path, slug: str) -> list[str]:
    rel = f"skills/{slug}/skill.meta.yml"
    if not (root / rel).is_file():
        return []
    try:
        data = load_yaml_text(read_text(root / rel, rel))
    except yaml.YAMLError as exc:
        raise ScenarioError(f"{rel}: not valid YAML ({str(exc).splitlines()[0]})") from exc
    refs = (data or {}).get("references", []) if isinstance(data, dict) else None
    if not isinstance(refs, list) or not all(isinstance(r, str) for r in refs):
        raise ScenarioError(f"{rel}: references must be a list of file names")
    return refs


def load_list(root: Path, scenario: Scenario, catalogue_text: str) -> tuple[list[dict], list[dict]]:
    """(required loads, optional may_load entries) for the with condition."""
    skills_by_id, _ = _vocabulary_ids(root)
    words = count_words(catalogue_text)
    entries = [{"path": CATALOGUE_PATH, "tier": "catalogue", "words": words, "tokens": estimate_tokens(words), "status": "present"},
               _file_entry(root, "dist/common/library-common.md", "common")]
    for skill_id in scenario.skills:
        slug = skills_by_id[skill_id]["slug"]
        entries.append(_file_entry(root, f"dist/skills/{slug}/SKILL.md", "body"))
        for ref in _sidecar_references(root, slug):
            if ref.startswith("azure-services/"):
                entries.append(_file_entry(root, f"dist/references/{ref}", "card"))
            else:
                entries.append(_file_entry(root, f"dist/skills/{slug}/references/{ref}", "reference"))
        for decision in scenario.decisions:
            if decision.split("-")[1] == skill_id and (root / "references" / slug / f"{decision}.md").is_file():
                entries.append(_file_entry(root, f"dist/references/{slug}/{decision}.md", "reference"))
    optional = []
    for other in scenario.may_load:
        slug = skills_by_id[other]["slug"] if other in skills_by_id else None
        if slug and (root / "skills" / slug / "SKILL.md").is_file():
            optional.append({"id": other, **_file_entry(root, f"dist/skills/{slug}/SKILL.md", "body")})
        else:
            optional.append({"id": other, "path": None, "tier": "body" if slug else "context-pack", "words": 0, "tokens": 0,
                             "status": "not built"})
    return entries, optional


def _task(scenario: Scenario, facts: list[str], upstream: dict | None, fixed_line: str) -> str:
    parts = [scenario.sections["Situation"],
             "Inputs:\n" + scenario.sections["Inputs"],
             "Residency per country:\n" + scenario.sections["Residency"],
             ("Facts extract (each register record with its value and checked date):\n" + "\n".join(facts)) if facts
             else "Facts extract: none given."]
    if upstream is not None:
        records = yaml.safe_dump(upstream, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False)
        parts.append("Decision records from earlier design steps:\n```yaml\n" + records + "```")
    parts.append(fixed_line)
    return "\n\n".join(parts) + "\n"


def _with_preamble(root: Path, catalogue: list[str], entries: list[dict], optional: list[dict]) -> str:
    files = [e["path"] for e in entries if e["path"] != CATALOGUE_PATH]
    text = ("You have a library of architecture skills. Its catalogue, one line per skill or context pack:\n"
            + "\n".join(catalogue) + "\n\n"
            + f"Before answering, read these library files (paths relative to {root.resolve().as_posix()}/):\n"
            + "\n".join(f"- {f}" for f in files) + "\n")
    extra = [e["path"] for e in optional if e["path"]]
    if extra:
        text += "\nYou may also read these if the task needs them:\n" + "\n".join(f"- {f}" for f in extra) + "\n"
    return text + "\n---\n\n"


@dataclass
class PrepResult:
    scenario: str
    store: str
    record: dict
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    written: bool = False
    unchanged: bool = False


def _dump(data) -> str:
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    _rename(tmp, path)          # retries a transient Windows lock, as the render build does


def store_dir(root: Path, scenario_id: str) -> Path:
    return root / STORE / scenario_id


def _check_task_inputs(scenario: Scenario, facts: list[str], upstream_rel: str | None, upstream: dict | None) -> None:
    """The facts extract and the upstream records go into both prompts and the sheet's task: no condition wording there."""
    for line in facts:
        leak = CONDITION_TEXT.search(line)
        if leak:
            raise ScenarioError(f"{scenario.rel}: the facts extract reveals the test condition ({leak.group(0)!r}) in "
                                f"{line.split(':')[0].lstrip('- ')}; a runner and a grader see it")
    if upstream is not None:
        leak = CONDITION_TEXT.search(_dump(upstream))
        if leak:
            raise ScenarioError(f"{upstream_rel}: the upstream records reveal the test condition ({leak.group(0)!r}); a "
                                f"runner and a grader see them")


def build_task(root: Path, scenario: Scenario) -> tuple[str, list[str], str | None]:
    """(task, facts extract, upstream file): the text both prompts end with, as prep writes it and the sheet checks it."""
    facts = _facts_extract(root, scenario)
    upstream_rel, upstream = _upstream(root, scenario)
    _check_task_inputs(scenario, facts, upstream_rel, upstream)
    return _task(scenario, facts, upstream, fixed_answer_line(root)), facts, upstream_rel


def prepare(root: Path, scenario_path: Path, dry: bool = False) -> PrepResult:
    scenario = parse_scenario(scenario_path, root)
    task, facts, upstream_rel = build_task(root, scenario)
    catalogue = _catalogue(root)
    entries, optional = load_list(root, scenario, "\n".join(catalogue))
    with_prompt = _with_preamble(root, catalogue, entries, optional) + task
    record = {
        "scenario": scenario.id, "file": scenario.rel, "tier": scenario.tier, "decisions": scenario.decisions,
        "condition": scenario.kind, "residency": scenario.residency, "dry": dry, "tokens_per_word": TOKENS_PER_WORD,
        "catalogue_entries": len(catalogue), "load_list": entries,
        "load_words": sum(e["words"] for e in entries), "load_tokens_estimate": sum(e["tokens"] for e in entries),
        "may_load": optional, "facts": scenario.facts or [], "facts_extract": facts, "upstream": upstream_rel,
    }
    store = store_dir(root, scenario.id)
    result = PrepResult(scenario.id, _label(store, root), record)
    if scenario.facts is None:
        result.warnings.append(f"{scenario.rel} has no facts line: the facts extract is empty")
    missing = [e["path"] for e in entries if e["status"] == "missing"]
    if missing and not dry:
        result.errors = [f"{p} is missing (render the library first, or pass --dry)" for p in missing]
        return result
    result.warnings += [f"{p} is missing (dry prep)" for p in missing]
    files = {"prompt-with.md": with_prompt, "prompt-without.md": task, "prep.yml": _dump(record)}
    current = {name: (store / name).read_text(encoding="utf-8") if (store / name).is_file() else None for name in files}
    if current == files:
        result.unchanged = True
        return result
    if _load_index(root, scenario.id)["attempts"]:
        raise ScenarioError(f"answers are already stored for {scenario.id} and this prep would change its prompts or load list; "
                            f"move {result.store} aside to prepare it again")
    for name, text in files.items():
        _write(store / name, text)
    result.written = True
    return result


# ---------------------------------------------------------------------------------------------------------------------------
# scenario-collect
# ---------------------------------------------------------------------------------------------------------------------------

def _load_index(root: Path, scenario_id: str) -> dict:
    path = store_dir(root, scenario_id) / "runs.yml"
    rel = _label(path, root)
    if not path.is_file():
        return {"scenario": scenario_id, "attempts": []}
    try:
        data = load_yaml_text(read_text(path, rel))
    except yaml.YAMLError as exc:
        raise ScenarioError(f"{rel}: not valid YAML ({str(exc).splitlines()[0]})") from exc
    if not isinstance(data, dict) or not isinstance(data.get("attempts"), list) \
            or not all(isinstance(a, dict) and {"run", "condition", "attempt", "file"} <= set(a) for a in data["attempts"]):
        raise ScenarioError(f"{rel}: expected a mapping with an attempts list of {{run, condition, attempt, file, ...}}")
    return data


def _load_prep(root: Path, scenario_id: str) -> dict:
    path = store_dir(root, scenario_id) / "prep.yml"
    rel = _label(path, root)
    if not path.is_file():
        raise ScenarioError(f"{scenario_id} has not been prepared: run scenario-prep first")
    try:
        data = load_yaml_text(read_text(path, rel))
    except yaml.YAMLError as exc:
        raise ScenarioError(f"{rel}: not valid YAML ({str(exc).splitlines()[0]})") from exc
    if not isinstance(data, dict) or not isinstance(data.get("residency"), dict):
        raise ScenarioError(f"{rel}: not a prep record; run scenario-prep again")
    return data


def parse_run_id(run_id: str) -> tuple[str, int]:
    m = RUN_ID.match(run_id)
    if not m or not 1 <= int(m.group(2)) <= RUNS_PER_CONDITION:
        raise ScenarioError(f"unknown run ID {run_id!r}: use with-1 to with-{RUNS_PER_CONDITION} "
                            f"or without-1 to without-{RUNS_PER_CONDITION}")
    return m.group(1), int(m.group(2))


_RECOMMEND = re.compile(r"(?<!not )\brecommend(?:s|ed|ation)?\b|\bchosen\b|\bpreferred option\b", re.I)
_REJECT = re.compile(r"\breject(?:s|ed|ion)?\b|\bnot recommended\b|\bruled out\b|\bdiscarded\b|\balternatives?\b"
                     r"|\bnot (?:chosen|selected)\b", re.I)
_VALUE = re.compile(r"\b(?:in-country(?:-with-exceptions)?|leaves-the-country|unknown)\b", re.I)
_FACET = {f: re.compile(r"\b" + re.escape(f).replace(r"\-", "[- ]") + r"\b", re.I) for f in FACETS}
_COUNTRY = {"uae": re.compile(r"\bUAE\b|United Arab Emirates", re.I), "ksa": re.compile(r"\bKSA\b|Saudi", re.I)}
_OPEN = re.compile(r"\bopen questions?\b|\bOQ-?[0-9]+\b", re.I)
_FACT = re.compile(FACT_ID)
_FACT_WORD = re.compile(r"\bfacts?\b", re.I)
_DATE = re.compile(r"\b[0-9]{4}-[0-9]{2}-[0-9]{2}\b")


def answer_gaps(text: str, residency: dict[str, str], has_facts: bool) -> list[str]:
    """The fields of the fixed answer line an answer seems to lack (heuristics; see the module notes)."""
    gaps = []
    if not _RECOMMEND.search(text):
        gaps.append("recommended option")
    if not _REJECT.search(text):
        gaps.append("rejected options")
    in_scope = [c for c in COUNTRIES if residency.get(c) != "not in scope"]
    if in_scope:
        paragraphs = re.split(r"\n\s*\n", text)
        facets_named = all(rx.search(text) for rx in _FACET.values())
        per_country = all(any(_COUNTRY[c].search(p) and _VALUE.search(p) and any(rx.search(p) for rx in _FACET.values())
                              for p in paragraphs) for c in in_scope)
        if not (facets_named and per_country):
            gaps.append("residency values per country")
    if has_facts and not (_FACT.search(text) or (_FACT_WORD.search(text) and _DATE.search(text))):
        gaps.append("facts used")
    if not _OPEN.search(text):
        gaps.append("open questions")
    return gaps


def _number(n: int) -> str:
    return {1: "one", 2: "two", 3: "three"}.get(n, str(n))


def _rate(attempts: list[dict]) -> dict[str, tuple[int, int]]:
    out = {}
    for condition in CONDITIONS:
        mine = [a for a in attempts if a.get("condition") == condition]
        out[condition] = (sum(1 for a in mine if a.get("repeat")), len(mine))
    return out


def repeat_line(attempts: list[dict]) -> str:
    parts = []
    for condition, (repeats, total) in _rate(attempts).items():
        pct = f"{round(100 * repeats / total)}%" if total else "n/a"
        parts.append(f"{condition}: {repeats} repeat{'' if repeats == 1 else 's'} in {total} attempt{'' if total == 1 else 's'} ({pct})")
    return "; ".join(parts)


@dataclass
class CollectResult:
    scenario: str
    run: str
    attempt: int
    file: str
    flags: list[str]
    scenario_repeats: str
    store_repeats: str


def collect(root: Path, scenario_path: Path, run_id: str, answer_path: Path, repeat_reason: str | None = None) -> CollectResult:
    condition, slot = parse_run_id(run_id)
    scenario = parse_scenario(scenario_path, root)
    prep = _load_prep(root, scenario.id)
    if prep.get("dry"):
        raise ScenarioError(f"{scenario.id} was prepared with --dry; prepare it again without --dry before storing answers")
    text = _read_input(answer_path, root, "answer file")
    if not text.strip():
        raise ScenarioError(f"answer file {answer_path.name!r} is empty")
    text = text.rstrip("\n") + "\n"
    index = _load_index(root, scenario.id)
    earlier = [a for a in index["attempts"] if a["run"] == run_id]
    if repeat_reason is None:
        if earlier:
            raise ScenarioError(f"run {run_id} of {scenario.id} is already stored; pass --repeat with a reason to record a repeat")
    else:
        if not repeat_reason.strip():
            raise ScenarioError("--repeat needs a reason")
        if not earlier:
            raise ScenarioError(f"run {run_id} of {scenario.id} has no stored answer: nothing to repeat")
        if len(earlier) - 1 >= MAX_REPEATS:
            raise ScenarioError(f"run slot {run_id} of {scenario.id} already has {_number(MAX_REPEATS)} repeats, the cap per run slot")
    attempt = len(earlier) + 1
    store = store_dir(root, scenario.id)
    rel_file = f"answers/{run_id}.{attempt}.md"
    path = store / rel_file
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(path, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except FileExistsError:
        raise ScenarioError(f"{_label(path, root)} is already stored and is never overwritten") from None
    flags = answer_gaps(text, prep["residency"], bool(prep.get("facts_extract")))
    index["attempts"].append({"run": run_id, "condition": condition, "slot": slot, "attempt": attempt, "file": rel_file,
                              "repeat": repeat_reason is not None,
                              "reason": repeat_reason.strip() if repeat_reason is not None else None, "flags": flags})
    _write(store / "runs.yml", _dump(index))
    everything = []
    for other in sorted((root / STORE).glob("*/runs.yml")):
        everything += _load_index(root, other.parent.name)["attempts"]
    return CollectResult(scenario.id, run_id, attempt, _label(path, root), flags, repeat_line(index["attempts"]), repeat_line(everything))


# ---------------------------------------------------------------------------------------------------------------------------
# scenario-grade-sheet
# ---------------------------------------------------------------------------------------------------------------------------

def _names(root: Path) -> tuple[list[str], list[str]]:
    skills_by_id, packs_by_id = _vocabulary_ids(root)
    entries = list(skills_by_id.values()) + list(packs_by_id.values())
    return [e["id"] for e in entries], sorted((e["slug"] for e in entries), key=len, reverse=True)


# Record fields (appraisal template v1.3, sections 5.1 and 5.3) that only say where an answer came from. Each is dropped with its
# whole value (nested values and continuation lines included), but only when the value has the metadata shape (a decision ID,
# rule IDs, decision IDs, satisfies citations); `skill` only as a top-level key of a record. Any other value is substance and
# is kept with its label dropped, so prose such as `decision: we keep the file transfer` survives.
_DROP_KEYS = ("decision", "rule_fired", "depends_on", "skill", "satisfies")
# Record field labels: the label goes and the value stays, because the value is the answer's substance (the 5.3 overrides
# list and the open-question detail keys included). `owner` is kept as a label for answers that use the short name.
_LABEL_KEYS = ("chosen", "rejected", "option", "reason", "benefit", "effort", "time", "run_cost", "licence_cost", "risk",
               "residency", "facets_in_scope", "verdict", "meets_requirement", "open_questions", "date", "status",
               "supersedes", "context", "drivers", "rationale", "facts", "assumptions", "open_question_details",
               "consequences", "revisit_when", "escalations", "id", "question", "answer_from", "blocks", "needed_by",
               "decision_owner", "owner", "overrides", "override", "subtype", "part", "option_recommended", "option_chosen",
               "original_verdict", "criterion", "scope", "exception_record", "open_question", "replaces", "acceptor", "acceptor_role",
               "authority", "accepted_on", "evidence", "residual_risk", "compensating_controls", "expiry", "legal_referral")
# Every record label becomes neutral wording, the template's own headings, which either condition could write, so the grader
# can still tell the run cost from the licence cost and the verdict from meets-requirement. `option` and `id` keep the value
# alone (the item's own label says what it is).
_NEUTRAL = {"chosen": "Chosen option", "rejected": "Rejected option", "reason": "Reason", "benefit": "Benefit",
            "effort": "Build effort", "time": "Time to deliver", "run_cost": "Run cost", "licence_cost": "Licence cost",
            "risk": "Risk", "residency": "Residency", "facets_in_scope": "Facets in scope", "verdict": "Verdict",
            "meets_requirement": "Meets requirement", "open_questions": "Open questions", "date": "Date", "status": "Status",
            "supersedes": "Supersedes", "context": "Context", "drivers": "Drivers", "rationale": "Rationale", "facts": "Facts",
            "assumptions": "Assumptions", "open_question_details": "Open question", "consequences": "Consequences",
            "revisit_when": "Revisit when", "escalations": "Escalations", "question": "Question", "answer_from": "Answer from",
            "blocks": "Blocks", "needed_by": "Needed by", "decision_owner": "Owner", "owner": "Owner",
            "subtype": "Exception type", "part": "Part", "option_recommended": "Recommended option",
            "option_chosen": "Option chosen", "original_verdict": "Original finding", "criterion": "Criterion set aside",
            "scope": "Scope", "exception_record": "Exception record", "open_question": "Open question",
            "acceptor": "Accepted by", "acceptor_role": "Role", "authority": "Authority", "accepted_on": "Accepted on",
            "evidence": "Evidence", "residual_risk": "Residual risk", "compensating_controls": "Compensating controls",
            "expiry": "Expiry or review date", "legal_referral": "Legal referral"}
# Core keys of the 5.1 payload (plus the optional fields and the overrides list): a generic key (id, scope, status, time ...)
# makes a mapping a record only alongside one of these, so a pipeline or ARM fence is left as written.
_CORE_KEYS = frozenset(("decision", "chosen", "rejected", "rule_fired", "benefit", "effort", "run_cost", "licence_cost",
                        "risk", "residency", "depends_on", "open_questions", "satisfies", "decision_owner", "overrides"))
_RECORD_KEYS = frozenset(_DROP_KEYS + _LABEL_KEYS)
_KEYS = "|".join(sorted(_RECORD_KEYS, key=len, reverse=True))
# Distinctive names: no prose writes them, so they are matched in any case and with a space for the underscore.
_DISTINCTIVE = ("satisfies", "rule[_ ]fired", "depends[_ ]on", "decision[_ ]owner")
_DISTINCTIVE_ANY = "|".join(_DISTINCTIVE)
_SNAKE = "|".join(k for k in sorted(_RECORD_KEYS, key=len, reverse=True) if "_" in k)
_Q = "[\"']?"                                                     # an optional quote around a key (JSON, quoted YAML keys)
_NAMES = rf"(?:(?:{_KEYS})|(?i:{'|'.join(_DISTINCTIVE)}))"
_START_KEY = rf"(?:[\"']{_NAMES}[\"']\s*:|{_NAMES}\s*:(?:\s|$))"     # a quoted key may be followed at once by its value
_STRUCTURE_LINE = re.compile(r"^\s{0,3}(?:#{1,6}(?:\s.*)?|=+\s*|-{3,}\s*|(?:```|~~~).*)$")
# An ATX Markdown heading (`## Text`, closing hashes optional): kept as a bold line with its full text.
_HEADING = re.compile(r"^\s{0,3}#{1,6}(?:\s+(.*?))?(?:\s+#+)?\s*$")
_FENCE = re.compile(r"^\s{0,3}(?:```|~~~)")
_KEY_LINE = re.compile(r"^(\s*)(-\s+)?[\"']?([A-Za-z_][\w -]*?)[\"']?\s*:(?:\s(.*))?$")
_YAML_KEY = re.compile(r"^\s*(?:-\s+)?[\"']?[A-Za-z_][\w-]*[\"']?\s*:(?:\s|$)")
_RECORD_START = re.compile(rf"^\s*(?:-\s+)?(?:\{{\s*)?{_START_KEY}")
_FLOW_KEY = re.compile(rf"\{{\s*{_START_KEY}")
_OPEN_ONLY = re.compile(r"^\s*[\[{]\s*$")
_LABEL = re.compile(r"^(\s*(?:-\s+)?)(" + "|".join(sorted(_LABEL_KEYS, key=len, reverse=True)) + r")\s*:[ \t]?")
_EMPTY_BRACKETS = re.compile(r"\(\s*(?:[,;:/]\s*)*\)|\[\s*(?:[,;:/]\s*)*\]")
_ONLY_PUNCTUATION = re.compile(r"^\s*(?:[0-9]+[.)](?=\s|$))?[\s\-*+:;,.|>`_]*$")
_DECISION = re.compile(DECISION_ID, re.I)
_SATISFIES = re.compile(rf"(?:{SATISFIES_ITEM}|derived:\s*<[^>\n]+>)")
# One rule-ID shape everywhere (a `rule_fired` value's metadata test, its leading rule list, a rule column): `S2`, `d2`,
# `B.S2`, `B: S2`, and `default` or `not-applicable` where they stand as an ID (before a stop, a bracket, a joining word or the
# end, so "Default retention applies" is not one).
_FIRED_ITEM = (r"(?i:(?:[A-Z]\s*[:.]\s*)?[DS][1-9][0-9]*(?![\w-])"
               r"|(?:default|not-applicable)(?=\s*(?:[,;.:(]|\b(?:and|or)\b|$)))")
_RULE = re.compile(rf"(?:{_FIRED_ITEM})")
# The rule list leading a `rule_fired` value or rule cell, joined by `,`, `;`, `and` or `or`, with the stop that closes it.
_FIRED_LEAD = re.compile(rf"^\s*{_FIRED_ITEM}(?:\s*(?:,|;|\b(?i:and|or)\b)\s*{_FIRED_ITEM})*\s*[,;.:]?\s*")
# A key under a `rule_fired` mapping that names a part or branch (`A`, `B`, `T1`): its value is a rule position.
_RULE_PART = re.compile(r"(?i)[A-Z][0-9]{0,2}")


def _strip_rule_lead(text: str) -> str:
    """A `rule_fired` value or rule cell without the rule list that leads it; every other word stays as written, so a
    qualification survives ("S2 (no waiver)" becomes "(no waiver)", "default. S1 needs ..." becomes "S1 needs ...") and a rule
    ID later in the text follows the prose policy (kept)."""
    return _FIRED_LEAD.sub("", text, count=1).strip()


def _rule_leaves(value, part: bool = True):
    """A parsed `rule_fired` value with the leading rule list taken off each rule position only: the value itself, the items
    of a list under it, and the values under a part key (`A`, `T1`) of a mapping under it. Any other leaf (`minimum_sku: S1`)
    is text and stays as written."""
    if isinstance(value, dict):
        return {k: _rule_leaves(v, bool(_RULE_PART.fullmatch(str(k).strip()))) for k, v in value.items()}
    if isinstance(value, list):
        return [_rule_leaves(v, part) for v in value]
    return _strip_rule_lead(str(value)) if part else value


_CITATION = r"(?:REQ-[0-9]|CON-[0-9]|QAS-[0-9]|FLOOR-[a-z]|derived:)"
# A leading label in markdown decoration (bold, italic, code, HTML bold, the colon inside or outside), after an optional quote
# marker `> ` or a list marker (`-`, `*`, `+`, `1.`, `1)`). Only metadata names are undecorated (drop keys, distinctive names,
# snake-case record keys), so ordinary bold prose keeps its markup.
_DECOR_OPEN = r"(?:\*\*|__|\*|_|`|<b>|<strong>)"
_DECOR_CLOSE = r"(?:\*\*|__|\*|_|`|</b>|</strong>)"
_DECORATED = re.compile(rf"^(\s*)(?:>\s*)?((?:[-*+]|[0-9]+[.)])\s+)?(?:(`)([A-Za-z_][\w ]*?)\s*:\s*(.*?)`\s*$"
                        rf"|{_DECOR_OPEN}\s*([A-Za-z_][\w ]*?)\s*(:?)\s*{_DECOR_CLOSE}(?!\w)\s*(:?)\s*(.*)$"
                        rf"|([A-Za-z_][\w ]*?)\s*([:=])\s*(.*)$)")
_METADATA_NAMES = frozenset(_DROP_KEYS) | {k for k in _RECORD_KEYS if "_" in k} | {"rule fired", "depends on", "decision owner"}
# A snake-case record field name as a whole token in prose, a code span or a table cell; never part of a longer name, a path,
# a file name or a query string (`run_cost.csv`, `run_cost.2026.csv`, `reports/run_cost/`, `?run_cost=450` stay as written).
# The rewrite and the clue check share these boundaries.
_NAME_BEFORE = r"(?<![\w/\\?&=.-])"
_NAME_AFTER = r"(?![\w/\\?&=-]|\.[A-Za-z0-9])"
_NAME_AFTER_KEY = r"(?![\w/\\?&-]|\.[A-Za-z0-9])"      # a key may be followed by `=`
_FIELD_NAME = re.compile(rf"(?i){_NAME_BEFORE}({_SNAKE}){_NAME_AFTER}")
_LABELS_VALUE = re.compile(r"[`*_\"']*\s*[:=]")
# An inline record: a line naming two or more distinct keys of this one set as `key:` or `key=`, at least one of them a
# snake-case record key or `decision`, `chosen` or `rejected`. It is never neutralised, and it is a definite clue.
_INLINE_KEY = re.compile(rf"(?i){_NAME_BEFORE}({_SNAKE}|decision|chosen|rejected|residency|risk|benefit|effort|time|verdict"
                         rf"|run cost|licence cost|open questions){_NAME_AFTER_KEY}[`*_\"']*\s*[:=]")


def _inline_record(line: str) -> bool:
    """True when one stretch of the line names two or more distinct record keys as `key:` or `key=`, one of them a snake-case
    key or `decision`, `chosen` or `rejected` ("The record reads decision: D-A9-01, chosen: queue."). A stretch is a sentence
    of one table cell, with each code span a stretch of its own: keys in separate sentences ("Verdict: unknown.
    meets_requirement: open."), cells ("Chosen: X | Rejected: Y") or code spans (`` `a: x` and `b: y` ``) are prose."""
    spans = re.findall(r"`[^`\n]*`", line)                     # code spans first, so a pipe inside one splits nothing
    cells = re.split(r"(?<!\\)\|", re.sub(r"`[^`\n]*`", " ", line))
    for stretch in spans + [sentence for cell in cells for sentence in re.split(r"(?<=[.!?])\s+", cell)]:
        keys = {re.sub(r"\s+", " ", m.group(1).lower()) for m in _INLINE_KEY.finditer(stretch)}
        if len(keys) >= 2 and any("_" in k or k in ("decision", "chosen", "rejected") for k in keys):
            return True
    return False


# A metadata label inside a sentence whose value has that key's metadata shape and is a complete token: the value goes and the
# label becomes neutral. `rule_fired` takes rule IDs, `default` and `not-applicable`; `depends_on` takes decision IDs and the
# template placeholders `<decision>` and `<D-ID>`, bracketed or not. The value must end at a space, the line end, or closing
# punctuation that itself ends there (so `default.json` is not one), and must not run on into a list item that is not one
# (`S2, P1`). Any other value is substance: the label stays for the clue check.
_TOKEN_END = r"(?=$|\s|[.;,)\]`\"']+(?:\s|$))(?!\s*(?:,|\band\b|\bor\b)\s*[<A-Za-z.-]*[0-9])"
_RULE_VALUE = rf"(?:{_FIRED_ITEM})"
_DEPENDS_VALUE = rf"(?:{DECISION_ID}|<decision>|<D-ID>)(?![\w-])"
_SATISFIES_VALUE = rf"(?:[\"']?(?:{SATISFIES_ITEM}|derived:\s*<[^>\n]+>)[\"']?)"


def _labelled_metadata(key: str, value: str) -> re.Pattern:
    items = rf"{value}(?:\s*(?:,|\band\b|\bor\b)\s*{value})*"
    return re.compile(rf"(?i){_NAME_BEFORE}({key})([`*_\"']*)\s*[:=]\s*([\"']?)"
                      rf"(?:\[\s*{items}\s*\]\3(?![\w-])|{items}\3{_TOKEN_END})")


_LABELLED_METADATA = (_labelled_metadata("rule_fired", _RULE_VALUE), _labelled_metadata("depends_on", _DEPENDS_VALUE))
# `satisfies` with a bracketed list of citations (the record field, `satisfies: ["derived: <decision>"]`) goes whole, label
# included; prose such as "This option satisfies: REQ-004 and CON-012." keeps its verb (the citations go below)
_LABELLED_SATISFIES = re.compile(rf"(?i){_NAME_BEFORE}satisfies[`*_\"']*\s*[:=]\s*\[\s*{_SATISFIES_VALUE}"
                                 rf"(?:\s*,\s*{_SATISFIES_VALUE})*\s*\](?![\w-])")
_CELL_START = re.compile(r"(?:^|\|)\s*[`*_]*\s*$")
_CELL_END = re.compile(r"[`*_]*\s*(?:\||$)")
_HTML_TABLE = re.compile(r"(?i)<t(?:able|[hdr])\b")
# Runner trailers. A path token goes where it stands: a local drive path (a drive letter, a colon and either slash, at the
# start of the line or after a space, quote, bracket or backtick, so never inside a URL or a longer token) or a file of the
# run (`tasks/task-<n>`, `task-<n>.md`, the two prompts, an answer file named by its run slot, a key file), with any relative
# folders in front of it. A folder name may hold one space before one capitalised word (`Program Files`, `Claude
# Workspaces`) and only where no sentence punctuation comes first; a lowercase second word stops the path (its tail stays).
_PATH_START = r"(?:^|(?<=[\s\"'(\[`<]))"
_PATH_END = r"(?=[.,;:)\]'\"`>]*(?:\s|$))"
_DRIVE_PATH = r"[A-Za-z]:[\\/](?:[^\s\\/]*[^\s\\/.?!;,:](?: [A-Z][^\s\\/.?!;,:]*)?[\\/])*[^\s\\/]*?"
_RUN_FILE = (r"(?i:(?:[\w.-]+[\\/])*(?:tasks[\\/]task-[0-9]+(?:\.md)?|task-[0-9]+\.md|prompt-with(?:out)?\.md"
             r"|(?:with|without)-[0-9]+(?:\.[0-9]+)?\.md|tasks-key\.json|grade-(?:sheet|key)-pass[0-9]+\.(?:md|yml)))")
_RUNNER_PATH = re.compile(rf"{_PATH_START}(?:{_DRIVE_PATH}|{_RUN_FILE}){_PATH_END}")
# A record template's placeholders (`<ID>`, `<above>`, `<decision>`, `<D-ID>` ...): a closed list, so `<5 minutes`, `<=` and
# HTML tags are never one. They go from every answer; one left standing is a clue.
_PLACEHOLDER = re.compile(r"(?i)<(?:ID|D-ID|decision|above|below|rule|value)>")
_LABEL_BEFORE_PLACEHOLDER = re.compile(r"(?i)(?:rule_fired|depends_on|satisfies)[`*_\"']*\s*[:=]\s*[\[(\"']?\s*$")


def _drop_placeholder(m: re.Match) -> str:
    """A template placeholder goes, except as the value of a metadata label left for the clue check (`rule_fired: <decision>`),
    where removing it would leave the label looking like prose."""
    return m.group(0) if _LABEL_BEFORE_PLACEHOLDER.search(m.string[:m.start()]) else ""


_LEFTOVER = re.compile(r"^\s*(?:[0-9]+[.)](?=\s|$))?[\s\-*+>:;,.|()\[\]{}\"'`_]*$")
# A file name in emphasis or a code span loses the emphasis first, so the path and narration tests see it.
_EMPHASISED_FILE = re.compile(r"(\*\*|__|\*|_|`)([\w./\\:-]+\.(?:md|json|ya?ml|txt|pdf|csv))\1")
# The labels a runner puts over the files it read (a closed list; an ordinary sentence or heading is never one).
_RUNNER_LABEL = re.compile(r"(?i)^\s*(?:[-*+]\s+|[0-9]+[.)]\s+|#{1,6}\s+)?(?:\*\*|__|\*|_)?\s*(?:files? read|files? used|relevant files?"
                           r"|sources? read|unread|summary of files|files?)\s*(?:\*\*|__|\*|_)?\s*[:;,.]*\s*(?:\*\*|__|\*|_)?"
                           r"[\s:;,.]*$")
# Runner narration, a closed set of sentence patterns, each a whole sentence that says only what the run read or used: the run
# (I, we, it, the run, the task file) reading, using, opening, naming or summarising its files, the task file, the library or
# reference files, the prompt or a counted set of files, with at most a short tail ("before answering", "it names"); "Its input
# was" the task, scenario or prompt; "It read in full" with an optional "and nothing came out garbled"; "Nothing came out
# garbled"; an `unread:` line. A sentence with assessment content (a fact, open-question or decision ID, a date, a figure,
# "because" or "so") is never narration, and nor is a table row, a line inside a fence or a record value.
_NARRATED_OBJECT = (r"(?:(?:\bthe\s+)?(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|[0-9]+)\s+)?(?:library|reference)"
                    r"\s+files?\b|\b(?:no|any)\s+other\s+files?\b|\bthe\s+task\s+file\b|\bthe\s+prompt\b"
                    r"|\bthe\s+(?:one|two|three|four|five|six|seven|eight|nine|ten|[0-9]+)\s+files\b"
                    r"|prompt-with(?:out)?\.md|\btask-[0-9]+(?:\.md)?|\btasks[\\/]task-[0-9]+)")
_NARRATION = re.compile(
    rf"(?i)^[\s*_`>-]*(?:"
    rf"(?:I|we|it|the run|this run|the runner|the task file)\b[^.!?]*?\b(?:read|used|opened|open|named|summari[sz]ed|loaded"
    rf"|consulted)\b[^.!?]*?{_NARRATED_OBJECT}(?:\s+[\w'-]+){{0,4}}"
    r"|its input was\b[^.!?]*?(?:\btask\b|\bscenario\b|\bprompt\b|task-[0-9]|[A-Za-z]:[\\/])[^.!?]*"
    r"|(?:it|the (?:task )?file|the one file|each file|all (?:the )?files|everything)\s+(?:was\s+|were\s+)?read in full"
    r"(?:\s+and\s+(?:nothing|none of it|it)\s+(?:came|come)\s+out\s+garbled|\s+and\s+(?:was|were)\s+not\s+garbled)?"
    r"|nothing\s+came\s+out\s+garbled"
    r"|unread\s*:\s*(?:\[\s*\]|none|nothing)?\s*(?:\([^)]*\))?"
    r")\s*[.!?]?\s*$")
_ASSESSMENT = re.compile(rf"(?i)\bF-[A-Z]{{2,4}}-[0-9]+|\bOQ-[0-9]|{DECISION_ID}|\b[0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}\b|[0-9]\s*%"
                         r"|\b[0-9][0-9,.]*\s+(?:invoices|users|weeks?|days?|months?|AED|USD|GB|TB)\b|\bbecause\b|\bso\b")
# A sentence ends at . ! or ? before a space, but not after an initial ("S. Aziz") or "e.g."/"i.e."
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])(?<!\b[A-Z]\.)(?<!\be\.g\.)(?<!\bi\.e\.)\s+(?=\S)")
_LINE_MARKER = re.compile(r"^(\s*(?:(?:[-*+]|[0-9]+[.)])\s+)?)(.*)$")
_RECORD_VALUE_LINE = re.compile(rf"^\s*(?:-\s+)?[\"']?(?:{_KEYS})[\"']?\s*:|^\s{{2,}}[\"']?[\w -]+[\"']?\s*:\s")


def _narration_only(sentence: str) -> bool:
    probe = _RUNNER_PATH.sub("the task file", sentence)                # a path in the sentence names the run's own file
    return bool(_NARRATION.match(probe)) and not _ASSESSMENT.search(probe)


def _drop_narration(line: str) -> str:
    """The line without its runner-narration sentences (`_narration_only`); the other sentences stay as written. A table row
    or a record value is never narration."""
    if "|" in line or _RECORD_VALUE_LINE.match(line):
        return line
    marker, body = _LINE_MARKER.match(line).groups()
    sentences = _SENTENCE_SPLIT.split(body)
    kept = [sentence for sentence in sentences if not _narration_only(sentence)]
    return line if len(kept) == len(sentences) else marker + " ".join(kept)


def _orphan_labels(lines: list[str], gone: list[bool]) -> None:
    """Mark as gone every runner label whose block under it (after any blank lines, up to the next blank line or the end) is
    all gone lines, at least one, until nothing changes. A label with anything left under it stays."""
    changed = True
    while changed:
        changed = False
        for i, line in enumerate(lines):
            if gone[i] or not _RUNNER_LABEL.match(line):
                continue
            j = i + 1
            while j < len(lines) and not gone[j] and not lines[j].strip():
                j += 1
            k = j
            while k < len(lines) and gone[k]:
                k += 1
            if k > j and (k == len(lines) or not lines[k].strip()):
                gone[i] = changed = True


def _strip_runner_paths(text: str) -> str:
    """The answer without runner narration and with every runner path token removed where it stands. A line goes only when
    nothing but a list marker, punctuation, brackets, bare decoration or a runner label is left of it, and then a runner label
    left with nothing under it goes too."""
    lines, gone, fenced = [], [], False
    for line in text.split("\n"):
        unemphasised = _EMPHASISED_FILE.sub(r"\2", line)
        new = _RUNNER_PATH.sub("", unemphasised if fenced or _FENCE.match(line) else _drop_narration(unemphasised))
        fenced = fenced != bool(_FENCE.match(line))
        lines.append(new)
        gone.append(new != line and bool(_LEFTOVER.match(new) or _RUNNER_LABEL.match(new)))
    _orphan_labels(lines, gone)
    return "\n".join(line for line, drop in zip(lines, gone) if not drop)


def _neutral_fields(line: str) -> str:
    """Snake-case record field names left in a prose line, a code span or a table cell (`meets_requirement`, `run_cost`)
    rewritten as the label pass's neutral wording ("meets requirement", "run cost"), the author's first-letter case kept; the
    backticks, bold and values around them stay. An inline record (`_inline_record`) is left as written. A metadata name
    (`rule_fired`, `depends_on`) labelling a value inside a sentence loses that value when it has that key's metadata shape and
    is a complete token ("has rule_fired: default." becomes "has rule fired."); where the value is anything else, or the name
    fills a table cell alone, the name stays and the clue check refuses it. Elsewhere a metadata name is only mentioned and is
    rewritten like any other."""
    if _inline_record(line):
        return line

    def words(token: str) -> str:
        name = token.lower()
        text = _NEUTRAL.get(name, name.replace("_", " "))
        return (text[0].upper() if token[0].isupper() else text[0].lower()) + text[1:]

    def neutral(m: re.Match) -> str:
        labels = _LABELS_VALUE.match(line, m.end())
        alone_in_cell = "|" in line and _CELL_START.search(line[:m.start()]) and _CELL_END.match(line, m.end())
        if m.group(1).lower() in _DROP_KEYS and (labels or alone_in_cell):
            return m.group(0)
        return words(m.group(1))
    for pattern in _LABELLED_METADATA:
        line = pattern.sub(lambda m: words(m.group(1)) + m.group(2), line)
    line = _LABELLED_SATISFIES.sub("", line)
    return _FIELD_NAME.sub(neutral, line)


# Definite clues only (a false clue refuses the whole sheet): a snake-case record key before a colon or `=` (not inside a file
# name, path or query string); `satisfies` with a citation, or `rule fired` and `depends on` with rule or decision IDs, at a
# line start or after `{` or `,`; a flow mapping that opens with a record key; a decision ID in any case (except one the task
# itself gives, see `residual_clues`); a floor ID; a `derived:` citation; a table row naming a snake-case field; a snake-case
# key alone in a code span, in a closing decoration before a colon, or alone in a cell of a table without outer pipes; a
# distinctive label at a line start; an HTML cell naming a field; an exception entry ID; an inline record (`_inline_record`).
_SNAKE_TOKEN = rf"{_NAME_BEFORE}(?:{_SNAKE}){_NAME_AFTER}"
_DECISION_CLUE = re.compile(rf"(?i)(?<![\w-]){DECISION_ID}(?![\w-])")
_CLUES = (re.compile(rf"(?i)(?<![\w/\\?&=.-]){_Q}(?:{_SNAKE}){_Q}{_NAME_AFTER_KEY}\s*[:=]"),
          re.compile(rf"(?im)(?:^\s*(?:-\s+)?|[{{,]\s*){_Q}satisfies{_Q}\s*:\s*\[?\s*{_Q}{_CITATION}"),
          re.compile(rf"(?im)(?:^\s*(?:-\s+)?|[{{,]\s*){_Q}(?:rule fired|depends on){_Q}\s*:\s*\[?\s*(?:D-|S[0-9]|default)"),
          re.compile(rf"\{{\s*{_Q}(?:decision|chosen|rejected|residency|open_questions|satisfies|{_SNAKE}){_Q}\s*:", re.I),
          _DECISION_CLUE,
          re.compile(r"(?i)(?<![\w-])FLOOR-[a-z]"),
          re.compile(r"(?i)\bderived:\s*D-"),
          re.compile(rf"(?im)^\|.*{_SNAKE_TOKEN}.*\|\s*$"),
          re.compile(rf"(?i)`\s*(?:{_SNAKE})\s*`"),
          re.compile(rf"(?im)^[^A-Za-z0-9\n]*(?:[0-9]+[.)]\s*)?(?:<\w+>)?\s*(?:{_DISTINCTIVE_ANY})\s*(?:</\w+>)?[*_`]*\s*[:=]"),
          re.compile(rf"(?i)<t[hd][^>]*>\s*(?:<[^>]+>\s*)*(?:{_DISTINCTIVE_ANY}|{_SNAKE})\s*(?:<[^>]+>\s*)*</t[hd]>"),
          re.compile(r"(?<![\w-])OV-[0-9]+(?![\w-])"),
          re.compile(rf"(?i)(?<![A-Za-z0-9-])[*_`]+(?:{_SNAKE})[*_`]+\s*[:=]"),
          re.compile(rf"(?im)^(?=[^\n]*\|)(?:[^\n]*\|)?[ \t]*[*_`]*(?:{_SNAKE})[*_`]*[ \t]*(?:\||$)"),
          re.compile(rf"(?i)<th\b[^>]*>\s*(?:<[^>]+>\s*)*(?:{_DISTINCTIVE_ANY}|{_SNAKE})(?![\w-])[^<]*"),
          # final round: a `derived:` citation with a template placeholder, and snake-case keys joined by slashes as a label
          re.compile(r"(?i)\bderived:\s*[\"']?<"),
          _PLACEHOLDER,
          re.compile(rf"(?i)(?:(?<=/)(?:{_SNAKE})|(?:{_SNAKE})(?=/))[\w/ ]*?\s*:"))

def _norm(key) -> str:
    return re.sub(r"[\s-]+", "_", str(key).strip().strip("\"'")).lower()


class _StrictLoader(yaml.BaseLoader):
    """BaseLoader that refuses a mapping with a repeated key, so an entry is never dropped silently by mapping construction
    (the text then goes to the line fallback, which keeps every line)."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=True)
            try:
                if key in seen:
                    raise yaml.constructor.ConstructorError(None, None, "repeated key", key_node.start_mark)
                seen.add(key)
            except TypeError:
                pass
        return super().construct_mapping(node, deep)


def _yaml(text: str):
    """The YAML value of `text` with every scalar kept as written (BaseLoader: `yes` stays `yes`, a date stays text; it builds
    only strings, lists and mappings, never objects), or None when it does not parse or repeats a key. JSON is YAML too."""
    try:
        return yaml.load(text, Loader=_StrictLoader)
    except yaml.YAMLError:
        return None


def _is_record(node, depth: int = 0) -> bool:
    """A record: a mapping whose top level holds `decision` or `chosen`, or at least two record keys of which one is a core
    key; a list holding one; or, at the top, a container whose value is a record or a list of records (`records:`)."""
    if isinstance(node, list):
        return any(_is_record(item, depth) for item in node)
    if not isinstance(node, dict):
        return False
    keys = {_norm(k) for k in node}
    if keys & {"decision", "chosen"} or (len(keys & _RECORD_KEYS) >= 2 and keys & _CORE_KEYS):
        return True
    return depth < 3 and any(_is_record(v, depth + 1) for v in node.values() if isinstance(v, (dict, list)))


def _holds_core(node) -> bool:
    """A mapping that holds `decision` or `chosen`: its top-level `skill` is record metadata."""
    return isinstance(node, dict) and bool({_norm(k) for k in node} & {"decision", "chosen"})


def _items(value) -> list[str]:
    """A value as its list of items, for the metadata shape tests."""
    if isinstance(value, dict):
        return [f"{k}: {_inline(v)}" for k, v in value.items()]
    if isinstance(value, list):
        return [_inline(item) for item in value]
    text = re.sub(r"^\s*\[|\]\s*$", "", str(value).strip())
    return [item.strip().strip("\"'`") for item in re.split(r"[,;\n]", text)]


# The decision IDs the task as given shows the grader, for the strip in progress (`strip_answer` sets it).
_KEEP_IDS: contextvars.ContextVar = contextvars.ContextVar("keep_ids", default=frozenset())


def _is_metadata(key, value, top_record: bool = False, honour_keep: bool = True) -> bool:
    """True when `key` is a metadata field and `value` has the metadata shape, so both go. One full stop closing an item is
    not part of it (a list line written as a sentence, `rule_fired: S2.`); two are (`S2..` is not the metadata shape). A
    `decision` or `depends_on` value holding a decision ID the task gives (`_KEEP_IDS`) is shared substance, not metadata."""
    key = _norm(key)
    items = [i for i in (re.sub(r"\.$", "", i.strip().strip("\"'`")).rstrip() for i in _items(value)) if i]
    if honour_keep and key in ("decision", "depends_on") and any(i.upper() in _KEEP_IDS.get() for i in items):
        return False
    if key == "skill":
        return top_record or bool(items and re.match(rf"(?:{SKILL_ID})(?![\w-])", items[0]))
    if key == "decision":
        return len(items) == 1 and bool(_DECISION.fullmatch(items[0]))
    if key == "depends_on":
        return all(_DECISION.fullmatch(i) for i in items)
    if key == "rule_fired":
        return bool(items) and all(_RULE.fullmatch(i) for i in items)
    if key == "satisfies":
        return all(_SATISFIES.fullmatch(i) for i in items)
    return False


def _scalar_lines(value) -> list[str]:
    return [line for line in (" ".join(part.split()) for part in str(value).split("\n")) if line]


def _labelled(key: str, lines: list[str], each: bool) -> list[str]:
    label = _NEUTRAL.get(key)
    if not label or not lines:
        return lines
    if each:
        return [f"{label}: {line}" if line else "" for line in lines]
    return [f"{label}: {lines[0]}"] + lines[1:]


def _field(key, value, top_record: bool = False) -> list[str]:
    """Lines for one mapping entry: a metadata field gives none; a record label gives its value, in neutral wording where its
    role matters; any other key (a country, a part letter, a client's own term) stays in front of its value."""
    name = _norm(key)
    if name in _DROP_KEYS and _is_metadata(name, value, top_record):
        return []
    if name in ("id", "replaces") and re.fullmatch(r"OV-[0-9]+", _inline(value)):     # exception entry IDs
        return []
    if name in _RECORD_KEYS:
        each = isinstance(value, dict) or (isinstance(value, list) and any(isinstance(item, dict) for item in value))
        if name == "rule_fired":                    # "S4 (ordering)": each value's leading rule list goes, the rest stays
            value = _rule_leaves(value)
        return _labelled(name, [line for line in _value_lines(value) if line], each)
    if isinstance(value, (dict, list)) and _is_record(value, 1):         # a container of records keeps its name as a heading
        heading = [] if _norm(key) in ("records", "decisions", "decision_records") else [f"{str(key).strip()}:"]
        return heading + _flatten(value)
    inline = _inline(value)
    return [f"{str(key).strip()}: {inline}"] if inline else []


def _value_lines(value) -> list[str]:
    if isinstance(value, dict):
        top = _holds_core(value)
        return [line for k, v in value.items() for line in _field(k, v, top)]
    if isinstance(value, list):
        if all(not isinstance(item, (dict, list)) for item in value):
            joined = ", ".join(s for s in (" ".join(str(item).split()) for item in value) if s)
            return [joined] if joined else []
        out: list[str] = []
        for item in value:
            if isinstance(item, dict) and len(item) > 4:          # a large entry (an override) keeps one line per field
                out += ([""] if out else []) + _value_lines(item)
            else:
                text = _inline(item)
                if text:
                    out.append(text)
        return out
    return _scalar_lines(value)


def _inline(value) -> str:
    if isinstance(value, dict):
        return "; ".join(" ".join(_field(k, v)) for k, v in value.items() if _field(k, v))
    if isinstance(value, list):
        return ", ".join(s for s in (_inline(item) for item in value) if s)
    return " ".join(str(value).split())


def _flatten(node) -> list[str]:
    """A parsed record (or list of records) as plain lines: no keys, no indentation, no brackets; records apart by a blank."""
    if isinstance(node, list) and any(isinstance(item, dict) for item in node):
        out: list[str] = []
        for item in node:
            lines = _flatten(item) if isinstance(item, (dict, list)) else _scalar_lines(item)
            if lines:
                out += ([""] if out else []) + lines
        return out
    if isinstance(node, dict):
        top = _holds_core(node)
        return [line for k, v in node.items() for line in _field(k, v, top)]
    return _value_lines(node)


def _scan(text: str, start: int, stop_at_comma: bool) -> int:
    """Index where a flow value starting at `start` ends: a top-level comma (when asked) or the bracket that closes outside it,
    outside quotes."""
    depth, quote, j = 0, None, start
    while j < len(text):
        ch = text[j]
        if quote:
            quote = None if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            if depth == 0:
                return j
            depth -= 1
        elif ch == "," and depth == 0 and stop_at_comma:
            return j
        j += 1
    return j


def _balance(text: str) -> int:
    """Open brackets minus closed ones, outside quotes."""
    depth, quote = 0, None
    for ch in text:
        if quote:
            quote = None if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
    return depth


def _strip_flow_text(segment: str) -> str:
    """Fallback for a flow mapping that does not parse: a metadata pair goes when its value has the metadata shape, record
    labels and brackets go, the rest stays."""
    out, i = segment, 0
    pair = re.compile(rf"(?<![\w-]){_Q}(" + "|".join(_DROP_KEYS) + rf"){_Q}\s*:\s*", re.I)
    while True:
        m = pair.search(out, i)
        if not m:
            break
        end = _scan(out, m.end(), True)
        if _is_metadata(m.group(1), out[m.end():end]):
            out = out[:m.start()] + out[min(end + 1, len(out)):]
            i = m.start()
        else:
            out = out[:m.start()] + out[m.end():]
            i = m.start()
    out = re.sub(rf"(?<![\w-]){_Q}({_KEYS}){_Q}\s*:\s*",
                 lambda k: (_NEUTRAL[k.group(1)] + ": ") if k.group(1) in _NEUTRAL else "", out)
    return re.sub(r"\s+", " ", re.sub(r"[{}\[\]\"]", " ", out)).strip(" ,;")


def _inline_flows(line: str) -> str:
    """Each flow mapping inside a line that opens with a record key and is a record, replaced by its values on one line."""
    pos = 0
    while True:
        m = _FLOW_KEY.search(line, pos)
        if not m:
            return line
        close = _scan(line, m.start() + 1, False)
        if close >= len(line):
            return line[:m.start()] + _strip_flow_text(line[m.start():])
        node = _yaml(line[m.start():close + 1])
        if isinstance(node, dict) and (_is_record(node) or any(_norm(k) in _DROP_KEYS for k in node)):
            text = "; ".join(_flatten(node))
        elif node is None:
            text = _strip_flow_text(line[m.start():close + 1])
        else:
            pos = close + 1
            continue
        line = line[:m.start()] + text + line[close + 1:]
        pos = m.start() + len(text)


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _next_text(lines: list[str], i: int) -> int:
    while i < len(lines) and not lines[i].strip():
        i += 1
    return i


def _strip_record_lines(lines: list[str]) -> list[tuple[str, bool]]:
    """Fallback for record text that does not parse as YAML. A metadata key line goes, with every line its value spans, only
    when that value has the metadata shape. The span is the deeper-indented lines, a block list at the key's own indent, a
    scalar continued under it, or an open flow collection; an open collection never runs past a sibling key, so a missing
    bracket cannot take the `chosen` or `risk` lines that follow. Other lines are left for the line pass."""
    out: list[tuple[str, bool]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = _KEY_LINE.match(line)
        if m and _norm(m.group(3)) in _DROP_KEYS:
            column = len(m.group(1)) + len(m.group(2) or "")
            rest = m.group(4) or ""
            depth, j = _balance(rest), i + 1
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    k = _next_text(lines, j)
                    if k < len(lines) and _indent(lines[k]) > column:
                        j = k
                        continue
                    break
                indent, item, key = _indent(nxt), nxt.lstrip().startswith("- "), _YAML_KEY.match(nxt)
                sibling = key and indent <= column and not item
                if (indent > column
                        or (depth > 0 and not sibling)
                        or (indent == column and not rest.strip() and item)
                        or (indent == column and rest.strip() and not item and not key)):
                    depth += _balance(nxt)
                    j += 1
                    continue
                break
            value = "\n".join([rest] + [re.sub(r"^\s*-\s+", "", l) for l in lines[i + 1:j]])
            if _is_metadata(m.group(3), value):
                i = j
                continue
        out.append((_inline_flows(line), False))
        i += 1
    return out


def _structure(lines: list[str], fenced: bool) -> list[tuple[str, bool]] | None:
    """Record text as protected plain lines from parsed YAML; the line fallback where it does not parse; None when the text is
    not a record, so it is left as written (in a fence, protected from the label pass too). A YAML comment is substance: it is
    parsed as a bracketed note on its line (`rule_fired: S2 # no waiver` keeps "(no waiver)"); where the note would break the
    line's YAML, the record is parsed without the comments and each comment follows it as a note line of its own."""
    notes = [_comment_note(line) for line in lines]
    if notes != lines:
        noted = _parsed(notes, fenced)
        if noted is not None and all(flag for _, flag in noted):
            return noted
        plain = _parsed(lines, fenced)
        if plain is not None and all(flag for _, flag in plain):
            comments = [line[len(_comment_note(line, keep=False)):].strip().lstrip("#").strip() for line in lines]
            return plain + [(f"({c})", True) for c in comments if c]
        return noted
    return _parsed(lines, fenced)


def _parsed(lines: list[str], fenced: bool) -> list[tuple[str, bool]] | None:
    node = _yaml("\n".join(lines))
    if node is not None and _is_record(node):
        return [(line, True) for line in _flatten(node)]
    if node is not None and not fenced and isinstance(node, dict):
        return [(line, True) for line in _flatten(node)]
    if node is None and any(_RECORD_START.match(l) or _FLOW_KEY.search(l) for l in lines):
        return _strip_record_lines(lines)
    return None


_TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")


def _cells(row: str) -> list[str]:
    """The cells of a table row, with or without outer pipes; an escaped pipe (`\\|`) stays inside its cell."""
    parts = [c.strip() for c in re.split(r"(?<!\\)\|", row.strip())]
    if row.strip().startswith("|"):
        parts = parts[1:]
    if row.strip().endswith("|") and not row.strip().endswith("\\|"):
        parts = parts[:-1]
    return parts


def _plain_name(cell: str) -> str:
    """A header for matching: its decoration and any bracketed note removed (`Satisfies (trace)` becomes `Satisfies`)."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", _plain(cell)).strip()


def _plain(cell: str) -> str:
    """A cell without markdown or HTML decoration (`**Rule fired**` becomes `Rule fired`)."""
    return re.sub(r"</?\w+>|\*\*|__|[*`]", "", cell).strip().strip("_").strip()


def _header_name(name: str) -> str:
    """A snake-case or decorated record header in neutral wording (`run_cost` becomes "Run cost"); any other as written."""
    plain = _plain(name)
    norm = _norm(plain)
    if norm in _RECORD_KEYS and ("_" in plain or plain != name):
        return _NEUTRAL.get(norm, norm.replace("_", " ").capitalize())
    return name


def _strip_tables(lines: list[str]) -> list[str]:
    """A markdown table (outer pipes optional) loses each column headed by a metadata field whose every cell has the metadata
    shape; a rule column whose cells carry notes keeps only the notes, under the neutral header "Note"; snake-case or decorated
    record headers become neutral wording, before the clue check sees them."""
    out, i = [], 0
    while i < len(lines):
        if ("|" in lines[i] and i + 1 < len(lines) and _TABLE_RULE.match(lines[i + 1]) and "|" in lines[i + 1] + lines[i]
                and len(_cells(lines[i])) > 1):
            j = i + 2
            while j < len(lines) and lines[j].strip() and "|" in lines[j]:
                j += 1
            header, body = _cells(lines[i]), [_cells(l) for l in lines[i + 2:j]]
            names = [_plain_name(h) for h in header]

            def metadata_cell(c: int, cell: str) -> bool:
                if _norm(names[c]) == "skill":
                    return bool(re.match(rf"(?:{SKILL_ID})\b", cell))
                return _is_metadata(names[c], cell)

            drop, noted = set(), set()
            for c, name in enumerate(names):
                if _norm(name) not in _DROP_KEYS:
                    continue
                cells = [row[c] for row in body if c < len(row) and row[c]]
                if all(metadata_cell(c, cell) for cell in cells):
                    drop.add(c)
                elif _norm(name) == "rule_fired" and all(_FIRED_LEAD.match(cell) for cell in cells):
                    noted.add(c)
            renamed = ["Note" if c in noted else _header_name(h) for c, h in enumerate(header)]
            body = [[_strip_rule_lead(cell) if c in noted else cell for c, cell in enumerate(row)] for row in body]
            if drop or noted or renamed != header:
                keep = [c for c in range(len(header)) if c not in drop]
                rows = [renamed, ["---"] * len(header)] + body
                out += ["| " + " | ".join(row[c] if c < len(row) else "" for c in keep) + " |" for row in rows] if keep else []
            else:
                out += lines[i:j]
            i = j
            continue
        out.append(lines[i])
        i += 1
    return out


def _undecorate(line: str) -> str:
    """A leading metadata label in markdown decoration, or after `> ` or a numbered marker, rewritten as a plain `name: value`
    (a `- ` marker kept), so the structural and line passes see it; any other line is returned unchanged."""
    m = _DECORATED.match(line)
    if not m:
        return line
    indent, marker = m.group(1), m.group(2) or ""
    if m.group(4) is not None:                                       # `name: value`
        name, value = m.group(4), m.group(5)
    elif m.group(6) is not None:                                     # **name:** value, **name**: value, <b>name:</b> value
        if not (m.group(7) or m.group(8)):
            return line
        name, value = m.group(6), m.group(9)
    else:                                       # plain name: value after >, a numbered, * or + marker, or name = value
        if not (marker.strip()[:1].isdigit() or marker.strip() in ("*", "+") or line.lstrip().startswith(">")
                or m.group(11) == "="):
            return line
        name, value = m.group(10), m.group(12)
    if name.strip().lower() not in _METADATA_NAMES and _norm(name) not in _METADATA_NAMES:
        return line
    keep_marker = "- " if marker.strip() in ("-", "*", "+") else ""
    return f"{indent}{keep_marker}{name.strip()}: {value}".rstrip()


def _strip_structures(text: str) -> list[tuple[str, bool]]:
    """The structural pass. Fenced blocks and record-shaped runs of lines (block YAML, flow YAML or JSON, starting with a
    record key or with a bare bracket before one) are replaced by protected plain lines; flow mappings inside other lines are
    stripped where they stand; tables lose their metadata columns. A run continues over blank lines when the next text line is
    deeper-indented (a multiline scalar). Each line comes with a flag: protected lines skip the label pass."""
    lines = _strip_tables([_undecorate(l) for l in text.split("\n")])
    out: list[tuple[str, bool]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if _FENCE.match(line):
            j = i + 1
            while j < len(lines) and not _FENCE.match(lines[j]):
                j += 1
            body = lines[i + 1:j]
            flat = _structure(body, True)
            out.append((line, False))
            out += [(l, True) for l in body] if flat is None else flat
            if j < len(lines):
                out.append((lines[j], False))
            i = j + 1
            continue
        opener = _OPEN_ONLY.match(line) and (k := _next_text(lines, i + 1)) < len(lines) and _RECORD_START.match(lines[k])
        if _RECORD_START.match(line) or opener:
            start_indent = _indent(line)
            j, depth = i + 1, _balance(line)
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    k = _next_text(lines, j)
                    if k < len(lines) and _indent(lines[k]) > start_indent:
                        j = k
                        continue
                    break
                indent = _indent(nxt)
                if depth > 0 or indent > start_indent or (indent == start_indent and (nxt.lstrip().startswith("- ")
                                                                                      or _YAML_KEY.match(nxt))):
                    depth += _balance(nxt)
                    j += 1
                    continue
                break
            region = lines[i:j]
            dedented = [l[start_indent:] if _indent(l) >= start_indent else l.lstrip() for l in region]
            flat = _structure(dedented, False)
            out += [(_comment_note(l), False) for l in region] if flat is None else flat     # a comment stays as a note
            i = j
            continue
        flowed = _inline_flows(line)
        out.append((flowed, flowed != line))
        i += 1
    return out


def residual_clues(text: str, keep_ids=frozenset()) -> list[str]:
    """Definite structural clues still in stripped text (see `_CLUES`), one entry per clue found, plus each inline record
    line. A decision ID in `keep_ids` (one the task itself gives the grader) is not a clue."""
    keep = {i.upper() for i in keep_ids}
    found = [m.group(0).strip() for pattern in _CLUES for m in pattern.finditer(text)
             if not (pattern is _DECISION_CLUE and m.group(0).upper() in keep)]
    return found + [line.strip() for line in text.split("\n") if _inline_record(line)]


# A decision ID in prose, or a run of them joined by commas, "and" or "or", with a sibling suffix (`D-P5-03/04`), a possessive,
# or a following "record(s)" or "decision(s)".
_DID = rf"(?:{DECISION_ID})(?:/[0-9]{{2}})*"
_DECISION_RUN = re.compile(rf"(?i)(?<![\w-])({_DID}(?:(?:\s*,\s*(?:(?:and|or)\s+)?|\s+(?:and|or)\s+){_DID})*)('s)?"
                           rf"(?:\s+(records?|decisions?)\b)?(?![\w-])")
_SENTENCE_START = re.compile(r"(?:^[\s>*_#`+-]*|[.!?][\"')\]]?\s+)$")
_NO_ARTICLE = re.compile(r"(?i)(?:\b(?:no|any|each|every|this|that|these|those|its|their|our|same|other|another|one|the|a|an"
                         r"|which|whose)|\b(?:the|a|an|its|each|every|their|our)\s+[a-z][a-z-]*)\s+$")
_LIST_BEFORE = re.compile(r"[(\[,;]\s*$")
_LIST_AFTER = re.compile(r"\s*[,;)\]]")


def _list_item(before: str, after: str) -> bool:
    """True for an item of a bracketed citation list with at least one other item ("(F-PP-629, D-F2-01)")."""
    sole = re.search(r"[(\[]\s*$", before) and re.match(r"\s*[)\]]", after)
    return bool(_LIST_BEFORE.search(before) and _LIST_AFTER.match(after) and not sole)


# Record keys joined by slashes (a template's `run_cost/licence_cost/residency:`): each snake-case key becomes neutral wording.
_SLASH_KEY = rf"(?:{_SNAKE}|decision|chosen|rejected|residency|risk|benefit|effort|time|verdict|reason|owner|scope|status)"
_KEY_SLASH_LIST = re.compile(rf"(?i)(?<![\w/\\?&=.-])({_SLASH_KEY}(?:/{_SLASH_KEY})+)(?![\w/\\-]|\.[A-Za-z0-9])")


def _neutral_slash_list(m: re.Match) -> str:
    def word(token: str) -> str:
        if "_" not in token:
            return token
        text = _NEUTRAL.get(token.lower(), token.lower().replace("_", " "))
        return (text[0].upper() if token[0].isupper() else text[0].lower()) + text[1:]
    return "/".join(word(token) for token in m.group(1).split("/"))


def _decision_words(body: str, keep: frozenset) -> str:
    """Decision IDs in one line of prose. One the task gives (`keep`) stays as written. Any other goes from a citation list, a
    table cell of its own or straight after the word "decision", and elsewhere reads as "the decision": the second distinct one
    in the line "the other decision", a third "another decision" (or "the other decision" after a determiner); a run of them
    reads as "the decisions" ("the decision records" before "records"); "record" and a possessive are kept, no article comes
    after a determiner and a capital comes at a sentence start."""
    seen: list[tuple] = []

    def phrase(ids: tuple, word: str | None, possessive: str, before: str) -> str:
        if ids not in seen:
            seen.append(ids)
        index, determiner = seen.index(ids), bool(_NO_ARTICLE.search(before))
        word = (word or "").lower()
        if len(ids) > 1:
            noun = {"record": "decision record", "records": "decision records"}.get(word, "decisions")
        else:
            noun = "decision" + (" record" if word == "record" else "")
        if index == 1 or (index > 1 and determiner):
            noun = "other " + noun
        elif index > 1:
            return "another " + noun + possessive
        if determiner:
            return noun + possessive
        return ("The " if _SENTENCE_START.search(before) else "the ") + noun + possessive

    def repl(m: re.Match) -> str:
        run, possessive, word = m.group(1), m.group(2) or "", m.group(3)
        ids = tuple(i.upper() for i in re.findall(DECISION_ID, run, re.I))
        before, after = m.string[:m.start()], m.string[m.end():]
        trailing = ""
        if word and len(ids) == 1 and word.lower() in ("records", "decisions"):     # "D-A9-01 records KSA": a verb
            trailing, word = m.group(0)[m.group(0).lower().rindex(word.lower()) - 1:], None
        if any(i in keep for i in ids):                     # a run holding a task ID: each other ID on its own
            if len(ids) == 1:
                return m.group(0)
            pieces, pos = [], 0
            for k in re.finditer(rf"(?i){_DID}", run):
                ident = re.match(DECISION_ID, k.group(0), re.I).group(0).upper()
                pieces.append(run[pos:k.start()])
                context = m.string[:m.start()] + "".join(pieces)
                pieces.append(k.group(0) if ident in keep else phrase((ident,), None, "", context))
                pos = k.end()
            return "".join(pieces) + run[pos:] + possessive + (f" {word}" if word else "") + trailing
        if not word and (_list_item(before, after) or (re.search(r"[(\[]\s*$", before) and re.match(r"\s*[)\]]", after))):
            return ""
        if re.search(r"\|\s*$", before) and re.match(r"\s*\|", after):
            return " "
        if re.search(r"(?i)\bdecisions?\s+$", before):                          # "Decision D-P5-01 part A"
            return (f"{word}" if word else "") + trailing
        return phrase(ids, word, possessive, before) + trailing
    return _DECISION_RUN.sub(repl, body)


# Rule IDs in running prose read as "the rule": after the word rule ("rule S2", "rules A.D1, D3 and A.D6") or qualified by a
# part letter ("B.D4", "A.S7/A.S8"). A bold or plain label made of rule IDs at a line start goes (`- **A.D1:** text`), and so
# does an item of a bracketed citation list; a slash joins alternatives (one rule), a comma or "and" several (rules).
_RID = r"(?:[A-Z]\.)?[DS][1-9][0-9]?(?![\w-])"
_QRID = r"[A-Z]\.[DS][1-9][0-9]?(?![\w-])"
_RSEP = r"\s*(?:,|/|\band\b|\bor\b)\s*"
_RULE_LABEL_LEAD = re.compile(rf"^((?:[-*+]|[0-9]+[.)])\s+)?(?:\*\*|__)?\s*{_RID}(?:\s*/\s*{_RID})*\s*(?:\*\*|__)?\s*:\s*"
                              r"(?:\*\*|__)?\s*")
_RULE_WORD = re.compile(rf"(?<![\w-])([Rr]ules?)\s*:?\s+{_RID}(?:{_RSEP}{_RID})*")
_RULE_QUALIFIED = re.compile(rf"(?<![\w-]){_QRID}(?:{_RSEP}{_RID})*")
_RULE_MODIFIER = re.compile(r"(?i)\b(?:select|selection|disqualify|disqualifying|default|gate|no|any|each|every|this|that|these"
                            r"|those|its|their|same|other|another|one|the|a|an|which|whose)\s+$")


def _rule_words(m: re.Match) -> str:
    before, after = m.string[:m.start()], m.string[m.end():]
    if _list_item(before, after):
        return ""
    word = m.group(1) if m.re is _RULE_WORD else None
    ids = m.group(0)[len(m.group(1)):] if word else m.group(0)
    plural = (word or "").lower() == "rules" or any(s.strip() != "/" for s in re.findall(_RSEP, ids))
    if word and _RULE_MODIFIER.search(before):
        return word
    noun = "rules" if plural else "rule"
    if _RULE_MODIFIER.search(before):
        return noun
    return ("The " if _SENTENCE_START.search(before) else "the ") + noun


def _comment_note(line: str, keep: bool = True) -> str:
    """A YAML comment as a bracketed note (`rule_fired: S2 # no waiver` becomes `rule_fired: S2 (no waiver)`), so parsing a
    record keeps its text; with `keep` false, the line without its comment. A `#` inside a quoted value is not a comment."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            quote = None if ch == quote else quote
        elif ch in "\"'" and (i == 0 or line[i - 1] in " \t:[{,"):
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            head, note = line[:i].rstrip(), line[i + 1:].strip()
            if not note or not keep:
                return head
            return f"{head} ({note})" if head.strip() else f"{line[:i]}({note})"
    return line


def strip_answer(text: str, skill_ids: list[str], slugs: list[str], keep_ids=frozenset()) -> str:
    """The answer with what could reveal its condition removed (see the module notes). `keep_ids` are the decision IDs the
    task gives the grader: they stay as written, in prose, table columns and record values alike."""
    keep = frozenset(i.upper() for i in keep_ids)
    token = _KEEP_IDS.set(keep)
    try:
        return _strip_answer(text, skill_ids, slugs, keep)
    finally:
        _KEEP_IDS.reset(token)


def _strip_answer(text: str, skill_ids: list[str], slugs: list[str], keep: frozenset) -> str:
    text = _strip_runner_paths(text)
    text = re.sub(r"\{\{F:(" + FACT_ID + r")\}\}", r"\1", text)
    text = re.sub(r"\[(" + FACT_ID + r"), (checked [^\]\n]*)\]", r"(\1, \2)", text)
    ids = "|".join(re.escape(i) for i in skill_ids) or "(?!)"
    slug_alt = "|".join(re.escape(x) for x in slugs) or "(?!)"
    subs: list[tuple] = [
        (r"(?:\bdist/)?\b(?:skills|references|common)/[\w./-]+", "", 0),
        (r"\b(?:with|without)[- ](?:the\s+)?skills?\b", "", re.I),
        (r"\bcondition\s*:\s*(?:with|without)\b", "", re.I),
        (r"\bSKILL\.md\b", "", re.I),
        (r"\blibrary[- ]common(?:\.md)?\b", "", re.I),
        (r"\bcommon file\b", "", re.I),
        (r"\bdecision catalogue\b", "", re.I),
        # "library files", "library reference files" and "library facts" lose the word library ("the library" stays)
        (r"\b([Ll])ibrary\s+((?:reference\s+)?files?\b|facts?\b)",
         lambda m: m.group(2)[0].upper() + m.group(2)[1:] if m.group(1) == "L" else m.group(2), 0),
        # scenario IDs and task numbers go wherever they occur
        (rf"(?<![\w-])(?:SC-(?:{SKILL_ID})-[0-9]{{2}}|TT-[0-9]{{2}}|TR-[0-9]{{2}})(?![\w-])", "", 0),
        (r"\bTask [0-9]+\b", "", 0),
        # a skill or pack ID goes only beside a slug or a slug form ("A3 skill", "skill A3", "C1 pack", "pack C1", "C1 context
        # pack"); anywhere else it may be a product SKU ("Standard (S2)", "S2's", "per P1", "See S1") and stays
        (rf"(?<![\w-])(?:{ids})\s+(?:{slug_alt})(?![\w-])", "", 0),
        (rf"(?:\b(?:the|this|that)\s+)?(?<![\w-])(?:{ids})\s+(?:skill|context pack|pack)s?\b", "", re.I),
        (rf"\b(?:skill|pack|context pack)s?\s+(?:{ids})(?![\w-])", "", re.I),
        ("(?<![\\w-])(?:" + "|".join(re.escape(s) for s in slugs) + ")(?![\\w-])", "", 0),
        (r"(?<![\w-])OV-[0-9]+(?![\w-])", "", 0),                    # exception entry IDs
        (r"[\"']?\bderived:\s*(?:" + DECISION_ID + r"|<[^>\n]+>)[\"']?", "", re.I),
        (_KEY_SLASH_LIST, _neutral_slash_list, 0),
        (_PLACEHOLDER, _drop_placeholder, 0),
        # a floor ID becomes neutral words ("the audit baseline"), so what was set aside stays readable
        (r"(?<![\w-])FLOOR-([a-z]+(?:-[a-z]+)*)(?![\w-])", lambda m: f"the {m.group(1).lower().replace('-', ' ')} baseline", re.I),
        (r"(?<![\w-])(?:REQ-[0-9]{3,}|CON-[0-9]{3,}|QAS-[0-9]{2,})(?![\w-])", "", 0),    # citations, in either condition alike
        # rule IDs only where they are metadata: a leading label of rule IDs and a reason that starts "D2:" go; "rule D2",
        # "B.S2" and their lists read as "the rule"; a tier name such as S2 elsewhere stays
        (_RULE_LABEL_LEAD, r"\1", 0),
        (r"(^|[;(\"']\s*|:\s+)[DS][1-9][0-9]?(?=\s*:)", r"\1", 0),
        (_RULE_WORD, _rule_words, 0),
        (_RULE_QUALIFIED, _rule_words, 0),
        # the words skill and library only where they name this library by a path (above), SKILL.md (above) or as "the skill
        # library"; "the library" or "the skills" in prose may be substance and stays (a documented limit)
        (r"\b(?:the\s+)?(?:architecture\s+)?skills?\s+library\b", "", re.I),
    ]
    out: list[str] = []
    gone: list[bool] = []                           # a line the strip emptied, as against one that was blank as written
    html = bool(_HTML_TABLE.search(text))          # an HTML table is never rewritten: the clue check judges it as written
    for line, protected in _strip_structures(text):
        if not line.strip():
            out.append("")
            gone.append(False)
            continue
        gone.append(True)
        if not protected:
            heading = _HEADING.match(line)
            if heading:                              # a heading stays as a bold line, its text neutralised like any line
                text = re.sub(r"^(\*\*|__)(.*)\1$", r"\2", (heading.group(1) or "").strip()).strip()
                if not text:
                    out.append("")
                    continue
                line = f"**{text}**"
            if _inline_record(line):                 # an inline record stays exactly as written, so the clue check refuses it
                out.append(line.rstrip())
                gone[-1] = False
                continue
            if _STRUCTURE_LINE.match(line):
                out.append("")
                continue
            m = _KEY_LINE.match(line)
            if m and _norm(m.group(3)) in _DROP_KEYS and _is_metadata(m.group(3), m.group(4) or "", honour_keep=False):
                if _is_metadata(m.group(3), m.group(4) or ""):
                    out.append("")
                    continue
                line = m.group(1) + (m.group(2) or "") + (m.group(4) or "")          # a task ID: the value without its label
            if m and _norm(m.group(3)) == "rule_fired":     # a list line, as a record's value: label and leading rule list go
                value = m.group(4) or ""
                node = _yaml(value) if value.lstrip()[:1] in ("[", "{") else None
                note = _inline(_rule_leaves(node)) if isinstance(node, (list, dict)) else _strip_rule_lead(value)
                if not note:
                    out.append("")
                    continue
                line = m.group(1) + (m.group(2) or "") + note
            line = _LABEL.sub(lambda k: k.group(1) + (_NEUTRAL[k.group(2)] + ": " if k.group(2) in _NEUTRAL else ""), line)
            line = re.sub(r"^(\s*(?:-\s+)?)(?i:decision[ _]owner)\s*:\s*", r"\1Owner: ", line)
            if not html:
                line = _neutral_fields(line)
        elif _FENCE.match(line):
            out.append("")
            continue
        indent = re.match(r"^\s*", line).group(0)
        body = line[len(indent):]
        for pattern, repl, flags in subs:
            body = re.sub(pattern, repl, body, flags=flags)
        body = _decision_words(body, keep)
        body = re.sub(r"[ \t]{2,}", " ", body).lstrip()
        previous = None
        while previous != body:
            previous = body
            body = _EMPTY_BRACKETS.sub("", body)
            body = re.sub(r"\(\s*[,;]\s*", "(", body)
            body = re.sub(r"\(\s+", "(", body)
            body = re.sub(r"\s*[,;]\s*\)", ")", body)
            body = re.sub(r",\s*,", ",", body)
            body = re.sub(r"[ \t]+([,.;:!?)\]])(?=\s|$|[,.;:!?)\]])", r"\1", body)
            body = re.sub(r"[ \t]{2,}", " ", body)
            body = re.sub(r"^[:;,]\s*", "", body)                  # a removed rule ID that led the text ("D2: ...")
            body = re.sub(r"([;,])\s*[:;,]\s*", r"\1 ", body)       # or that followed a separator ("option; D2: ...")
            body = re.sub(r"(\w):\s*:\s", r"\1: ", body)            # or that followed a neutral label ("Reason: D2: ...")
            body = re.sub(r"(\w):\s*\.(?=\s|$)", r"\1.", body)      # or that stood alone after a label ("Part A: D2.")
            body = re.sub(r"^(\*\*|__)\s*[:;,]\s*", r"\1", body)       # or that opened a bold heading ("**SC-.. Task 5: ...")
            body = re.sub(r"(\w):\s*,\s*", r"\1: ", body)              # or that followed a label ("Recommendation: SC-.., x")
            body = re.sub(r"[ \t]+(\*\*|__)$", r"\1", body)              # or that closed a bold heading ("**Record (D-..)**")
            body = re.sub(r"(?:^|(?<=\s))(\*\*|__):?\1:?(?=\s|$)\s*", "", body)   # a bold span left with nothing inside
            body = re.sub(r"(?<!`)`[ \t]*`(?!`)", "", body)                  # a code span left with nothing inside
            body = re.sub(r"[;,]\s*\.(?=\s|$)", ".", body)                     # a separator left before the stop
            body = body.lstrip()
        new = (indent + body).rstrip()
        table_rule = re.fullmatch(r"\s*\|[\s:|-]*-[\s:|-]*\|", new)              # a table's separator row stays
        emptied = bool(_ONLY_PUNCTUATION.match(new)) and not table_rule
        out.append("" if emptied else new)
        gone[-1] = emptied
    _orphan_labels(out, gone)                      # a runner label whose list went with the library and run paths goes too
    out = ["" if drop else line for line, drop in zip(out, gone)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n") + "\n"

def parse_whole_number(text: str, option: str, minimum: int) -> int:
    if not re.fullmatch(r"[0-9]+", text or "") or int(text) < minimum:
        raise ScenarioError(f"{option} must be a whole number from {minimum}")
    return int(text)


@dataclass
class SheetResult:
    scenario: str
    sheet: str
    key: str
    answers: int
    unchanged: bool


def answer_order(slots: list[str], scenario_id: str, seed: int, pass_no: int) -> list[str]:
    """The run slots in sheet order: a copy shuffled with `random.Random("<scenario>:<seed>:<pass>")`. The scenario ID is in
    the key so that one seed does not give every scenario the same condition-by-position order (a grader who sees two sheets
    could otherwise carry a tell from one to the other)."""
    order = list(slots)
    random.Random(f"{scenario_id}:{seed}:{pass_no}").shuffle(order)
    return order


def grade_sheet(root: Path, scenario_path: Path, pass_no: int, seed: int) -> SheetResult:
    scenario = parse_scenario(scenario_path, root)
    _load_prep(root, scenario.id)
    store = store_dir(root, scenario.id)
    task_path = store / "prompt-without.md"
    task = read_text(task_path, _label(task_path, root)) if task_path.is_file() else None
    if task is None:
        raise ScenarioError(f"{scenario.id} has no stored prompt: run scenario-prep first")
    if build_task(root, scenario)[0] != task:
        raise ScenarioError(f"{scenario.id}: the scenario, its facts or its upstream records changed since scenario-prep, so "
                            f"the stored task is not the current one; no grade sheet was written. The stored answers answer "
                            f"the stored task: move the store aside and run scenario-prep and the runs again")
    latest: dict[str, dict] = {}
    for attempt in _load_index(root, scenario.id)["attempts"]:
        if attempt["run"] not in latest or attempt["attempt"] > latest[attempt["run"]]["attempt"]:
            latest[attempt["run"]] = attempt
    slots = [f"{c}-{n}" for c in CONDITIONS for n in range(1, RUNS_PER_CONDITION + 1)]
    missing = [s for s in slots if s not in latest]
    if missing:
        raise ScenarioError(f"{scenario.id} has no stored answer for {', '.join(missing)}; every run slot needs one before grading")
    order = [latest[s] for s in answer_order(slots, scenario.id, seed, pass_no)]
    skill_ids, slugs = _names(root)
    # Decision IDs the task as given shows the grader (situation, inputs, residency, facts extract, upstream records) are
    # shared substance: an answer keeps them as written and they are not clues
    task_ids = frozenset(m.upper() for m in re.findall(DECISION_ID, task, re.I))
    # The seed and the pass stay in the private key: with them, the fixed slot order and the seeded shuffle would give back
    # every answer's condition (Astra 5)
    parts = ["# Grade sheet", f"answers: {len(order)}",
             "Grade each answer on its own, against the task as given and the grading fields below.",
             RUBRIC_NOTE,
             "## Task as given\n\n" + task.strip("\n")]
    parts += [f"## {name}\n\n{scenario.sections[name]}" for name in GRADER_SECTIONS]
    key_answers = []
    found: list[str] = []
    empty: list[str] = []
    for i, attempt in enumerate(order, start=1):
        answer_path = store / attempt["file"]
        answer = read_text(answer_path, _label(answer_path, root))
        stripped = strip_answer(answer, skill_ids, slugs, task_ids)
        if not stripped.strip():
            empty.append(f"Answer {i} ({attempt['file']})")
        clues = residual_clues(stripped, task_ids)
        if clues:
            found.append(f"Answer {i} ({attempt['file']}): " + ", ".join(repr(c) for c in dict.fromkeys(clues)))
        parts.append(f"## Answer {i}\n\n" + stripped.strip("\n"))
        key_answers.append({"label": f"Answer {i}", "run": attempt["run"], "condition": attempt["condition"],
                            "attempt": attempt["attempt"], "file": attempt["file"]})
    if found or empty:
        problems = (["a structural clue remains after stripping: " + "; ".join(found)] if found else []) + (
            ["an answer is empty after stripping: " + "; ".join(empty)] if empty else [])
        raise ScenarioError("no grade sheet was written: " + "; and ".join(problems) + ". Fix and test the strip, or repeat "
                            "a run whose answer is empty (scenario-collect --repeat), then run again on a new pass number; "
                            "never edit a stored answer")
    sheet = "\n\n".join(parts) + "\n"
    key = _dump({"scenario": scenario.id, "pass": pass_no, "seed": seed, "sheet": f"grade-sheet-pass{pass_no}.md",
                 "answers": key_answers})
    sheet_path, key_path = store / f"grade-sheet-pass{pass_no}.md", store / f"grade-key-pass{pass_no}.yml"
    result = SheetResult(scenario.id, _label(sheet_path, root), _label(key_path, root), len(order), False)
    if sheet_path.exists() or key_path.exists():
        old_sheet = read_text(sheet_path, result.sheet) if sheet_path.is_file() else None
        old_key = read_text(key_path, result.key) if key_path.is_file() else None
        if (old_sheet, old_key) == (sheet, key):
            result.unchanged = True
            return result
        raise ScenarioError(f"pass {pass_no} of {scenario.id} already has a grade sheet with other content; use another pass number")
    _write(sheet_path, sheet)
    _write(key_path, key)
    return result

