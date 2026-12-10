"""L15 Rules reachable: every disqualify rule (D1 ...), select rule (S1 ...) and the default of each owned decision has a
`rule_triggers` entry in the sidecar, and no entry names a rule that does not exist (`spec/skill-format.md` section 5).
Warns in daily mode, fails at release.

A rule is a list item that starts with its bold ID, as in the skeleton: `- **D1.** ...`, `- **S2.** ...`, `- **Default.** ...`.
The rules of a decision are those between its heading (`### D-A3-02 ...`) and the next heading of the same or a higher
level; a decision held in `references/<slug>/<decision-id>.md` uses every rule line of that file. The default needs an
entry whether or not the section prints a default line. Code fences are ignored.

Decisions with parts (owner decision OD22): a heading `Part A: ...` deeper than the decision heading starts part A, and the
part runs to the next part heading or the end of the decision. In a per-decision reference a `Part X` heading at any level
starts a part. Rule IDs are scoped to the part, so each part is checked on its own: every rule and the default of each part
needs an entry carrying that part's letter, every part needs a default line, and the same rule ID in two parts needs one
entry each. A rule line between the decision heading and its first part is reported. An entry without `part` for a decision
with parts, or with `part` for a decision without parts, is reported. A decision without parts is checked as before.

Layout faults that would otherwise merge or drop rules are reported (gate-od22 review S4): a part letter used twice in one
decision; a rule ID (or Default) written twice in one scope, a part or a part-less decision; a heading or bold label that
looks like a part but is not a `Part X` heading (any case of `part x`, or `**Part A**`), which starts no part; and a `Part`
heading at or above the decision heading's level, which ends the decision. A non-Part heading at or above the current part
heading's level ends the part, so rules after it sit outside any part and are reported as such."""
from __future__ import annotations

import re

from . import Result
from ..catalogue import DECISION_ID
from ..findings import Finding
from .util import fenced_lines

ID = "L15"
RELEASE_ONLY = False

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$")
RULE_LINE = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?\*\*(D[1-9][0-9]*|S[1-9][0-9]*|[Dd]efault)\.?\*\*")
DECISION_HEADING = re.compile(rf"({DECISION_ID})\b")
PART_HEADING = re.compile(r"Part[ \t]+([A-Z])\b")
LOOSE_PART = re.compile(r"part[ \t]+[a-z]\b", re.IGNORECASE)           # looks like a part heading in any case
PART_LABEL = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?\*\*[ \t]*part[ \t]+[a-z]\b", re.IGNORECASE)   # a bold label, not a heading

Key = tuple[str | None, str]          # (part letter or None, rule ID or "default")


class Section:
    """One decision as written: its heading line, its parts (letter -> heading line) and its rules keyed by (part, rule)."""

    def __init__(self, decision: str, line: int):
        self.decision = decision
        self.line = line
        self.parts: dict[str, int] = {}
        self.rules: dict[Key, int] = {}
        self.problems: list[tuple[int, str]] = []    # (line, message): layout faults found while reading the decision

    def start_part(self, letter: str, line: int) -> None:
        if letter in self.parts:
            self.problems.append((line, f"{self.decision} has part {letter} twice (first at line {self.parts[letter]}): "
                                        "each part letter is used once in a decision"))
        else:
            self.parts[letter] = line

    def add_rule(self, part: str | None, rule: str, line: int) -> None:
        if (part, rule) in self.rules:
            scope = "part" if part else "decision"
            self.problems.append((line, f"{_label(self.decision, part, rule)} is written more than once (first at line "
                                        f"{self.rules[(part, rule)]}): a rule ID is used once in its {scope}"))
        else:
            self.rules[(part, rule)] = line

    def not_a_part(self, text: str, line: int) -> None:
        self.problems.append((line, f"{self.decision}: '{text}' looks like a part label but is not a 'Part X: ...' heading "
                                    "(capital P, capital letter), so it starts no part"))

    def outside(self) -> dict[str, int]:
        """Rule lines that sit before the first part heading of a decision written in parts."""
        return {r: n for (p, r), n in self.rules.items() if p is None} if self.parts else {}

    def checked_rules(self) -> dict[Key, int]:
        """Rules that need an entry, with the default of every part (or of the whole decision) whether or not it is printed."""
        rules = {k: n for k, n in self.rules.items() if k[0] is not None or not self.parts}
        for part in (list(self.parts) if self.parts else [None]):
            rules.setdefault((part, "default"), self.parts.get(part, self.line) if part else self.line)
        return rules


