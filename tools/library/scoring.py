"""Scenario scores, the win rule, the not-worth-keeping checks, grader calibration and the trigger test (`spec/test-method.md`
sections 3, 4, 5 and 7). Commands: `scenario-score`, `trigger-sheet` and `trigger-score` (`tools/library/commands/scoring_cmd.py`).

Graded scores file (input of `scenario-score`): a YAML list of grade records, one per grade of one answer. A folder argument
reads every `*.yml` file in it. Fields, all required except `notes`:

    - run: R-P5-01-w1            # run ID: one answer; every grade of that answer uses the same ID
      scenario: SC-P5-01
      skill: P5                  # the skill under test
      condition: with            # with | without
      pass: 1                    # grading pass, a whole number from 1
      grader: sonnet             # sonnet | opus
      scores: {d1: 4, d2: 2, d3: n/a, d4: 1, d5: 2}   # rubric points (d1 0-4, d2 to d5 0-2); only d3 may be n/a
      disqualified: false        # a disqualifier needs d1 = 0
      notes: free text

Load file (`--load`, for check 4): a YAML list of `{skill, task, load_tokens, budget}`, for example
`{skill: P5, task: TT-04, load_tokens: 8450, budget: 8000}`; `task` is a typical task or an S3 step, as measured (section 6).

Trigger files (input of `trigger-sheet`): `tests/triggers/<skill id>.yml` as section 5 lays out (`positive:` and `negative:`
lists of a prompt string or `{prompt, near_miss_of: <skill id>}`). `trigger-sheet` writes two files. The sheet, which the
tester sees, is `{batch_size, prompts: [{id, batch, prompt}]}` in shuffled order, with no skill, label or seed in it. The labels
file, held apart, is `{seed, batch_size, sources, items: {<id>: {skill, label, prompt, near_miss_of?}}}`, where `label` is
`should-trigger` or `should-not-trigger`. The tester's results file (input of `trigger-score`) maps each sheet ID to the one
skill or context pack ID the tester would load, or `none`: `{TP-001: P5, TP-002: none}`.

Behaviour chosen where the method is silent (each is the smallest reading consistent with sections 3 to 7):

- Run score. Points gained / points available x 100; d3 n/a leaves 10 points. When one grader graded a run in several passes,
  the run score is the mean of those grades. Every grade of one scenario must agree on whether d3 is n/a.
- Scoring grader, per skill. A run is scored by its Sonnet grades; a run with no Sonnet grade (an Opus-tier scenario) by its
  Opus grades. When every Sonnet-graded run of the skill also has an Opus grade (the full Opus re-grade of section 3), the
  Opus grades score every run. A run is a disqualifier hit when any of its scoring grades records one.
- Grader variance is pooled across skills (plan T1): half the mean of (Sonnet run score - Opus run score) squared over every
  run, of any skill, that has both grades. With no such run it is not available, and SE uses run-to-run variance alone.
- Run-to-run variance, per skill: the within-condition sample variance pooled over every scenario and condition of the skill,
  weighted by degrees of freedom (n - 1 per scenario and condition). A single-run condition adds nothing and borrows the pooled
  value. With no degrees of freedom at all SE cannot be computed and rules 1 and 2 are undecided, unless `--margin` is given.
- SE. For one scenario, SE^2 = (run variance + grader variance) x (1/n_with + 1/n_without), the standard error of the
  difference between two run means whose single-run variance has both parts. The skill's SE is the root mean square of its
  scenario SEs (with three runs per condition everywhere it is the SE of the difference between two three-run means). One
  M = max(10, 2 SE) per skill is used in rules 1 and 2. Adding the run-to-run variance and the pooled grader variance may
  count grader noise twice, because the run-to-run variance already contains whatever the grader contributes, and so it gives
  a wider margin than the M0b trial (20.4 against 18.8 on that trial's figures). That is the owner's deliberate choice (owner
  decision OD24 item 3), recorded as a test-method change in `spec/test-method.md` section 4; it is not to be corrected
  without a new owner decision. `--margin` applies a given M (the M in force) and still reports the
  computed one.
- Win rule 1 compares the unweighted mean over scenarios of (with mean - without mean) with M. Rule 3 is applied per scenario
  for dimension 4 (the with mean of d4 is never below the without mean) and over the skill for disqualifier hits.
- Check 3 re-scores every run without d5 (points available drop by 2), recomputes the grader variance, SE and M the same way
  (or keeps a given M) and re-applies the win rule; it applies only when the skill wins with d5.
- Check 4 compares each `--load` row for the skill with its budget (above the budget fires). It is reported for the owner to
  decide and is never by itself a reason to trim or withhold (OD14). Without `--load` it is "not checked".
- Calibration, per skill, on the runs that have both grades. The sample needs 25% of the skill's Sonnet-graded runs, rounded
  up, with both conditions present; a shortfall is noted. Signed differences are Sonnet minus Opus. A grader's disqualifier
  decision for a run is "any of its grades records one". A failed calibration without the full Opus re-grade marks the skill
  provisional. The same figures pooled across skills are reported, and decide nothing.
- Trigger pass rule for a skill with other than 10 and 10 prompts: at least 90% of positives (rounded up) and at most 10% of
  negatives (rounded down) load the skill; a count other than 10, or fewer than 6 near misses, is warned by `trigger-sheet`.
  A negative that loads its `near_miss_of` owner, or none, is correct. A prompt of another skill that chose this skill is
  listed but does not count in its pass rule.
- Input order never changes a trigger sheet: files are read in skill ID order, positives before negatives, before the
  seeded shuffle. Without `--seed` a seed is drawn and printed, and recorded in the labels file.
- Exit codes: 0 when a report is produced, whatever it says; 2 for bad input, with a one-line reason."""
from __future__ import annotations

