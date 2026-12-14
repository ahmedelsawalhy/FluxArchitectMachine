"""L04 Fact markers resolve.

Every well-formed `{{F:<id>}}` marker in a rendered source file resolves to a record in the register. Every ID in a skill's
`fact_ids` is cited by that skill, and every ID the skill cites is listed. An illustrative record is never cited by a released
skill: that part runs and fails only at release (daily runs print nothing for it). A `rejected` record (the support check found
it unsupported, owner decision OD39 item 3) is never cited by a released skill either: it warns daily, so the author sees it
early, and fails at release.

A skill's citations are the markers in its SKILL.md body, in its own `references/` folder and in its per-decision references
(`references/<slug>/<decision-id>.md`). Shared service cards have no owning skill, so their markers are checked for
resolution only. Malformed markers belong to L05."""
from __future__ import annotations

import re

from ..findings import Finding, ERROR
from . import Context, Result
from .util import Citation, collect_citations

ID = "L04"
RELEASE_ONLY = False


def _listed_line(meta_text: str, fact_id: str) -> int:
    pattern = re.compile(rf"(?<![\w-]){re.escape(fact_id)}(?![\w-])")
    for number, line in enumerate(meta_text.splitlines(), start=1):
        if pattern.search(line):
            return number
    return 0


def check(ctx: Context) -> Result:
    findings: list[Finding] = []
    citations, scanned = collect_citations(ctx)

    for c in citations:
        fact = ctx.register.get(c.fact_id)
        if fact is None:
            findings.append(Finding(ID, c.file, c.line, ERROR, f"marker {c.fact_id} is not in the register"))
        elif fact.illustrative and ctx.release:
            findings.append(Finding(ID, c.file, c.line, ERROR,
                                    f"{c.fact_id} is an illustrative record (a teaching example): a released skill never cites it"))
        elif fact.status == "rejected":
            findings.append(Finding(ID, c.file, c.line, ctx.severity_warn_error_at_release(),
                                    f"{c.fact_id} is rejected (the support check found it does not support its claim or value): "
                                    "a released skill never cites it; cite a verified fact or write the value as unknown"))

    sidecars = 0
    for sk in ctx.skills:
        if sk.meta is None:
            continue
        listed = sk.meta.get("fact_ids")
        if not isinstance(listed, list):
            continue
        sidecars += 1
        meta_rel = f"{sk.rel}/skill.meta.yml"
        mine = [c for c in citations if c.owner == sk.slug]
        used = {c.fact_id for c in mine}
        listed_ids = [str(i) for i in listed]
        for fact_id in dict.fromkeys(listed_ids):
            if fact_id not in used:
                extra = "" if ctx.register.get(fact_id) else " and is not in the register"
                findings.append(Finding(ID, meta_rel, _listed_line(sk.meta_text, fact_id), ERROR,
                                        f"{fact_id} is listed in fact_ids but the skill never cites it{extra}"))
        first: dict[str, Citation] = {}
        for c in mine:
            first.setdefault(c.fact_id, c)
        for fact_id, c in first.items():
            # An unresolved marker is already reported once; listing it would not fix it.
            if fact_id not in listed_ids and ctx.register.get(fact_id) is not None:
                findings.append(Finding(ID, c.file, c.line, ERROR, f"{fact_id} is cited here but not listed in fact_ids of {meta_rel}"))

    return Result(findings, scanned + sidecars)
