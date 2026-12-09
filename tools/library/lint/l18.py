"""L18 Facts register is valid: every fact record in `facts/<area>.yml` (and every valid teaching record in `facts/examples/`)
validates against `facts/fact.schema.json`; the ID area matches the register file; no ID is defined twice. A file that is not a
list of records is an error. Runs in both modes; the count is the number of fact files examined."""
from __future__ import annotations

from . import Result
from .util import register_findings

ID = "L18"
RELEASE_ONLY = False


def check(ctx) -> Result:
    findings, examined = register_findings(ctx.root, ID)
    return Result(findings, examined)
