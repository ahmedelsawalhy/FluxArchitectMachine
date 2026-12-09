"""ID patterns read from `spec/vocabulary.yml`, the one source of names (`fact_ids.pattern`, `decision_id.pattern`).

The vocabulary gives anchored patterns with capturing groups. The tools embed them in longer expressions, so they are returned
without `^` and `$` and with every group non-capturing (group numbers in the callers do not shift). The vocabulary defines no
pattern for a skill ID, only the list of skills; `catalogue.SKILL_ID` stays a constant, and a test keeps it equal to that list."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from .loaders import LoadError

VOCABULARY = Path(__file__).resolve().parents[2] / "spec" / "vocabulary.yml"


def embeddable(pattern: str) -> str:
    """The pattern without its anchors, with capturing groups turned into non-capturing ones."""
    bare = pattern[1:] if pattern.startswith("^") else pattern
    bare = bare[:-1] if bare.endswith("$") else bare
    return re.sub(r"\((?!\?)", "(?:", bare)


def _read(section: str) -> str:
    try:
        data = yaml.safe_load(VOCABULARY.read_text(encoding="utf-8"))
        pattern = embeddable(data[section]["pattern"])
        re.compile(pattern)         # a pattern that does not compile is a vocabulary error, reported here with the file name
        return pattern
    except (OSError, UnicodeDecodeError, yaml.YAMLError, KeyError, TypeError, AttributeError, re.error) as exc:
        raise LoadError(f"spec/vocabulary.yml: cannot read {section}.pattern ({type(exc).__name__})") from exc


FACT_ID = _read("fact_ids")
DECISION_ID = _read("decision_id")