def _scan(text: str, first_line: int, whole: str | None = None) -> dict[str, Section]:
    """decision ID -> Section. With `whole`, the file is that one decision: a `Part X` heading at any level starts a part and
    other headings are ignored."""
    found: dict[str, Section] = {}
    current: tuple[str, int] | None = None          # (decision, heading level)
    part: str | None = None
    part_level = 0                                  # heading level of the current part; 0 when outside a part
    if whole:
        found[whole] = Section(whole, first_line)
        current = (whole, 0)
    lines = text.split("\n")
    for i, (line, inside) in enumerate(zip(lines, fenced_lines(lines))):
        number = first_line + i
        if inside:
            continue
        h = HEADING.match(line)
        if h:
            level, title = len(h.group(1)), h.group(2)
            p = PART_HEADING.match(title)
            loose = not p and LOOSE_PART.match(title)
            m = None if whole else DECISION_HEADING.match(title)
            if m:
                current, part, part_level = (m.group(1), level), None, 0
                found.setdefault(m.group(1), Section(m.group(1), number))
            elif current and level <= current[1]:
                if p or loose:
                    found[current[0]].problems.append((number, (
                        f"{current[0]}: heading '{title}' is at or above the level of the {current[0]} heading, so it ends "
                        f"{current[0]} and the rules under it are not read; a part heading goes one level below the decision heading")))
                current, part, part_level = None, None, 0
            elif current and p:
                part, part_level = p.group(1), level
                found[current[0]].start_part(part, number)
            elif current:
                if loose:
                    found[current[0]].not_a_part(title, number)
                if part_level and level <= part_level:      # a sibling heading ends the part; later rules sit outside it
                    part, part_level = None, 0
            continue
        if current:
            r = RULE_LINE.match(line)
            if r:
                rule = "default" if r.group(1).lower() == "default" else r.group(1)
                found[current[0]].add_rule(part, rule, number)
            elif PART_LABEL.match(line):
                found[current[0]].not_a_part(line.strip(), number)
    return found


def _label(decision: str, part: str | None, rule: str | None = None) -> str:
    text = decision + (f" part {part}" if part else "")
    return text + (f" rule {rule}" if rule else "")


def _entry_line(meta_text: str, decision: str, rule: str, part: str | None = None) -> int:
    lines = meta_text.split("\n")
    rule_re = re.compile(rf"\brule:\s*['\"]?{re.escape(rule)}['\"]?(?=[\s,}}]|$)")
    part_re = re.compile(rf"\bpart:\s*['\"]?{re.escape(part)}['\"]?(?=[\s,}}]|$)") if part else None
    for i, line in enumerate(lines):
        window = "\n".join(lines[max(0, i - 2):i + 3])
        if decision in line and rule_re.search(window) and (part_re is None or part_re.search(window)):
            return i + 1
    return next((i + 1 for i, l in enumerate(lines) if l.startswith("rule_triggers")), 1)


def check(ctx) -> Result:
    res = Result()
    sev = ctx.severity_warn_error_at_release()
    for sk in ctx.skills:
        owned = sk.meta.get("decisions_owned") if sk.meta else None
        if not isinstance(owned, list):
            continue
        meta_rel, body_rel = f"{sk.rel}/skill.meta.yml", f"{sk.rel}/SKILL.md"

        def add(file: str, line: int, message: str) -> None:
            res.findings.append(Finding(ID, file, line, sev, message))

        entries: dict[str, dict[Key, list[dict]]] = {}
        triggers = sk.meta.get("rule_triggers")
        for e in triggers if isinstance(triggers, list) else []:
            if isinstance(e, dict) and isinstance(e.get("decision"), str) and isinstance(e.get("rule"), str):
                part = e.get("part") if isinstance(e.get("part"), str) and e.get("part") else None
                entries.setdefault(e["decision"], {}).setdefault((part, e["rule"]), []).append(e)

        sections = _scan(sk.body, sk.body_line)
        examined: dict[str, tuple[str, Section]] = {}      # owned decision -> (file, section)
        for d in (d for d in owned if isinstance(d, str)):
            res.checked += 1
            if d in sections:
                examined[d] = (body_rel, sections[d])
                continue
            ref = ctx.root / "references" / sk.slug / f"{d}.md"
            if ref.is_file():
                examined[d] = (ctx.rel(ref), _scan(ctx.read(ref), 1, whole=d)[d])
            else:
                add(meta_rel, 1, f"no section for {d} in the body or references, so its rule_triggers cannot be checked")

        for d, (file, sec) in examined.items():
            for line, message in sec.problems:
                add(file, line, message)
            for rule, line in sec.outside().items():
                add(file, line, f"{d} rule {rule} sits outside a part: a decision written in parts has every rule inside a part")
            for part, line in sec.parts.items():
                if (part, "default") not in sec.rules:
                    add(file, line, f"{_label(d, part)} has no Default rule")
            for (part, rule), line in sec.checked_rules().items():
                if (part, rule) not in entries.get(d, {}):
                    add(file, line, f"{_label(d, part, rule)} has no rule_triggers entry in the sidecar")

        for d, by_key in entries.items():
            sec = examined[d][1] if d in examined else None
            for (part, rule), found in by_key.items():
                line = _entry_line(sk.meta_text, d, rule, part)
                if d not in owned:
                    add(meta_rel, line, f"rule_triggers names {d}, which the skill does not own")
                elif sec is not None:
                    if sec.parts and part is None:
                        add(meta_rel, line, f"entry for {d} rule {rule} has no part, but the decision is written in parts")
                    elif not sec.parts and part is not None:
                        add(meta_rel, line, f"entry for {d} rule {rule} names part {part}, but the decision has no parts")
                    elif part is not None and part not in sec.parts:
                        add(meta_rel, line, f"rule_triggers has an entry for {_label(d, part)}, which the decision does not have")
                    elif rule != "default" and (part, rule) not in sec.rules:
                        add(meta_rel, line, f"rule_triggers has an entry for {_label(d, part, rule)}, which the decision does not have")
                if len(found) > 1:
                    add(meta_rel, line, f"more than one entry for {_label(d, part, rule)}")
                if any(not str(e.get("trigger_input", "")).strip() for e in found):
                    add(meta_rel, line, f"entry for {_label(d, part, rule)} has an empty trigger_input")
    return res
