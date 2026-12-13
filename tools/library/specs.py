"""The level-2 spec checker (`cli specs`): checks `spec/skills/<ID>-<slug>.md` against `spec/level2-spec-template.md`.

It is separate from `lint`: a spec is not a skill, it is the entry to a skill's pipeline. Two profiles: `skill` (the 29 skills of
the vocabulary) and `pack` (the context packs C1 and C2: scope, issuers, items to cover; no decisions owned). Rules SP01 to
SP10 are listed in the template. Findings use the same `Finding` record and exit codes as `lint` (0 clean or warnings, 1 errors,
2 could not run)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .catalogue import DECISION_ID, ParseError, load_catalogue
from .findings import ERROR, WARN, CouldNotRun, Finding
from .lint.util import fenced_lines, size_finding
from .loaders import LoadError, load_register, load_vocabulary
from .patterns import FACT_ID
from .words import count_words

SPEC_DIR = "spec/skills"
MAX_WORDS = 900
MAX_DESCRIPTION_WORDS = 40
MAX_BODY_PLACEMENTS = 3
MIN_SEEDS, MAX_SEEDS = 2, 4         # SP06: two to four seeds (OD22 item 2)
TIERS = ("Sonnet", "Opus")           # the consuming tier of a scenario; Haiku never runs or grades one (OD25 item 3)
HAIKU_MESSAGE = "Haiku never runs or grades a scenario: use Sonnet or Opus"
CONDITIONS = ("facts-trap", "conflict", "missing-fact", "residency-verdict", "trade-off", "stop-and-ask")
FACETS = ("stored", "processed", "logged", "backup-or-dr", "support-access")
EXPECTED_ANSWER_WORDS = re.compile(r"\b(?:expected|must state|should recommend|correct answer|right answer|good answer)\b", re.I)

SKILL_SECTIONS = {
    "Decisions owned": ["Decision ID", "Statement", "Placement (body or per-decision)", "Options to compare", "Disqualify rules known now", "Select rules known now"],
    "Inputs": ["Input", "From (decision ID, skill or owner)", "If missing: ask, assume and label, or stop"],
    "Outputs": None,
    "Microsoft and official sources to check": ["Source", "URL", "Source type", "Used for"],
    "Facts to research": ["Claim to establish", "Volatility class", "Residency record needed (yes or no)", "Source to check"],
    "Residency relevance": ["Country", *FACETS, "Notes and open questions"],
    "Scenario seeds": None,
    "References and cards needed": ["File", "Load tier (reference or card)", "Loaded by which decision", "Exists or new"],
    "Feeds and handoffs": ["Decision ID", "Feeds skill", "Record fields the receiver uses"],
    "Estimate and ownership": None,
    "Open questions": ["Question", "Owner", "Blocks"],
}
PACK_SECTIONS = {
    "Scope": None,
    "Issuers and sources": ["Issuer or source", "URL", "Source type", "Used for"],
    "Items to cover": ["Item", "Country", "Issuer", "Volatility class", "Residency record needed (yes or no)"],
    "Estimate and ownership": None,
    "Open questions": ["Question", "Owner", "Blocks"],
}
TABLE_OPTIONAL_EMPTY = {"References and cards needed", "Feeds and handoffs", "Open questions"}      # a table that may have no rows
FACT_ID_RE = re.compile(FACT_ID)
DECISION_ID_RE = re.compile(DECISION_ID)


@dataclass
class Table:
    header: list[str]
    rows: list[tuple[int, list[str]]]         # (1-based file line, cells)
    line: int


@dataclass
class Section:
    title: str
    line: int
    lines: list[tuple[int, str]]              # (file line, text), the heading excluded

    def tables(self) -> list[Table]:
        out: list[Table] = []
        current: Table | None = None
        for number, text in self.lines:
            if not text.lstrip().startswith("|"):
                current = None
                continue
            cells = [c.strip() for c in text.strip().strip("|").split("|")]
            if current is None:
                current = Table(cells, [], number)
                out.append(current)
            elif set("".join(cells)) <= set("-: "):
                continue
            else:
                current.rows.append((number, cells))
        return out


@dataclass
class Spec:
    rel: str
    text: str
    skill_id: str
    slug: str
    profile: str                              # skill | pack
    header: dict[str, str] = field(default_factory=dict)
    title: str = ""
    sections: list[Section] = field(default_factory=list)


def _split(rel: str, text: str, skill_id: str, slug: str, profile: str) -> Spec:
    spec = Spec(rel, text, skill_id, slug, profile)
    lines = text.split("\n")
    fenced = fenced_lines(lines)
    current: Section | None = None
    for number, line in enumerate(lines, 1):
        if fenced[number - 1]:
            continue
        if line.startswith("# ") and number == 1:
            spec.title = line[2:].strip()
        elif line.startswith("## "):
            current = Section(line[3:].strip(), number, [])
            spec.sections.append(current)
        elif current is None:
            m = re.match(r"^(slug|layer|milestone|description):[ \t]*(.*)$", line)
            if m:
                spec.header[m.group(1)] = m.group(2).strip()
        else:
            current.lines.append((number, line))
    return spec


class Checker:
    def __init__(self, root: Path, today=None):
        self.root = root
        try:
            self.vocab = load_vocabulary(root)
            self.catalogue = load_catalogue(root)
        except (LoadError, ParseError, OSError) as exc:
            raise CouldNotRun(str(exc)) from exc
        self.register = load_register(root)
        self.skills = {s["id"]: s for s in self.vocab.get("skills", [])}
        self.packs = {p["id"]: p for p in self.vocab.get("context_packs", [])}
        self.classes = {c["class"] for c in self.vocab.get("volatility_classes", {}).get("classes", [])}
        self.residency_required = set(self.vocab.get("residency_check_required", []))
        self.milestones = [m for m in self.vocab.get("milestones", []) if m in ("M2", "M2b", "M3", "M4", "M5", "M6")]
        self.findings: list[Finding] = []

    # --- plumbing -----------------------------------------------------------------------------------------------
    def add(self, rel: str, line: int, severity: str, rule: str, message: str) -> None:
        self.findings.append(Finding(rule, rel, line, severity, message))

    def files(self) -> list[Path]:
        folder = self.root / SPEC_DIR
        return sorted(folder.glob("*.md")) if folder.is_dir() else []

    def load(self, path: Path) -> Spec | None:
        rel = path.relative_to(self.root).as_posix()
        m = re.fullmatch(r"([A-Z][0-9])-([a-z0-9][a-z0-9-]*)\.md", path.name)
        if not m:
            self.add(rel, 0, ERROR, "SP01", "file name must be <ID>-<slug>.md")
            return None
        skill_id, slug = m.groups()
        if skill_id in self.skills:
            profile, entry = "skill", self.skills[skill_id]
        elif skill_id in self.packs:
            profile, entry = "pack", self.packs[skill_id]
        else:
            self.add(rel, 0, ERROR, "SP01", f"{skill_id} is neither a skill nor a context pack in the vocabulary")
            return None
        if entry["slug"] != slug:
            self.add(rel, 0, ERROR, "SP01", f"the vocabulary slug for {skill_id} is {entry['slug']}")
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise CouldNotRun(f"{rel}: cannot read as UTF-8 ({type(exc).__name__})") from exc
        return _split(rel, text, skill_id, slug, profile)

    # --- rules ----------------------------------------------------------------------------------------------------
    def check_header(self, s: Spec) -> None:
        entry = self.skills.get(s.skill_id) or self.packs[s.skill_id]
        expected = f"Level-2 spec: {s.skill_id} {entry['title']}"
        if s.title != expected:
            self.add(s.rel, 1, ERROR, "SP01", f"the first line must be '# {expected}'")
        for key in ("slug", "layer", "milestone", "description"):
            if not s.header.get(key):
                self.add(s.rel, 0, ERROR, "SP01", f"missing '{key}:' line before the first section")
        if s.header.get("slug") and s.header["slug"] != entry["slug"]:
            self.add(s.rel, 0, ERROR, "SP01", f"slug is {s.header['slug']}, the vocabulary says {entry['slug']}")
        if s.header.get("layer") and s.header["layer"] != entry["layer"]:
            self.add(s.rel, 0, ERROR, "SP01", f"layer is {s.header['layer']}, the vocabulary says {entry['layer']}")
        if s.header.get("milestone") and s.header["milestone"] not in self.milestones:
            self.add(s.rel, 0, ERROR, "SP01", f"milestone must be one of {', '.join(self.milestones)}")
        description = s.header.get("description", "")
        if description:
            words = count_words(description)
            if not description.startswith("Use when"):
                self.add(s.rel, 0, ERROR, "SP02", 'the description must begin "Use when"')
            if words > MAX_DESCRIPTION_WORDS:
                self.add(s.rel, 0, ERROR, "SP02", f"the description has {words} words, over the {MAX_DESCRIPTION_WORDS} limit")

    def check_sections(self, s: Spec) -> dict[str, Section]:
        wanted = SKILL_SECTIONS if s.profile == "skill" else PACK_SECTIONS
        by_title: dict[str, Section] = {}
        for sec in s.sections:
            if sec.title in by_title:
                self.add(s.rel, sec.line, ERROR, "SP03", f"section '{sec.title}' appears twice")
            by_title.setdefault(sec.title, sec)
        for title, columns in wanted.items():
            sec = by_title.get(title)
            if sec is None:
                self.add(s.rel, 0, ERROR, "SP03", f"missing section '{title}'")
                continue
            if not any(t.strip() for _, t in sec.lines):
                self.add(s.rel, sec.line, ERROR, "SP03", f"section '{title}' is empty")
                continue
            if columns is None:
                continue
            tables = sec.tables()
            if not tables:
                self.add(s.rel, sec.line, ERROR, "SP03", f"section '{title}' has no table")
                continue
            table = tables[0]
            if table.header != columns:
                self.add(s.rel, table.line, ERROR, "SP03", f"the table in '{title}' must have the columns: {' | '.join(columns)}")
                continue
            if not table.rows and title not in TABLE_OPTIONAL_EMPTY:
                self.add(s.rel, table.line, ERROR, "SP03", f"the table in '{title}' has no rows")
            for number, cells in table.rows:
                if len(cells) != len(columns):
                    self.add(s.rel, number, ERROR, "SP03", f"the row has {len(cells)} cells, expected {len(columns)}")
                elif any(not c or re.fullmatch(r"<[^>]*>", c) for c in cells):
                    self.add(s.rel, number, ERROR, "SP03", "a cell is empty or still a template placeholder (write 'none known' or an open question)")
        known = set(wanted)
        for sec in s.sections:
            if sec.title not in known:
                self.add(s.rel, sec.line, WARN, "SP03", f"section '{sec.title}' is not in the template")
        order = [t for t in wanted if t in by_title]
        actual = [sec.title for sec in s.sections if sec.title in wanted]
        if actual != order and len(set(actual)) == len(actual):
            self.add(s.rel, 0, ERROR, "SP03", "sections are out of the template order")
        return by_title

    def check_decisions(self, s: Spec, sections: dict[str, Section], owners: dict[str, list[str]]) -> set[str]:
        owned: set[str] = set()
        if s.profile == "pack":
            for sec in s.sections:
                if sec.title == "Decisions owned":
                    self.add(s.rel, sec.line, ERROR, "SP04", "a context pack owns no decisions")
            return owned
        sec = sections.get("Decisions owned")
        if sec is None or not sec.tables():
            return owned
        body_placements = 0
        for number, cells in sec.tables()[0].rows:
            if len(cells) != 6:
                continue
            decision, placement = cells[0], cells[2].strip().lower()
            if not DECISION_ID_RE.fullmatch(decision):
                self.add(s.rel, number, ERROR, "SP04", f"'{decision}' is not a decision ID")
                continue
            entry = self.catalogue.decisions.get(decision)
            if entry is None:
                self.add(s.rel, number, ERROR, "SP04", f"{decision} is not in the decision catalogue")
                continue
            if entry.skill != s.skill_id:
                self.add(s.rel, number, ERROR, "SP04", f"{decision} is owned by {entry.skill} in the catalogue, not {s.skill_id}")
            if decision in owned:
                self.add(s.rel, number, ERROR, "SP04", f"{decision} is listed twice")
            else:
                owned.add(decision)
                owners.setdefault(decision, []).append(s.rel)
            if placement not in ("body", "per-decision"):
                self.add(s.rel, number, ERROR, "SP04", f"placement of {decision} must be 'body' or 'per-decision'")
            elif placement == "body":
                body_placements += 1
        for decision in sorted(d.id for d in self.catalogue.by_skill(s.skill_id) if d.id not in owned):
            self.add(s.rel, sec.line, ERROR, "SP04", f"{decision} is owned by {s.skill_id} in the catalogue and is missing here")
        if body_placements > MAX_BODY_PLACEMENTS:
            self.add(s.rel, sec.line, ERROR, "SP04", f"{body_placements} decisions are placed in the body; at most {MAX_BODY_PLACEMENTS} (use per-decision, or flag a split)")
        return owned

    def check_seeds(self, s: Spec, sections: dict[str, Section], owned: set[str]) -> None:
        sec = sections.get("Scenario seeds")
        if sec is None:
            return
        seeds = [(n, m.group(1)) for n, t in sec.lines if (m := re.match(r"^\s*\d+[.)]\s+(.+)$", t))]
        if not MIN_SEEDS <= len(seeds) <= MAX_SEEDS:
            self.add(s.rel, sec.line, ERROR, "SP06", f"{len(seeds)} scenario seeds; write two to four")
        conditions: list[str] = []
        for number, seed in seeds:
            parts = [p.strip() for p in seed.split(" | ")]
            fields = {}
            for part in parts[1:]:
                key, _, value = part.partition(":")
                fields[key.strip()] = value.strip()
            if len(parts) != 4 or not parts[0] or set(fields) != {"decision", "tier", "condition"}:
                self.add(s.rel, number, ERROR, "SP06", "a seed reads '<situation> | decision: <ID> | tier: <tier> | condition: <kind>'")
                continue
            if fields["tier"] == "Haiku":
                self.add(s.rel, number, ERROR, "SP06", HAIKU_MESSAGE)
            elif fields["tier"] not in TIERS:
                self.add(s.rel, number, ERROR, "SP06", f"tier must be one of {', '.join(TIERS)}")
            if fields["condition"] not in CONDITIONS:
                self.add(s.rel, number, ERROR, "SP06", f"condition must be one of {', '.join(CONDITIONS)}")
            else:
                conditions.append(fields["condition"])
            decision = fields["decision"]
            if decision not in self.catalogue.decisions:
                self.add(s.rel, number, ERROR, "SP06", f"{decision} is not in the decision catalogue")
            elif s.profile == "skill" and owned and decision not in owned:
                self.add(s.rel, number, ERROR, "SP06", f"{decision} is not a decision this skill owns")
            if EXPECTED_ANSWER_WORDS.search(seed):
                self.add(s.rel, number, WARN, "SP06", "a seed holds no expected answer; remove the wording that states one")
        if seeds and "trade-off" not in conditions:
            self.add(s.rel, sec.line, ERROR, "SP06", "one seed must test a benefit-against-cost trade-off (condition: trade-off)")
        if s.skill_id in self.residency_required and seeds and "residency-verdict" not in conditions:
            self.add(s.rel, sec.line, ERROR, "SP06", f"{s.skill_id} needs a residency check: one seed must need a per-country verdict (condition: residency-verdict)")

    def check_facts(self, s: Spec, sections: dict[str, Section]) -> None:
        sec = sections.get("Facts to research") or sections.get("Items to cover")
        if sec is not None and sec.tables():
            for number, cells in sec.tables()[0].rows:
                if len(cells) not in (4, 5):
                    continue
                volatility = cells[3] if s.profile == "pack" else cells[1]
                needed = (cells[4] if s.profile == "pack" else cells[2]).lower()
                if volatility not in self.classes:
                    self.add(s.rel, number, ERROR, "SP07", f"volatility class must be one of {', '.join(sorted(self.classes))}")
                if needed not in ("yes", "no"):
                    self.add(s.rel, number, ERROR, "SP07", "the residency-record column must be yes or no")
                elif volatility in self.classes and (needed == "yes") != (volatility == "residency"):
                    self.add(s.rel, number, ERROR, "SP07", "residency facts have class 'residency', and only they do (record needed is yes exactly then)")
        residency = sections.get("Residency relevance")
        residency_lines = {n for n, _ in residency.lines} if residency else set()
        for number, line in enumerate(s.text.split("\n"), 1):
            if number in residency_lines:
                continue
            for m in FACT_ID_RE.finditer(line):
                self.add(s.rel, number, ERROR, "SP07", f"fact ID {m.group(0)} outside the Residency relevance table; research assigns fact IDs, and values are written once")

    def residency_problem(self, fact_id: str, country: str, facet: str) -> str | None:
        """Why a cited fact cannot fill a residency cell: it must be a verified residency record that gives this facet a value
        for this country. None when it can."""
        fact = self.register.get(fact_id)
        if fact is None:
            return "is not in the register"
        if fact.illustrative or fact.data.get("kind") != "residency":
            return "is not a residency record"
        if fact.status != "verified":
            return f"is {fact.status}, not verified"
        block = ((fact.data.get("residency") or {}).get(country) or {}).get(facet) or {}
        if not isinstance(block, dict) or block.get("value", "unknown") == "unknown":
            return f"gives {facet} no value for {country}"
        return None

    def check_residency(self, s: Spec, sections: dict[str, Section]) -> None:
        sec = sections.get("Residency relevance")
        if sec is None or not sec.tables():
            return
        rows = sec.tables()[0].rows
        countries = [cells[0] for _, cells in rows if cells]
        if sorted(countries) != ["ksa", "uae"]:
            self.add(s.rel, sec.line, ERROR, "SP08", "the table needs exactly one row for uae and one for ksa")
        required = s.skill_id in self.residency_required or s.skill_id == "F7"
        for number, cells in rows:
            if len(cells) != 7:
                continue
            for facet, cell in zip(FACETS, cells[1:6]):
                for token in filter(None, (t.strip() for t in re.split(r"[;,]", cell))):
                    if token == "unknown":
                        continue
                    if FACT_ID_RE.fullmatch(token):
                        problem = self.residency_problem(token, cells[0], facet)
                        if problem:
                            self.add(s.rel, number, ERROR, "SP08", f"{facet}: {token} {problem}")
                    elif token == "n/a" and not required:
                        continue
                    elif token == "points to F7" and s.skill_id.startswith("F") and s.skill_id != "F7":
                        continue
                    else:
                        self.add(s.rel, number, ERROR, "SP08", f"{facet}: '{token}' must be unknown, a register fact ID" +
                                 ("" if required else ", n/a") + (", or 'points to F7'" if s.skill_id.startswith("F") and s.skill_id != "F7" else ""))

    def check_ownership(self, s: Spec, sections: dict[str, Section]) -> None:
        sec = sections.get("Estimate and ownership")
        if sec is None:
            return
        text = "\n".join(t for _, t in sec.lines)
        if not re.search(r"Build cost:\s*\S", text):
            self.add(s.rel, sec.line, ERROR, "SP09", "state 'Build cost:' (tokens, as an assumption)")
        if s.profile == "skill" and not re.search(r"Owner model tier for drafting:\s*(Sonnet|Opus)\b", text):
            self.add(s.rel, sec.line, ERROR, "SP09", "state 'Owner model tier for drafting:' Sonnet or Opus, with the reason")

    # --- entry point ----------------------------------------------------------------------------------------------
    def run(self, complete: bool = False) -> tuple[list[Finding], int]:
        owners: dict[str, list[str]] = {}
        seen: set[str] = set()
        paths = self.files()
        for path in paths:
            s = self.load(path)
            if s is None:
                continue
            seen.add(s.skill_id)
            self.check_header(s)
            sections = self.check_sections(s)
            owned = self.check_decisions(s, sections, owners)
            self.check_seeds(s, sections, owned)
            self.check_facts(s, sections)
            self.check_residency(s, sections)
            self.check_ownership(s, sections)
            f = size_finding("SP10", s.rel, count_words(s.text), "spec", MAX_WORDS)
            if f:
                # Advisory at any size (OD14, OD16): a spec is not cut to fit the word guide.
                self.findings.append(Finding(f.rule, f.file, f.line, WARN, f.message))
        for decision, files in sorted(owners.items()):
            if len(files) > 1:
                for rel in files:
                    self.add(rel, 0, ERROR, "SP05", f"{decision} appears in more than one spec: {', '.join(files)}")
        if complete:
            for item in [*self.skills, *self.packs]:
                if item not in seen:
                    self.add(SPEC_DIR, 0, ERROR, "SP01", f"no spec for {item}")
        return self.findings, len(paths)


def check_specs(root: Path, complete: bool = False) -> tuple[list[Finding], int]:
    """Every finding for the specs under `root`/spec/skills and how many spec files were read."""
    return Checker(Path(root)).run(complete)
