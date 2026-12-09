"""L07 Expiry.

A fact cited by any file the render build reads, and past its `recheck_by` date, warns daily and fails at release. The date
the rule compares with is `ctx.today` (`--today`), never the clock read inside the rule. `recheck_by` equal to today is
not expired, as in `render.is_expired`, so the lint and the `re-check due` note in the rendered file agree.

The earliest `recheck_by` of the cited facts is already written into `dist/MANIFEST.yml` by the render build; this rule does
not repeat it. A cited fact whose `recheck_by` is missing or not a date cannot be judged, and is reported at the same severity."""
from __future__ import annotations

from datetime import date

from ..findings import Finding
from ..render import is_expired
from . import Context, Result
from .util import collect_citations

ID = "L07"
RELEASE_ONLY = False


def check(ctx: Context) -> Result:
    severity = ctx.severity_warn_error_at_release()
    citations, scanned = collect_citations(ctx)
    findings: list[Finding] = []
    seen: set[tuple[str, str]] = set()
    for c in citations:
        fact = ctx.register.get(c.fact_id)
        if fact is None or (c.file, c.fact_id) in seen:
            continue            # unresolved markers are L04's; report a fact once per citing file
        seen.add((c.file, c.fact_id))
        recheck = str(fact.data.get("recheck_by", ""))
        try:
            date.fromisoformat(recheck)
        except ValueError:
            findings.append(Finding(ID, c.file, c.line, severity,
                                    f"{c.fact_id} has no valid recheck_by date, so its expiry cannot be judged"))
            continue
        if is_expired(fact.data, ctx.today):
            findings.append(Finding(ID, c.file, c.line, severity,
                                    f"{c.fact_id} is past its recheck_by date {recheck} (checked against {ctx.today.isoformat()}): re-check it"))
    return Result(findings, scanned)
