"""Scoring commands (`spec/test-method.md` sections 3 to 5 and 7; file formats and chosen behaviour in `tools/library/scoring.py`).

    python -m tools.library.cli scenario-score GRADES... [--load FILE] [--margin M] [--scenarios DIR] [--manifest FILE]
                                                        [--json] [--root PATH]
        run scores, scenario means, M, win rules 1 to 3, not-worth-keeping checks 1 to 4, grader calibration, and an
        incomplete verdict with its reasons when runs, the calibration sample or the scenario tiers fall short
    python -m tools.library.cli trigger-sheet [TRIGGERS...] --sheet OUT --labels OUT [--seed N] [--batch-size 10] [--root PATH]
        the shuffled sheet the tester sees, and the labels held apart (default input: tests/triggers/*.yml)
    python -m tools.library.cli trigger-score LABELS RESULTS [--json] [--root PATH]
        the section 5 pass rule per skill, with misses and false triggers

Relative paths are read against the root (default: the repository). Exit codes: 0 a report or sheet was produced, 2 bad input
(one line on stderr, never a traceback)."""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from ..loaders import LoadError

# tools.library.scoring is imported inside the commands: importing it reads spec/vocabulary.yml, and a vocabulary that is
# missing or malformed must end as one line and exit code 2 when that command runs, not stop every command at registration.

REPO = Path(__file__).resolve().parents[3]
DEFAULT_BATCH = 10                         # prompts per call in the batched trigger proxy (plan T5)


def _root(args) -> Path:
    from .. import scoring
    root = Path(args.root).resolve() if args.root else REPO
    if not root.is_dir():
        raise scoring.ScoringError(f"--root {root.name!r} is not a folder")
    return root


def _path(root: Path, raw: str) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else root / p


def _guard(name: str, fn):
    def run(args) -> int:
        try:
            from .. import scoring
        except LoadError as exc:
            print(f"{name}: could not run: {exc}", file=sys.stderr)
            return 2
        try:
            return fn(args)
        except (scoring.ScoringError, LoadError) as exc:
            print(f"{name}: {exc}", file=sys.stderr)
            return 2
    return run


def cmd_scenario_score(args) -> int:
    from .. import scoring
    root = _root(args)
    if args.margin is not None and not (math.isfinite(args.margin) and args.margin >= 0):
        raise scoring.ScoringError("--margin must be a number of points, 0 or more")
    if args.margin is not None and args.margin < scoring.START_MARGIN:
        raise scoring.ScoringError(f"--margin must be at least {scoring.START_MARGIN:g}: M = max(10, 2 SE), so a smaller M is "
                                   f"not one the method allows")
    grades = scoring.load_grades([_path(root, p) for p in args.grades])
    load_rows = scoring.load_load_file(_path(root, args.load)) if args.load else None
    folder_name = args.scenarios or scoring.SCENARIO_FOLDER
    folder = _path(root, folder_name)
    skills = {g.skill for g in grades}
    # the scenarios each skill's experiment holds: the manifest's list, else every SC-<skill>-<nn>.md in the folder
    expected = (scoring.load_manifest(_path(root, args.manifest), grades) if args.manifest
                else scoring.skill_scenario_files(folder, skills))
    ids = {g.scenario for g in grades} | {sid for ids_ in expected.values() for sid in ids_}
    # the default folder may be absent (a scratch root): every tier is then unchecked and the skills are incomplete; a folder
    # given with --scenarios must exist
    files = scoring.read_scenario_files(folder, ids) if (args.scenarios or folder.is_dir()) else dict.fromkeys(ids)
    scoring.check_scenario_skills(grades, files)
    tiers = {sid: (info.tier if info else None) for sid, info in files.items()}
    report = scoring.score(grades, load_rows, args.margin, tiers, folder_name, expected)
    sys.stdout.write(json.dumps(report, indent=2) + "\n" if args.json else scoring.render_text(report))
    return 0


