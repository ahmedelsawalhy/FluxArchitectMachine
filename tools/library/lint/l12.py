"""L12 Reference limit: at most three references (a card counts as one) and two other skills named per skill; every file
the body names is listed in the sidecar."""
from __future__ import annotations

import re

from . import Result
from ..findings import Finding, ERROR
from .util import as_list

ID = "L12"
RELEASE_ONLY = False
MD_NAME = re.compile(r"(?<![\w./-])((?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.md)\b")
COMMON = "common/library-common.md"


def check(ctx) -> Result:
    res = Result()
    limits = ctx.vocab.get("load_limits", {"max_other_skills": 2, "max_references": 3})
    slugs = ctx.skill_ids()
    for sk in ctx.skills:
        if not sk.skill_text or sk.meta is None:
            continue
        rel = f"{sk.rel}/SKILL.md"
        res.checked += 1
        listed = [r for r in as_list(sk.meta.get("references")) if isinstance(r, str)]   # a malformed field is L03's finding
        if len(listed) > limits["max_references"]:
            res.findings.append(Finding(ID, f"{sk.rel}/skill.meta.yml", 1, ERROR,
                                        f"{len(listed)} references listed, the limit is {limits['max_references']}"))
        named = {m.group(1) for m in MD_NAME.finditer(sk.body)} - {COMMON, "SKILL.md", "skill.meta.yml"}
        for name in sorted(named - set(listed)):
            res.findings.append(Finding(ID, rel, 0, ERROR, f"body names {name}, which the sidecar does not list"))
        others = {slug for slug in slugs if slug != sk.slug and re.search(rf"(?<![\w-]){re.escape(slug)}(?![\w-])", sk.body)}
        if len(others) > limits["max_other_skills"]:
            res.findings.append(Finding(ID, rel, 0, ERROR,
                                        f"body names {len(others)} other skills, the limit is {limits['max_other_skills']}"))
    return res
