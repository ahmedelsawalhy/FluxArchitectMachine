"""L06 Alias map.

A `previous` name from `facts/aliases.yml` is rejected in a skill, reference, card or the common file; the skill writes the
`current` name. Severity follows the entry: `error` for a verified entry (status `verified`, a `fact_id`, a relation other than
`unknown`), `warn` for every other entry, so an unverified or `unknown` entry never fails a run.

An entry of relation `replaced-by` is not a rename: the old product still exists. Its `previous` name may appear when the
paragraph (a block of lines with no blank line in it) also names the `current` name.

Matching is case-insensitive on whole phrases, longest phrase first, so a previous name inside a longer current name is not
reported. Code fences and link targets are ignored, as in L08 (`prose_view`)."""
from __future__ import annotations

from pathlib import Path

from ..findings import Finding, ERROR, WARN
from ..loaders import line_of
from . import Context, Result
from .util import ALIAS_FILE, find_phrases, load_aliases, phrase_pattern, prose_view

ID = "L06"
RELEASE_ONLY = False

ENFORCED_RELATIONS = ("renamed", "folded-into", "replaced-by")

def _paragraph(text: str, start: int, end: int) -> str:
    before = text.rfind("\n\n", 0, start)
    after = text.find("\n\n", end)
    return text[before + 2 if before >= 0 else 0: after if after >= 0 else len(text)]


def _key(name: str) -> str:
    return " ".join(name.split()).casefold()


def _enforced(entry: dict) -> bool:
    return entry.get("status") == "verified" and bool(entry.get("fact_id")) and entry.get("relation") in ENFORCED_RELATIONS


def scanned_files(ctx: Context) -> list[Path]:
    files: list[Path] = []
    common = ctx.common_path()
    if common.is_file():
        files.append(common)
    for sk in ctx.skills:
        if (sk.dir / "SKILL.md").is_file():
            files.append(sk.dir / "SKILL.md")
        files += sk.reference_files
    files += ctx.shared_reference_files()
    return files


def _alias_line(text: str, current: str) -> int:
    for number, line in enumerate(text.splitlines(), start=1):
        if "current:" in line and current in line:
            return number
    return 0


def check(ctx: Context) -> Result:
    entries, reason = load_aliases(ctx.root)
    if entries is None:
        return Result([Finding(ID, ALIAS_FILE, 0, ERROR, reason)], 0)

    findings: list[Finding] = []
    alias_text = ctx.read(ctx.root / ALIAS_FILE)
    current_keys = {_key(e["current"]) for e in entries}
    previous: dict[str, list[dict]] = {}
    for e in entries:
        if e.get("status") == "verified" and not e.get("fact_id"):
            findings.append(Finding(ID, ALIAS_FILE, _alias_line(alias_text, e["current"]), WARN,
                                    "entry is marked verified but has no fact_id, so it is not enforced"))
        names = e.get("previous")
        for name in [names] if isinstance(names, str) else names if isinstance(names, list) else []:
            if isinstance(name, str) and _key(name) not in current_keys:
                previous.setdefault(_key(name), []).append(e)
    phrases = list(current_keys) + list(previous)

    files = scanned_files(ctx)
    for path in files:
        text = ctx.read(path)
        view = prose_view(text)
        rel = ctx.rel(path)
        for start, end, phrase in find_phrases(view, phrases):
            owners = previous.get(_key(phrase))
            if not owners:
                continue
            owner = next((e for e in owners if _enforced(e)), owners[0])
            if owner.get("relation") == "replaced-by" and any(
                    phrase_pattern(e["current"]).search(_paragraph(view, start, end)) for e in owners if e.get("relation") == "replaced-by"):
                continue        # the old name beside its successor
            enforced = _enforced(owner)
            qualifier = "" if enforced else (
                " (relation unknown, warn only)" if owner.get("relation") not in ENFORCED_RELATIONS else " (unverified entry, warn only)")
            if owner.get("relation") == "replaced-by":
                advice = f"it is withdrawn or closed to new use; name it only beside {owner['current']}"
            else:
                advice = f"use {owner['current']}"
            findings.append(Finding(ID, rel, line_of(text, start), ERROR if enforced else WARN,
                                    f"previous name {' '.join(text[start:end].split())}: {advice}{qualifier}"))
    return Result(findings, len(files))
