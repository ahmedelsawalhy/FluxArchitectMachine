"""A lint finding and the exit-code rule shared by every command."""
from __future__ import annotations

from dataclasses import dataclass, asdict

ERROR, WARN = "error", "warn"


@dataclass(frozen=True, order=True)
class Finding:
    rule: str          # L01..L18, RENDER for build failures, RELEASE for a release-wide failure
    file: str          # repository-relative, forward slashes
    line: int          # 1-based; 0 when the finding is about the whole file
    severity: str      # error | warn
    message: str       # never quotes forbidden text (hygiene findings give file and line only)

    def text(self) -> str:
        where = f"{self.file}:{self.line}" if self.line else self.file
        return f"{self.severity.upper():5} {self.rule} {where} {self.message}"

    def as_dict(self) -> dict:
        return asdict(self)


def exit_code(findings: list[Finding]) -> int:
    """0 clean or warnings only, 1 at least one error."""
    return 1 if any(f.severity == ERROR for f in findings) else 0


class CouldNotRun(Exception):
    """A check that cannot do its job (an unreadable input, a missing tool). Reported in one line; the command exits 2."""


def describe_error(exc: BaseException) -> str:
    """One line for a failure: the message alone for a LoadError or CouldNotRun (they already say what is wrong), else type and first line."""
    from .loaders import LoadError
    from .research import FetchError, MergeError
    text = (str(exc).strip().splitlines() or [""])[0]
    if isinstance(exc, (LoadError, CouldNotRun, FetchError, MergeError)):
        return text
    return f"{type(exc).__name__}: {text}" if text else type(exc).__name__
