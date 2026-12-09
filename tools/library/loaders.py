"""Readers for the repository's source files. Dates stay strings (a YAML timestamp must never become a date object)."""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import yaml

TIMESTAMP_TAG = "tag:yaml.org,2002:timestamp"


class LoadError(Exception):
    """A source file cannot be read or parsed. The message names the file and gives the reason in one line; the commands
    report it as 'could not run' (exit code 2)."""


def read_text(path: Path, label: str | None = None) -> str:
    """Read a UTF-8 source file; an unreadable file raises LoadError naming `label` (default: the file name)."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        reason = "not valid UTF-8" if isinstance(exc, UnicodeDecodeError) else (exc.strerror or type(exc).__name__)
        raise LoadError(f"{label or path.name}: cannot be read ({reason})") from exc


class _StringDatesLoader(yaml.SafeLoader):
    """SafeLoader that leaves 2026-12-08 and 2026-12-08T10:00:00+04:00 as strings."""


_StringDatesLoader.yaml_implicit_resolvers = {
    key: [(tag, rx) for tag, rx in resolvers if tag != TIMESTAMP_TAG]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml_text(text: str):
    return yaml.load(text, Loader=_StringDatesLoader)


def load_yaml(path: Path):
    return load_yaml_text(path.read_text(encoding="utf-8"))


_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def split_frontmatter(text: str) -> tuple[dict | None, str, int]:
    """Return (frontmatter mapping or None, body text, line number where the body starts)."""
    m = _FRONTMATTER.match(text)
    if not m:
        return None, text, 1
    data = load_yaml_text(m.group(1))
    return (data if isinstance(data, dict) else {}), text[m.end():], text[:m.end()].count("\n") + 1


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


@dataclass
class Fact:
    id: str
    data: dict
    file: str
    illustrative: bool

    @property
    def status(self) -> str:
        return self.data.get("status", "")


@dataclass
class Register:
    """Facts in `facts/<area>.yml` (the register) and in `facts/examples/` (teaching records, kept apart)."""
    facts: dict[str, Fact] = field(default_factory=dict)
    duplicates: list[tuple[str, str]] = field(default_factory=list)

    def add(self, fact: Fact) -> None:
        if fact.id in self.facts:
            self.duplicates.append((fact.id, fact.file))
        else:
            self.facts[fact.id] = fact

    def get(self, fact_id: str) -> Fact | None:
        return self.facts.get(fact_id)


@dataclass
class FactFile:
    """One file that holds fact records: `facts/<area>.yml` (a list of records, the register) or a teaching record under
    `facts/examples/` (one record). `records` is the list of raw items, or None when a register file is not a list."""
    rel: str
    example: bool
    text: str
    records: list | None


def read_fact_files(root: Path) -> list[FactFile]:
    """Every register file, then every example that is not an `invalid-*` one, in file name order. The one place that decides
    which files hold facts. Raises LoadError for a file that cannot be read or is not valid YAML."""
    out: list[FactFile] = []
    facts_dir = root / "facts"
    for path in sorted(facts_dir.glob("*.yml")) + sorted((facts_dir / "examples").glob("*.yml")):
        example = path.parent.name == "examples"
        if (not example and path.name == "aliases.yml") or (example and path.name.startswith("invalid-")):
            continue
        rel = path.relative_to(root).as_posix()
        text = read_text(path, rel)
        try:
            data = load_yaml_text(text)
        except yaml.YAMLError as exc:
            raise LoadError(f"{rel}: not valid YAML ({str(exc).splitlines()[0]})") from exc
        if example:
            records = [data] if data is not None else []
        else:
            records = [] if data is None else (data if isinstance(data, list) else None)
        out.append(FactFile(rel, example, text, records))
    return out


def load_register(root: Path) -> Register:
    """Raises LoadError for a facts file that cannot be read or is not valid YAML."""
    reg = Register()
    for fact_file in read_fact_files(root):
        for item in fact_file.records or []:
            if isinstance(item, dict) and "id" in item:
                reg.add(Fact(str(item["id"]), item, fact_file.rel, True if fact_file.example else bool(item.get("illustrative"))))
    return reg


def load_vocabulary(root: Path) -> dict:
    return load_yaml(root / "spec" / "vocabulary.yml")


def skill_slugs(root: Path) -> list[str]:
    base = root / "skills"
    return sorted(p.name for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def git(root: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout
