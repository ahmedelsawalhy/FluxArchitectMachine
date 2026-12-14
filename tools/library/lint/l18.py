"""L18 Facts register is valid: every fact record in `facts/<area>.yml` (and every valid teaching record in `facts/examples/`)
validates against `facts/fact.schema.json`; the ID area matches the register file; no ID is defined twice. A file that is not a
list of records is an error. These structural checks are the ones the render build also refuses a register on.

Beyond them (spec/facts-schema.md, "Linter checks beyond the schema"): `recheck_by` lies between `accessed` and accessed plus
the volatility period; every `see_fact` target is in the register, is not the record itself, is not a teaching example (for a
register record) and is verified when the citing record is; every register record a likelihood basis names exists; an
illustrative record sits only under `facts/examples/`; a register subject is not a previous name of a `renamed` or
`folded-into` alias entry (error for a verified entry with a `fact_id`, warning otherwise); a list-price `value` states the
price's amount and currency, unit, region and date; and every alias `fact_id` is in the register. Runs in both modes; the count
is the number of fact files examined."""
from __future__ import annotations

from . import Result
from .util import register_findings

ID = "L18"
RELEASE_ONLY = False


def check(ctx) -> Result:
    findings, examined = register_findings(ctx.root, ID, rules=True)
    return Result(findings, examined)
