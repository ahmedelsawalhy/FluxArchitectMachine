"""L08 Residency check present.

1. A skill in `residency_check_required` (spec/vocabulary.yml) has a `Residency check` section in its body that covers the UAE
   and the KSA separately: it names both countries. There is no other way to satisfy it (a pointer to `library-common` does not
   count). Missing section or missing coverage is an error.
2. Every service, feature, product or model named in a skill, reference or card has a residency fact with that subject. A
   missing fact warns daily and fails at release.

Names come from the subject list (spec/lint-rules.md, "How L08 finds names"): fact subjects of type product, service, feature
or model; the `current` names of the alias map; and the M1.1 names-only inventory when `inventory/names.yml` exists (a missing
inventory is normal until M1.1). Matching is case-insensitive on whole phrases, longest first, in the body of a skill and in
references and cards, ignoring code fences and link targets. A name is reported once per file, at its first occurrence. An
illustrative residency record does not count as the residency fact."""
from __future__ import annotations

import re

import yaml

from ..findings import Finding, ERROR
from ..loaders import load_yaml, line_of
from . import Context, Result
from .util import find_phrases, load_aliases, prose_view, split_body

ID = "L08"
RELEASE_ONLY = False

INVENTORY_FILE = "inventory/names.yml"
SUBJECT_TYPES = ("product", "service", "feature", "model")

_HEADING = re.compile(r"^(#{1,6})[ \t]+\S.*$", re.M)
_SECTION = re.compile(r"^(#{1,6})[ \t]+(?:\d+[.)]?[ \t]+)?residency check\b.*$", re.I | re.M)
_UAE = re.compile(r"\b(?:UAE|United Arab Emirates)\b", re.I)
_KSA = re.compile(r"\b(?:KSA|Kingdom of Saudi Arabia)\b", re.I)


def _key(name: str) -> str:
    return " ".join(name.split()).casefold()


def residency_section(view: str) -> tuple[int, str] | None:
    """(offset of the heading, section text) of the first Residency check heading outside code fences."""
    m = _SECTION.search(view)
    if not m:
        return None
    level = len(m.group(1))
    end = len(view)
    for h in _HEADING.finditer(view, m.end()):
        if len(h.group(1)) <= level:
            end = h.start()
            break
    return m.start(), view[m.end():end]


def section_gap(section: str) -> str:
    """Empty when the section covers both countries separately, else what is missing."""
    missing = [name for name, rx in (("UAE", _UAE), ("KSA", _KSA)) if not rx.search(section)]
    return " and ".join(missing)


def _inventory_names(ctx: Context) -> tuple[list[str], str]:
    path = ctx.root / INVENTORY_FILE
    if not path.is_file():
        return [], ""
    try:
        data = load_yaml(path)
    except yaml.YAMLError as exc:
        return [], f"inventory is not valid YAML: {str(exc).splitlines()[0]}"
    if isinstance(data, dict):
        data = data.get("names")
    if not isinstance(data, list):
        return [], "inventory is neither a list nor a mapping with a names list"
    names = [item if isinstance(item, str) else item.get("name") if isinstance(item, dict) else None for item in data]
    return [n for n in names if isinstance(n, str)], ""


def subject_list(ctx: Context) -> tuple[dict[str, str], str]:
    """key -> display name for every name the rule can detect, and a problem found while reading the optional inventory."""
    names: dict[str, str] = {}
    for fact in ctx.register.facts.values():
        subject = fact.data.get("subject")
        if isinstance(subject, dict) and subject.get("type") in SUBJECT_TYPES and isinstance(subject.get("name"), str):
            names.setdefault(_key(subject["name"]), " ".join(subject["name"].split()))
    entries, _ = load_aliases(ctx.root)       # a missing or broken alias map is L06's finding
    for entry in entries or []:
        names.setdefault(_key(entry["current"]), " ".join(entry["current"].split()))
    inventory, problem = _inventory_names(ctx)
    for name in inventory:
        names.setdefault(_key(name), " ".join(name.split()))
    names.pop("", None)
    return names, problem


def residency_subjects(ctx: Context) -> set[str]:
    out: set[str] = set()
    for fact in ctx.register.facts.values():
        subject = fact.data.get("subject")
        if fact.data.get("kind") == "residency" and not fact.illustrative and isinstance(subject, dict) and isinstance(subject.get("name"), str):
            out.add(_key(subject["name"]))
    return out


def check(ctx: Context) -> Result:
    findings: list[Finding] = []
    missing_fact_severity = ctx.severity_warn_error_at_release()
    required = set(ctx.vocab.get("residency_check_required", []))
    names, problem = subject_list(ctx)
    if problem:
        findings.append(Finding(ID, INVENTORY_FILE, 0, missing_fact_severity, problem))
    covered = residency_subjects(ctx)
    ids = ctx.skill_ids()
    phrases = list(names.values())
    checked = 0

    def scan(rel: str, text: str, first_line: int) -> None:
        view = prose_view(text)
        seen: set[str] = set()
        for start, _end, phrase in find_phrases(view, phrases):
            key = _key(phrase)
            if key in seen or key in covered:
                continue
            seen.add(key)
            findings.append(Finding(ID, rel, first_line - 1 + line_of(view, start), missing_fact_severity,
                                    f"{names[key]} is named here but the register has no residency fact with this subject"))

    for sk in ctx.skills:
        skill_file = sk.dir / "SKILL.md"
        if skill_file.is_file():
            checked += 1
            skill_id = ids.get(sk.slug) or (sk.meta or {}).get("id")
            view = prose_view(sk.body)
            if skill_id in required:
                found = residency_section(view)
                if found is None:
                    findings.append(Finding(ID, f"{sk.rel}/SKILL.md", 0, ERROR,
                                            f"{skill_id} must carry a Residency check section (residency_check_required)"))
                else:
                    gap = section_gap(found[1])
                    if gap:
                        findings.append(Finding(ID, f"{sk.rel}/SKILL.md", sk.body_line - 1 + line_of(view, found[0]), ERROR,
                                                f"the Residency check does not cover the UAE and the KSA separately (no mention of {gap}); "
                                                "name both countries"))
            scan(f"{sk.rel}/SKILL.md", sk.body, sk.body_line)
        for path in sk.reference_files:
            checked += 1
            body, body_line = split_body(ctx.read(path))
            scan(ctx.rel(path), body, body_line)
    for path in ctx.shared_reference_files():
        checked += 1
        body, body_line = split_body(ctx.read(path))
        scan(ctx.rel(path), body, body_line)
    return Result(findings, checked)
