"""The scenario commands (`tools/library/scenarios.py` holds the logic and the file formats):

    python -m tools.library.cli scenario-prep SCENARIO.md [--dry] [--root PATH]
    python -m tools.library.cli scenario-collect SCENARIO.md RUN_ID ANSWER.md [--repeat REASON] [--root PATH]
    python -m tools.library.cli scenario-grade-sheet SCENARIO.md --pass N --seed S [--root PATH]

Exit codes as for every library command: 0 done (warnings only), 1 scenario-prep found a missing library file, 2 the command
could not run (a bad scenario, answer, run ID or store; the reason is one line on stderr)."""
from __future__ import annotations

import sys
from pathlib import Path

# tools/library/scenarios.py is imported inside the commands: it reads spec/vocabulary.yml at import, and a missing or
# malformed vocabulary must not stop the other commands from registering.


def register(sub) -> None:
    sp = sub.add_parser("scenario-prep", help="assemble the with and without prompts, the load list and the load-token estimate")
    sp.add_argument("scenario")
    sp.add_argument("--root")
    sp.add_argument("--dry", action="store_true", help="write the prompts even when a library file is missing (no answers may follow)")
    sp.set_defaults(fn=cmd_prep)
    sp = sub.add_parser("scenario-collect", help="store an answer under a run ID (with-1 to with-3, without-1 to without-3)")
    sp.add_argument("scenario")
    sp.add_argument("run_id")
    sp.add_argument("answer")
    sp.add_argument("--root")
    sp.add_argument("--repeat", metavar="REASON", help="record a repeat of a stored run, with the reason (at most two per run slot)")
    sp.set_defaults(fn=cmd_collect)
    sp = sub.add_parser("scenario-grade-sheet", help="write a blind, shuffled grade sheet and its key for one grading pass")
    sp.add_argument("scenario")
    sp.add_argument("--root")
    sp.add_argument("--pass", dest="pass_no", required=True, help="grading pass number, from 1")
    sp.add_argument("--seed", required=True, help="shuffle seed, a whole number; recorded in the sheet header")
    sp.set_defaults(fn=cmd_grade_sheet)


def _run(args, body) -> int:
    from ..cli import _root
    from ..loaders import LoadError
    from ..scenarios import ScenarioError
    root = _root(args.root)
    try:
        return body(root)
    except (ScenarioError, LoadError) as exc:
        print(f"{args.cmd}: {exc}", file=sys.stderr)
        return 2


def cmd_prep(args) -> int:
    def body(root: Path) -> int:
        from ..scenarios import prepare
        result = prepare(root, Path(args.scenario), dry=args.dry)
        for line in result.warnings:
            print(f"WARN  {line}")
        for line in result.errors:
            print(f"ERROR {line}")
        if result.errors:
            print(f"{result.scenario} not prepared: {len(result.errors)} library file(s) missing")
            return 1
        record = result.record
        state = "unchanged" if result.unchanged else "prepared"
        print(f"{state} {result.scenario}: {len(record['load_list'])} entries in the load list, about "
              f"{record['load_tokens_estimate']:,} load tokens at {record['tokens_per_word']} tokens per word; "
              f"prompts in {result.store}" + (" (dry)" if record["dry"] else ""))
        return 0
    return _run(args, body)


def cmd_collect(args) -> int:
    def body(root: Path) -> int:
        from ..scenarios import collect
        result = collect(root, Path(args.scenario), args.run_id, Path(args.answer), args.repeat)
        print(f"stored {result.run} of {result.scenario}, attempt {result.attempt}: {result.file}")
        if result.flags:
            print(f"WARN  {result.run} lacks: {', '.join(result.flags)}")
        print(f"repeats in {result.scenario}: {result.scenario_repeats}")
        print(f"repeats in all scenarios: {result.store_repeats}")
        return 0
    return _run(args, body)


def cmd_grade_sheet(args) -> int:
    def body(root: Path) -> int:
        from ..scenarios import grade_sheet, parse_whole_number
        pass_no = parse_whole_number(args.pass_no, "--pass", 1)
        seed = parse_whole_number(args.seed, "--seed", 0)
        result = grade_sheet(root, Path(args.scenario), pass_no, seed)
        if result.unchanged:
            print(f"{result.sheet} unchanged")
        else:
            print(f"wrote {result.sheet} and {result.key}: {result.answers} answers, pass {pass_no}, seed {seed}")
        return 0
    return _run(args, body)
