"""Command line: render, lint, check, specs, baseline, and the research commands fetch, verify-excerpts, support-sheet, merge-facts.

    python -m tools.library.cli render [--tag vX.Y.Z] [--release] [--allow-dirty] [--root PATH] [--now ISO]
    python -m tools.library.cli lint   [--release] [--today YYYY-MM-DD] [--root PATH] [--rule L01 ...] [paths ...]
    python -m tools.library.cli check  [same options]   render, then lint
    python -m tools.library.cli baseline [--check] [--root PATH]   write (or check) docs/residency-baseline.md from the register
    python -m tools.library.cli specs  [--complete] [--root PATH] [paths ...]   check spec/skills/*.md against the level-2 template

    python -m tools.library.cli fetch URL [--refresh] [--text | --find REGEX [--context N] | --links]   raw page text, cached per day (docs/evidence-local/cache)
    python -m tools.library.cli verify-excerpts BATCH.yml                    prove each excerpt is on its page; writes `check` into the batch
    python -m tools.library.cli support-sheet (BATCH.yml | --facts ID ...) [--context N]   one line per record for the support checker: subject,
                                                                             claim, value, rendered text, excerpt, residency facets, review key and
                                                                             N characters of page text around the excerpt (default 200; 0 for none)
    python -m tools.library.cli merge-facts BATCH.yml [--support FILE.yml]   assign IDs and append to the register (all or nothing)
    python -m tools.library.cli confirm-facts SUPPORT.yml                    re-check unverified or verified register facts from a later support
                                                                             check (fact ID: {verdict, reviewer, reviewed}): verify, reject or demote
    python -m tools.library.cli historical-rejections                        list unverified facts whose note records a does-not-support verdict
    (a support entry's `reviewed` is the review key on its sheet line; an entry without one never verifies a fact)
    (research commands also take --root, --today YYYY-MM-DD and --cache DIR)

    Scenario and trigger commands live in tools/library/commands (one module each; the CLI registers every module there that defines register(sub)):
    python -m tools.library.cli scenario-prep | scenario-collect | scenario-grade-sheet   assemble, store and blind scenario runs (tools/library/scenarios.py)
    python -m tools.library.cli scenario-score | trigger-sheet | trigger-score            score graded runs, build and score the trigger test (tools/library/scoring.py)

`paths` (lint and check) limits the report to findings in those files or folders, given relative to the root; the rules still
read the whole library, because most of them compare files with each other.

Exit codes: 0 clean or warnings only, 1 at least one error, 2 the check could not run (bad usage, an unreadable or malformed
source file, a rule that crashed). The reason is one line on stderr, never a traceback. `--release` needs `--tag` and cannot be
combined with `--allow-dirty`. `lint --release` also fails when the library has no skill."""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime
from pathlib import Path

from . import commands
from .findings import describe_error, exit_code
from .loaders import git

# The lint and render modules are imported inside the commands: importing them reads spec/vocabulary.yml, and a vocabulary that
# is missing or malformed must end as one line and exit code 2 (main's handler), not as a traceback at import.

RELEASE_TAG = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")
SOURCE_FOLDERS = ("common", "skills", "references", "facts", "plugin")


class UsageError(Exception):
    """A bad option value: reported as one line, exit code 2."""


def _root(arg: str | None) -> Path:
    root = Path(arg).resolve() if arg else Path(__file__).resolve().parents[2]
    if not root.is_dir():
        raise UsageError(f"--root {root.name!r} is not a folder")
    return root


def _print_findings(findings) -> None:
    for f in findings:
        print(f.text())


def _parse_now(text: str | None) -> str:
    """The render clock: an ISO 8601 date-time with an offset, or the current local time."""
    if text is None:
        return datetime.now().astimezone().isoformat(timespec="seconds")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        parsed = None
    if parsed is None or parsed.tzinfo is None:
        raise UsageError("--now must be an ISO 8601 date-time with an offset, for example 2026-12-09T10:00:00+04:00")
    return text


def _parse_today(text: str | None) -> date | None:
    if text is None:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise UsageError("--today must be YYYY-MM-DD") from None


