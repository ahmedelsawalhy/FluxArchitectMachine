"""Validation of the facts register, shared by lint rule L18 and the render build (a render refuses a register that fails it).

A register file `facts/<area>.yml` is a YAML list of fact records; a teaching record under `facts/examples/` is one record
(`invalid-*` files are failing examples and are not read). Every record must validate against `facts/fact.schema.json`; the ID
area must match the register file (`F-AZ-001` lives in `facts/az.yml`); IDs are unique across all files (`spec/facts-schema.md`)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema
import yaml

from .findings import CouldNotRun, Finding, ERROR
from .loaders import FactFile, read_fact_files, read_text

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


def register_findings(root: Path, rule: str) -> tuple[list[Finding], int]:
    """(findings, number of fact files examined). Raises LoadError for an unreadable file and CouldNotRun for a missing schema."""
    files: list[FactFile] = read_fact_files(root)
    findings: list[Finding] = []
    if not any(f.records is None or f.records for f in files):
        return findings, len(files)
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
    return findings, len(files)
