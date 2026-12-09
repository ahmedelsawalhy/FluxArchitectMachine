"""The one word-count rule used by every size check (spec/skill-format.md section 6).

Frontmatter and HTML comments are excluded; everything else is split on whitespace, so table syntax and code fences
count. This reproduces the figures recorded in the specs (skeleton body 1,182; library-common 896)."""
from __future__ import annotations

import re

_FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
_COMMENT = re.compile(r"<!--.*?-->", re.S)


def strip_frontmatter(text: str) -> str:
    m = _FRONTMATTER.match(text)
    return text[m.end():] if m else text


def count_words(text: str) -> int:
    """Words in a document body: frontmatter and HTML comments removed, whitespace-separated tokens."""
    return len(_COMMENT.sub("", strip_frontmatter(text)).split())
