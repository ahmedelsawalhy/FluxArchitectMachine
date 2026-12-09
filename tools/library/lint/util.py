"""Helpers shared by rule modules. A rule module imports only from here and from the framework, never from another rule."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Iterable

import yaml

from ..factcheck import register_findings      # noqa: F401  (re-exported for L18)
from ..findings import Finding, ERROR, WARN
from ..loaders import line_of, load_yaml, split_frontmatter
from ..render import MARKER_FORMAT, replace_markers, source_files
from ..words import count_words

if TYPE_CHECKING:
    from . import Context

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.M)


def as_list(value) -> list:
    """`value` when it is a list, else an empty list: a malformed sidecar field is L03's finding, not a crash in another rule."""
    return value if isinstance(value, list) else []


# --- sizes and rendering ---------------------------------------------------------------------------------------------
def rendered_text(ctx, text: str, rel: str) -> str:
    """The text as the render build would write it: markers replaced by their values (unresolved markers stay as they are)."""
    out, _used, _findings = replace_markers(text, ctx.register, ctx.today, rel)
    return out


def rendered_words(ctx, text: str, rel: str) -> int:
    return count_words(rendered_text(ctx, text, rel))


def size_finding(rule: str, rel: str, words: int, label: str, high: int, low: int | None = None) -> Finding | None:
    """Within the stated size: none. Over (or under, for a card) by up to 10%: warn. Beyond that: error."""
    if low is not None and words < low:
        sev = WARN if words >= round(low * 0.9) else ERROR
        return Finding(rule, rel, 0, sev, f"{label} has {words} words, below the {low} minimum")
    if words > high:
        sev = WARN if words <= round(high * 1.1) else ERROR
        return Finding(rule, rel, 0, sev, f"{label} has {words} words, over the {high} budget")
    return None


# --- markdown structure: the one code-fence parser ---------------------------------------------------------------------
_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def fenced_lines(lines: list[str]) -> list[bool]:
    """For each line, True when it is part of a fenced code block, fence lines included. A fence opens with three or more
    backticks or tildes (at most three spaces of indent) and closes with a line of the same character, at least as long."""
    out: list[bool] = []
    fence: tuple[str, int] | None = None
    for line in lines:
        m = _FENCE_OPEN.match(line)
        if fence is None:
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
            out.append(fence is not None)
        else:
            out.append(True)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and line.strip() == m.group(1):
                fence = None
    return out


def blank_code_fences(text: str) -> str:
    """Replace every character of a fenced code block (fence lines included) with a space; length and line numbers are unchanged."""
    lines = text.split("\n")
    return "\n".join(" " * len(line) if inside else line for line, inside in zip(lines, fenced_lines(lines)))


def blank_html_comments(text: str) -> str:
    """Replace every character of an HTML comment (newlines kept) with a space; length and line numbers are unchanged."""
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)


def visible_text(text: str) -> str:
    """The text a reader sees as markdown structure: HTML comments and fenced code blocks blanked, line numbers unchanged."""
    return blank_code_fences(blank_html_comments(text))


def headings(text: str, level: int) -> list[tuple[str, int]]:
    """(title, 1-based line) of every heading of exactly this level, ignoring fenced code and HTML comments."""
    lines = visible_text(text).split("\n")
    out = []
    for i, line in enumerate(lines, 1):
        m = HEADING.match(line)
        if m and len(m.group(1)) == level:
            out.append((m.group(2), i))
    return out


# --- prose matching (L06 and L08) ------------------------------------------------------------------------------------------
_LINK_TARGET = re.compile(r"(\]\(\s*)(<[^>\n]*>|[^)\s\n]*)")
_LINK_DEFINITION = re.compile(r"^( {0,3}\[[^\]\n]+\]:[ \t]*)(<[^>\n]*>|\S+)", re.M)
_AUTOLINK = re.compile(r"<[A-Za-z][A-Za-z0-9+.\-]*:[^>\s]*>")


def _blank(m: re.Match, group: int) -> str:
    whole, part = m.group(0), m.group(group)
    start = m.start(group) - m.start()
    return whole[:start] + " " * len(part) + whole[start + len(part):]


