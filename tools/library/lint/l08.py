"""L08 Residency check present.

1. A skill in `residency_check_required` (spec/vocabulary.yml) has a `Residency check` section in its body that covers the UAE
   and the KSA separately: it names both countries. There is no other way to satisfy it (a pointer to `library-common` does not
   count). Missing section or missing coverage is an error.
2. Every service, feature, product or model named in a skill, reference or card has a residency fact with that subject. A
   missing fact warns daily and fails at release.

Names come from the subject list (spec/lint-rules.md, "How L08 finds names"): fact subjects of type product, service, feature
or model; the `current` names of the alias map; and the entries of the M1.1 names inventory that have `residency_required: true`
(a missing inventory is normal until M1.1; a malformed one is an error, whatever the mode). Matching is case-insensitive on
whole phrases, longest first, except for inventory entries marked `case-sensitive-phrase`, in the body of a skill and in
references and cards, ignoring code fences and link targets. A name is reported once per file, at its first occurrence. An
illustrative residency record does not count as the residency fact."""
from __future__ import annotations

import json
import re

import jsonschema
import yaml

from ..findings import Finding, ERROR
from ..loaders import line_of, load_yaml_text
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


def _item_lines(text: str) -> list[int]:
    """File line of each top-level list item (a line that starts with '- ' in column one)."""
    return [i for i, line in enumerate(text.splitlines(), 1) if line.startswith("- ")]


def _inventory(ctx: Context) -> tuple[list[dict], list[Finding]]:
    """The valid inventory entries and a finding for each problem. A malformed inventory is an error at every severity level,
    because every name it lists would otherwise be silently ignored or trusted."""
    path = ctx.root / INVENTORY_FILE
    if not path.is_file():
        return [], []                      # normal until M1.1
    problems: list[Finding] = []

    def problem(line: int, message: str) -> None:
        problems.append(Finding(ID, INVENTORY_FILE, line, ERROR, message))

    text = ctx.read(path)
    try:
        data = load_yaml_text(text)
    except yaml.YAMLError as exc:
        problem(0, f"inventory is not valid YAML: {str(exc).splitlines()[0]}")
        return [], problems
    if not isinstance(data, list):
        problem(0, "inventory must be a YAML list of records (spec/inventory.schema.json)")
        return [], problems
    schema_path = ctx.root / "spec" / "inventory.schema.json"
    if not schema_path.is_file():
        problem(0, "spec/inventory.schema.json is missing, so the inventory cannot be checked")
        return [], problems
    validator = jsonschema.Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
    lines = _item_lines(text)
    bad: set[int] = set()
    by_record: dict[int | None, list] = {}
    for error in sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.path]):
        by_record.setdefault(error.path[0] if error.path and isinstance(error.path[0], int) else None, []).append(error)
    for index, errors in by_record.items():          # one finding per record: the first error, and how many more there are
        if index is not None:
            bad.add(index)
        first = errors[0]
        field = ".".join(str(p) for p in list(first.path)[1:])
        more = f" (and {len(errors) - 1} more)" if len(errors) > 1 else ""
        problem(lines[index] if index is not None and index < len(lines) else 0,
                f"record {index + 1 if index is not None else '?'} fails the schema" + (f" at {field}" if field else "") + f": {first.message[:100]}{more}")
    seen: dict[str, int] = {}
    for index, entry in enumerate(data):
        if index in bad or not isinstance(entry, dict):
            continue
        where = lines[index] if index < len(lines) else 0
        key = _key(entry["name"])
        if key in seen:
            problem(where, f"{entry['name']} is listed twice (first at record {seen[key] + 1})")
            bad.add(index)
            continue
        seen[key] = index
        fact_id = entry.get("fact_id")
        if fact_id is not None:
            fact = ctx.register.get(fact_id)
            if fact is None:
                problem(where, f"{entry['name']}: fact_id {fact_id} is not in the register")
                bad.add(index)
            elif entry["status"] != "unverified" and fact.status != "verified":
                problem(where, f"{entry['name']}: status {entry['status']} needs a verified fact, but {fact_id} is {fact.status}")
                bad.add(index)
    return [e for i, e in enumerate(data) if i not in bad and isinstance(e, dict)], problems


def subject_list(ctx: Context) -> tuple[dict[str, str], set[str], list[Finding]]:
    """key -> display name for every name the rule can detect, the keys that must match in the case given, and the findings
    from reading the inventory. Inventory entries with residency_required false are not detected: they only record a name."""
    names: dict[str, str] = {}
    for fact in ctx.register.facts.values():
        subject = fact.data.get("subject")
        if isinstance(subject, dict) and subject.get("type") in SUBJECT_TYPES and isinstance(subject.get("name"), str):
            names.setdefault(_key(subject["name"]), " ".join(subject["name"].split()))
    entries, _ = load_aliases(ctx.root)       # a missing or broken alias map is L06's finding
    for entry in entries or []:
        names.setdefault(_key(entry["current"]), " ".join(entry["current"].split()))
    inventory, problems = _inventory(ctx)
    exact: set[str] = set()
    for entry in inventory:
        if entry["residency_required"]:
            names.setdefault(_key(entry["name"]), " ".join(entry["name"].split()))
            if entry["match"] == "case-sensitive-phrase":
                exact.add(_key(entry["name"]))
    names.pop("", None)
    return names, exact, problems


def residency_subjects(ctx: Context) -> set[str]:
    out: set[str] = set()
    for fact in ctx.register.facts.values():
        subject = fact.data.get("subject")
        if (fact.data.get("kind") == "residency" and not fact.illustrative and fact.status != "rejected"   # rejected: no evidence
                and isinstance(subject, dict) and isinstance(subject.get("name"), str)):
            out.add(_key(subject["name"]))
    return out


def check(ctx: Context) -> Result:
    findings: list[Finding] = []
    missing_fact_severity = ctx.severity_warn_error_at_release()
    required = set(ctx.vocab.get("residency_check_required", []))
    names, exact, inventory_findings = subject_list(ctx)
    findings.extend(inventory_findings)
    covered = residency_subjects(ctx)
    ids = ctx.skill_ids()
    phrases = list(names.values())
    checked = 0

    def scan(rel: str, text: str, first_line: int) -> None:
        view = prose_view(text)
        seen: set[str] = set()
        for start, _end, phrase in find_phrases(view, phrases, exact):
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
