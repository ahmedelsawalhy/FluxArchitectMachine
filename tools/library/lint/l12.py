"""L12 Reference limit: more than three references (a card counts as one) is an advisory warning, because load is measured and
reported and a skill is not cut to fit (owner decision OD15); more than two other skills named per skill, and a file the body
names that the sidecar does not list, are errors. The skill's own per-decision references (`references/<slug>/<decision-id>.md`
for an owned decision) are not counted among the three."""
from __future__ import annotations

import re

from . import Result
from ..findings import Finding, ERROR, WARN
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
            res.findings.append(Finding(ID, f"{sk.rel}/skill.meta.yml", 1, WARN,
                                        f"{len(listed)} references listed, above the advisory limit of {limits['max_references']}; "
                                        "report the measured load, do not cut content"))
        # A per-decision reference of this skill is not one of the three references (spec/skill-format.md section 5): the sidecar
        # cannot list it, and L17 requires the body to name it.
        owned = {d for d in as_list(sk.meta.get("decisions_owned")) if isinstance(d, str)}
        per_decision = {f"references/{sk.slug}/{d}.md" for d in owned}
        named = {m.group(1) for m in MD_NAME.finditer(sk.body)} - {COMMON, "SKILL.md", "skill.meta.yml"} - per_decision
        for name in sorted(named - set(listed)):
            res.findings.append(Finding(ID, rel, 0, ERROR, f"body names {name}, which the sidecar does not list"))
        others = {slug for slug in slugs if slug != sk.slug and re.search(rf"(?<![\w-]){re.escape(slug)}(?![\w-])", sk.body)}
        if len(others) > limits["max_other_skills"]:
            res.findings.append(Finding(ID, rel, 0, ERROR,
                                        f"body names {len(others)} other skills, the limit is {limits['max_other_skills']}"))
    return res
