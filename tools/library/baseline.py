"""The UAE and KSA residency baseline (M1.2), generated from the facts register.

`inventory/baseline-items.yml` lists the items the baseline answers for (a product, a service group or a topic), each with the
fact subjects it covers: exact names (`subjects`) and name beginnings (`prefixes`), compared without regard to case or spacing.
An item may also cite, per country, the verified facts that say whether the item is offered there (`availability`). A fact subject in
the register that no item covers is listed at the end, so that no register fact is left out of the baseline. `build()` turns the register and that list into `docs/residency-baseline.md`: one row per item,
and for each country and facet either a verified residency fact (its ID and value) or `unknown`, the vocabulary's value for
a facet no source establishes (`open` is a meets_requirement value, not a facet value). Values are written once, in the
register; this file only reads them, and a test fails when the committed file differs from `build()`."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urldefrag

import jsonschema

from .findings import CouldNotRun
from .loaders import load_register, load_yaml, read_text

ITEMS_FILE = "inventory/baseline-items.yml"
OUTPUT_FILE = "docs/residency-baseline.md"
COUNTRIES = ("uae", "ksa")
FACETS = ("stored", "processed", "logged", "backup-or-dr", "support-access")
UNKNOWN = "unknown"           # spec/vocabulary.yml residency.values: not established from a source

ITEMS_SCHEMA = {
    "type": "object",
    "required": ["items"],
    "additionalProperties": False,
    "properties": {"items": {"type": "array", "minItems": 1, "items": {
        "type": "object",
        "required": ["id", "group", "title"],
        "anyOf": [{"required": ["subjects"]}, {"required": ["prefixes"]}],
        "additionalProperties": False,
        "properties": {
            "id": {"type": "string", "pattern": "^B-[0-9]{2}$"},
            "group": {"type": "string", "minLength": 1},
            "title": {"type": "string", "minLength": 1},
            "roadmap": {"type": "string"},
            "subjects": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string", "minLength": 1}},
            "prefixes": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string", "minLength": 1}},
            "availability": {"type": "object", "additionalProperties": False, "properties": {
                c: {"type": "array", "uniqueItems": True, "items": {"type": "string", "pattern": "^F-[A-Z]+-[0-9]{3,}$"}} for c in ("uae", "ksa")}},
        }}}},
}


def _key(name: str) -> str:
    return " ".join(str(name).split()).casefold()


@dataclass(frozen=True)
class Item:
    id: str
    group: str
    title: str
    roadmap: str
    subjects: tuple[str, ...]
    prefixes: tuple[str, ...]
    availability: dict


def load_items(root: Path) -> list[Item]:
    path = Path(root) / ITEMS_FILE
    if not path.is_file():
        raise CouldNotRun(f"{ITEMS_FILE} is missing")
    data = load_yaml(path)
    try:
        jsonschema.validate(data, ITEMS_SCHEMA)
    except jsonschema.ValidationError as exc:
        where = "/".join(str(p) for p in exc.absolute_path)
        raise CouldNotRun(f"{ITEMS_FILE}: {exc.message[:100]}" + (f" (at {where})" if where else "")) from exc
    items = [Item(i["id"], i["group"], i["title"], i.get("roadmap", ""), tuple(i.get("subjects", ())), tuple(i.get("prefixes", ())), i.get("availability", {})) for i in data["items"]]
    ids = [i.id for i in items]
    if len(set(ids)) != len(ids):
        raise CouldNotRun(f"{ITEMS_FILE}: an item ID appears twice")
    return items


def _facet_value(fact, country: str, facet: str) -> str:
    block = ((fact.data.get("residency") or {}).get(country) or {}).get(facet) or {}
    return block.get("value", "unknown") if isinstance(block, dict) else "unknown"


def _cell(facts, country: str, facet: str) -> str:
    entries = []
    for fact in facts:
        value = _facet_value(fact, country, facet)
        if value != "unknown":
            entries.append(f"{fact.id} ({value})")
    return "<br>".join(entries) if entries else UNKNOWN


LEVELS = ("high", "medium", "low")


def _likelihood(facts, country: str, facet: str) -> list[tuple[str, str, str]]:
    """(fact id, outcome, level) for each record whose unknown facet carries a likelihood above none. A judgement, never a verified cell."""
    found = []
    for fact in facts:
        block = ((fact.data.get("residency") or {}).get(country) or {}).get(facet)
        likelihood = block.get("likelihood") if isinstance(block, dict) and block.get("value") == "unknown" else None
        if isinstance(likelihood, dict) and likelihood.get("level") in LEVELS:
            found.append((fact.id, str(likelihood.get("outcome")), str(likelihood["level"])))
    return found


def _source_page(fact) -> str:
    return urldefrag(str((fact.data.get("source") or {}).get("url", "")))[0]


def build(root: Path) -> str:
    root = Path(root)
    items = load_items(root)
    register = load_register(root)
    facts = [f for f in register.facts.values() if not f.illustrative]
    by_subject: dict[str, list] = {}
    for fact in facts:
        subject = fact.data.get("subject")
        if isinstance(subject, dict) and isinstance(subject.get("name"), str):
            by_subject.setdefault(_key(subject["name"]), []).append(fact)
    register_facts = [f for f in facts if f.id.startswith(("F-PP-", "F-AZ-"))]
    covered: set[str] = set()

    rows: list[str] = []
    open_cells = {c: 0 for c in COUNTRIES}
    total_cells = {c: 0 for c in COUNTRIES}
    residency_verified: list = []
    likely_rows: list[str] = []
    likely_counts = {c: {level: 0 for level in LEVELS} for c in COUNTRIES}
    unmatched: list[str] = []
    for item in items:
        subjects = {_key(n) for n in item.subjects}
        prefixes = tuple(_key(p) for p in item.prefixes)
        matched = [f for f in register_facts if _key(f.data.get("subject", {}).get("name", "")) in subjects
                   or (prefixes and _key(f.data.get("subject", {}).get("name", "")).startswith(prefixes))]
        covered.update(f.id for f in matched)
        for name in item.subjects:
            if _key(name) not in by_subject:
                unmatched.append(f"{item.id}: {name}")
        residency = sorted((f for f in matched if f.data.get("kind") == "residency" and f.status == "verified"), key=lambda f: f.id)
        residency_verified += residency
        # A rejected fact (the support check found it unsupported) says nothing about the item: it is not counted at all.
        others = [f for f in matched if f.data.get("kind") != "residency" and f.status != "rejected"]
        verified = sum(1 for f in others if f.status == "verified")
        cells = []
        likely_cells = []
        for country in COUNTRIES:
            for facet in FACETS:
                cell = _cell(residency, country, facet)
                total_cells[country] += 1
                open_cells[country] += cell == UNKNOWN
                cells.append(cell)
                found = _likelihood(residency, country, facet) if cell == UNKNOWN else []
                if found:
                    likely_counts[country][min((f[2] for f in found), key=LEVELS.index)] += 1
                likely_cells.append("<br>".join(f"{fid} {outcome} ({level})" for fid, outcome, level in found) if found else "none")
        likely_rows.append(f"| {item.title} ({item.id}) | " + " | ".join(likely_cells) + " |")
        avail = []
        for country in COUNTRIES:
            ids = item.availability.get(country, [])
            for fid in ids:
                fact = register.facts.get(fid)
                if fact is None or fact.illustrative or fact.status != "verified":
                    raise CouldNotRun(f"{ITEMS_FILE}: {item.id} cites {fid} as {country.upper()} availability, but it is not a verified fact in the register")
            avail.append("<br>".join(ids) if ids else UNKNOWN)
        rows.append(f"| {item.id} | {item.group} | {item.title} | {verified} / {len(others) - verified} | " + " | ".join(avail + cells) + " |")
    uncovered = sorted({str(f.data["subject"]["name"]) for f in register_facts if f.id not in covered})

    seen: dict[str, object] = {}
    for fact in residency_verified:
        seen.setdefault(fact.id, fact)
    unique = list(seen.values())
    pages = {_source_page(f) for f in unique}
    earliest = min((str(f.data.get("recheck_by", "")) for f in unique), default="none")
    header = " | ".join([f"{c.upper()} availability facts" for c in COUNTRIES] + [f"{c.upper()} {f}" for c in COUNTRIES for f in FACETS])
    out = [
        "# UAE and KSA residency baseline",
        "",
        "Generated by `python -m tools.library.cli baseline` from `facts/*.yml` and `inventory/baseline-items.yml`; do not edit by hand. The values are written once, in the register.",
        "`Facts` counts the item's verified and unverified facts of other kinds (limits, status, dates, availability). An availability cell cites the verified facts that say whether the item is offered in the country, or that it is not listed there.",
        "A facet cell holds the verified residency fact that gives the facet a value for the item, with its value. A cell the register cannot fill says `unknown`.",
        "",
        f"| Item | Group | Title | Facts (verified / unverified) | {header} |",
        "|---|---|---|---|" + "|".join("---" for _ in range(len(COUNTRIES) * (len(FACETS) + 1))) + "|",
        *rows,
        "",
        "## Totals",
        "",
        f"- Items: {len(items)}.",
        f"- Verified residency records matched to an item: {len(unique)} (a record that gives no facet a value still appears in the list of records below).",
        *[f"- {c.upper()}: {total_cells[c] - open_cells[c]} of {total_cells[c]} facet cells have a verified value; {open_cells[c]} are unknown." for c in COUNTRIES],
        f"- Re-check load: residency facts expire after 60 days; the {len(unique)} verified records here need {len(pages)} page fetches (one fetch re-checks every excerpt on a page). Earliest `recheck_by`: {earliest}.",
    ]
    likely_header = " | ".join(f"{c.upper()} {f}" for c in COUNTRIES for f in FACETS)
    out += ["", "## Likelihood assessments (unconfirmed, judgement only)", "",
            "A likelihood is the assistant's judgement of how an unknown facet is likely to resolve, with the page or record it rests on. It is not a source statement, it does not change the value and it is not counted in the verified cells above. Skills show it as \"unconfirmed, likelihood only\" and never as an answer. A cell shows the assessments above `none` on the verified records matched to the item; `none` means no assessment or no evidence either way.", "",
            *[f"- {c.upper()}: {sum(likely_counts[c].values())} of {open_cells[c]} unknown facet cells carry a likelihood assessment above none (high {likely_counts[c]['high']}, medium {likely_counts[c]['medium']}, low {likely_counts[c]['low']})." for c in COUNTRIES],
            "", f"| Item | {likely_header} |", "|---|" + "|".join("---" for _ in range(len(COUNTRIES) * len(FACETS))) + "|", *likely_rows]
    if unique:
        out += ["", "## Residency records used", "",
                "A facet value holds only under the configuration its record states; the table shows the value, not the condition.", "",
                "| Record | Subject | Configuration the values assume |", "|---|---|---|"]
        for fact in sorted(unique, key=lambda f: f.id):
            config = " ".join(str((fact.data.get("residency") or {}).get("configuration", "")).split()).replace("|", "/")
            subject = " ".join(str(fact.data["subject"]["name"]).split()).replace("|", "/")
            out.append(f"| {fact.id} | {subject} | {config} |")
    if unmatched:
        out += ["", "## Item subjects with no fact in the register", "", *[f"- {u}" for u in sorted(set(unmatched))]]
    if uncovered:
        out += ["", "## Register subjects that no item covers", "", *[f"- {u}" for u in uncovered]]
    return "\n".join(out) + "\n"


def write(root: Path) -> str:
    text = build(root)
    target = Path(root) / OUTPUT_FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    return text


def is_current(root: Path) -> bool:
    target = Path(root) / OUTPUT_FILE
    return target.is_file() and read_text(target, OUTPUT_FILE) == build(root)
