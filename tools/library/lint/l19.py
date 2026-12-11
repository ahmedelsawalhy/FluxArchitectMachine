"""L19 Path length (KB bridge K9; owner decisions OD16 and OD22 item 8; `docs/m2/entry-decisions.md` section 2, K9). Every path the
render build writes, laid out as the build lays it out (`dist/`, the plugin root, and `render-meta/`), is at most PATH_LIMIT
characters from the repository root, and every skill slug at most SLUG_LIMIT characters. A path over the Windows limit of 260 is
silently not tracked by version control when long paths are off (the K9 spike), and no machine setting is changed; short library
paths keep the clone, the worktrees and the installed plugin under it. Both limits are the proposals the owner agreed in principle
(OD16): no source fixes them. Decision file names (`D-XX-NN.md`) are at most 11 characters by their pattern, so only slugs are
measured. Warns daily, fails at release."""
from __future__ import annotations

from pathlib import Path

from . import Result
from ..findings import Finding
from ..render import PLUGIN_TEMPLATE, source_files

ID = "L19"
RELEASE_ONLY = False
PATH_LIMIT = 120        # characters from the repository root (K9 proposal; the spike measured 134 absolute against 260)
SLUG_LIMIT = 42         # characters in a skill slug (K9 proposal; the longest catalogue slug is 42)


def rendered_paths(root: Path) -> list[tuple[str, str]]:
    """(source path, rendered path), both from the repository root, for every file the render build writes from a source file:
    each rendered markdown file under dist/, each rendered sidecar under render-meta/, and the plugin manifest. The fixed-name
    dist/MANIFEST.yml is not derived from a source path and is left out."""
    out = [(src.relative_to(root).as_posix(), f"dist/{rel.as_posix()}") for src, rel in source_files(root)]
    skills = root / "skills"
    if skills.is_dir():
        for sdir in sorted(p for p in skills.iterdir() if p.is_dir()):
            if (sdir / "skill.meta.yml").is_file():
                out.append((f"skills/{sdir.name}/skill.meta.yml", f"render-meta/skills/{sdir.name}/skill.meta.yml"))
    if (root / PLUGIN_TEMPLATE).is_file():
        out.append((PLUGIN_TEMPLATE.as_posix(), "dist/.claude-plugin/plugin.json"))
    return out


def check(ctx) -> Result:
    res = Result()
    severity = ctx.severity_warn_error_at_release()
    for sk in ctx.skills:
        if len(sk.slug) > SLUG_LIMIT:
            res.findings.append(Finding(ID, sk.rel, 0, severity, f"skill slug is {len(sk.slug)} characters, over the "
                                        f"{SLUG_LIMIT}-character limit (K9): shorten the slug"))
    for source, rendered in rendered_paths(ctx.root):
        res.checked += 1
        if len(rendered) > PATH_LIMIT:
            res.findings.append(Finding(ID, source, 0, severity, f"rendered path {rendered} is {len(rendered)} characters, over the "
                                        f"{PATH_LIMIT}-character limit from the repository root (K9): shorten a folder or file name"))
    return res
