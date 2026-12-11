"""Linter framework. One module per rule, `tools/library/lint/lNN.py`, each exposing

    ID = "L01"
    RELEASE_ONLY = False          # True: the rule is not run (and prints nothing) in daily mode
    def check(ctx: Context) -> Result

`run()` discovers the modules, runs them in rule order and returns every finding plus, for each rule, how many files it
checked (a rule that checks zero files is reported, so a glob bug cannot pass everything). A rule that raises, or a source file
that cannot be loaded, does not end the run with a traceback: it is recorded in `Report.errors` (one line each) and the command
exits 2, "could not run". A rule that knows it cannot do its job raises `CouldNotRun` with the reason. A release run of a library with no skill
adds one `RELEASE` error: every skill rule would have checked nothing."""
from __future__ import annotations

import importlib
import pkgutil
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from ..findings import CouldNotRun, Finding, ERROR, WARN, describe_error
from ..loaders import (LoadError, Register, load_register, load_vocabulary, read_text, split_frontmatter, load_yaml_text,
                       skill_slugs)
import yaml


@dataclass
class Skill:
    slug: str
    dir: Path
    rel: str                       # skills/<slug>
    skill_text: str = ""
    fm: dict | None = None         # parsed frontmatter, None when absent or unparsable
    fm_error: str = ""
    body: str = ""
    body_line: int = 1             # file line on which the body starts
    meta_text: str = ""
    meta: dict | None = None       # parsed sidecar, None when absent or unparsable
    meta_error: str = ""
    reference_files: list[Path] = field(default_factory=list)   # every .md under references/ of the skill


@dataclass
class Result:
    findings: list[Finding] = field(default_factory=list)
    checked: int = 0
    waivers: dict[str, list[str]] = field(default_factory=dict)    # skill slug -> files whose error a sidecar size_waiver downgraded (L01)


class Context:
    """Everything a rule needs. Sources are read once. `root` is the library root (a repository or a test tree)."""

    def __init__(self, root: Path, release: bool = False, today: date | None = None):
        self.root = root
        self.release = release
        self.today = today or date.today()
        self.vocab = self._load_vocabulary(root)
        self.register: Register = load_register(root)
        self.skills: list[Skill] = [self._load_skill(s) for s in skill_slugs(root)]

    # --- helpers -----------------------------------------------------------------------------------------------
    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def read(self, path: Path) -> str:
        """Raises LoadError (naming the file) when the file cannot be read as UTF-8."""
        try:
            label = self.rel(path)
        except ValueError:
            label = path.name
        return read_text(path, label)

    @staticmethod
    def _load_vocabulary(root: Path) -> dict:
        path = root / "spec" / "vocabulary.yml"
        if not path.is_file():
            return {}
        try:
            data = load_vocabulary(root)
        except yaml.YAMLError as exc:
            raise LoadError(f"spec/vocabulary.yml: not valid YAML ({str(exc).splitlines()[0]})") from exc
        if not isinstance(data, dict):
            raise LoadError("spec/vocabulary.yml: not a mapping")
        return data

    def severity_warn_error_at_release(self) -> str:
        return ERROR if self.release else WARN

    def common_path(self) -> Path:
        return self.root / "common" / "library-common.md"

    def shared_reference_files(self) -> list[Path]:
        """Source cards and per-decision references under references/ at the library root."""
        base = self.root / "references"
        return sorted(base.rglob("*.md")) if base.is_dir() else []

    def skill_ids(self) -> dict[str, str]:
        """slug -> id for every skill and context pack in the vocabulary."""
        out = {s["slug"]: s["id"] for s in self.vocab.get("skills", [])}
        out.update({c["slug"]: c["id"] for c in self.vocab.get("context_packs", [])})
        return out

    # --- loading -----------------------------------------------------------------------------------------------
    def _load_skill(self, slug: str) -> Skill:
        d = self.root / "skills" / slug
        sk = Skill(slug=slug, dir=d, rel=f"skills/{slug}")
        sp = d / "SKILL.md"
        if sp.is_file():
            sk.skill_text = self.read(sp)
            try:
                sk.fm, sk.body, sk.body_line = split_frontmatter(sk.skill_text)
            except yaml.YAMLError as exc:
                sk.fm_error = str(exc).splitlines()[0]
                sk.body = sk.skill_text
        mp = d / "skill.meta.yml"
        if mp.is_file():
            sk.meta_text = self.read(mp)
            try:
                data = load_yaml_text(sk.meta_text)
                sk.meta = data if isinstance(data, dict) else None
                if sk.meta is None:
                    sk.meta_error = "sidecar is not a mapping"
            except yaml.YAMLError as exc:
                sk.meta_error = str(exc).splitlines()[0]
        refs = d / "references"
        sk.reference_files = sorted(refs.rglob("*.md")) if refs.is_dir() else []
        return sk


def rule_modules() -> list:
    pkg = __package__
    mods = []
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        if info.name.startswith("l") and info.name[1:].isdigit():
            mods.append(importlib.import_module(f"{pkg}.{info.name}"))
    return mods


@dataclass
class Report:
    findings: list[Finding]
    checked: dict[str, int]
    skipped: list[str]
    errors: list[str] = field(default_factory=list)    # one line per rule or step that could not run; any entry means exit code 2
    waivers: dict[str, list[str]] = field(default_factory=dict)   # skill slug -> files whose size error its size_waiver downgraded

    def summary(self) -> str:
        """The one-line lint summary: files checked per rule, the rules not run in daily mode, and the size waivers used."""
        line = "checked " + ", ".join(f"{k}:{v}" for k, v in sorted(self.checked.items()))
        if self.skipped:
            line += f"; not run in daily mode: {' '.join(self.skipped)}"
        if self.waivers:
            line += f"; size waivers used: {len(self.waivers)} ({', '.join(sorted(self.waivers))})"
        return line


def run(root: Path, release: bool = False, today: date | None = None, only: set[str] | None = None) -> Report:
    try:
        ctx = Context(root, release=release, today=today)
    except Exception as exc:        # unreadable or malformed sources: nothing can be checked
        return Report([], {}, [], [f"could not load the library sources: {describe_error(exc)}"])
    findings: list[Finding] = []
    checked: dict[str, int] = {}
    skipped: list[str] = []
    errors: list[str] = []
    waivers: dict[str, list[str]] = {}
    for mod in rule_modules():
        if only and mod.ID not in only:
            continue
        if getattr(mod, "RELEASE_ONLY", False) and not release:
            skipped.append(mod.ID)
            continue
        try:
            res = mod.check(ctx)
        except Exception as exc:    # a crashing rule must not look like a pass, or end the run with a traceback
            errors.append(f"{mod.ID} could not run: {describe_error(exc)}")
            continue
        findings += res.findings
        checked[mod.ID] = res.checked
        for slug, files in res.waivers.items():
            waivers.setdefault(slug, []).extend(files)
    if release and not ctx.skills:      # every skill rule would have checked nothing and passed: a release of nothing is not a release
        findings.append(Finding("RELEASE", "skills", 0, ERROR, "the library has no skill, so there is nothing to release"))
    return Report(sorted(findings), checked, skipped, errors, waivers)
