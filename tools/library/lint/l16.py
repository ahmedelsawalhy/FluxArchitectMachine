"""L16 Dependencies run forward: every `depends_on` ID in a skill is an S3 entry record, or in an earlier row, or earlier in
the same row of the `spec/s3-flow.md` order.

`depends_on` is not a field of `spec/skill-meta.schema.json` (the schema allows no extra keys); the rule reads the sidecar
key `depends_on`, a list of decision IDs. A skill-level list has no single decision to compare with, so each ID must come
before the first of the skill's owned decisions in the S3 order. A skill none of whose decisions is in a row (the delivery
skills outside S3) has no position: only the ID itself is checked."""
from __future__ import annotations

import re

from . import Result
from ..catalogue import DECISION_ID
from ..findings import Finding, ERROR
from ..s3flow import S3FLOW_REL, ParseError, load_s3flow

ID = "L16"
RELEASE_ONLY = False


def _line_of(meta_text: str, value: str) -> int:
    """Line of the first mention of `value` after the `depends_on` key, else the key's line, else 1."""
    lines = meta_text.split("\n")
    key = next((i for i, l in enumerate(lines) if re.match(r"\s*depends_on\s*:", l)), None)
    if key is None:
        return 1
    for i in range(key, len(lines)):
        if value and value in lines[i]:
            return i + 1
    return key + 1


def check(ctx) -> Result:
    res = Result()
    try:
        flow = load_s3flow(ctx.root)
    except ParseError as exc:
        res.findings.append(Finding(ID, S3FLOW_REL, exc.line, ERROR, f"the S3 flow cannot be read: {exc}"))
        return res
    for sk in ctx.skills:
        if sk.meta is None:
            continue
        res.checked += 1
        rel = f"{sk.rel}/skill.meta.yml"
        deps = sk.meta.get("depends_on")
        if deps is None:
            continue
        if not isinstance(deps, list):
            res.findings.append(Finding(ID, rel, _line_of(sk.meta_text, ""), ERROR, "depends_on must be a list of decision IDs"))
            continue
        owned = sk.meta.get("decisions_owned")
        owned = [d for d in owned if isinstance(d, str)] if isinstance(owned, list) else []
        placed = [(flow.position(d), d) for d in owned if flow.position(d) is not None]
        first_pos, first_decision = min(placed) if placed else (None, None)
        for dep in deps:
            line = _line_of(sk.meta_text, str(dep))
            if not isinstance(dep, str) or not re.fullmatch(DECISION_ID, dep):
                res.findings.append(Finding(ID, rel, line, ERROR, f"depends_on entry {dep!r} is not a decision ID"))
            elif flow.is_entry(dep):
                continue
            elif flow.position(dep) is None:
                res.findings.append(Finding(ID, rel, line, ERROR, f"depends_on {dep} is not an entry record and is in no S3 row"))
            elif first_pos is not None and not flow.position(dep) < first_pos:
                step = flow.steps[flow.position(dep)[0]].label
                res.findings.append(Finding(ID, rel, line, ERROR, f"depends_on {dep} (step {step}) does not come before {first_decision}, the skill's first decision in the S3 order"))
    return res
