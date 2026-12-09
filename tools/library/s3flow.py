"""Reader for `spec/s3-flow.md`: the ordered S3 step list, the entry records and the decisions outside the table.

A row's cell reads `F1: D-F1-01, D-F1-02; S3: D-S3-01` and may use ranges (`D-P1-01 to D-P1-06`) and a trailing
parenthesis (`(reads C1, C2)`). `position(decision)` is `(row index, place in row)`, both 0-based, so positions compare
with `<` in S3 order."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .catalogue import DECISION_ID, DECISION_ID_RE, SKILL_ID, SKILL_ID_RE, Catalogue, ParseError

S3FLOW_REL = "spec/s3-flow.md"
HEADER = ("#", "Step", "Owning skill: decisions", "Entry condition")


@dataclass(frozen=True)
class Group:
    skill: str                     # the skill the row names before the colon
    decisions: tuple[str, ...]     # ranges expanded, in the order shown


@dataclass(frozen=True)
class Step:
    index: int                     # 0-based row index in file order
    label: str                     # the # column: 1a, 1b, 2 ...
    name: str
    groups: tuple[Group, ...]
    entry_condition: str
    line: int                      # 1-based file line of the row

    @property
    def decisions(self) -> tuple[str, ...]:
        return tuple(d for g in self.groups for d in g.decisions)


@dataclass
class S3Flow:
    steps: list[Step] = field(default_factory=list)
    entry: tuple[str, ...] = ()            # the entry records (D-S2-01, D-S2-03)
    outside_ids: tuple[str, ...] = ()      # decisions the "Outside the table" paragraph places outside by ID
    outside_skills: tuple[str, ...] = ()   # skills whose decisions all belong to other phases
    loopback_takes: tuple[str, ...] = ()   # decisions the paragraph says a skill "takes" on a loop-back: they keep their row

    def position(self, decision: str) -> tuple[int, int] | None:
        """(row index, place in row) of the first row that lists the decision; None for an entry, outside or unplaced one."""
        for step in self.steps:
            decisions = step.decisions
            if decision in decisions:
                return step.index, decisions.index(decision)
        return None

    def rows_of(self, decision: str) -> list[Step]:
        """Every row that lists the decision (more than one is a design error)."""
        return [s for s in self.steps if decision in s.decisions]

    def is_entry(self, decision: str) -> bool:
        return decision in self.entry

    def outside(self, catalogue: Catalogue) -> set[str]:
        """Decisions outside the table: the IDs named, plus every catalogue decision of an outside skill."""
        out = set(self.outside_ids)
        out.update(d.id for d in catalogue.decisions.values() if d.skill in self.outside_skills)
        return out

    def placements(self, catalogue: Catalogue) -> dict[str, list[str]]:
        """For every catalogue decision (and every ID the rows place), where the flow puts it: `row <label>` once per row
        that lists it, `entry`, `outside`. One place each is the intended state; none or several is a design error."""
        outside = self.outside(catalogue)
        ids = list(catalogue.decisions) + [d for s in self.steps for d in s.decisions if d not in catalogue.decisions]
        placed: dict[str, list[str]] = {}
        for d in dict.fromkeys(ids):
            places = [f"row {s.label}" for s in self.rows_of(d)]
            if d in self.entry:
                places.append("entry")
            if d in outside:
                places.append("outside")
            placed[d] = places
        return placed


def _expand(item: str, line: int) -> list[str]:
    item = item.strip()
    if re.fullmatch(DECISION_ID, item):
        return [item]
    m = re.fullmatch(rf"({DECISION_ID}) to ({DECISION_ID})", item)
    if not m:
        raise ParseError(f"cannot read the decision list item '{item}' (expected an ID or 'D-X-01 to D-X-06')", line)
    first, last = m.group(1), m.group(2)
    a, b = first.rsplit("-", 1), last.rsplit("-", 1)
    if a[0] != b[0] or int(a[1]) > int(b[1]):
        raise ParseError(f"range '{item}' must stay within one skill and run upwards", line)
    return [f"{a[0]}-{n:02d}" for n in range(int(a[1]), int(b[1]) + 1)]


def _parse_cell(cell: str, line: int) -> tuple[Group, ...]:
    cell = re.sub(r"\([^)]*\)", "", cell)
    groups = []
    for part in (p.strip() for p in cell.split(";") if p.strip()):
        m = re.fullmatch(rf"({SKILL_ID}):\s*(.+)", part)
        if not m:
            raise ParseError(f"cannot read '{part}' (expected '<skill>: <decision IDs>')", line)
        ids: list[str] = []
        for item in m.group(2).split(","):
            ids += _expand(item, line)
        groups.append(Group(m.group(1), tuple(ids)))
    if not groups:
        raise ParseError("a step row lists no decisions", line)
    return tuple(groups)


def _paragraph_after(text: str, marker: str) -> tuple[str, int]:
    """The blank-line-delimited paragraph that holds `marker`, whitespace-normalised, with the line it starts on."""
    pos = text.find(marker)
    if pos < 0:
        raise ParseError(f"'{marker}' not found")
    start = text.rfind("\n\n", 0, pos) + 2 if text.rfind("\n\n", 0, pos) >= 0 else 0
    end = text.find("\n\n", pos)
    para = text[start:end if end >= 0 else len(text)]
    return " ".join(para.split()), text.count("\n", 0, start) + 1


def parse_s3flow(text: str) -> S3Flow:
    flow = S3Flow()

    columns_seen = False
    for number, line in enumerate(text.split("\n"), 1):
        if not line.lstrip().startswith("|"):
            if columns_seen and flow.steps:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if tuple(cells) == HEADER:
            columns_seen = True
            continue
        if not columns_seen or set("".join(cells)) <= set("-: "):
            continue
        if len(cells) != len(HEADER):
            raise ParseError(f"step row '{cells[0]}' has {len(cells)} columns, expected {len(HEADER)}", number)
        flow.steps.append(Step(len(flow.steps), cells[0], cells[1], _parse_cell(cells[2], number), cells[3], number))
    if not columns_seen:
        raise ParseError("step table not found (a table headed " + " | ".join(HEADER) + ")")
    if not flow.steps:
        raise ParseError("step table has no rows")

    entry_para, _ = _paragraph_after(text, "Entry to S3:")
    flow.entry = tuple(dict.fromkeys(DECISION_ID_RE.findall(entry_para)))
    if not flow.entry:
        raise ParseError("no entry records named after 'Entry to S3:'")

    para, line = _paragraph_after(text, "Outside the table:")
    m = re.search(r"Outside the table:(.*?)\.(?:\s|$)", para)
    if not m:
        raise ParseError("the 'Outside the table' sentence does not end", line)
    outside_ids: list[str] = []
    outside_skills: list[str] = []
    takes: list[str] = []
    # Clauses end at ';' or at ', and <Skill> takes': a clause with the verb "takes" names a decision that keeps its row
    # and is only taken out of order; every other clause names decisions that sit outside the table.
    for clause in re.split(r";|,\s+and\s+(?=\S+\s+takes\b)", m.group(1)):
        ids = DECISION_ID_RE.findall(clause)
        if re.search(r"\btakes\b", clause):
            takes += ids
            continue
        outside_ids += ids
        phrase = re.search(r"\bthe\s+(.+?)\s+decisions\b", clause)
        if phrase:
            outside_skills += SKILL_ID_RE.findall(phrase.group(1))
    flow.outside_ids = tuple(dict.fromkeys(outside_ids))
    flow.outside_skills = tuple(dict.fromkeys(outside_skills))
    flow.loopback_takes = tuple(dict.fromkeys(takes))
    return flow


def load_s3flow(root: Path) -> S3Flow:
    path = Path(root) / S3FLOW_REL
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ParseError(f"cannot read {S3FLOW_REL}: {exc.strerror or exc}") from exc
    return parse_s3flow(text)
