"""L02 Description: frontmatter holds only name and description; one sentence, at most 40 words, begins 'Use when';
name equals the folder slug and is one skill of the vocabulary."""
from __future__ import annotations

import json
import re

import jsonschema

from . import Result
from ..findings import Finding, ERROR

ID = "L02"
RELEASE_ONLY = False
# Abbreviations whose full stop does not end a sentence ("e.g.", "i.e.", "vs.", "cf.").
ABBREVIATION = re.compile(r"(?<![A-Za-z])(?:e\.g|i\.e|vs|cf)\.")    # lower case, as in spec/skill-frontmatter.schema.json


def _schema(ctx):
    path = ctx.root / "spec" / "skill-frontmatter.schema.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def check(ctx) -> Result:
    res = Result()
    schema = _schema(ctx)
    known = ctx.skill_ids()
    for sk in ctx.skills:
        rel = f"{sk.rel}/SKILL.md"
        if not sk.skill_text:
            continue
        res.checked += 1
        if sk.fm_error:
            res.findings.append(Finding(ID, rel, 1, ERROR, f"frontmatter is not valid YAML: {sk.fm_error}"))
            continue
        if sk.fm is None:
            res.findings.append(Finding(ID, rel, 1, ERROR, "SKILL.md has no frontmatter"))
            continue
        extra = sorted(set(sk.fm) - {"name", "description"})
        if extra:
            res.findings.append(Finding(ID, rel, 1, ERROR, f"frontmatter holds only name and description, found: {', '.join(extra)}"))
        name, desc = sk.fm.get("name"), sk.fm.get("description")
        if not isinstance(desc, str) or not desc.strip():
            res.findings.append(Finding(ID, rel, 1, ERROR, "description is missing"))
        else:
            words = len(desc.split())
            if words > 40:
                res.findings.append(Finding(ID, rel, 1, ERROR, f"description has {words} words, over the 40 limit"))
            if re.search(r"[.!?]\s+\S", ABBREVIATION.sub("", desc.strip())):
                res.findings.append(Finding(ID, rel, 1, ERROR, "description is more than one sentence"))
            if not desc.strip().startswith("Use when"):
                res.findings.append(Finding(ID, rel, 1, ERROR, "description must begin with 'Use when' (it says when to load the skill)"))
            if not desc.strip().endswith("."):
                res.findings.append(Finding(ID, rel, 1, ERROR, "description must end with a full stop"))
        if name != sk.slug:
            res.findings.append(Finding(ID, rel, 1, ERROR, f"name must equal the folder slug '{sk.slug}'"))
        if known and name not in known:
            res.findings.append(Finding(ID, rel, 1, ERROR, "name is not a skill slug of the vocabulary"))
        if schema is not None and not extra and isinstance(desc, str) and isinstance(name, str):
            try:
                jsonschema.validate({"name": name, "description": desc}, schema)
            except jsonschema.ValidationError as exc:
                if not any(f.file == rel for f in res.findings):
                    res.findings.append(Finding(ID, rel, 1, ERROR, f"frontmatter fails the schema: {exc.message[:80]}"))
    return res