def _check_tag(args) -> None:
    if args.tag is not None and not RELEASE_TAG.match(args.tag):
        raise UsageError("--tag must look like v1.2.3")
    if args.release and args.tag is None:
        raise UsageError("--release needs --tag vX.Y.Z (a release records its tag)")
    if args.release and args.allow_dirty:
        raise UsageError("--release cannot be combined with --allow-dirty (the manifest names a commit, which must hold the rendered sources)")


def _check_rules(rules: list[str] | None) -> set[str] | None:
    if not rules:
        return None
    from .lint import rule_modules
    known = {m.ID for m in rule_modules()}
    unknown = sorted(set(rules) - known)
    if unknown:
        raise UsageError(f"unknown rule {', '.join(unknown)} (rules: {', '.join(sorted(known))})")
    return set(rules)


def _scope(root: Path, paths: list[str] | None) -> list[str]:
    """Root-relative forward-slash prefixes for the `paths` arguments."""
    out = []
    for raw in paths or []:
        p = Path(raw)
        if p.is_absolute():
            try:
                p = p.resolve().relative_to(root)
            except ValueError:
                raise UsageError(f"{raw!r} is outside the root") from None
        rel = p.as_posix().strip("/")
        if rel in ("", "."):
            continue                # the whole library
        if not (root / rel).exists():
            raise UsageError(f"{raw!r} does not exist under the root")
        out.append(rel)
    return out


def _in_scope(file: str, prefixes: list[str]) -> bool:
    return not prefixes or any(file == p or file.startswith(p + "/") for p in prefixes)


def cmd_render(args) -> int:
    root = _root(args.root)
    now = _parse_now(args.now)
    _check_tag(args)
    try:
        commit = git(root, "rev-parse", "HEAD").strip()
        if not args.allow_dirty and git(root, "status", "--porcelain", "--", *SOURCE_FOLDERS).strip():
            print("render: source files have uncommitted changes (commit them, or pass --allow-dirty)", file=sys.stderr)
            return 2
    except RuntimeError as exc:
        print(f"render: {exc}", file=sys.stderr)
        return 2
    from .render import render_tree
    findings = render_tree(root, root, commit=commit, now=now, ref=args.tag or "untagged", release=args.release)
    _print_findings(findings)
    return 1 if findings else 0


def cmd_lint(args) -> int:
    root = _root(args.root)
    today = _parse_today(args.today)
    only = _check_rules(args.rule)
    prefixes = _scope(root, args.paths)
    from .lint import run as run_lint
    report = run_lint(root, release=args.release, today=today, only=only)
    findings = [f for f in report.findings if _in_scope(f.file, prefixes)]
    _print_findings(findings)
    print(report.summary())
    for line in report.errors:
        print(f"lint: {line}", file=sys.stderr)
    return 2 if report.errors else exit_code(findings)


def cmd_check(args) -> int:
    root = _root(args.root)         # every option is validated before anything is written
    _parse_now(args.now)
    _parse_today(args.today)
    _check_tag(args)
    _check_rules(args.rule)
    _scope(root, args.paths)
    rc = cmd_render(args)
    if rc == 2:
        return 2
    rc_lint = cmd_lint(args)
    return max(rc, rc_lint)


def _research_args(args) -> tuple[Path, str, Path]:
    root = _root(args.root)
    today = _parse_today(args.today) or date.today()
    cache = Path(args.cache).resolve() if args.cache else root / "docs" / "evidence-local" / "cache"
    return root, today.isoformat(), cache


def _read_batch(path: str) -> list[dict]:
    from .loaders import load_yaml_text, read_text
    batch = Path(path)
    if not batch.is_file():
        raise UsageError(f"batch file {batch.name!r} does not exist")
    data = load_yaml_text(read_text(batch))
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise UsageError(f"{batch.name} must be a YAML list of fact records")
    return data


def _write_yaml(path: str, data) -> None:
    import yaml
    Path(path).write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False), encoding="utf-8", newline="\n")


