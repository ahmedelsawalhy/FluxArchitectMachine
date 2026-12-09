"""L03 Sidecar schema: skill.meta.yml validates against spec/skill-meta.schema.json; each owned decision is in the
decision catalogue with this skill as its only owner."""
from __future__ import annotations

import json
import re

import jsonschema

from . import Result
from ..findings import Finding, ERROR
from .util import as_list

ID = "L03"
RELEASE_ONLY = False
CATALOGUE_ROW = re.compile(r"^\|\s*(D-[A-Z0-9]+-[0-9]{2})\s*\|", re.M)


def _owners(ctx) -> dict[str, set[str]] | None:
    """decision id -> set of owning skill ids, from the catalogue's tables (owner = the id between the D- prefix parts)."""
    path = ctx.root / "spec" / "decision-catalogue.md"
    if not path.is_file():
        return None
    owners: dict[str, set[str]] = {}
    for m in CATALOGUE_ROW.finditer(ctx.read(path)):
        did = m.group(1)
        owners.setdefault(did, set()).add(did.split("-")[1])
    return owners


def check(ctx) -> Result:
    res = Result()
    schema_path = ctx.root / "spec" / "skill-meta.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8")) if schema_path.is_file() else None
    owners = _owners(ctx)
    for sk in ctx.skills:
        rel = f"{sk.rel}/skill.meta.yml"
        if not sk.meta_text:
            res.findings.append(Finding(ID, sk.rel, 0, ERROR, "skill folder has no skill.meta.yml"))
            continue
        res.checked += 1
        if sk.meta is None:
            res.findings.append(Finding(ID, rel, 1, ERROR, f"sidecar is not valid: {sk.meta_error}"))
            continue
        if schema is not None:
            validator = jsonschema.Draft202012Validator(schema)
            for err in sorted(validator.iter_errors(sk.meta), key=lambda e: list(e.path)):
                where = ".".join(str(p) for p in err.path) or "(root)"
                res.findings.append(Finding(ID, rel, 1, ERROR, f"sidecar fails the schema at {where}: {err.message[:90]}"))
        if owners is not None:
            skill_id = sk.meta.get("id")
            for did in (d for d in as_list(sk.meta.get("decisions_owned")) if isinstance(d, str)):
                owning = owners.get(did)
                if owning is None:
                    res.findings.append(Finding(ID, rel, 1, ERROR, f"owned decision {did} is not in the decision catalogue"))
                elif owning != {skill_id}:
                    res.findings.append(Finding(ID, rel, 1, ERROR, f"owned decision {did} is owned by {', '.join(sorted(owning))} in the catalogue, not {skill_id}"))
    return res
