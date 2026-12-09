"""L10 Rendered files.

* A source sidecar carries no `rendered` key.
* Every file under `dist/` equals a fresh render of the current source, made with the recorded `rendered_at` (read from
  `dist/MANIFEST.yml`) as its clock, so the `re-check due` notes agree. The `rendered_at` line itself is ignored in the
  comparison. A file missing from `dist/`, or present in it but not produced by the render, is a difference too. The fresh
  render goes to a temporary folder; nothing in the tree is written.
* `from_commit` (the manifest's `built_from_commit` and each rendered sidecar's `rendered.from_commit`) is provenance: it must
  be an ancestor of HEAD (HEAD itself counts).
* Each rendered sidecar in `render-meta/` equals its source sidecar plus a `rendered` block of exactly `from_commit` and
  `rendered_at` (an ISO 8601 date-time with offset). Both values equal the manifest's `built_from_commit` and `rendered_at`,
  because one build writes them all.

A tree with neither `dist/` nor `render-meta/` has nothing rendered yet: only the first check applies. Findings give the file
and the first differing line, never file content."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

import yaml

from ..findings import Finding, ERROR
from ..loaders import load_yaml
from ..render import render_tree
from . import Context, Result

ID = "L10"
RELEASE_ONLY = False

_COMMIT = re.compile(r"^[0-9a-f]{7,64}$")
_IGNORED_MANIFEST_LINE = re.compile(rb"^(\s*)(rendered_at|built_from_commit):.*$")
_GIT_ENV_DROP = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")


def _tree(base: Path) -> dict[str, Path]:
    return {p.relative_to(base).as_posix(): p for p in sorted(base.rglob("*")) if p.is_file()} if base.is_dir() else {}


def _comparable(rel: str, data: bytes) -> list[bytes]:
    """Lines of a file. In the manifest the values of `rendered_at` (ignored by design) and `built_from_commit` (provenance,
    checked as an ancestor of HEAD) are blanked; the lines stay, so numbering is unchanged."""
    lines = data.split(b"\n")
    if rel == "MANIFEST.yml":
        lines = [_IGNORED_MANIFEST_LINE.sub(rb"\1\2: <ignored>", line) for line in lines]
    return lines


def _first_difference(a: list[bytes], b: list[bytes]) -> int:
    for number, (x, y) in enumerate(zip(a, b), start=1):
        if x != y:
            return number
    return min(len(a), len(b)) + 1


def _is_ancestor(root: Path, commit: str) -> tuple[bool, str]:
    """(is an ancestor of HEAD, reason when it is not or cannot be told)."""
    if not _COMMIT.match(commit):
        return False, "is not a commit hash"
    env = {k: v for k, v in os.environ.items() if k not in _GIT_ENV_DROP}
    try:
        out = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", commit, "HEAD"],
                             capture_output=True, text=True, env=env)
    except OSError:
        return False, "cannot be verified: git is not available"
    if out.returncode == 0:
        return True, ""
    if out.returncode == 1:
        return False, "is not an ancestor of HEAD"
    return False, "cannot be verified: the commit or HEAD is not in this repository (shallow clone, no commits or not a git repository)"


def _load_mapping(path: Path):
    try:
        data = load_yaml(path)
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _rendered_line(meta_text: str) -> int:
    for number, line in enumerate(meta_text.splitlines(), start=1):
        if line.startswith("rendered:"):
            return number
    return 0


def check(ctx: Context) -> Result:
    findings: list[Finding] = []
    checked = 0

    for sk in ctx.skills:
        if sk.meta is None:
            continue
        checked += 1
        if "rendered" in sk.meta:
            findings.append(Finding(ID, f"{sk.rel}/skill.meta.yml", _rendered_line(sk.meta_text), ERROR,
                                    "a source sidecar carries a rendered key; only the build writes it, into render-meta/"))

    dist, meta_dir = ctx.root / "dist", ctx.root / "render-meta"
    if not dist.is_dir() and not meta_dir.is_dir():
        return Result(findings, checked)

    commits: list[tuple[str, str]] = []      # (commit, file that records it)
    checked += _check_dist(ctx, findings, commits)
    blocks: dict[str, dict] = {}          # rendered sidecar file -> its rendered block, when the block is well formed
    checked += _check_sidecars(ctx, findings, commits, blocks)

    verdicts: dict[str, tuple[bool, str]] = {}
    for commit, file in commits:
        if commit not in verdicts:
            verdicts[commit] = _is_ancestor(ctx.root, commit)
        ok, reason = verdicts[commit]
        if not ok:
            findings.append(Finding(ID, file, 0, ERROR, f"from_commit {commit[:12]} {reason}"))
    _check_block_matches_manifest(ctx.root / "dist" / "MANIFEST.yml", blocks, verdicts, findings)
    return Result(findings, checked)


def _check_dist(ctx: Context, findings: list[Finding], commits: list[tuple[str, str]]) -> int:
    dist = ctx.root / "dist"
    if not dist.is_dir():
        findings.append(Finding(ID, "dist", 0, ERROR, "render-meta/ exists but dist/ is missing: render the library"))
        return 0
    manifest_path = dist / "MANIFEST.yml"
    manifest = _load_mapping(manifest_path) if manifest_path.is_file() else None
    existing = _tree(dist)
    if manifest is None or not isinstance(manifest.get("rendered_at"), str):
        findings.append(Finding(ID, "dist/MANIFEST.yml", 0, ERROR,
                                "the manifest is missing, unreadable or has no rendered_at: dist/ cannot be compared with a fresh render"))
        return len(existing)
    try:
        datetime.fromisoformat(manifest["rendered_at"])
    except ValueError:
        findings.append(Finding(ID, "dist/MANIFEST.yml", 0, ERROR, "rendered_at is not an ISO 8601 date-time"))
        return len(existing)
    built = manifest.get("built_from_commit")
    if isinstance(built, str) and built:
        commits.append((built, "dist/MANIFEST.yml"))
    else:
        findings.append(Finding(ID, "dist/MANIFEST.yml", 0, ERROR, "the manifest records no built_from_commit"))

    with tempfile.TemporaryDirectory(prefix="library-l10-", ignore_cleanup_errors=True) as tmp:
        problems = render_tree(ctx.root, Path(tmp), commit=str(built or "0" * 40), now=manifest["rendered_at"],
                               ref=str(manifest.get("release_tag") or "untagged"), release=False)
        if any(p.severity == ERROR for p in problems):
            findings.append(Finding(ID, "dist", 0, ERROR,
                                    "the current source does not render, so dist/ cannot be compared (run the render command for the reasons)"))
            return len(existing)
        fresh = _tree(Path(tmp) / "dist")
        for rel in sorted(set(existing) | set(fresh)):
            file = f"dist/{rel}"
            if rel == "MANIFEST.yml" and not built:
                continue            # already reported as incomplete; its lines cannot line up with a fresh manifest
            if rel not in existing:
                findings.append(Finding(ID, file, 0, ERROR, "a render of the current source produces this file but dist/ lacks it: render again"))
            elif rel not in fresh:
                findings.append(Finding(ID, file, 0, ERROR, "a render of the current source does not produce this file"))
            else:
                a = _comparable(rel, existing[rel].read_bytes())
                b = _comparable(rel, fresh[rel].read_bytes())
                if a != b:
                    findings.append(Finding(ID, file, _first_difference(a, b), ERROR,
                                            "differs from a fresh render of the current source (first difference at this line): render again, never edit dist/"))
    return len(existing)


def _check_block_matches_manifest(manifest_path: Path, blocks: dict[str, dict], verdicts: dict[str, tuple[bool, str]],
                                  findings: list[Finding]) -> None:
    """One build writes the manifest and every rendered sidecar, so their `from_commit` and `rendered_at` agree. This is checked
    only when each side passed its own checks above, so a single tampered value gives a single finding."""
    manifest = _load_mapping(manifest_path) if manifest_path.is_file() else None
    if manifest is None:
        return
    built, at = manifest.get("built_from_commit"), manifest.get("rendered_at")
    for file, block in sorted(blocks.items()):
        differ = []
        if (isinstance(built, str) and block["from_commit"] != built
                and verdicts.get(built, (False, ""))[0] and verdicts.get(block["from_commit"], (False, ""))[0]):
            differ.append("from_commit")
        if isinstance(at, str) and _is_offset_datetime(at) and _is_offset_datetime(block["rendered_at"]) and block["rendered_at"] != at:
            differ.append("rendered_at")
        if differ:
            findings.append(Finding(ID, file, 0, ERROR,
                                    f"the rendered block differs from dist/MANIFEST.yml ({', '.join(differ)}): one build writes both, so render again"))


def _is_offset_datetime(text: str) -> bool:
    try:
        return datetime.fromisoformat(text).tzinfo is not None
    except ValueError:
        return False


def _check_sidecars(ctx: Context, findings: list[Finding], commits: list[tuple[str, str]], blocks: dict[str, dict]) -> int:
    meta_dir = ctx.root / "render-meta" / "skills"
    present = {p.parent.name: p for p in sorted(meta_dir.glob("*/skill.meta.yml"))} if meta_dir.is_dir() else {}
    checked = 0
    wanted = {sk.slug: sk for sk in ctx.skills if sk.meta is not None}
    for slug, sk in wanted.items():
        file = f"render-meta/skills/{slug}/skill.meta.yml"
        path = present.get(slug)
        if path is None:
            findings.append(Finding(ID, file, 0, ERROR, "the rendered sidecar is missing: render again"))
            continue
        checked += 1
        data = _load_mapping(path)
        if data is None:
            findings.append(Finding(ID, file, 0, ERROR, "the rendered sidecar is not a readable mapping"))
            continue
        block = data.pop("rendered", None)
        if not isinstance(block, dict) or set(block) != {"from_commit", "rendered_at"} or not all(isinstance(v, str) and v for v in block.values()):
            findings.append(Finding(ID, file, 0, ERROR, "the rendered block must hold exactly from_commit and rendered_at"))
        else:
            commits.append((block["from_commit"], file))
            blocks[file] = block
            try:
                if datetime.fromisoformat(block["rendered_at"]).tzinfo is None:
                    raise ValueError
            except ValueError:
                findings.append(Finding(ID, file, 0, ERROR, "rendered_at must be an ISO 8601 date-time with an offset"))
        if data != sk.meta:
            keys = sorted(str(k) for k in set(data) | set(sk.meta) if data.get(k) != sk.meta.get(k))
            findings.append(Finding(ID, file, 0, ERROR,
                                    f"the rendered sidecar differs from the source sidecar apart from rendered (fields: {', '.join(keys) or 'content'})"))
    for slug in sorted(set(present) - set(wanted)):
        findings.append(Finding(ID, f"render-meta/skills/{slug}/skill.meta.yml", 0, ERROR, "no source sidecar for this rendered sidecar"))
    return checked