def _write(path: Path, text: str) -> None:
    from .. import scoring
    if not path.parent.is_dir():
        raise scoring.ScoringError(f"folder for {path.name} does not exist")
    path.write_text(text, encoding="utf-8", newline="\n")


def _dump(data) -> str:
    import yaml
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False)


def cmd_trigger_sheet(args) -> int:
    from .. import scoring
    root = _root(args)
    sheet_path, labels_path = _path(root, args.sheet), _path(root, args.labels)
    if sheet_path.resolve() == labels_path.resolve():
        raise scoring.ScoringError("--labels must be a different file from --sheet (the labels are held apart)")
    if args.batch_size < 1:
        raise scoring.ScoringError("--batch-size must be 1 or more")
    if args.seed is not None and args.seed < 0:
        raise scoring.ScoringError("--seed must be a whole number, 0 or more")
    inputs = [_path(root, p) for p in args.triggers] if args.triggers else [root / "tests" / "triggers"]
    items, warnings = scoring.load_triggers(inputs)
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 2 ** 31)
    sources = sorted({p.name for p in scoring.yaml_files(inputs)})
    sheet, labels = scoring.build_sheet(items, seed, args.batch_size, sources)
    _write(sheet_path, scoring.SHEET_HEADER + _dump(sheet))
    _write(labels_path, _dump(labels))
    batches = sheet["prompts"][-1]["batch"]
    print(f"wrote {args.sheet} ({len(items)} prompts in {batches} batches of up to {args.batch_size}) and {args.labels}; "
          f"seed {seed}")
    for w in warnings:
        print(f"warning: {w}")
    return 0


def cmd_trigger_score(args) -> int:
    from .. import scoring
    root = _root(args)
    labels_path, results_path = _path(root, args.labels), _path(root, args.results)
    report = scoring.score_triggers(scoring.read_yaml(labels_path), scoring.read_yaml(results_path), labels_path.name,
                                    results_path.name)
    sys.stdout.write(json.dumps(report, indent=2) + "\n" if args.json else scoring.render_triggers(report))
    return 0


def register(sub) -> None:
    sp = sub.add_parser("scenario-score", help="score graded scenario runs: M, win rules, not-worth-keeping checks, calibration")
    sp.add_argument("grades", nargs="+", help="graded scores files or folders of them")
    sp.add_argument("--load", help="load measurements for check 4: a YAML list of {skill, task, load_tokens, budget}")
    sp.add_argument("--margin", type=float, help="apply this M (the M in force) instead of the computed one")
    sp.add_argument("--scenarios", help="folder of the scenario files whose tier the grades must follow "
                                        "(default: tests/scenarios under the root)")
    sp.add_argument("--manifest", help="experiment manifest: a YAML mapping of skill ID to the scenario IDs it holds "
                                       "(default: every SC-<skill>-<nn>.md in the scenario folder)")
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--root")
    sp.set_defaults(fn=_guard("scenario-score", cmd_scenario_score))

    sp = sub.add_parser("trigger-sheet", help="shuffle trigger prompts into a sheet, with the labels held apart")
    sp.add_argument("triggers", nargs="*", help="trigger files or folders (default: tests/triggers)")
    sp.add_argument("--sheet", required=True, help="the sheet the tester sees")
    sp.add_argument("--labels", required=True, help="the labels and seed, held apart from the tester")
    sp.add_argument("--seed", type=int, help="shuffle seed (default: drawn at random, printed and recorded)")
    sp.add_argument("--batch-size", type=int, default=DEFAULT_BATCH, help="prompts per call (default 10)")
    sp.add_argument("--root")
    sp.set_defaults(fn=_guard("trigger-sheet", cmd_trigger_sheet))

    sp = sub.add_parser("trigger-score", help="score trigger results against the labels (test method section 5)")
    sp.add_argument("labels", help="the labels file from trigger-sheet")
    sp.add_argument("results", help="the tester's results: a mapping of prompt ID to a skill ID, a context pack ID or none")
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--root")
    sp.set_defaults(fn=_guard("trigger-score", cmd_trigger_score))
