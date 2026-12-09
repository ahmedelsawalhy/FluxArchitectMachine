"""L14 Public hygiene: no tracked or staged file, or file name, holds a term from the untracked local term list or an
absolute local path. The rule runs `scripts/scrub-check.sh` (the one source of patterns) with SCRUB_ROOT set to the library
root and maps its output lines `term: <file>:<line>`, `local-path: <file>:<line>` and `file-name: <file>:0` to findings.

A finding carries the file and the line, never the matching text. A file-name finding necessarily names the file, as the
script's own output does. Exit 2 of the script (no term list, git failure) is reported as an error: the rule never passes
unchecked. Without bash the rule reports an error rather than skipping."""
from __future__ import annotations

import os
import re
import shutil
from pathlib import Path
import subprocess

from . import Result
from ..findings import CouldNotRun, Finding, ERROR

ID = "L14"
RELEASE_ONLY = False

SCRIPT_REL = "scripts/scrub-check.sh"
TIMEOUT_SECONDS = 600
OUTPUT_LINE = re.compile(r"^(term|term-wrapped|local-path|file-name): (.+):([0-9]+)$")
EVIDENCE_LINE = re.compile(r"^local-evidence-tracked: ")
MESSAGES = {
    "term": "contains a term from the local term list (the term is not shown)",
    "local-path": "contains an absolute local path (the path is not shown)",
    "term-wrapped": "contains a term from the local term list, wrapped over two lines (the term is not shown)",
    "file-name": "file name contains a term from the local term list or an absolute local path",
}



def find_bash() -> str | None:
    """Git's own bash first (next to the git installation), then the first bash on PATH. On Windows the first bash on PATH can be
    the WSL launcher, which cannot run the script against a Windows path."""
    git = shutil.which("git")
    if git:
        root = Path(git).resolve().parent.parent
        for candidate in (root / "bin" / "bash.exe", root / "usr" / "bin" / "bash.exe", root / "bin" / "bash"):
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash")

def _tracked_files(root) -> int:
    out = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return len(out.stdout.splitlines()) if out.returncode == 0 else 0


def check(ctx) -> Result:
    res = Result()

    def cannot(reason: str):
        raise CouldNotRun(f"the public hygiene check could not run: {reason}")

    bash = find_bash()
    if not bash:
        return cannot("bash is not available (it runs scripts/scrub-check.sh)")
    if not (ctx.root / SCRIPT_REL).is_file():
        return cannot(f"{SCRIPT_REL} not found")
    env = {**os.environ, "SCRUB_ROOT": ctx.root.as_posix()}
    try:
        proc = subprocess.run([bash, SCRIPT_REL], cwd=ctx.root, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return cannot(f"the script did not finish within {TIMEOUT_SECONDS} seconds")
    except OSError as exc:
        return cannot(exc.strerror or "the script could not be started")

    if proc.returncode not in (0, 1):
        # Only the script's own fixed messages are repeated: other stderr text could echo what it was matching.
        said = next((l for l in proc.stderr.splitlines() if l.startswith("scrub-check: ")), "")
        return cannot(f"exit code {proc.returncode}" + (f" ({said[len('scrub-check: '):]})" if said else ""))

    res.checked = _tracked_files(ctx.root)
    if proc.returncode == 1:
        for line in proc.stdout.splitlines():
            if EVIDENCE_LINE.match(line.strip()):
                res.findings.append(Finding(ID, "docs/evidence-local", 0, ERROR, "the local-only evidence folder has tracked or staged files"))
                continue
            m = OUTPUT_LINE.match(line.strip())
            if m:
                res.findings.append(Finding(ID, m.group(2), int(m.group(3)), ERROR, MESSAGES[m.group(1)]))
        if not res.findings:
            res.findings.append(Finding(ID, SCRIPT_REL, 0, ERROR, "the script reported findings in a form this rule could not be read"))
    return res
