"""L17 Decisions per body: at most three decision subsections (four warns); every owned decision appears exactly once, as a
body subsection or as references/<slug>/<decision-id>.md listed in one line; each section is complete."""
from __future__ import annotations

import re

from . import Result
from ..findings import Finding, ERROR, WARN
from .util import as_list, headings, split_body, visible_text

ID = "L17"
RELEASE_ONLY = False
DECISION_HEAD = re.compile(r"^(D-[A-Z0-9]+-[0-9]{2})\b")
REQUIRED_MARKERS = ["**Disqualify", "**Select", "**Default.**", "**Options**"]


def _decisions_section(body: str) -> str:
    marks = headings(body, 2)
    lines = body.split("\n")
    for n, (title, line) in enumerate(marks):
        if title == "Decisions":
            end = marks[n + 1][1] - 1 if n + 1 < len(marks) else len(lines)
            return "\n".join(lines[line:end])
    return ""


def _section_findings(did: str, text: str, rel: str) -> list[Finding]:
    """A decision section is complete when a scope line precedes the rules and all four parts are present, so S3 can load it alone.
    Leading heading lines (a per-decision reference starts with its title) are not a scope line. A marker or scope text inside an
    HTML comment or a code fence does not count: the agent does not read it as part of the decision."""
    out: list[Finding] = []
    text = visible_text(text)
    scope = ""
    if "**Disqualify" in text:
        scope = "\n".join(l for l in text.split("**Disqualify")[0].split("\n") if not l.lstrip().startswith("#")).strip()
    if not scope:
        out.append(Finding(ID, rel, 0, ERROR, f"{did} has no scope line before its rules"))
    for marker in REQUIRED_MARKERS:
        if marker not in text:
            out.append(Finding(ID, rel, 0, ERROR, f"{did} is incomplete: missing {marker.strip('*. ')}"))
    return out


def check(ctx) -> Result:
    res = Result()
    for sk in ctx.skills:
        if not sk.skill_text or sk.meta is None:
            continue
        rel = f"{sk.rel}/SKILL.md"
        res.checked += 1
        owned = [d for d in as_list(sk.meta.get("decisions_owned")) if isinstance(d, str)]
        section = _decisions_section(sk.body)
        lines = section.split("\n")
        subs = headings(section, 3)
        in_body: list[str] = []
        for n, (title, line) in enumerate(subs):
            m = DECISION_HEAD.match(title)
            if not m:
                continue
            did = m.group(1)
            in_body.append(did)
            end = subs[n + 1][1] - 1 if n + 1 < len(subs) else len(lines)
            res.findings += _section_findings(did, "\n".join(lines[line:end]), rel)
        if len(in_body) > 4:
            res.findings.append(Finding(ID, rel, 0, ERROR, f"{len(in_body)} decision subsections in the body, the limit is 3"))
        elif len(in_body) == 4:
            res.findings.append(Finding(ID, rel, 0, WARN, "4 decision subsections in the body, the limit is 3"))
        by_reference = []
        for did in owned:
            path = f"references/{sk.slug}/{did}.md"
            if (ctx.root / path).is_file() and re.search(rf"^.*{re.escape(path)}.*$", sk.body, re.M):
                by_reference.append(did)
                res.checked += 1
                res.findings += _section_findings(did, split_body(ctx.read(ctx.root / path))[0], path)
        for did in owned:
            count = in_body.count(did) + (1 if did in by_reference else 0)
            if count == 0:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"owned decision {did} is neither a body subsection nor a listed per-decision reference"))
            elif count > 1:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"owned decision {did} appears {count} times"))
        for did in in_body:
            if did not in owned:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"body decides {did}, which the sidecar does not list as owned"))
    return res