import math
import random
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .loaders import LoadError, load_yaml_text, read_text
from .patterns import SKILL_ID, VOCABULARY

EPS = 1e-9
START_MARGIN = 10.0
MAX_POINTS = {"d1": 4, "d2": 2, "d3": 2, "d4": 2, "d5": 2}
DIMENSIONS = tuple(MAX_POINTS)
CONDITIONS = ("with", "without")
GRADERS = ("sonnet", "opus")
GRADE_FIELDS = {"run", "scenario", "skill", "condition", "pass", "grader", "scores", "disqualified"}
OPTIONAL_FIELDS = {"notes"}
NOT_APPLICABLE = "n/a"
WITHOUT_HIGH = 90.0                        # check 2
CAL_MAD, CAL_GAP = 5.0, 3.0                # section 3 calibration limits (assumptions)
SAMPLE_SHARE = 0.25
TRIGGER_POSITIVES, TRIGGER_NEGATIVES, TRIGGER_NEAR = 10, 10, 6
SKILL_RE = re.compile(rf"^{SKILL_ID}$")


class ScoringError(ValueError):
    """Bad input: one line naming the file or record and what is wrong. The command prints it and exits 2."""


# ---------------------------------------------------------------- reading

def read_yaml(path: Path):
    if not path.is_file():
        raise ScoringError(f"{path.name}: file does not exist")
    text = read_text(path)
    try:
        return load_yaml_text(text)
    except yaml.YAMLError as exc:
        raise ScoringError(f"{path.name}: not valid YAML ({str(exc).splitlines()[0]})") from None


def yaml_files(paths: list[Path]) -> list[Path]:
    out = []
    for p in paths:
        if p.is_dir():
            out += sorted(p.glob("*.yml"))
        else:
            out.append(p)
    return out


@dataclass(frozen=True)
class Grade:
    run: str
    scenario: str
    skill: str
    condition: str
    pass_: int
    grader: str
    scores: dict
    disqualified: bool
    where: str


