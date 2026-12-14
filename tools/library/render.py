"""Render build: replace {{F:id}} markers with fact values and write dist/, render-meta/ and the manifest.

Deterministic for a given (source tree, commit, now): LF only, sorted, no other clock reads. The linter's L10 relies on this
by re-rendering a commit's source with the recorded `rendered_at`."""
from __future__ import annotations

import json
import os
import re
import shutil
import time
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

import yaml

from .factcheck import register_findings
from .findings import CouldNotRun, Finding, ERROR
from .patterns import FACT_ID
from .loaders import Register, load_register, load_yaml, line_of, read_text, split_frontmatter

MARKER_FORMAT = re.compile(r"\{\{F:(" + FACT_ID + r")\}\}")   # fact ID pattern from spec/vocabulary.yml
ANY_OPENING = re.compile(r"\{\{F:")
TRUSTED_SOURCE_TYPES = ("microsoft", "official-issuer", "standard")


def is_expired(fact_data: dict, today: date) -> bool:
    recheck = str(fact_data.get("recheck_by", ""))
    try:
        return date.fromisoformat(recheck) < today
    except ValueError:
        return False


def marker_text(fact_data: dict, today: date) -> str:
    notes = [f"checked {fact_data.get('accessed', 'unknown')}"]
    status = fact_data.get("status")
    if status in ("unverified", "assumption", "rejected"):        # a rejected fact never reads like a verified one
        notes.append(status)
    if is_expired(fact_data, today):
        notes.append("re-check due")
    return f"{fact_data.get('value', '')} [{fact_data['id']}, {', '.join(notes)}]"


