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
  `random.Random("<seed>:<pass>")`, so one seed gives one sheet and another pass with the same seed gives another order. A
  written pass is never replaced by a different sheet. The sheet holds the task as given (identical in both conditions), the
  Expected, Must state, Disqualifiers and Grader notes sections as written, and the answers; the scenario ID, skills and
  condition are only in the key.
- Stripping (answers only; the scenario's own fields are shown as written): markdown headings, setext underlines and code-fence
  lines are removed; decision-record field labels (`chosen:` and the rest) are removed and the `decision`, `rule_fired`,
  `depends_on` and `skill` lines dropped; `{{F:id}}` becomes the fact ID and a rendered marker `[F-.., checked <date>, ..]`
  becomes `(F-.., checked <date>, ..)`, keeping the value for rubric dimension 5; library paths, `SKILL.md`, skill and pack
  slugs and IDs, decision IDs, rule IDs (D1, S2, also `rule D1`), the words skill and library, "common file", "decision
  catalogue" and condition labels are removed, then empty brackets and stray spaces are tidied. Skill titles are not removed:
  they are everyday phrases (Identity, Data and analytics) and removing them would change answers. A bare skill ID also
  removes a look-alike such as a P1 priority label."""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .loaders import LoadError, load_register, load_vocabulary, load_yaml_text, read_text, split_frontmatter
from .patterns import DECISION_ID, FACT_ID, SKILL_ID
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
REQUIRED_HEADER = ("id", "skills", "source", "tier", "decision under test", "condition")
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
    sections: dict[str, str]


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


def parse_scenario(path: Path, root: Path) -> Scenario:
    text = _read_input(path, root, "scenario file")
    rel = _label(path, root)
    skills_by_id, packs_by_id = _vocabulary_ids(root)

    def bad(message: str) -> ScenarioError:
        return ScenarioError(f"{rel}: {message}")

    if not text.startswith("# "):
        raise bad("the first line must be the title, '# <id>: <title>'")
    first = _SECTION.search(text)
    head = text[:first.start()] if first else text
    header: dict[str, str] = {}
    for line in head.split("\n")[1:]:
        m = _HEADER.match(line)
        if m:
            header[m.group(1).strip().lower()] = m.group(2).strip()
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
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections[m.group(1)] = text[m.end():end].strip("\n").strip()
    for name in SECTIONS:
        if not sections.get(name):
            raise bad(f"the section '## {name}' is missing or empty")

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
                    {k: sections[k] for k in SECTIONS})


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


def prepare(root: Path, scenario_path: Path, dry: bool = False) -> PrepResult:
    scenario = parse_scenario(scenario_path, root)
    fixed_line = fixed_answer_line(root)
    facts = _facts_extract(root, scenario)
    upstream_rel, upstream = _upstream(root, scenario)
    catalogue = _catalogue(root)
    entries, optional = load_list(root, scenario, "\n".join(catalogue))
    task = _task(scenario, facts, upstream, fixed_line)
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


_DROP_LINE = re.compile(r"^\s{0,3}(?:#{1,6}(?:\s.*)?|=+\s*|-{3,}\s*|(?:```|~~~).*)$"
                        r"|^\s*(?:-\s+)?(?:decision|rule_fired|depends_on|skill)\s*:")
_LABEL_KEYS = ("chosen", "rejected", "option", "reason", "benefit", "effort", "time", "run_cost", "licence_cost", "risk",
               "residency", "facets_in_scope", "verdict", "meets_requirement", "open_questions", "date", "status",
               "supersedes", "context", "drivers", "rationale", "facts", "assumptions", "open_question_details",
               "consequences", "revisit_when", "escalations")
_LABEL = re.compile(r"^(\s*(?:-\s+)?)(?:" + "|".join(_LABEL_KEYS) + r")\s*:[ \t]?")
_EMPTY_BRACKETS = re.compile(r"\(\s*(?:[,;:]\s*)*\)|\[\s*(?:[,;:]\s*)*\]")
_ONLY_PUNCTUATION = re.compile(r"^[\s\-*+:;,.|>]*$")


def strip_answer(text: str, skill_ids: list[str], slugs: list[str]) -> str:
    """The answer with what could reveal its condition removed (see the module notes)."""
    subs: list[tuple[str, str, int]] = [
        (r"\{\{F:(" + FACT_ID + r")\}\}", r"\1", 0),
        (r"\[(" + FACT_ID + r"), (checked [^\]\n]*)\]", r"(\1, \2)", 0),
        (r"(?:\bdist/)?\b(?:skills|references|common)/[\w./-]+", "", 0),
        (r"\b(?:with|without)[- ](?:the\s+)?skills?\b", "", re.I),
        (r"\bcondition\s*:\s*(?:with|without)\b", "", re.I),
        (r"\bSKILL\.md\b", "", re.I),
        (r"\blibrary[- ]common(?:\.md)?\b", "", re.I),
        (r"\bcommon file\b", "", re.I),
        (r"\bdecision catalogue\b", "", re.I),
        ("(?<![\\w-])(?:" + "|".join(re.escape(s) for s in slugs) + ")(?![\\w-])", "", 0),
        (r"(?<![\w-])(?:" + DECISION_ID + r")(?:'s)?(?![\w-])", "", 0),
        (r"(?<![\w-])(?:rules?\s+)?[DS][1-9][0-9]?(?![\w-])", "", 0),
        ("(?<![\\w-])(?:" + "|".join(re.escape(i) for i in skill_ids) + ")(?![\\w-])", "", 0),
        (r"\bskills?\b", "", re.I),
        (r"\blibrary\b", "", re.I),
    ]
    out = []
    for line in text.split("\n"):
        if not line.strip():
            out.append("")
            continue
        if _DROP_LINE.match(line):
            out.append("")
            continue
        new = _LABEL.sub(r"\1", line)
        for pattern, repl, flags in subs:
            new = re.sub(pattern, repl, new, flags=flags)
        indent = re.match(r"^\s*", new).group(0)
        body = re.sub(r"[ \t]{2,}", " ", new[len(indent):])
        previous = None
        while previous != body:
            previous = body
            body = _EMPTY_BRACKETS.sub("", body)
            body = re.sub(r"\(\s*[,;]\s*", "(", body)
            body = re.sub(r"\s*[,;]\s*\)", ")", body)
            body = re.sub(r",\s*,", ",", body)
            body = re.sub(r"[ \t]+([,.;:!?)\]])", r"\1", body)
            body = re.sub(r"[ \t]{2,}", " ", body)
        new = (indent + body).rstrip()
        out.append("" if _ONLY_PUNCTUATION.match(new) else new)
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


def grade_sheet(root: Path, scenario_path: Path, pass_no: int, seed: int) -> SheetResult:
    scenario = parse_scenario(scenario_path, root)
    _load_prep(root, scenario.id)
    store = store_dir(root, scenario.id)
    task_path = store / "prompt-without.md"
    task = read_text(task_path, _label(task_path, root)) if task_path.is_file() else None
    if task is None:
        raise ScenarioError(f"{scenario.id} has no stored prompt: run scenario-prep first")
    latest: dict[str, dict] = {}
    for attempt in _load_index(root, scenario.id)["attempts"]:
        if attempt["run"] not in latest or attempt["attempt"] > latest[attempt["run"]]["attempt"]:
            latest[attempt["run"]] = attempt
    slots = [f"{c}-{n}" for c in CONDITIONS for n in range(1, RUNS_PER_CONDITION + 1)]
    missing = [s for s in slots if s not in latest]
    if missing:
        raise ScenarioError(f"{scenario.id} has no stored answer for {', '.join(missing)}; every run slot needs one before grading")
    order = [latest[s] for s in slots]
    random.Random(f"{seed}:{pass_no}").shuffle(order)
    skill_ids, slugs = _names(root)
    parts = [f"# Grade sheet, pass {pass_no}", f"seed: {seed}\nanswers: {len(order)}, in an order shuffled with this seed for this pass",
             "Grade each answer on its own, against the task as given and the grading fields below.",
             "## Task as given\n\n" + task.strip("\n")]
    parts += [f"## {name}\n\n{scenario.sections[name]}" for name in GRADER_SECTIONS]
    key_answers = []
    for i, attempt in enumerate(order, start=1):
        answer_path = store / attempt["file"]
        answer = read_text(answer_path, _label(answer_path, root))
        parts.append(f"## Answer {i}\n\n" + strip_answer(answer, skill_ids, slugs).strip("\n"))
        key_answers.append({"label": f"Answer {i}", "run": attempt["run"], "condition": attempt["condition"],
                            "attempt": attempt["attempt"], "file": attempt["file"]})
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