def cmd_fetch(args) -> int:
    from .research import fetch_page
    _, today, cache = _research_args(args)
    page = fetch_page(args.url, cache, today, opener=args.opener, refresh=args.refresh)
    print(f"status {page.status}, {len(page.text)} characters, fetched {page.fetched}")
    if page.warning:
        print(f"warning: {page.warning}")
    if args.find:
        try:
            pattern = re.compile(args.find, re.I)
        except re.error as exc:
            raise UsageError(f"--find is not a valid pattern ({exc})") from None
        hits = list(pattern.finditer(page.text))
        for m in hits[:args.max_matches]:
            lo, hi = max(0, m.start() - args.context), min(len(page.text), m.end() + args.context)
            print(f"[{m.start()}] ...{page.text[lo:hi]}...")
        print(f"{len(hits)} matches" + (f", first {args.max_matches} shown" if len(hits) > args.max_matches else "") if hits else "no match")
    if args.text:
        print(page.text)
    if args.links:
        print("\n".join(page.links))
    return 0


def cmd_verify_excerpts(args) -> int:
    from .research import verify_records
    _, today, cache = _research_args(args)
    records = _read_batch(args.batch)
    checked = verify_records(records, cache, today, opener=args.opener)
    _write_yaml(args.batch, checked)
    failed = [r for r in checked if not r["check"]["excerpt_found"]]
    for rec in failed:
        print(f"not found: {rec.get('local_id', '?')}: {rec['check']['reason']}")
    print(f"{len(failed)} of {len(checked)} excerpts not found")
    return 1 if failed else 0


def cmd_support_sheet(args) -> int:
    from .research import register_support_sheet, support_sheet
    root, today, cache = _research_args(args)
    if (args.batch is None) == (args.facts is None):
        raise UsageError("give a batch file or --facts with register fact IDs, not both")
    context = max(args.context, 0)
    if args.facts is not None:
        sys.stdout.write(register_support_sheet(root, args.facts, context=context, cache_dir=cache, today=today, opener=args.opener))
    else:
        sys.stdout.write(support_sheet(_read_batch(args.batch), context=context, cache_dir=cache, today=today, opener=args.opener))
    return 0


def cmd_confirm_facts(args) -> int:
    from .loaders import load_yaml_text, read_text
    from .research import confirm_facts
    root, today, cache = _research_args(args)
    path = Path(args.support_file)
    if not path.is_file():
        raise UsageError(f"support file {path.name!r} does not exist")
    support = load_yaml_text(read_text(path))
    if not isinstance(support, dict):
        raise UsageError("the support file must be a YAML mapping of fact ID to {verdict: supports, does-not-support or unclear; reviewer: who made the check; reviewed: the review key}")
    result = confirm_facts(root, {str(k): v for k, v in support.items()}, cache, today, args.opener)
    for fact_id in result.confirmed:
        print(f"{fact_id} verified")
    for fact_id in result.rejected:
        print(f"{fact_id} rejected")
    for fact_id in result.demoted:
        print(f"{fact_id} unverified (the re-check was unclear)")
    for fact_id, why in result.skipped.items():
        print(f"{fact_id} left as it was: {why}")
    print(f"confirmed {len(result.confirmed)} of {len(support)} facts")
    return 0


def cmd_historical_rejections(args) -> int:
    from .research import historical_rejections
    root = _root(args.root)
    found = historical_rejections(root)
    for fact_id, rel in found:
        print(f"{fact_id} {rel}")
    n = len(found)
    print(f"{n} unverified record{'s carry' if n != 1 else ' carries'} a does-not-support verdict from before the rejected status: "
          "set each to rejected with an audit note (this command changes nothing)")
    return 0


def cmd_specs(args) -> int:
    from .specs import check_specs
    root = _root(args.root)
    prefixes = _scope(root, args.paths)
    findings, checked = check_specs(root, complete=args.complete)
    findings = [f for f in findings if _in_scope(f.file, prefixes)]
    _print_findings(findings)
    print(f"checked {checked} specs")
    return exit_code(findings)


def cmd_baseline(args) -> int:
    from . import baseline
    root = _root(args.root)
    if args.check:
        if baseline.is_current(root):
            print(f"{baseline.OUTPUT_FILE} is up to date")
            return 0
        print(f"{baseline.OUTPUT_FILE} differs from the register: run `baseline` to regenerate it", file=sys.stderr)
        return 1
    baseline.write(root)
    print(f"wrote {baseline.OUTPUT_FILE}")
    return 0


