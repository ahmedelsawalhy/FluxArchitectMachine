"""Validation of the facts register, shared by lint rule L18 and the render build (a render refuses a register that fails it).

A register file `facts/<area>.yml` is a YAML list of fact records; a teaching record under `facts/examples/` is one record
(`invalid-*` files are failing examples and are not read). Every record must validate against `facts/fact.schema.json`; the ID
area must match the register file (`F-AZ-001` lives in `facts/az.yml`); IDs are unique across all files (`spec/facts-schema.md`)."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import jsonschema
import yaml

from .findings import CouldNotRun, Finding, ERROR, WARN
from .loaders import FactFile, load_vocabulary, read_fact_files, read_text

SCHEMA = "facts/fact.schema.json"
AREA = re.compile(r"^F-([A-Za-z]+)-")


def _record_lines(text: str, count: int) -> list[int]:
    """1-based line of each list item (or of the document, for a one-record file); 1 for any item that cannot be located."""
    try:
        node = yaml.compose(text)
    except yaml.YAMLError:
        node = None
    if isinstance(node, yaml.SequenceNode):
        lines = [item.start_mark.line + 1 for item in node.value]
    else:
        lines = [1]
    return (lines + [1] * count)[:count]


def _schema(root: Path) -> dict:
    path = root / SCHEMA
    if not path.is_file():
        raise CouldNotRun(f"{SCHEMA} is missing, so the facts register cannot be validated")
    try:
        return json.loads(read_text(path, SCHEMA))
    except json.JSONDecodeError as exc:
        raise CouldNotRun(f"{SCHEMA} is not valid JSON ({exc.msg})") from exc


BASIS_CITES = re.compile(r"F-[A-Z]+-\d{3,}|\b(page|pages|excerpt|record|FAQ|guide|article|table|overview|terms|documentation|announcement|blog|release|statement|tables|comparison|listing|matrix|FAQs|articles|guides)\b", re.IGNORECASE)
FACETS = ("stored", "processed", "logged", "backup-or-dr", "support-access")


def likelihood_basis_problems(record: dict) -> list[str]:
    """A likelihood above `none` must name the page or register record it rests on (spec/facts-schema.md); the schema checks the shape."""
    problems: list[str] = []
    residency = record.get("residency")
    if not isinstance(residency, dict):
        return problems
    for country in ("uae", "ksa"):
        block = residency.get(country)
        for facet in FACETS:
            entry = block.get(facet) if isinstance(block, dict) else None
            likelihood = entry.get("likelihood") if isinstance(entry, dict) else None
            if not isinstance(likelihood, dict) or likelihood.get("level") in (None, "none"):
                continue
            basis = likelihood.get("basis")
            if isinstance(basis, str) and basis.strip() and not BASIS_CITES.search(basis):
                problems.append(f"residency.{country}.{facet}.likelihood.basis must name the page or the register record the judgement rests on")
    return problems


FACT_REF = re.compile(r"F-[A-Z]+-\d{3,}")
ALIAS_FILE = "facts/aliases.yml"
# Alias relations whose previous name is no longer the product's name. A `replaced-by` predecessor still exists (a fact about
# its withdrawal names it), and an `unknown` entry is documentation only (spec/facts-schema.md, alias map).
RENAMING_RELATIONS = ("renamed", "folded-into")
_NUMBER = r"\d[\d,]*(?:\.\d+)?"


REVIEW_KEY_VERSION = "v1"
MIN_EXCERPT_WORDS = 5
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _one_line(value) -> str:
    return " ".join(str(value).split())


def review_key(rec: dict) -> str:
    """The review key of a fact record: `v1:` and the first 32 hex digits (128 bits) of a SHA-256 digest of what the support
    checker reviews: kind, subject, claim, value, excerpt, source (URL, type and publisher), the price block and the residency
    block, top-level text with spaces collapsed. Status, dates, note, the check block, the batch ID and a stored review are not
    part of it: they are outcomes of the check, so the key follows the content (OD39 item 4a). The version prefix changes
    whenever what the key covers changes, so a stored key can never be compared with a key of another kind."""
    subject = rec.get("subject") if isinstance(rec.get("subject"), dict) else {}
    source = rec.get("source") if isinstance(rec.get("source"), dict) else {}
    reviewed = {"kind": _one_line(rec.get("kind", "")), "subject": _one_line(subject.get("name", "")),
                "subject_type": _one_line(subject.get("type", "")), "claim": _one_line(rec.get("claim", "")),
                "value": _one_line(rec.get("value", "")), "excerpt": _one_line(rec.get("excerpt", "")),
                "url": _one_line(source.get("url", "")), "source_type": _one_line(source.get("type", "")),
                "publisher": _one_line(source.get("publisher", "")), "price": rec.get("price"), "residency": rec.get("residency")}
    blob = json.dumps(reviewed, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return f"{REVIEW_KEY_VERSION}:" + hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]


def _key(name: str) -> str:
    return " ".join(str(name).split()).casefold()


def _date(text) -> date | None:
    try:
        return date.fromisoformat(str(text))
    except ValueError:
        return None


def _plain(amount) -> str:
    """A price amount as written in a value: 0.000026, not 2.6e-05; 200, not 200.0."""
    return format(Decimal(str(amount)).normalize(), "f")


def recheck_problems(record: dict, periods: dict[str, int]) -> list[str]:
    """`recheck_by` is not before `accessed` and not later than accessed plus the volatility period (spec/facts-schema.md)."""
    accessed, recheck = _date(record.get("accessed")), _date(record.get("recheck_by"))
    days = periods.get(str(record.get("volatility")))
    if accessed is None or recheck is None or days is None:
        return []                   # a missing or malformed date or class is the schema's finding
    fact_id = record.get("id")
    if recheck < accessed:
        return [f"{fact_id}: recheck_by {recheck.isoformat()} is before accessed {accessed.isoformat()}"]
    latest = accessed + timedelta(days=days)
    if recheck > latest:
        return [f"{fact_id}: recheck_by {recheck.isoformat()} is later than accessed {accessed.isoformat()} plus the "
                f"{record.get('volatility')} period of {days} days ({latest.isoformat()}); it may be earlier, never later"]
    return []


def date_problems(record: dict) -> list[str]:
    """A date the schema pattern accepts must also be a real calendar date (2026-02-30 is not)."""
    problems = []
    price = record.get("price") if isinstance(record.get("price"), dict) else {}
    reviewed = record.get("reviewed") if isinstance(record.get("reviewed"), dict) else {}
    for label, value in (("accessed", record.get("accessed")), ("recheck_by", record.get("recheck_by")),
                         ("price.as_of", price.get("as_of")), ("reviewed.date", reviewed.get("date"))):
        if isinstance(value, str) and ISO_DATE.match(value) and _date(value) is None:
            problems.append(f"{record.get('id')}: {label} {value} is not a real date")
    return problems


def excerpt_problems(record: dict) -> list[str]:
    """The schema caps an excerpt at 25 words; fewer than 5 proves nothing (spec/facts-schema.md, `excerpt`)."""
    excerpt = record.get("excerpt")
    words = len(excerpt.split()) if isinstance(excerpt, str) else 0
    if isinstance(excerpt, str) and words < MIN_EXCERPT_WORDS:
        return [f"{record.get('id')}: the excerpt has {words} words; at least {MIN_EXCERPT_WORDS} are needed to prove anything"]
    return []


def review_problems(record: dict) -> list[str]:
    """A stored review (`reviewed: {key, reviewer, date}`) must still match the record: a verified or rejected record edited after
    its support check no longer has the verdict it shows (OD39 item 4a, fix round M3)."""
    reviewed = record.get("reviewed")
    if not isinstance(reviewed, dict) or not isinstance(reviewed.get("key"), str):
        return []                   # absent, or the wrong shape: the schema's finding
    fact_id, stored = record.get("id"), reviewed["key"]
    if not stored.startswith(f"{REVIEW_KEY_VERSION}:"):
        return [f"{fact_id}: review key {stored} is not of version {REVIEW_KEY_VERSION}; re-check the record with support-sheet --facts and confirm-facts"]
    now = review_key(record)
    if stored != now:
        return [f"{fact_id}: the record changed after its support check (stored review key {stored}, now {now}); re-check it with "
                "support-sheet --facts and confirm-facts, or set it to unverified"]
    return []


def price_problems(record: dict) -> list[str]:
    """A list-price `value` states the same amount (next to the currency code), unit, region and as_of date as `price`, so the
    rendered price cell is complete. The unit is matched up to its first comma and the region before any bracket, so the value
    may word their qualifiers its own way; the amount compares as a number (10.00 is 10)."""
    price = record.get("price")
    if record.get("kind") != "list-price" or not isinstance(price, dict) or record.get("value") is None:
        return []
    value = " ".join(str(record["value"]).split())
    lowered = value.casefold()
    fact_id = record.get("id")
    problems: list[str] = []
    amount, currency = price.get("amount"), price.get("currency")
    if isinstance(amount, (int, float)) and not isinstance(amount, bool) and isinstance(currency, str) and currency:
        cur = re.escape(currency)
        stated = re.findall(rf"(?<![\d.,])({_NUMBER})\s*{cur}(?![A-Za-z])|(?<![A-Za-z]){cur}\s*({_NUMBER})(?![\d.])", value)
        numbers = [Decimal((a or b).replace(",", "")) for a, b in stated]
        if Decimal(str(amount)) not in numbers:
            problems.append(f"{fact_id}: list-price value does not state the price amount {_plain(amount)} {currency} "
                            "(the amount next to the currency code)")
    for part, text in (("unit", str(price.get("unit", "")).split(", ")[0]), ("region", re.split(r"\s+\(", str(price.get("region", "")))[0]),
                       ("as_of", str(price.get("as_of", "")))):
        text = " ".join(text.split())
        if text and text.casefold() not in lowered:
            problems.append(f"{fact_id}: list-price value does not state the price {part} ({text!r}); the rendered price cell "
                            "gives amount, currency, unit, region and date")
    return problems


def _see_facts(node, path: str = ""):
    """(dotted path, target) of every see_fact in a record."""
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else str(key)
            if key == "see_fact":
                yield here, value
            else:
                yield from _see_facts(value, here)
    elif isinstance(node, list):
        for item in node:
            yield from _see_facts(item, path)


def _alias_entries(root: Path) -> tuple[list[dict], str]:
    """The alias entries that are mappings, and the file text (for lines). A missing or malformed alias map gives none: L06
    reports it."""
    path = root / ALIAS_FILE
    if not path.is_file():
        return [], ""
    text = read_text(path, ALIAS_FILE)
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError:
        return [], text
    entries = data.get("aliases") if isinstance(data, dict) else None
    return ([e for e in entries if isinstance(e, dict)] if isinstance(entries, list) else []), text


def _alias_lines(text: str) -> list[int]:
    """1-based line of each item of the `aliases` list, in order."""
    try:
        node = yaml.compose(text)
    except yaml.YAMLError:
        return []
    if isinstance(node, yaml.MappingNode):
        for key, value in node.value:
            if key.value == "aliases" and isinstance(value, yaml.SequenceNode):
                return [item.start_mark.line + 1 for item in value.value]
    return []


def _previous_names(entries: list[dict]) -> dict[str, dict]:
    """Previous name (key) -> the entry that renames it, for renaming relations only; a verified entry wins over others."""
    out: dict[str, dict] = {}
    for entry in entries:
        if entry.get("relation") not in RENAMING_RELATIONS or not isinstance(entry.get("current"), str):
            continue
        names = entry.get("previous")
        for name in [names] if isinstance(names, str) else names if isinstance(names, list) else []:
            if isinstance(name, str) and _key(name) != _key(entry["current"]):
                if _key(name) not in out or _enforced(entry):
                    out[_key(name)] = entry
    return out


def _enforced(entry: dict) -> bool:
    return entry.get("status") == "verified" and bool(entry.get("fact_id"))


def rule_findings(root: Path, rule: str, files: list[FactFile]) -> list[Finding]:
    """The register rules beyond the schema, the area and the unique-ID checks (spec/facts-schema.md, linter checks): the
    recheck_by window, see_fact targets (in the register, not the record itself, not a teaching example for a register record,
    verified for a verified record), register records named in a likelihood basis, illustrative records only under
    facts/examples/, current subject names, list-price agreement, and alias `fact_id` targets. Records that fail the schema are
    still read for these where the fields are present."""
    try:
        vocab = load_vocabulary(root)
        periods = {c["class"]: int(c["recheck_days"]) for c in vocab["volatility_classes"]["classes"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError):
        periods = {}                # no vocabulary: the window cannot be judged here; the lint framework reports the vocabulary
    records: dict[str, tuple[FactFile, dict]] = {}
    for fact_file in files:
        for item in fact_file.records or []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                records.setdefault(item["id"], (fact_file, item))
    entries, alias_text = _alias_entries(root)
    previous = _previous_names(entries)
    findings: list[Finding] = []
    unreviewed: dict[str, int] = {}
    for fact_file in files:
        if not fact_file.records:
            continue
        lines = _record_lines(fact_file.text, len(fact_file.records))
        for item, line in zip(fact_file.records, lines):
            if not isinstance(item, dict):
                continue

            def add(message: str, severity: str = ERROR) -> None:
                findings.append(Finding(rule, fact_file.rel, line, severity, message))

            fact_id = item.get("id")
            for message in (date_problems(item) + recheck_problems(item, periods) + price_problems(item) + excerpt_problems(item)
                            + review_problems(item)):
                add(message)
            for path, target in _see_facts(item):
                if not isinstance(target, str):
                    continue
                if target == fact_id:
                    add(f"{fact_id}: {path} points to the record itself")
                elif target not in records:
                    add(f"{fact_id}: {path} points to {target}, which is not in the register")
                elif records[target][0].example and not fact_file.example:
                    add(f"{fact_id}: {path} points to {target}, a teaching example; a register record rests only on register records")
                elif records[target][1].get("status") == "rejected" and item.get("status") != "rejected":
                    add(f"{fact_id}: {path} points to {target}, which is rejected; no record rests on a rejected record")
                elif item.get("status") == "verified" and records[target][1].get("status") != "verified":
                    add(f"{fact_id}: {path} points to {target}, which is {records[target][1].get('status')}; "
                        "a verified record's facet rests only on a verified record")
            residency = item.get("residency")
            for country in ("uae", "ksa"):
                block = residency.get(country) if isinstance(residency, dict) else None
                for facet in FACETS:
                    entry = block.get(facet) if isinstance(block, dict) else None
                    likelihood = entry.get("likelihood") if isinstance(entry, dict) else None
                    basis = likelihood.get("basis") if isinstance(likelihood, dict) else None
                    for named in FACT_REF.findall(basis) if isinstance(basis, str) else []:
                        if named not in records:
                            add(f"{fact_id}: residency.{country}.{facet}.likelihood.basis names {named}, which is not in the register")
            if fact_file.example:
                continue            # teaching records: placement and names are theirs to illustrate
            if item.get("illustrative") is True:
                add(f"{fact_id} is an illustrative (teaching) record; it belongs in facts/examples/, not in the register")
            subject = item.get("subject")
            name = subject.get("name") if isinstance(subject, dict) else None
            if item.get("status") == "verified" and not isinstance(item.get("reviewed"), dict):
                unreviewed[fact_file.rel] = unreviewed.get(fact_file.rel, 0) + 1
            owner = previous.get(_key(name)) if isinstance(name, str) else None
            if owner is not None and owner.get("fact_id") != fact_id:      # the alias's own proving fact names the old product
                enforced = _enforced(owner)
                add(f"{fact_id}: subject {' '.join(name.split())!r} is a previous name in {ALIAS_FILE} ({owner.get('relation')}); "
                    f"use {owner['current']}" + ("" if enforced else " (unverified entry, warn only)"), ERROR if enforced else WARN)
    for rel, count in unreviewed.items():
        findings.append(Finding(rule, rel, 1, WARN,
                                f"{count} verified record{'s carry' if count != 1 else ' carries'} no review key (verified before review "
                                "keys, OD39 item 4a), so an edit since the support check cannot be detected; re-check them with "
                                "support-sheet --facts and confirm-facts"))
    alias_lines = _alias_lines(alias_text)
    for n, entry in enumerate(entries):
        target = entry.get("fact_id")
        if isinstance(target, str) and target and target not in records:
            line = alias_lines[n] if n < len(alias_lines) else 1
            findings.append(Finding(rule, ALIAS_FILE, line, ERROR,
                                    f"alias entry {entry.get('current')}: fact_id {target} is not in the register"))
    return findings


def register_findings(root: Path, rule: str, rules: bool = False) -> tuple[list[Finding], int]:
    """(findings, number of fact files examined). Raises LoadError for an unreadable file and CouldNotRun for a missing schema.

    Without `rules`, the structural checks the render build relies on: every file a list of records, the schema, the ID area and
    unique IDs. With `rules` (lint rule L18, merge-facts and confirm-facts), also the register rules of `rule_findings`."""
    files: list[FactFile] = read_fact_files(root)
    findings: list[Finding] = []
    if not any(f.records is None or f.records for f in files):
        return (rule_findings(root, rule, files) if rules else findings), len(files)
    validator = jsonschema.Draft202012Validator(_schema(root))
    first_seen: dict[str, str] = {}
    for fact_file in files:
        if fact_file.records is None:
            findings.append(Finding(rule, fact_file.rel, 1, ERROR, "a register file must be a YAML list of fact records"))
            continue
        lines = _record_lines(fact_file.text, len(fact_file.records))
        for item, line in zip(fact_file.records, lines):
            def add(message: str) -> None:
                findings.append(Finding(rule, fact_file.rel, line, ERROR, message))

            if not isinstance(item, dict):
                add("a fact record must be a mapping")
                continue
            for err in sorted(validator.iter_errors(item), key=lambda e: list(map(str, e.path))):
                where = ".".join(str(p) for p in err.path) or "(record)"
                add(f"record fails the schema at {where}: {err.message[:90]}")
            for message in likelihood_basis_problems(item):
                add(message)
            fact_id = item.get("id")
            if not isinstance(fact_id, str):
                continue
            area = AREA.match(fact_id)
            if not fact_file.example and area and area.group(1).lower() != Path(fact_file.rel).stem:
                add(f"{fact_id} does not belong in {fact_file.rel} (its area is {area.group(1).lower()})")
            if fact_id in first_seen:
                add(f"{fact_id} is already defined in {first_seen[fact_id]}")
            else:
                first_seen[fact_id] = fact_file.rel
    if rules:
        findings += rule_findings(root, rule, files)
    return findings, len(files)