def replace_markers(text: str, register: Register, today: date, file: str, line_offset: int = 0) -> tuple[str, set[str], list[Finding]]:
    """Return rendered text, the fact IDs used, and RENDER errors for malformed or unresolved markers."""
    findings: list[Finding] = []
    used: set[str] = set()
    for m in ANY_OPENING.finditer(text):
        if not MARKER_FORMAT.match(text, m.start()):
            findings.append(Finding("RENDER", file, line_of(text, m.start()) + line_offset, ERROR, "malformed fact marker"))

    def sub(m: re.Match) -> str:
        fact = register.get(m.group(1))
        if fact is None:
            findings.append(Finding("RENDER", file, line_of(text, m.start()) + line_offset, ERROR, f"marker {m.group(1)} is not in the register"))
            return m.group(0)
        used.add(fact.id)
        return marker_text(fact.data, today)

    return MARKER_FORMAT.sub(sub, text), used, findings


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _host(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def trusted_hosts(register: Register) -> list[str]:
    hosts = set()
    for fact in register.facts.values():
        if fact.illustrative or fact.status != "verified":
            continue
        source = fact.data.get("source") or {}
        if source.get("type") in TRUSTED_SOURCE_TYPES and _host(str(source.get("url", ""))):
            hosts.add(_host(str(source["url"])))
    return sorted(hosts)


def source_files(root: Path) -> list[tuple[Path, Path]]:
    """(source file, path under dist/) for every markdown file the build renders."""
    pairs: list[tuple[Path, Path]] = []
    common = root / "common" / "library-common.md"
    if common.is_file():
        pairs.append((common, Path("common/library-common.md")))
    skills = root / "skills"
    if skills.is_dir():
        for sdir in sorted(p for p in skills.iterdir() if p.is_dir()):
            for md in sorted(sdir.rglob("*.md")):
                pairs.append((md, Path("skills") / sdir.name / md.relative_to(sdir)))
    refs = root / "references"
    if refs.is_dir():
        for md in sorted(refs.rglob("*.md")):
            pairs.append((md, Path("references") / md.relative_to(refs)))
    return pairs


RETRY_ATTEMPTS = 6
RETRY_WAIT = 0.5
STAGING = ".staging"
SWAPPED = ("dist", "render-meta")       # replaced together, in this order


def _retry(action) -> None:
    """Run a file operation, retrying on transient locks (an indexer or antivirus can hold a file briefly on Windows)."""
    for i in range(RETRY_ATTEMPTS):
        try:
            action()
            return
        except OSError:
            if i == RETRY_ATTEMPTS - 1:
                raise
            time.sleep(RETRY_WAIT)


def _rename(src: Path, dst: Path) -> None:
    _retry(lambda: os.replace(src, dst))


def _rmtree(path: Path) -> None:
    _retry(lambda: shutil.rmtree(path))


def _discard(path: Path) -> None:
    """Delete a folder if possible. A leftover is harmless: the next render recovers or removes it."""
    try:
        _rmtree(path)
    except OSError:
        pass


def _recover(out: Path) -> None:
    """Undo an interrupted swap. The previous render of a folder waits in `.staging/old/` while the new one goes in; if that
    folder is missing from `out`, the run died between the two renames and the previous render comes back."""
    old = out / STAGING / "old"
    if not old.is_dir():
        return
    for name in SWAPPED:
        if (old / name).exists() and not (out / name).exists():
            _rename(old / name, out / name)


def _swap_in(stage: Path, out: Path) -> None:
    """Replace `out/dist` and `out/render-meta` with the staged copies. The previous folders are renamed aside first and
    deleted last; any failure renames everything back, so the old render stays whole. Raises the OSError that stopped it."""
    old = stage / "old"
    old.mkdir(parents=True, exist_ok=True)
    aside: list[str] = []
    placed: list[str] = []
    try:
        for name in SWAPPED:
            if (out / name).exists():
                _rename(out / name, old / name)
                aside.append(name)
        for name in SWAPPED:
            if (stage / name).exists():
                _rename(stage / name, out / name)
                placed.append(name)
    except Exception:
        try:
            for name in placed:
                _rename(out / name, stage / name)
            for name in aside:
                _rename(old / name, out / name)
        except OSError:
            raise       # the rollback failed too: `.staging/old` still holds the previous render, and the next run restores it
        _discard(stage)
        raise
    _discard(stage)     # the previous render is deleted last


YAML_DUMP = dict(sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000)


def render_tree(src: Path, out: Path, *, commit: str, now: str, ref: str = "untagged", release: bool = False) -> list[Finding]:
    """Render `src` into `out/dist` and `out/render-meta`. `now` is an ISO 8601 date-time with offset.

    The build writes to `out/.staging` and replaces `dist/` and `render-meta/` only when it finished without an error. The
    replacement renames the old folders aside, renames the new ones in and deletes the old ones last, so a failed or
    interrupted build, or a file lock, never leaves a half-written or half-deleted `dist/`."""
    stage = out / STAGING
    _recover(out)
    if stage.exists():
        _rmtree(stage)
    try:
        findings = _render_into(src, stage, commit=commit, now=now, ref=ref, release=release)
    except BaseException:
        _discard(stage)
        raise
    if any(f.severity == ERROR for f in findings):
        _discard(stage)
        return findings
    _swap_in(stage, out)
    return findings


PLUGIN_TEMPLATE = Path("plugin") / "plugin.json"
SEMVER_TAG = re.compile(r"^v([0-9]+\.[0-9]+\.[0-9]+)$")


def _plugin_manifest(src: Path, out: Path, ref: str) -> dict | None:
    """Copy the plugin manifest template to dist/.claude-plugin/plugin.json (dist/ is the plugin root), setting `version` from a vX.Y.Z tag."""
    template = src / PLUGIN_TEMPLATE
    if not template.is_file():
        return None
    data = json.loads(template.read_text(encoding="utf-8"))
    m = SEMVER_TAG.match(ref)
    if m:
        data["version"] = m.group(1)
    dest = out / "dist" / ".claude-plugin" / "plugin.json"
    _write(dest, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return {"path": ".claude-plugin/plugin.json", "size": dest.stat().st_size}


LINK_MESSAGE = "reached through a symbolic link: the build renders only files that live in the source tree"


def _is_linked(path: Path, root: Path) -> bool:
    """True when the path, or a folder on the way to it, is a symbolic link or junction, so its content could come from outside the tree."""
    real_root = Path(os.path.realpath(root))
    return Path(os.path.realpath(path)) != real_root / path.relative_to(root)


def _sidecar_mapping(path: Path, root: Path) -> dict:
    """The sidecar as a mapping for the manifest; {} when absent, linked or unusable (the sidecar loop reports why)."""
    if not path.is_file() or _is_linked(path, root):
        return {}
    try:
        data = load_yaml(path)
    except (yaml.YAMLError, OSError, UnicodeDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _render_into(src: Path, out: Path, *, commit: str, now: str, ref: str, release: bool) -> list[Finding]:
    today = datetime.fromisoformat(now).date()
    register = load_register(src)
    problems, _ = register_findings(src, "L18")
    if problems:        # the manifest exports hosts from the register: never from records that fail validation
        raise CouldNotRun(f"the facts register fails validation ({len(problems)} problems, first: {problems[0].text()}); nothing was rendered, run lint")
    findings: list[Finding] = []

    used_all: set[str] = set()
    files: list[dict] = []
    skills: list[dict] = []
    for path, rel in source_files(src):
        name = path.relative_to(src).as_posix()
        if _is_linked(path, src):
            findings.append(Finding("RENDER", name, 0, ERROR, LINK_MESSAGE))
            continue
        text = read_text(path, name)
        try:
            fm, body, _ = split_frontmatter(text)
        except yaml.YAMLError as exc:
            findings.append(Finding("RENDER", name, 1, ERROR, f"frontmatter is not valid YAML ({str(exc).splitlines()[0]})"))
            continue
        head = text[: len(text) - len(body)]
        if "{{F:" in head:
            findings.append(Finding("RENDER", name, 1, ERROR, "marker in frontmatter: frontmatter is copied unchanged"))
        rendered_body, used, f = replace_markers(body, register, today, name, len(head.splitlines()))
        findings += f
        used_all |= used
        rendered = head + rendered_body
        dest = out / "dist" / rel
        _write(dest, rendered)
        files.append({"path": rel.as_posix(), "size": dest.stat().st_size})
        if rel.parts[0] == "skills" and rel.name == "SKILL.md" and len(rel.parts) == 3:
            meta = _sidecar_mapping(path.parent / "skill.meta.yml", src)
            skills.append({"id": meta.get("id", ""), "path": rel.as_posix(), "size": dest.stat().st_size,
                           "description": (fm or {}).get("description", "")})

    if (src / "skills").is_dir():
        for sdir in sorted(p for p in (src / "skills").iterdir() if p.is_dir()):
            meta_path = sdir / "skill.meta.yml"
            if not meta_path.is_file():
                continue
            name = meta_path.relative_to(src).as_posix()
            if _is_linked(meta_path, src):
                findings.append(Finding("RENDER", name, 0, ERROR, LINK_MESSAGE))
                continue
            raw = read_text(meta_path, name)
            try:
                meta = yaml.safe_load(raw)
            except yaml.YAMLError as exc:
                findings.append(Finding("RENDER", name, 0, ERROR, f"sidecar is not valid YAML ({str(exc).splitlines()[0]})"))
                continue
            if meta is not None and not isinstance(meta, dict):
                findings.append(Finding("RENDER", name, 0, ERROR, "sidecar is not a mapping"))
                continue
            if meta and "rendered" in meta:
                findings.append(Finding("RENDER", name, 0, ERROR, "source sidecar carries a rendered key"))
                continue
            block = f"\nrendered:\n  from_commit: {commit}\n  rendered_at: \"{now}\"\n"
            _write(out / "render-meta" / "skills" / sdir.name / "skill.meta.yml", raw.rstrip("\n") + "\n" + block)

    plugin_file = _plugin_manifest(src, out, ref)
    if plugin_file:
        files.append(plugin_file)

    cited = [register.get(i).data.get("recheck_by") for i in sorted(used_all) if register.get(i)]
    manifest = {
        "release_tag": ref,
        "built_from_commit": commit,
        "rendered_at": now,
        "skills": sorted(skills, key=lambda s: s["path"]),
        "files": sorted(files, key=lambda f: f["path"]),
        "hosts": trusted_hosts(register),
        "earliest_recheck_by": min((str(c) for c in cited if c), default=None),
    }
    if release and not manifest["hosts"]:
        findings.append(Finding("RENDER", "facts", 0, ERROR, "no verified trusted hosts in the register: a release needs a non-empty host list"))
    _write(out / "dist" / "MANIFEST.yml", yaml.safe_dump(manifest, **YAML_DUMP))
    return findings
