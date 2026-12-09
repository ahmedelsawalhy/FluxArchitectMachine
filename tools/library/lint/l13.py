"""L13 Trigger test file: `tests/triggers/<skill id>.yml` exists with 10 positive and 10 negative prompts, at least six
negatives marked `near_miss_of: <skill id>` (`spec/test-method.md` section 5). Warns in daily mode, fails at release.

The spec fixes the counts and the `near_miss_of` key but not the file layout; this rule reads

    positive:                          # exactly 10, each a string or {prompt: ...}
      - "Which service should carry ..."
    negative:                          # exactly 10, each a string or {prompt: ..., near_miss_of: <skill id>}
      - {prompt: "...", near_miss_of: A4}

with an optional top-level `skill: <skill id>` that must equal the file's skill. A mark counts only when it names another
skill of the vocabulary (a neighbour, never the skill itself or a context pack)."""
from __future__ import annotations

import re

import yaml

from . import Result
from ..catalogue import SKILL_ID
from ..findings import Finding
from ..loaders import load_yaml_text

ID = "L13"
RELEASE_ONLY = False

PROMPTS_REQUIRED = 10
NEAR_MISSES_REQUIRED = 6
KEYS = ("skill", "positive", "negative")


def _skill_id(ctx, sk) -> str | None:
    if sk.meta and isinstance(sk.meta.get("id"), str):
        return sk.meta["id"]
    return {slug: i for slug, i in ctx.skill_ids().items() if re.fullmatch(SKILL_ID, i)}.get(sk.slug)


def check(ctx) -> Result:
    res = Result()
    sev = ctx.severity_warn_error_at_release()
    known = {s["id"] for s in ctx.vocab.get("skills", [])}   # a mark must name one of these skills

    for sk in ctx.skills:
        res.checked += 1
        skill_id = _skill_id(ctx, sk)
        if skill_id is None:
            res.findings.append(Finding(ID, sk.rel, 0, sev, "cannot find the skill ID (no sidecar id, and the folder is not a skill slug of the vocabulary), so the trigger test file cannot be located"))
            continue
        rel = f"tests/triggers/{skill_id}.yml"
        path = ctx.root / rel

        def add(message: str, line: int = 0) -> None:
            res.findings.append(Finding(ID, rel, line, sev, message))

        if not path.is_file():
            add(f"{rel} is missing for skill {skill_id} (needs {PROMPTS_REQUIRED} positive and {PROMPTS_REQUIRED} negative prompts)")
            continue
        try:
            data = load_yaml_text(ctx.read(path))
        except yaml.YAMLError as exc:
            add(f"trigger test file cannot be read: {str(exc).splitlines()[0]}")
            continue
        if not isinstance(data, dict):
            add("trigger test file must be a mapping with positive and negative lists")
            continue

        for key in data:
            if key not in KEYS:
                add(f"unknown key {key!r} (allowed: {', '.join(KEYS)})")
        if "skill" in data and data["skill"] != skill_id:
            add(f"file names skill {data['skill']}, but it is the file of skill {skill_id}")

        seen: set[str] = set()
        valid_marks = 0
        for kind in ("positive", "negative"):
            items = data.get(kind)
            if not isinstance(items, list):
                add(f"{kind} must be a list of prompts")
                continue
            if len(items) != PROMPTS_REQUIRED:
                add(f"{len(items)} {kind} prompts, needs {PROMPTS_REQUIRED}")
            for n, item in enumerate(items, 1):
                prompt, has_mark, mark = item, False, None
                if isinstance(item, dict):
                    prompt, has_mark, mark = item.get("prompt"), "near_miss_of" in item, item.get("near_miss_of")
                if not isinstance(prompt, str):
                    add(f"{kind} item {n} must be text or a mapping with a prompt")
                    continue
                if not prompt.strip():
                    add(f"{kind} item {n} is a blank prompt")
                else:
                    norm = " ".join(prompt.split()).casefold()
                    if norm in seen:
                        add(f"{kind} item {n} duplicates an earlier prompt")
                    seen.add(norm)
                if not has_mark:
                    continue
                if kind == "positive":
                    add(f"positive item {n} carries near_miss_of, which marks only a negative prompt")
                elif not isinstance(mark, str) or not (mark in known if known else re.fullmatch(SKILL_ID, mark)):
                    add(f"negative item {n}: near_miss_of {mark!r} is not a skill ID of the vocabulary")
                elif mark == skill_id:
                    add(f"negative item {n}: near_miss_of {mark} is the skill itself; name the neighbouring skill that owns the request")
                else:
                    valid_marks += 1
        if isinstance(data.get("negative"), list) and valid_marks < NEAR_MISSES_REQUIRED:
            add(f"{valid_marks} negative prompts marked near_miss_of, needs at least {NEAR_MISSES_REQUIRED}")
    return res
