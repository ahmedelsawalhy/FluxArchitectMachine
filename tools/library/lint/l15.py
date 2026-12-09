"""L15 Rules reachable: every disqualify rule (D1 ...), select rule (S1 ...) and the default of each owned decision has a
`rule_triggers` entry in the sidecar, and no entry names a rule that does not exist (`spec/skill-format.md` section 5).
Warns in daily mode, fails at release.

A rule is a list item that starts with its bold ID, as in the skeleton: `- **D1.** ...`, `- **S2.** ...`, `- **Default.** ...`.
The rules of a decision are those between its heading (`### D-A3-02 ...`) and the next heading of the same or a higher
level; a decision held in `references/<slug>/<decision-id>.md` uses every rule line of that file. The default needs an
entry whether or not the section prints a default line. Code fences are ignored."""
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


def _scan(text: str, first_line: int, whole: str | None = None) -> dict[str, tuple[int, dict[str, int]]]:
    """decision ID -> (heading line, {rule: line}). With `whole`, the file is that one decision and headings are ignored."""
    found: dict[str, tuple[int, dict[str, int]]] = {}
    current: tuple[str, int] | None = None
    if whole:
        found[whole] = (first_line, {})
        current = (whole, 0)
    lines = text.split("\n")
    for i, (line, inside) in enumerate(zip(lines, fenced_lines(lines))):
        number = first_line + i
        if inside:
            continue
        h = None if whole else HEADING.match(line)
        if h:
            level, title = len(h.group(1)), h.group(2)
            m = DECISION_HEADING.match(title)
            if m:
                current = (m.group(1), level)
                found.setdefault(m.group(1), (number, {}))
            elif current and level <= current[1]:
                current = None
            continue
        if current:
            r = RULE_LINE.match(line)
            if r:
                found[current[0]][1].setdefault("default" if r.group(1).lower() == "default" else r.group(1), number)
    return found


def _entry_line(meta_text: str, decision: str, rule: str) -> int:
    lines = meta_text.split("\n")
    rule_re = re.compile(rf"\brule:\s*['\"]?{re.escape(rule)}['\"]?(?=[\s,}}]|$)")
    for i, line in enumerate(lines):
        if decision in line and rule_re.search("\n".join(lines[max(0, i - 2):i + 3])):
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

        entries: dict[str, dict[str, list[dict]]] = {}
        triggers = sk.meta.get("rule_triggers")
        for e in triggers if isinstance(triggers, list) else []:
            if isinstance(e, dict) and isinstance(e.get("decision"), str) and isinstance(e.get("rule"), str):
                entries.setdefault(e["decision"], {}).setdefault(e["rule"], []).append(e)

        sections = _scan(sk.body, sk.body_line)
        examined: dict[str, tuple[str, int, dict[str, int]]] = {}      # owned decision -> (file, heading line, rules)
        for d in (d for d in owned if isinstance(d, str)):
            res.checked += 1
            if d in sections:
                examined[d] = (body_rel, *sections[d])
                continue
            ref = ctx.root / "references" / sk.slug / f"{d}.md"
            if ref.is_file():
                examined[d] = (ctx.rel(ref), *_scan(ctx.read(ref), 1, whole=d)[d])
            else:
                add(meta_rel, 1, f"no section for {d} in the body or references, so its rule_triggers cannot be checked")

        for d, (file, heading, rules) in examined.items():
            for rule in [*rules, *(["default"] if "default" not in rules else [])]:
                if rule not in entries.get(d, {}):
                    add(file, rules.get(rule, heading), f"{d} rule {rule} has no rule_triggers entry in the sidecar")

        for d, by_rule in entries.items():
            for rule, found in by_rule.items():
                line = _entry_line(sk.meta_text, d, rule)
                if d not in owned:
                    add(meta_rel, line, f"rule_triggers names {d}, which the skill does not own")
                elif d in examined and rule != "default" and rule not in examined[d][2]:
                    add(meta_rel, line, f"rule_triggers has an entry for {d} rule {rule}, which the decision does not have")
                if len(found) > 1:
                    add(meta_rel, line, f"more than one entry for {d} rule {rule}")
                if any(not str(e.get("trigger_input", "")).strip() for e in found):
                    add(meta_rel, line, f"entry for {d} rule {rule} has an empty trigger_input")
    return res
