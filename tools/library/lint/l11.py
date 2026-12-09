"""L11 Links.

In every tracked markdown file (`git ls-files`, so staged files count; outside a git repository every `.md` file under the
root, apart from hidden folders), except `spec/skeleton/` and `facts/examples/`:

* a relative link (`[text](target)`, an image, or a `[label]: target` definition) resolves to a file or folder of the
  repository. A fragment (`#...`) and a query are dropped first; links with a scheme (`https:`, `mailto:`), pure fragments
  and targets holding a placeholder are not checked. A path with a different letter case from the real one fails, because
  it works on Windows and breaks on GitHub and Linux.
* in library content (`common/`, `skills/`, `references/` and their copies under `dist/`) a backticked `*.md` path, the way a
  body names a reference (`azure-services/service-bus.md`, `table.md`, `common/library-common.md`), resolves. A name is
  tried from the library root, from the references folder at the library root (the shared cards), from the file's own folder
  and from the skill's own folder and `references/` folder.

Code fences, inline code (for links only) and HTML comments are ignored. Anchors are not checked."""
from __future__ import annotations

import os
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

from ..findings import Finding, ERROR
from ..loaders import line_of
from . import Context, Result
from .util import blank_code_fences

ID = "L11"
RELEASE_ONLY = False

EXCLUDED_PREFIXES = ("spec/skeleton/", "facts/examples/")
LIBRARY_AREAS = ("common", "skills", "references")
_GIT_ENV_DROP = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1", re.S)
_INLINE_LINK = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\(\s*(<[^>\n]*>|[^)\s]*)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
_DEFINITION = re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*(<[^>\n]*>|\S+)", re.M)
_REFERENCE_PATH = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_.\-/]*\.md)`")
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")


def tracked_markdown(root: Path) -> list[str]:
    """Repository-relative paths of tracked (or staged) markdown files that exist, sorted."""
    env = {k: v for k, v in os.environ.items() if k not in _GIT_ENV_DROP}
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached"], capture_output=True, env=env)
    except OSError:
        out = None
    if out is not None and out.returncode == 0:
        names = [n.decode("utf-8", "surrogateescape") for n in out.stdout.split(b"\0") if n]
    else:
        names = []
        for base, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            names += [(Path(base) / f).relative_to(root).as_posix() for f in files]
    return sorted(n for n in set(names) if n.endswith(".md") and (root / n).is_file())


class _Tree:
    """Case-exact existence test for paths under the root, with directory listings cached."""

    def __init__(self, root: Path):
        self.root = root
        self._cache: dict[str, set[str]] = {}

    def _names(self, rel_dir: str) -> set[str]:
        if rel_dir not in self._cache:
            try:
                self._cache[rel_dir] = set(os.listdir(self.root / rel_dir if rel_dir else self.root))
            except OSError:
                self._cache[rel_dir] = set()
        return self._cache[rel_dir]

    def exists(self, rel: str) -> bool:
        if rel in ("", "."):
            return True
        current = ""
        for part in rel.split("/"):
            if part not in self._names(current):
                return False
            current = f"{current}/{part}" if current else part
        return True


def _mask(text: str, *, keep_inline_code: bool) -> str:
    """Blank (same length, same line numbers) HTML comments, fenced code and, unless kept, inline code."""
    text = _COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    text = blank_code_fences(text)
    if not keep_inline_code:
        text = _INLINE_CODE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    return text


def _link_target(raw: str) -> str | None:
    """The path part of a link target to check, or None when it is not a relative repository path."""
    target = raw[1:-1] if raw.startswith("<") and raw.endswith(">") else raw
    target = target.strip()
    if not target or target.startswith("#") or target.startswith("//") or _SCHEME.match(target):
        return None
    if any(c in target for c in "{}<>$"):
        return None
    path = re.split(r"[#?]", target, maxsplit=1)[0]
    return unquote(path) if path else None


def _resolve(file_rel: str, target: str) -> str | None:
    """Repository-relative form of a link target, or None when it climbs out of the repository."""
    joined = target[1:] if target.startswith("/") else posixpath.join(posixpath.dirname(file_rel), target)
    norm = posixpath.normpath(joined)
    if norm == ".." or norm.startswith("../"):
        return None
    return norm


def _library_base(file_rel: str) -> str | None:
    """'' for library content in the source tree, 'dist/' for its rendered copy, None for any other file."""
    for base in ("", "dist/"):
        if any(file_rel.startswith(f"{base}{area}/") for area in LIBRARY_AREAS):
            return base
    return None


def _reference_candidates(file_rel: str, base: str, token: str) -> list[str]:
    parts = file_rel[len(base):].split("/")
    candidates = [f"{base}{token}", f"{base}references/{token}", posixpath.normpath(posixpath.join(posixpath.dirname(file_rel), token))]
    if parts[0] == "skills" and len(parts) >= 3:
        skill_dir = f"{base}skills/{parts[1]}"
        candidates += [f"{skill_dir}/{token}", f"{skill_dir}/references/{token}"]
    if "/" not in token:
        candidates.append(f"{base}common/{token}")
    return candidates


def check(ctx: Context) -> Result:
    findings: list[Finding] = []
    tree = _Tree(ctx.root)
    files = [f for f in tracked_markdown(ctx.root) if not f.startswith(EXCLUDED_PREFIXES)]
    for rel in files:
        text = ctx.read(ctx.root / rel)

        masked = _mask(text, keep_inline_code=False)
        raw_targets = [(m.start(1), m.group(1)) for m in _INLINE_LINK.finditer(masked)]
        raw_targets += [(m.start(1), m.group(1)) for m in _DEFINITION.finditer(masked)]
        for offset, raw in sorted(raw_targets):
            target = _link_target(raw)
            if target is None:
                continue
            resolved = _resolve(rel, target)
            line = line_of(text, offset)
            shown = target if len(target) <= 80 else target[:77] + "..."
            if resolved is None:
                findings.append(Finding(ID, rel, line, ERROR, f"link target {shown} points outside the repository"))
            elif not tree.exists(resolved):
                findings.append(Finding(ID, rel, line, ERROR, f"link target {shown} does not exist (check the path and its letter case)"))

        base = _library_base(rel)
        if base is not None:
            kept = _mask(text, keep_inline_code=True)
            for m in _REFERENCE_PATH.finditer(kept):
                token = m.group(1)
                if not any(tree.exists(c) for c in _reference_candidates(rel, base, token)):
                    findings.append(Finding(ID, rel, line_of(text, m.start()), ERROR, f"referenced file {token} does not exist"))
    return Result(sorted(findings), len(files))
