"""L05 Marker format: a marker is exactly {{F:<id>}} with an ID matching the vocabulary pattern, no spaces, no unclosed braces."""
from __future__ import annotations

import re

from . import Result
from ..findings import Finding, ERROR
from ..loaders import line_of
from ..render import MARKER_FORMAT, source_files

ID = "L05"
RELEASE_ONLY = False
CANDIDATE = re.compile(r"\{\{\s*[Ff]\s*:")


def check(ctx) -> Result:
    res = Result()
    for path, _ in source_files(ctx.root):     # every file the render reads
        text = ctx.read(path)
        res.checked += 1
        for m in CANDIDATE.finditer(text):
            if not MARKER_FORMAT.match(text, m.start()):
                res.findings.append(Finding(ID, ctx.rel(path), line_of(text, m.start()), ERROR,
                                            "malformed fact marker: use exactly {{F:F-<AREA>-<number>}} with no spaces and a closing }}"))
    return res
