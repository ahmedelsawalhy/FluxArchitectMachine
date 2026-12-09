"""L01 Structure and size: body sections in order; size budgets with a 10% warn band."""
from __future__ import annotations

import re

from . import Result
from ..findings import Finding, ERROR
from .util import headings, rendered_words, size_finding

ID = "L01"
RELEASE_ONLY = False

SECTIONS = ["Inputs", "Decisions", "Residency check", "Appraisal", "Output", "Done check", "Escalate when", "Capability switch"]
DECISION_REF = re.compile(r"^D-[A-Z0-9]+-[0-9]{2}\.md$")


def _section_bodies(body: str) -> dict[str, str]:
    marks = headings(body, 2)
    lines = body.split("\n")
    out = {}
    for n, (title, line) in enumerate(marks):
        end = marks[n + 1][1] - 1 if n + 1 < len(marks) else len(lines)
        out[title] = "\n".join(lines[line:end]).strip()
    return out


def check(ctx) -> Result:
    res = Result()
    for sk in ctx.skills:
        rel = f"{sk.rel}/SKILL.md"
        if not sk.skill_text:
            res.findings.append(Finding(ID, sk.rel, 0, ERROR, "skill folder has no SKILL.md"))
            continue
        res.checked += 1
        titles = [t for t, _ in headings(sk.body, 2)]
        positions = []
        for name in SECTIONS:
            if name not in titles:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"missing section '{name}'"))
            else:
                positions.append(titles.index(name))
        if positions != sorted(positions):
            res.findings.append(Finding(ID, rel, 0, ERROR, "body sections are out of order"))
        for name, text in _section_bodies(sk.body).items():
            if name in SECTIONS and not text:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"section '{name}' is empty: give a line pointing to the common file"))
        f = size_finding(ID, rel, rendered_words(ctx, sk.body, rel), "skill body", 1200)
        if f:
            res.findings.append(f)
        for ref in sk.reference_files:
            rrel = ctx.rel(ref)
            res.checked += 1
            budget = 450 if DECISION_REF.match(ref.name) else 1500
            f = size_finding(ID, rrel, rendered_words(ctx, ctx.read(ref), rrel), "reference", budget)
            if f:
                res.findings.append(f)
    common = ctx.common_path()
    if common.is_file():
        res.checked += 1
        f = size_finding(ID, ctx.rel(common), rendered_words(ctx, ctx.read(common), ctx.rel(common)), "common file", 900)
        if f:
            res.findings.append(f)
    for ref in ctx.shared_reference_files():
        rrel = ctx.rel(ref)
        res.checked += 1
        words = rendered_words(ctx, ctx.read(ref), rrel)
        if "azure-services" in ref.parts:
            f = size_finding(ID, rrel, words, "service card", 250, low=150)
        elif DECISION_REF.match(ref.name):
            f = size_finding(ID, rrel, words, "per-decision reference", 450)
        else:
            f = size_finding(ID, rrel, words, "reference", 1500)
        if f:
            res.findings.append(f)
    return res