def prose_view(text: str) -> str:
    """The text with fenced code blocks and link targets blanked out, same length and same line numbers."""
    text = blank_code_fences(text)
    text = _LINK_TARGET.sub(lambda m: _blank(m, 2), text)
    text = _LINK_DEFINITION.sub(lambda m: _blank(m, 2), text)
    return _AUTOLINK.sub(lambda m: " " * len(m.group(0)), text)


def phrase_pattern(phrase: str, ignore_case: bool = True) -> re.Pattern:
    words = phrase.split()
    gap = r"(?:[ \t]+|[ \t]*\n[ \t]*)"          # spaces, or one line break: a phrase never runs across a blank line
    return re.compile(r"(?<!\w)" + gap.join(re.escape(w) for w in words) + r"(?!\w)", re.I if ignore_case else 0)


def find_phrases(text: str, phrases: Iterable[str], exact: Iterable[str] = ()) -> list[tuple[int, int, str]]:
    """(start, end, phrase) for every whole-phrase match, longest phrases first: a match that overlaps a longer one already
    found is dropped. Result is in text order. Matching ignores case, except for the phrases in `exact`, which must match
    in the case given. Duplicate phrases (ignoring case) are tried once; an exact phrase that is also in `phrases` is
    matched exactly."""
    exact_keys = {" ".join(p.split()).casefold() for p in exact}
    unique: dict[str, str] = {}
    for p in phrases:
        key = " ".join(p.split()).casefold()
        if key:
            unique.setdefault(key, " ".join(p.split()))
    tried = [(v, k in exact_keys) for k, v in unique.items()]
    claimed: list[tuple[int, int, str]] = []
    for phrase, is_exact in sorted(tried, key=lambda t: (-len(t[0]), t[0].casefold())):
        for m in phrase_pattern(phrase, ignore_case=not is_exact).finditer(text):
            if not any(m.start() < e and s < m.end() for s, e, _ in claimed):
                claimed.append((m.start(), m.end(), phrase))
    return sorted(claimed)


ALIAS_FILE = "facts/aliases.yml"


def load_aliases(root: Path) -> tuple[list[dict] | None, str]:
    """The alias entries, or (None, reason) when the file is missing or unreadable."""
    path = root / ALIAS_FILE
    if not path.is_file():
        return None, "alias map is missing"
    try:
        data = load_yaml(path)
    except yaml.YAMLError as exc:
        return None, f"alias map is not valid YAML: {str(exc).splitlines()[0]}"
    entries = data.get("aliases") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return None, "alias map has no aliases list"
    return [e for e in entries if isinstance(e, dict) and isinstance(e.get("current"), str)], ""


# --- fact citations (L04 and L07) ------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Citation:
    fact_id: str
    file: str       # repository-relative, forward slashes
    line: int       # 1-based line in the file
    owner: str | None   # slug of the skill that owns the file, None for the common file and shared cards


def split_body(text: str) -> tuple[str, int]:
    """Body text and the file line on which it starts. Frontmatter is copied unchanged by the render, so it is not scanned."""
    try:
        _, body, body_line = split_frontmatter(text)
    except yaml.YAMLError:
        return text, 1
    return body, body_line


def owner_of(rel: str, slugs: set[str]) -> str | None:
    parts = rel.split("/")
    if parts[0] == "skills" and len(parts) >= 3 and parts[1] in slugs:
        return parts[1]
    if parts[0] == "references" and len(parts) >= 3 and parts[1] != "azure-services" and parts[1] in slugs:
        return parts[1]
    return None


def collect_citations(ctx: "Context") -> tuple[list[Citation], int]:
    """Every well-formed marker in every file the render build reads, in file and line order, and the number of files read."""
    slugs = {s.slug for s in ctx.skills}
    out: list[Citation] = []
    scanned = 0
    for path, _ in source_files(ctx.root):
        text = ctx.read(path)
        rel = ctx.rel(path)
        scanned += 1
        body, body_line = split_body(text)
        for m in MARKER_FORMAT.finditer(body):
            out.append(Citation(m.group(1), rel, body_line - 1 + line_of(body, m.start()), owner_of(rel, slugs)))
    return out, scanned