def _whole(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _text(rec: dict, key: str, where: str) -> str:
    value = rec.get(key)
    if not isinstance(value, (str, int)) or isinstance(value, bool) or not str(value).strip():
        raise ScoringError(f"{where}: `{key}` must be a non-empty text")
    return str(value).strip()


def _grade(rec, where: str) -> Grade:
    if not isinstance(rec, dict):
        raise ScoringError(f"{where}: a grade record must be a mapping")
    missing = sorted(GRADE_FIELDS - rec.keys())
    run_name = rec.get("run", "?")
    if missing:
        raise ScoringError(f"{where} (run {run_name}): missing {', '.join(f'`{m}`' for m in missing)}")
    unknown = sorted(rec.keys() - GRADE_FIELDS - OPTIONAL_FIELDS)
    if unknown:
        raise ScoringError(f"{where} (run {run_name}): unknown field {', '.join(f'`{u}`' for u in unknown)}")
    run = _text(rec, "run", where)
    where = f"{where} (run {run})"
    condition = str(rec["condition"]).strip().lower()
    if condition not in CONDITIONS:
        raise ScoringError(f"{where}: `condition` must be with or without")
    grader = str(rec["grader"]).strip().lower()
    if grader not in GRADERS:
        raise ScoringError(f"{where}: `grader` must be sonnet or opus")
    if not _whole(rec["pass"]) or rec["pass"] < 1:
        raise ScoringError(f"{where}: `pass` must be a whole number from 1")
    if not isinstance(rec["disqualified"], bool):
        raise ScoringError(f"{where}: `disqualified` must be true or false")
    scores = rec["scores"]
    if not isinstance(scores, dict):
        raise ScoringError(f"{where}: `scores` must be a mapping of d1 to d5")
    extra = sorted(map(str, scores.keys() - set(DIMENSIONS)))
    if extra:
        raise ScoringError(f"{where}: unknown dimension {', '.join(extra)} (dimensions are d1 to d5)")
    clean = {}
    for dim in DIMENSIONS:
        if dim not in scores:
            raise ScoringError(f"{where}: missing score {dim}")
        value = scores[dim]
        if isinstance(value, str) and value.strip().lower() == NOT_APPLICABLE:
            if dim != "d3":
                raise ScoringError(f"{where}: {dim} cannot be n/a (only d3, residency, can)")
            clean[dim] = NOT_APPLICABLE
            continue
        if not _whole(value):
            raise ScoringError(f"{where}: {dim} must be a whole number of points, not {value!r}")
        if not 0 <= value <= MAX_POINTS[dim]:
            raise ScoringError(f"{where}: {dim} must be 0 to {MAX_POINTS[dim]}, not {value}")
        clean[dim] = value
    if rec["disqualified"] and clean["d1"] != 0:
        raise ScoringError(f"{where}: disqualified, so d1 must be 0 (a disqualifier sets dimension 1 to zero)")
    skill = _text(rec, "skill", where)
    if not SKILL_RE.match(skill):
        raise ScoringError(f"{where}: `skill` {skill!r} is not a skill ID")
    return Grade(run, _text(rec, "scenario", where), skill, condition, rec["pass"], grader, clean, rec["disqualified"], where)


def load_grades(paths: list[Path]) -> list[Grade]:
    grades: list[Grade] = []
    files = yaml_files(paths)
    if not files:
        raise ScoringError("no graded scores file given")
    for path in files:
        data = read_yaml(path)
        if not isinstance(data, list):
            raise ScoringError(f"{path.name}: must be a YAML list of grade records")
        grades += [_grade(rec, f"{path.name} record {i}") for i, rec in enumerate(data, 1)]
    if not grades:
        raise ScoringError("the graded scores files hold no grade")
    _check_consistent(grades)
    return grades


def _check_consistent(grades: list[Grade]) -> None:
    answer: dict[str, tuple] = {}
    seen: set[tuple] = set()
    applicable: dict[tuple, bool] = {}
    conditions: dict[tuple, set] = {}
    for g in grades:
        key = (g.scenario, g.skill, g.condition)
        if answer.setdefault(g.run, key) != key:
            raise ScoringError(f"{g.where}: run {g.run} is already used for {' '.join(answer[g.run])}")
        if (g.run, g.grader, g.pass_) in seen:
            raise ScoringError(f"{g.where}: a second {g.grader} grade for run {g.run} in pass {g.pass_}")
        seen.add((g.run, g.grader, g.pass_))
        na = g.scores["d3"] == NOT_APPLICABLE
        if applicable.setdefault((g.skill, g.scenario), na) != na:
            raise ScoringError(f"{g.where}: {g.scenario} has d3 n/a in some grades and scored in others")
        conditions.setdefault((g.skill, g.scenario), set()).add(g.condition)
    for (skill, scenario), present in sorted(conditions.items()):
        for c in CONDITIONS:
            if c not in present:
                raise ScoringError(f"{skill} {scenario}: no {c} runs (a scenario needs both conditions)")


@dataclass(frozen=True)
class LoadRow:
    skill: str
    task: str
    load_tokens: int
    budget: int


def load_load_file(path: Path) -> list[LoadRow]:
    data = read_yaml(path)
    if not isinstance(data, list):
        raise ScoringError(f"{path.name}: must be a YAML list of {{skill, task, load_tokens, budget}}")
    rows = []
    for i, rec in enumerate(data, 1):
        where = f"{path.name} row {i}"
        if not isinstance(rec, dict) or set(rec) != {"skill", "task", "load_tokens", "budget"}:
            raise ScoringError(f"{where}: needs exactly skill, task, load_tokens and budget")
        for key in ("load_tokens", "budget"):
            if not _whole(rec[key]) or rec[key] < 0:
                raise ScoringError(f"{where}: {key} must be a whole number of tokens")
        rows.append(LoadRow(_text(rec, "skill", where), _text(rec, "task", where), rec["load_tokens"], rec["budget"]))
    return rows


# ---------------------------------------------------------------- rules (pure)

def run_score(scores: dict, exclude: tuple = ()) -> float:
    dims = [d for d in DIMENSIONS if d not in exclude and scores[d] != NOT_APPLICABLE]
    return 100.0 * sum(scores[d] for d in dims) / sum(MAX_POINTS[d] for d in dims)


def margin(se: float) -> float:
    return max(START_MARGIN, 2 * se)


def rule_1(mean_difference: float, m: float) -> bool:
    """The mean of (with - without) across the skill's scenarios is at least M."""
    return mean_difference >= m - EPS


def rule_2(differences: list[float], m: float) -> bool:
    """On no scenario does with trail without by more than M."""
    return all(-d <= m + EPS for d in differences)


def rule_3(d4_means: list[tuple[float, float]], dq_with: int, dq_without: int) -> bool:
    """With never scores lower on dimension 4 (per scenario: (with mean, without mean)) and has no more disqualifier hits."""
    return all(w >= wo - EPS for w, wo in d4_means) and dq_with <= dq_without


def check_2(without_means: list[float]) -> bool:
    """Without scores 90 or more on every scenario."""
    return all(m >= WITHOUT_HIGH - EPS for m in without_means)


def calibration_reasons(mad: float, gap: float | None, dq_disagreements: int) -> list[str]:
    out = []
    if mad > CAL_MAD + EPS:
        out.append(f"mean absolute difference {mad:.1f} is more than {CAL_MAD:g}")
    if gap is not None and gap > CAL_GAP + EPS:
        out.append(f"signed differences for with and without differ by {gap:.1f}, more than {CAL_GAP:g}")
    if dq_disagreements:
        out.append(f"{dq_disagreements} sampled answer(s) with the disqualifier decided differently")
    return out


def trigger_pass(positives_loaded: int, positives: int, negatives_loaded: int, negatives: int) -> bool:
    """At least 9 of 10 positives and at most 1 of 10 negatives load the skill (scaled for other counts)."""
    return positives_loaded >= math.ceil(0.9 * positives - EPS) and negatives_loaded <= math.floor(0.1 * negatives + EPS)


# ---------------------------------------------------------------- runs

@dataclass
class Run:
    id: str
    scenario: str
    skill: str
    condition: str
    grades: dict = field(default_factory=lambda: {g: [] for g in GRADERS})     # grader -> [Grade]

    def score(self, grader: str, exclude: tuple = ()) -> float:
        return statistics.fmean(run_score(g.scores, exclude) for g in self.grades[grader])

    def dq(self, grader: str) -> bool:
        return any(g.disqualified for g in self.grades[grader])

    def mean_dim(self, grader: str, dim: str) -> float | None:
        values = [g.scores[dim] for g in self.grades[grader] if g.scores[dim] != NOT_APPLICABLE]
        return statistics.fmean(values) if values else None

    @property
    def paired(self) -> bool:
        return bool(self.grades["sonnet"]) and bool(self.grades["opus"])


def build_runs(grades: list[Grade]) -> dict[str, Run]:
    runs: dict[str, Run] = {}
    for g in grades:
        runs.setdefault(g.run, Run(g.run, g.scenario, g.skill, g.condition)).grades[g.grader].append(g)
    return runs


def grader_variance(runs: list[Run], exclude: tuple = ()) -> tuple[float | None, int]:
    """Half the mean squared Sonnet - Opus difference over every paired run (pooled across skills)."""
    diffs = [r.score("sonnet", exclude) - r.score("opus", exclude) for r in runs if r.paired]
    if not diffs:
        return None, 0
    return statistics.fmean(d * d for d in diffs) / 2, len(diffs)


def _pass_notes(runs: list[Run], grader_of) -> list[str]:
    notes = []
    counts = {r.id: len(r.grades[grader_of(r)]) for r in runs}
    most = max(counts.values())
    short = sorted(i for i, n in counts.items() if n < most)
    if short:
        notes.append(f"runs scored from fewer passes than others ({most}): {', '.join(short)}")
    return notes


def calibration(runs: list[Run], needed: int | None = None) -> dict:
    """Section 3 calibration on the runs with both grades. `needed` is the sample size (default: 25% of the Sonnet-graded
    runs, rounded up, as for one skill)."""
    sonnet_runs = [r for r in runs if r.grades["sonnet"]]
    pairs = [r for r in runs if r.paired]
    out = {"status": "not applicable", "sonnet_graded": len(sonnet_runs), "pairs": len(pairs),
           "needed": math.ceil(len(sonnet_runs) * SAMPLE_SHARE) if needed is None else needed, "mean_absolute_difference": None, "signed_with": None,
           "signed_without": None, "signed_gap": None, "disqualifier_disagreements": 0, "reasons": [], "notes": []}
    if not sonnet_runs and not pairs:
        out["notes"].append("no Sonnet-graded answers: Opus grades in full")
        return out
    if not pairs:
        out["status"] = "no sample"
        out["notes"].append(f"no answer has both a Sonnet and an Opus grade (the sample needs {out['needed']})")
        return out
    diffs = {r.id: r.score("sonnet") - r.score("opus") for r in pairs}
    out["mean_absolute_difference"] = statistics.fmean(abs(d) for d in diffs.values())
    for c in CONDITIONS:
        in_c = [diffs[r.id] for r in pairs if r.condition == c]
        out[f"signed_{c}"] = statistics.fmean(in_c) if in_c else None
        if not in_c:
            out["notes"].append(f"the sample has no {c} answer (both conditions must be present)")
    if out["signed_with"] is not None and out["signed_without"] is not None:
        out["signed_gap"] = abs(out["signed_with"] - out["signed_without"])
    out["disqualifier_disagreements"] = sum(1 for r in pairs if r.dq("sonnet") != r.dq("opus"))
    if len(pairs) < out["needed"]:
        out["notes"].append(f"the sample has {len(pairs)} of the {out['needed']} answers it needs (25% of the "
                            f"Sonnet-graded answers, rounded up per skill)")
    out["reasons"] = calibration_reasons(out["mean_absolute_difference"], out["signed_gap"], out["disqualifier_disagreements"])
    out["status"] = "fails" if out["reasons"] else "passes"
    return out


# ---------------------------------------------------------------- one skill

def _scoring_grader(runs: list[Run]):
    sonnet_runs = [r for r in runs if r.grades["sonnet"]]
    full_regrade = bool(sonnet_runs) and all(r.grades["opus"] for r in sonnet_runs)
    if full_regrade:
        return "opus", (lambda r: "opus")
    return ("sonnet" if sonnet_runs else "opus"), (lambda r: "sonnet" if r.grades["sonnet"] else "opus")


def _decide(runs: list[Run], grader_of, gvar: float | None, given_margin: float | None, exclude: tuple) -> dict:
    """Scenario means, SE, M and the three win rules for one skill's runs."""
    by_scenario: dict[str, dict[str, list[Run]]] = {}
    for r in runs:
        by_scenario.setdefault(r.scenario, {c: [] for c in CONDITIONS})[r.condition].append(r)
    scenarios, squares, df, inverse_sums = [], 0.0, 0, []
    for name in sorted(by_scenario):
        cells = by_scenario[name]
        row = {"scenario": name}
        for c in CONDITIONS:
            scores = [r.score(grader_of(r), exclude) for r in cells[c]]
            mean = statistics.fmean(scores)
            squares += sum((x - mean) ** 2 for x in scores)
            df += len(scores) - 1
            d4 = [r.mean_dim(grader_of(r), "d4") for r in cells[c]]
            row.update({f"{c}_mean": mean, f"{c}_runs": len(scores), f"d4_{c}": statistics.fmean(d4),
                        f"disqualifiers_{c}": sum(1 for r in cells[c] if r.dq(grader_of(r)))})
        row["difference"] = row["with_mean"] - row["without_mean"]
        inverse_sums.append(1 / row["with_runs"] + 1 / row["without_runs"])
        scenarios.append(row)
    run_var = squares / df if df else None
    se = None
    if run_var is not None:
        se = math.sqrt((run_var + (gvar or 0.0)) * statistics.fmean(inverse_sums))
    computed = margin(se) if se is not None else None
    m = given_margin if given_margin is not None else computed
    diffs = [s["difference"] for s in scenarios]
    mean_diff = statistics.fmean(diffs)
    dq_with = sum(s["disqualifiers_with"] for s in scenarios)
    dq_without = sum(s["disqualifiers_without"] for s in scenarios)
    rules = {}
    if m is None:
        why = "SE cannot be computed: no condition of any scenario has two runs, and no --margin was given"
        rules["1"] = {"result": "undecided", "why": why}
        rules["2"] = {"result": "undecided", "why": why}
    else:
        ok = rule_1(mean_diff, m)
        rules["1"] = {"result": "pass" if ok else "fail",
                      "why": f"mean difference {mean_diff:+.2f} is {'at least' if ok else 'below'} M {m:.2f}"}
        trailing = [s["scenario"] for s in scenarios if not rule_2([s["difference"]], m)]
        rules["2"] = {"result": "fail" if trailing else "pass",
                      "why": (f"with trails without by more than M {m:.2f} on {', '.join(trailing)}" if trailing
                              else f"with trails without by more than M {m:.2f} on no scenario")}
    lower = [s["scenario"] for s in scenarios if not rule_3([(s["d4_with"], s["d4_without"])], 0, 0)]
    reasons = []
    if lower:
        reasons.append(f"with scores lower on dimension 4 on {', '.join(lower)}")
    if dq_with > dq_without:
        reasons.append(f"with has more disqualifier hits ({dq_with} against {dq_without})")
    rules["3"] = {"result": "fail" if reasons else "pass",
                  "why": "; ".join(reasons) or (f"dimension 4 never lower with; disqualifier hits {dq_with} with, "
                                                f"{dq_without} without")}
    results = [r["result"] for r in rules.values()]
    win = "no" if "fail" in results else ("undecided" if "undecided" in results else "yes")
    return {"scenarios": scenarios, "run_variance": run_var, "run_variance_df": df, "se": se, "margin_computed": computed,
            "margin": m, "margin_source": "given" if given_margin is not None else ("computed" if computed is not None else "none"),
            "mean_difference": mean_diff, "rules": rules, "win": win}


def _dimension_means(runs: list[Run], grader_of) -> dict:
    out = {}
    for c in CONDITIONS:
        in_c = [r for r in runs if r.condition == c]
        out[c] = {}
        for dim in DIMENSIONS:
            values = [v for v in (r.mean_dim(grader_of(r), dim) for r in in_c) if v is not None]
            out[c][dim] = statistics.fmean(values) if values else None
    return out


def score_skill(skill: str, runs: list[Run], gvar, gvar_no_d5, given_margin, load_rows: list[LoadRow] | None) -> dict:
    name, grader_of = _scoring_grader(runs)
    result = {"skill": skill, "scoring_grader": name}
    result.update(_decide(runs, grader_of, gvar, given_margin, ()))
    result["dimension_means"] = _dimension_means(runs, grader_of)
    cal = calibration(runs)
    result["calibration"] = cal
    result["provisional"] = cal["status"] == "fails" and name != "opus"
    notes = _pass_notes(runs, grader_of)
    for s in result["scenarios"]:
        if s["with_runs"] != s["without_runs"]:
            notes.append(f"{s['scenario']}: unequal run counts (with {s['with_runs']}, without {s['without_runs']})")
    for scenario in sorted({r.scenario for r in runs}):
        graders = {grader_of(r) for r in runs if r.scenario == scenario}
        if len(graders) > 1:
            notes.append(f"{scenario}: some runs are scored by Sonnet and some by Opus (a run lacks a Sonnet grade)")
    if result["provisional"]:
        notes.append("calibration fails and Opus has not re-graded every answer: these results are provisional")
    result["notes"] = notes

    checks = {}
    win = result["win"]
    checks["1"] = ({"result": "fires", "why": "fails the win rule (rule " + ", ".join(
                       k for k, v in result["rules"].items() if v["result"] == "fail") + ")"} if win == "no"
                   else {"result": "undecided", "why": "the win rule is undecided"} if win == "undecided"
                   else {"result": "does not fire", "why": "the win rule holds"})
    without = [(s["scenario"], s["without_mean"]) for s in result["scenarios"]]
    if check_2([m for _, m in without]):
        checks["2"] = {"result": "fires", "why": "without scores 90 or more on every scenario"}
    else:
        low = [f"{n} ({m:.1f})" for n, m in without if m < WITHOUT_HIGH - EPS]
        checks["2"] = {"result": "does not fire", "why": f"without scores below 90 on {', '.join(low)}"}
    no_d5 = _decide(runs, grader_of, gvar_no_d5, given_margin, ("d5",))
    result["without_d5"] = {k: no_d5[k] for k in ("mean_difference", "se", "margin", "win")}
    result["without_d5"]["rules"] = no_d5["rules"]
    if win != "yes":
        checks["3"] = {"result": "does not apply", "why": "no win to lose"}
    elif no_d5["win"] == "yes":
        checks["3"] = {"result": "does not fire",
                       "why": f"without dimension 5 the win holds (difference {no_d5['mean_difference']:+.1f}, M {no_d5['margin']:.1f})"}
    else:
        failed = ", ".join(k for k, v in no_d5["rules"].items() if v["result"] != "pass")
        checks["3"] = {"result": "fires", "why": f"without dimension 5 the win disappears (difference "
                       f"{no_d5['mean_difference']:+.1f}, rule {failed} not met)"}
    if load_rows is None:
        checks["4"] = {"result": "not checked", "why": "no load measurements given (--load)"}
    else:
        mine = [r for r in load_rows if r.skill == skill]
        over = [r for r in mine if r.load_tokens > r.budget]
        if not mine:
            checks["4"] = {"result": "not checked", "why": "the load file has no row for this skill"}
        elif over:
            checks["4"] = {"result": "fires", "why": "; ".join(f"{r.task} {r.load_tokens} load tokens against a budget of "
                                                               f"{r.budget}" for r in over)
                           + ": reported to the owner, who decides; never by itself a reason to trim or withhold (OD14)"}
        else:
            checks["4"] = {"result": "does not fire", "why": "; ".join(f"{r.task} {r.load_tokens} within {r.budget}" for r in mine)}
    result["checks"] = checks
    return result


# ---------------------------------------------------------------- the whole report

def score(grades: list[Grade], load_rows: list[LoadRow] | None = None, given_margin: float | None = None) -> dict:
    runs = build_runs(grades)
    all_runs = list(runs.values())
    gvar, pairs = grader_variance(all_runs)
    gvar_no_d5, _ = grader_variance(all_runs, ("d5",))
    notes = []
    if gvar is None:
        notes.append("grader variance not available: no answer has both a Sonnet and an Opus grade, so SE uses "
                     "run-to-run variance only")
    skills = []
    for skill in sorted({r.skill for r in all_runs}):
        skills.append(score_skill(skill, [r for r in all_runs if r.skill == skill], gvar, gvar_no_d5, given_margin, load_rows))
    pooled = calibration(all_runs, needed=sum(s["calibration"]["needed"] for s in skills))
    pooled["note"] = "pooled across skills; reported only (the re-grade decision is per skill)"
    return {"grader_variance": {"value": gvar, "pairs": pairs, "method": "half the mean squared Sonnet - Opus difference, "
                                "pooled across skills"},
            "calibration_pooled": pooled, "given_margin": given_margin, "skills": skills, "notes": notes,
            "counts": {"grades": len(grades), "runs": len(all_runs), "skills": len(skills),
                       "scenarios": len({(r.skill, r.scenario) for r in all_runs})}}


def _f(value, fmt=".1f", none="n/a") -> str:
    return none if value is None else format(value, fmt)


def _calibration_lines(cal: dict, indent: str, pooled: bool = False) -> list[str]:
    if cal["status"] == "not applicable":
        return [f"{indent}not applicable: " + "; ".join(cal["notes"])]
    status = cal["status"]
    if pooled:
        status = {"fails": "outside the per-skill limits", "passes": "within the per-skill limits"}.get(status, status)
    lines = [f"{indent}{status}: {cal['pairs']} answers with both grades (sample needs {cal['needed']} of "
             f"{cal['sonnet_graded']} Sonnet-graded)"]
    if cal["mean_absolute_difference"] is not None:
        lines.append(f"{indent}mean absolute difference {_f(cal['mean_absolute_difference'])}; mean signed (Sonnet - Opus) "
                     f"with {_f(cal['signed_with'], '+.1f')}, without {_f(cal['signed_without'], '+.1f')}; "
                     f"disqualifier decided differently {cal['disqualifier_disagreements']}")
    for r in cal["reasons"]:
        lines.append(f"{indent}{'over a limit' if pooled else 'fires'}: {r}")
    for n in cal["notes"]:
        lines.append(f"{indent}note: {n}")
    return lines


def render_text(report: dict) -> str:
    c = report["counts"]
    gv = report["grader_variance"]
    lines = [f"Scenario scores: {c['skills']} skills, {c['scenarios']} scenarios, {c['runs']} runs, {c['grades']} grades",
             f"Grader variance (pooled across skills): {_f(gv['value'])}" + (
                 f" from {gv['pairs']} answers with Sonnet and Opus grades (half the mean squared difference)"
                 if gv["value"] is not None else " (no answer has both a Sonnet and an Opus grade)")]
    if report["given_margin"] is not None:
        lines.append(f"M in force (given): {report['given_margin']:.1f}")
    for n in report["notes"]:
        lines.append(f"Note: {n}")
    for s in report["skills"]:
        lines += ["", f"Skill {s['skill']}" + ("  (provisional)" if s["provisional"] else ""),
                  f"  Scoring grader: {s['scoring_grader']}"]
        for sc in s["scenarios"]:
            lines.append(f"  {sc['scenario']}: with {sc['with_mean']:.1f} ({sc['with_runs']} runs), without "
                         f"{sc['without_mean']:.1f} ({sc['without_runs']} runs), difference {sc['difference']:+.1f}; "
                         f"d4 with {sc['d4_with']:.2f}, without {sc['d4_without']:.2f}; disqualifiers with "
                         f"{sc['disqualifiers_with']}, without {sc['disqualifiers_without']}")
        lines.append(f"  Run-to-run variance {_f(s['run_variance'])} ({s['run_variance_df']} degrees of freedom); SE {_f(s['se'])}")
        if s["margin_computed"] is not None:
            lines.append(f"  M = max(10, 2 x {s['se']:.1f}) = {s['margin_computed']:.1f}"
                         + (f"; applied: {s['margin']:.1f} (given)" if s["margin_source"] == "given" else ""))
        else:
            lines.append("  M = not computed" + (f"; applied: {s['margin']:.1f} (given)" if s["margin"] is not None else ""))
        lines.append(f"  Mean difference {s['mean_difference']:+.1f}")
        for k, v in s["rules"].items():
            lines.append(f"  Win rule {k}: {v['result']}: {v['why']}")
        lines.append(f"  Win: {s['win']}")
        lines.append("  Not worth keeping (section 7):")
        for k, v in s["checks"].items():
            lines.append(f"    Check {k} {v['result']}: {v['why']}")
        dm = s["dimension_means"]
        for cond in CONDITIONS:
            lines.append(f"  Mean per dimension, {cond}: " + ", ".join(f"{d} {_f(dm[cond][d], '.2f')}" for d in DIMENSIONS))
        lines.append("  Calibration:")
        lines += _calibration_lines(s["calibration"], "    ")
        for n in s["notes"]:
            lines.append(f"  Note: {n}")
    lines += ["", "Calibration pooled across skills (reported only):"]
    lines += _calibration_lines(report["calibration_pooled"], "  ", pooled=True)
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- trigger test (section 5)

SHOULD, SHOULD_NOT = "should-trigger", "should-not-trigger"


@dataclass(frozen=True)
class TriggerItem:
    skill: str
    label: str
    prompt: str
    near_miss_of: str | None
    order: int                     # position in its file's list, positives first


def context_pack_ids() -> set[str]:
    try:
        data = yaml.safe_load(VOCABULARY.read_text(encoding="utf-8"))
        return {str(p["id"]) for p in data.get("context_packs") or []}
    except (OSError, UnicodeDecodeError, yaml.YAMLError, KeyError, TypeError, AttributeError) as exc:
        raise LoadError(f"spec/vocabulary.yml: cannot read context_packs ({type(exc).__name__})") from exc


def _trigger_item(raw, skill: str, label: str, where: str, order: int) -> TriggerItem:
    near = None
    if isinstance(raw, dict):
        unknown = sorted(map(str, raw.keys() - {"prompt", "near_miss_of"}))
        if unknown or "prompt" not in raw:
            raise ScoringError(f"{where}: an item is a prompt string or {{prompt, near_miss_of}}"
                               + (f" (unknown key {', '.join(unknown)})" if unknown else " (no prompt)"))
        if "near_miss_of" in raw:
            if label == SHOULD:
                raise ScoringError(f"{where}: near_miss_of belongs to a negative prompt")
            near = str(raw["near_miss_of"]).strip()
            if not SKILL_RE.match(near):
                raise ScoringError(f"{where}: near_miss_of {near} is not a skill ID")
            if near == skill:
                raise ScoringError(f"{where}: near_miss_of names the file's own skill {skill}")
        raw = raw["prompt"]
    if not isinstance(raw, str) or not raw.strip():
        raise ScoringError(f"{where}: the prompt is empty or not text")
    return TriggerItem(skill, label, raw.strip(), near, order)


def load_triggers(paths: list[Path]) -> tuple[list[TriggerItem], list[str]]:
    """Items of every trigger file, in skill ID order, and warnings for counts that differ from section 5."""
    files = yaml_files(paths)
    if not files:
        raise ScoringError("no trigger file found (tests/triggers/<skill id>.yml)")
    by_skill: dict[str, Path] = {}
    for path in files:
        if not SKILL_RE.match(path.stem):
            raise ScoringError(f"{path.name}: the file name must be a skill ID (tests/triggers/<skill id>.yml)")
        if path.stem in by_skill:
            raise ScoringError(f"{path.name}: skill {path.stem} is given twice")
        by_skill[path.stem] = path
    items, warnings = [], []
    for skill in sorted(by_skill):
        path = by_skill[skill]
        data = read_yaml(path)
        if not isinstance(data, dict) or set(data) != {"positive", "negative"}:
            raise ScoringError(f"{path.name}: must hold exactly a positive: list and a negative: list")
        order = 0
        for key, label in (("positive", SHOULD), ("negative", SHOULD_NOT)):
            if not isinstance(data[key], list) or not data[key]:
                raise ScoringError(f"{path.name}: {key} must be a non-empty list")
            for i, raw in enumerate(data[key], 1):
                items.append(_trigger_item(raw, skill, label, f"{path.name} {key} item {i}", order))
                order += 1
        n_pos, n_neg = len(data["positive"]), len(data["negative"])
        near = sum(1 for it in items if it.skill == skill and it.near_miss_of)
        if n_pos != TRIGGER_POSITIVES:
            warnings.append(f"{skill} has {n_pos} positive prompts (section 5 asks for {TRIGGER_POSITIVES})")
        if n_neg != TRIGGER_NEGATIVES:
            warnings.append(f"{skill} has {n_neg} negative prompts (section 5 asks for {TRIGGER_NEGATIVES})")
        if near < TRIGGER_NEAR:
            warnings.append(f"{skill} has {near} near misses among its negatives (section 5 asks for at least {TRIGGER_NEAR})")
    return items, warnings


def build_sheet(items: list[TriggerItem], seed: int, batch_size: int, sources: list[str]) -> tuple[dict, dict]:
    """(sheet, labels): the items shuffled with `seed`; the sheet holds only ID, batch and prompt."""
    ordered = sorted(items, key=lambda it: (it.skill, it.order))
    random.Random(seed).shuffle(ordered)
    width = max(3, len(str(len(ordered))))
    prompts, labelled = [], {}
    for i, it in enumerate(ordered):
        item_id = f"TP-{i + 1:0{width}d}"
        prompts.append({"id": item_id, "batch": i // batch_size + 1, "prompt": it.prompt})
        labelled[item_id] = {"skill": it.skill, "label": it.label, "prompt": it.prompt}
        if it.near_miss_of:
            labelled[item_id]["near_miss_of"] = it.near_miss_of
    sheet = {"batch_size": batch_size, "prompts": prompts}
    labels = {"seed": seed, "batch_size": batch_size, "sources": sources, "items": labelled}
    return sheet, labels


SHEET_HEADER = ("# Trigger test sheet. For each prompt, name the one skill or context pack from the catalogue that you would\n"
                "# load, or none. Answer as a mapping of prompt ID to that ID, for example TP-001: none.\n")


def _labels(data, name: str) -> dict:
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, dict) or not items:
        raise ScoringError(f"{name}: not a labels file from trigger-sheet (no items mapping)")
    for item_id, v in items.items():
        if (not isinstance(v, dict) or v.get("label") not in (SHOULD, SHOULD_NOT) or not SKILL_RE.match(str(v.get("skill", "")))
                or not isinstance(v.get("prompt"), str)):
            raise ScoringError(f"{name}: item {item_id} needs skill, label ({SHOULD} or {SHOULD_NOT}) and prompt")
    return {str(k): v for k, v in items.items()}


def _results(data, name: str, labels: dict) -> dict[str, str | None]:
    if not isinstance(data, dict):
        raise ScoringError(f"{name}: must be a mapping of prompt ID to a skill ID, a context pack ID or none")
    if "prompts" in data and "batch_size" in data:
        raise ScoringError(f"{name}: this is the trigger sheet; give the tester's results (prompt ID to skill ID or none)")
    packs = context_pack_ids()
    results = {}
    for key, value in data.items():
        item_id = str(key)
        if item_id not in labels:
            raise ScoringError(f"{name}: {item_id} is not on the sheet")
        if not isinstance(value, str) or not value.strip():
            raise ScoringError(f"{name}: {item_id}: give a skill ID, a context pack ID or none")
        value = value.strip()
        if value.lower() == "none":
            results[item_id] = None
        elif SKILL_RE.match(value) or value in packs:
            results[item_id] = value
        else:
            raise ScoringError(f"{name}: {item_id}: {value} is not a skill ID, a context pack ID or none")
    missing = sorted(set(labels) - set(results))
    if missing:
        raise ScoringError(f"{name}: no result for {len(missing)} prompt(s), first {missing[0]}")
    return results


def score_triggers(labels_data, results_data, labels_name: str = "labels", results_name: str = "results") -> dict:
    labels = _labels(labels_data, labels_name)
    results = _results(results_data, results_name, labels)
    skills = []
    for skill in sorted({v["skill"] for v in labels.values()}):
        own = {i: v for i, v in sorted(labels.items()) if v["skill"] == skill}
        pos = {i: v for i, v in own.items() if v["label"] == SHOULD}
        neg = {i: v for i, v in own.items() if v["label"] == SHOULD_NOT}
        misses = [{"id": i, "chosen": results[i] or "none", "prompt": v["prompt"]} for i, v in pos.items() if results[i] != skill]
        false = [{"id": i, "near_miss_of": v.get("near_miss_of"), "prompt": v["prompt"]}
                 for i, v in neg.items() if results[i] == skill]
        others = [{"id": i, "skill": v["skill"], "label": v["label"], "prompt": v["prompt"]}
                  for i, v in sorted(labels.items()) if v["skill"] != skill and results[i] == skill]
        loaded = len(pos) - len(misses)
        ok = trigger_pass(loaded, len(pos), len(false), len(neg))
        skills.append({"skill": skill, "result": "pass" if ok else "fail", "positives": len(pos), "positives_loaded": loaded,
                       "negatives": len(neg), "negatives_loaded": len(false),
                       "needed_positives": math.ceil(0.9 * len(pos) - EPS), "allowed_negatives": math.floor(0.1 * len(neg) + EPS),
                       "misses": misses, "false_triggers": false, "chosen_by_other_prompts": others})
    seed = labels_data.get("seed") if isinstance(labels_data, dict) else None
    return {"seed": seed, "prompts": len(labels), "skills": skills}


def render_triggers(report: dict) -> str:
    lines = [f"Trigger test (section 5): {report['prompts']} prompts, sheet seed {report['seed']}. A skill passes when at least "
             "90% of its positives (9 of 10) and at most 10% of its negatives (1 of 10) load it."]
    for s in report["skills"]:
        lines.append(f"{s['skill']}: {'passes' if s['result'] == 'pass' else 'fails'}: {s['positives_loaded']} of "
                     f"{s['positives']} positives loaded it (needs {s['needed_positives']}), {s['negatives_loaded']} of "
                     f"{s['negatives']} negatives loaded it (allows {s['allowed_negatives']})")
        for m in s["misses"]:
            lines.append(f"  miss: {m['id']} chose {m['chosen']}: {m['prompt']}")
        for f in s["false_triggers"]:
            near = f" (near miss of {f['near_miss_of']})" if f["near_miss_of"] else ""
            lines.append(f"  false trigger: {f['id']}{near}: {f['prompt']}")
        for o in s["chosen_by_other_prompts"]:
            lines.append(f"  chosen by a {o['skill']} {'positive' if o['label'] == SHOULD else 'negative'} prompt "
                         f"(not counted here): {o['id']}: {o['prompt']}")
    return "\n".join(lines) + "\n"
