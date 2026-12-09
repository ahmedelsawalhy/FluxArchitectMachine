"""Reader for `spec/decision-catalogue.md`: the decision tables (ID, Decision, Key inputs, Feeds, Residency depends on).

Only tables whose header row names those columns are read. Other tables (handoffs, assignments) are ignored. A malformed
decision row raises `ParseError`, so a rule never runs on half a catalogue."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .patterns import DECISION_ID      # from spec/vocabulary.yml (decision_id.pattern)

SKILL_ID = r"(?:F[1-7]|P[1-6]|A[1-9]|X1|S[1-6])"   # the vocabulary lists skill IDs but gives no pattern; tests keep this equal to the list
DECISION_ID_RE = re.compile(DECISION_ID)
SKILL_ID_RE = re.compile(rf"\b{SKILL_ID}\b")

CATALOGUE_REL = "spec/decision-catalogue.md"
COLUMNS = ("ID", "Decision", "Key inputs", "Feeds", "Residency depends on")


class ParseError(ValueError):
    """A spec file does not have the shape the parser needs. `line` is the 1-based file line, 0 when not tied to one."""

    def __init__(self, message: str, line: int = 0):
        super().__init__(message)
        self.line = line


@dataclass(frozen=True)
class Decision:
    id: str
    skill: str                     # owning skill ID (the part of the ID after "D-")
    text: str                      # the Decision column
    key_inputs_text: str           # the Key inputs column as written
    key_inputs: tuple[str, ...]    # decision IDs named in it, in order, without repeats
    feeds_text: str
    feeds: tuple[str, ...]         # skill IDs named in Feeds ("Every design skill" names none)
    residency: str                 # the "Residency depends on" column
    section: str                   # the "## " heading above the table
    line: int                      # 1-based file line of the row


@dataclass
class Catalogue:
    decisions: dict[str, Decision] = field(default_factory=dict)
    declared_total: int | None = None                       # "holds **124 decisions**" in the prose
    declared_by_section: dict[str, int] = field(default_factory=dict)   # "Foundations 27, Power Platform 30, ..."

    def by_skill(self, skill: str) -> list[Decision]:
        return [d for d in self.decisions.values() if d.skill == skill]


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _unique(items) -> tuple[str, ...]:
    return tuple(dict.fromkeys(items))


def parse_catalogue(text: str) -> Catalogue:
    cat = Catalogue()
    prose = " ".join(text.split())
    m = re.search(r"holds \*\*(\d+) decisions\*\*", prose)
    if m:
        cat.declared_total = int(m.group(1))
    m = re.search(r"\*\*\d+ decisions\*\* owned by [^:]*: (.+?)\.(?: |$)", prose)
    if m:
        cat.declared_by_section = {name.strip(): int(n) for name, n in re.findall(r"([A-Za-z][A-Za-z -]*?) (\d+)(?:,|$)", m.group(1))}

    section, columns = "", None
    for number, line in enumerate(text.split("\n"), 1):
        if line.startswith("## "):
            section = line[3:].strip()
        if not line.lstrip().startswith("|"):
            columns = None
            continue
        cells = _cells(line)
        if cells and cells[0] == "ID":
            columns = {name: cells.index(name) for name in COLUMNS} if all(c in cells for c in COLUMNS) else None
            continue
        if columns is None or set("".join(cells)) <= set("-: "):
            continue
        first = cells[0]
        if not first.startswith("D-"):
            continue
        if not re.fullmatch(DECISION_ID, first):
            raise ParseError(f"decision ID {first} does not match the decision ID pattern", number)
        if len(cells) != len(COLUMNS):
            raise ParseError(f"{first}: the row has {len(cells)} columns, expected {len(COLUMNS)}", number)
        if first in cat.decisions:
            raise ParseError(f"{first} appears twice (also on line {cat.decisions[first].line})", number)
        keys, feeds = cells[columns["Key inputs"]], cells[columns["Feeds"]]
        cat.decisions[first] = Decision(
            id=first, skill=first.split("-")[1], text=cells[columns["Decision"]],
            key_inputs_text=keys, key_inputs=_unique(DECISION_ID_RE.findall(keys)),
            feeds_text=feeds, feeds=_unique(SKILL_ID_RE.findall(feeds)),
            residency=cells[columns["Residency depends on"]], section=section, line=number)
    if not cat.decisions:
        raise ParseError("no decision table found (a table headed " + ", ".join(COLUMNS) + ")")
    return cat


def load_catalogue(root: Path) -> Catalogue:
    path = Path(root) / CATALOGUE_REL
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ParseError(f"cannot read {CATALOGUE_REL}: {exc.strerror or exc}") from exc
    return parse_catalogue(text)