def cmd_merge_facts(args) -> int:
    from .loaders import load_yaml_text, read_text
    from .research import merge_records
    root, today, cache = _research_args(args)
    records = _read_batch(args.batch)
    support = {}
    if args.support:
        support = load_yaml_text(read_text(Path(args.support)))
        if not isinstance(support, dict):
            raise UsageError("--support must be a YAML mapping of local ID to {verdict: supports, does-not-support or unclear; reviewer: who made the check; reviewed: the review key}")
    result = merge_records(root, records, {str(k): v for k, v in support.items()}, today,
                           recheck=True, cache_dir=cache, opener=args.opener)
    for local, fact_id in result.ids.items():
        print(f"{local} -> {fact_id}")
    for local in result.unkeyed:
        print(f"{local}: legacy support entry without a review key: merged as unverified (print the support sheet again and have it re-checked)")
    print(f"merged {len(result.ids)} facts into {', '.join(result.files)}: {result.verified} verified, {result.unverified} unverified, "
          f"{result.rejected} rejected")
    return 0


def main(argv: list[str] | None = None, opener=None) -> int:
    p = argparse.ArgumentParser(prog="library")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("render", cmd_render), ("lint", cmd_lint), ("check", cmd_check)):
        sp = sub.add_parser(name)
        sp.add_argument("--root")
        sp.add_argument("--release", action="store_true")
        if name in ("render", "check"):
            sp.add_argument("--tag")
            sp.add_argument("--allow-dirty", action="store_true")
            sp.add_argument("--now")
        if name in ("lint", "check"):
            sp.add_argument("--today")
            sp.add_argument("--rule", action="append")
            sp.add_argument("paths", nargs="*")
        sp.set_defaults(fn=fn)
    sp = sub.add_parser("baseline")
    sp.add_argument("--root")
    sp.add_argument("--check", action="store_true", help="fail when docs/residency-baseline.md differs from the register")
    sp.set_defaults(fn=cmd_baseline)
    sp = sub.add_parser("historical-rejections")
    sp.add_argument("--root")
    sp.set_defaults(fn=cmd_historical_rejections)
    sp = sub.add_parser("specs")
    sp.add_argument("--root")
    sp.add_argument("--complete", action="store_true", help="also require a spec for every skill and context pack")
    sp.add_argument("paths", nargs="*")
    sp.set_defaults(fn=cmd_specs)
    for name, fn, extra in (("fetch", cmd_fetch, "url"), ("verify-excerpts", cmd_verify_excerpts, "batch"),
                            ("support-sheet", cmd_support_sheet, "batch"), ("merge-facts", cmd_merge_facts, "batch"),
                            ("confirm-facts", cmd_confirm_facts, "support_file")):
        sp = sub.add_parser(name)
        sp.add_argument(extra, nargs="?" if name == "support-sheet" else None)
        sp.add_argument("--root")
        sp.add_argument("--today")
        sp.add_argument("--cache")
        if name == "fetch":
            sp.add_argument("--refresh", action="store_true")
            sp.add_argument("--text", action="store_true", help="print the page text")
            sp.add_argument("--find", help="print each match of this pattern (case-insensitive) with its surroundings")
            sp.add_argument("--context", type=int, default=200)
            sp.add_argument("--max-matches", type=int, default=20)
            sp.add_argument("--links", action="store_true", help="print the page's https links")
        if name == "support-sheet":
            sp.add_argument("--facts", nargs="+", help="register fact IDs (a sheet for confirm-facts) instead of a batch file")
            sp.add_argument("--context", type=int, default=200, help="characters of page text either side of each excerpt (0: none)")
        if name == "merge-facts":
            sp.add_argument("--support")
        sp.set_defaults(fn=fn)
    try:
        commands.register_all(sub)
    except SystemError as exc:
        print(f"library: {exc}", file=sys.stderr)
        return 2
    args = p.parse_args(argv)
    args.opener = opener
    for stream in (sys.stdout, sys.stderr):          # page text is UTF-8; a console code page must not stop a command
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace" if stream is sys.stderr else "strict")
    try:
        return args.fn(args)
    except UsageError as exc:
        print(f"{args.cmd}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:    # unreadable or malformed sources, a file lock that outlasted the retries, a bug: never a traceback
        print(f"{args.cmd}: could not run: {describe_error(exc)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
